# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from qshot.qsix import long
from qshot.qsix import map2

__all__ = ['ColumnSchemaError', 'ColumnSchemaCache',
           'get_schema', 'fetch_custom_columns']

import time
from fnmatch import fnmatch

import qshot
from qshot import constants as c
import qshot.sql.model as m
from qshot.sql.model import CustomColumn, ColumnSchema
from ._base import resolve_one # circle jerk: cache

from qshot import loggers
LOG = loggers.getLogger(__name__)
COMMIT = True

class ColumnSchemaError(qshot.exc.QshotError):
	pass


class ColumnSchemaCache(object):
	_schemas = {}
	_schemas_by_code = {}
	_schemas_by_project = {}

	@classmethod
	def get(self, link_type, project, column_name='', refresh=False, return_dict=False):
		from . import cache, db
		if link_type=='Project':
			key = 'Project'
		else:
			if project and not isinstance(project, cache.CachedEntity):
				project = cache.ProjectCache.get(project)
			key = (project['code'], link_type)

		if refresh or key not in self._schemas:
			if link_type == 'Project':
				querystr = ("SELECT * FROM ColumnSchema"
				            " WHERE link_type='%s' AND retired=0") % link_type
			else:
				querystr = ("SELECT * FROM ColumnSchema"
				            " WHERE link_type='%s'"
				            " AND project_id=%i AND retired=0") % (link_type, project['id'])
			schemas = db.execute_query(querystr)

			for sch in schemas:
				# Add some extra data to each schema record
				if link_type != 'Project':
					sch['project'] = project
				sch['entity_type'] = 'ColumnSchema'
				# Cast `default_value` to correct type (always stored as string in db)
				if sch['datatype'] in ('date', 'datetime'):
					sch['default_value'] = None
				else:
					_convert_datatype(sch['datatype'], sch, key='default_value')

			# Cast to cache.CachedEntity
			schemas = map2(cache.CachedEntity, schemas)

			# Keep track of all Project/entity_type schemas that have been
			# fetched from db, for caching use
			self._schemas[key] = schemas

			schema_dict = {}
			for entry in schemas:
				if entry['code'] in schema_dict:
					raise RuntimeError('duplicate schema key: %s' % entry['code'])
				schema_dict[entry['code']] = entry
			if link_type!='Project':
				self._schemas_by_project[project['code']] = schema_dict
			self._schemas_by_code.update(schema_dict)

		if column_name and return_dict:
			raise qshot.exc.ArgumentError("column_name and return_dict can't both be True")
		elif column_name:
			column_name = get_column_name(link_type, project, column_name)
			return self._schemas_by_code.get(column_name)
		elif return_dict:
			return self._schemas_by_project[project['code']]
		else:
			return self._schemas[key]

	@classmethod
	def clear(cls):
		cls._schemas.clear()
		cls._schemas_by_code.clear()
		cls._schemas_by_project.clear()


def get_schema(project, link_type, code, datatype='', name='', category='',
               default_value=None, default_visible=False, gui_visible=True,
               description='', list_values=None,
               create_missing=False, commit=COMMIT, sqla_record=False, **args):
	from . import cache, resolve

	project = cache.ProjectCache.get(project) # sometimes redundant when passing project record

	code = get_column_name(link_type, project.code, code)

	schema = ColumnSchemaCache.get(link_type, project, code, return_dict=False)
	if not schema:
		# Try once more, but refresh cache first - in case schema has just been created
		schema = ColumnSchemaCache.get(link_type, project, code,
		                               refresh=True, return_dict=False)
	#if len(schema) > 1:
	#	raise qshot.exc.FindOneError('Found more than one ColumnSchema named '+code)
	if schema and sqla_record:
		schema = resolve('ColumnSchema', schema)
	if not schema:
		if not datatype:
			raise qshot.exc.ArgumentError('datatype not specified')
		if not create_missing:
			raise ColumnSchemaError("No ColumnSchema named '%s' exists" % code)

		# FixMe: Extract column creation to separate function.
		# Having it here is ridiculous
		args.update({
		    'link_type':       link_type,
		    'code':            code,
		    'name':            name or code.split('/')[-1].replace('_', ' ').capitalize(),
		    'datatype':        datatype,
		    'default_value':   default_value,
		    'gui_visible':     gui_visible,
		    'description':     description,
		    'category':        category,
		    'list_values':     list_values,
		    'default_visible': default_visible,
		})
		if link_type != 'Project':
			args['project'] = resolve_one('Project', project)

		unknown_columns = []
		for col in args.keys():
			if col not in ColumnSchema.columns():
				unknown_columns.append(col)
		if unknown_columns:
			raise qshot.exc.SchemaError(
			    'Unknown column%s: %s' % ('s' if len(unknown_columns)>1 else '',
			                              ', '.join(unknown_columns)))

		schema = ColumnSchema(**args)

		if commit:
			schema.add_to_session(True)
		ColumnSchemaCache.clear()
	return schema

def get_column_name(link_type, projectname, code):
	if link_type=='Project':
		return 'Project/%s' % (code.lower())
	if not isinstance(projectname, basestring):
		projectname = projectname['code']
	if not fnmatch(code, '%s/%s/*' % (projectname, link_type)):
		if '/' in code or projectname.lower() in code or link_type in code:
			raise qshot.exc.SchemaError('Incorrect ColumnSchema name')
		code = '%s/%s/%s' % (projectname.lower(), link_type, code.lower())
	return code

_set_custom_column_value = lambda *x, **xx: set_value(*x, **xx)
# internal use only, to make locating usages easier

def set_value(entity, schema, value, add_to_session=True, commit=COMMIT, resolved=False):
	"""
	``entity`` - a resolvable entity, hash or database id

	``schema`` can be any of the following:

	 * An SqlAlchemy, CachedEntity or Entity instance
	 * The schema code (either *projectname/link_type/code* or just the code - eg
	   *myproject/shot/myproperty* or simply *myproperty*
	 * The schema id
	"""
	# todo: preserve db connection
	# Removed resolving schemas based on their names - sha1: 8bd6111f5cd8a92674e3a126f1fdcb73b6e8e032
	if not resolved:
		entity = resolve_one(entity['entity_type'], entity)

	# Look for existing custom column entry on entity and use that - or create new one
	custcols = [x for x in entity[c.CUSTOM_COLUMNS] if x.code==schema.code]
	if len(custcols) > 1:
		raise qshot.exc.FindOneError("Found more than one CustomColumn named '%s' on entity '%s'"
		                             % (schema.code, entity.code))
	elif custcols:
		# Use existing
		custcol = custcols[0]
	else:
		# Create new
		if not resolved:
			schema = resolve_one('ColumnSchema', schema)
		args = {
		    'code': schema.code,
		    'schema': schema,
		    'project': getattr(entity, 'project', None),
		    'value': None, # value is set further down in this method
		    entity.entity_type.lower(): entity
		}
		custcol = CustomColumn(**args)
		if add_to_session:
			custcol.add_to_session()

	# Set the value
	if schema.datatype in ('int', 'float'):
		if value is not None:
			assert isinstance(value, (int, long, float)), TypeError('Expected int, long, float')
		custcol.number_value = value
		custcol.value = str(value)
	elif schema.datatype in ('date', 'datetime'):
		if value:
			custcol.value = value.strftime('%Y-%m-%d' if schema.datatype=='date'
			                               else '%Y-%m-%d %H.%M.%S')
		custcol.date_value = value
	else:
		custcol.value = value

	if commit:
		custcol.commit()
	return custcol

def fetch(entitylist, inject=True, all_entities=False):
	"""``all_entities`` - fetch custom columns for ALL entities, not just
	those passed in ``entitylist``. This is significantly faster in some
	cases, like when fetching columns for all projects"""
	from .find import _gui_find
	tm = time.time()

	enttype = entitylist[0]['entity_type']

	if enttype=='Project':
		# Get schema for the Project entity
		# Most tables have custom columns on a per-project page, but the Project
		# type obvisouly doesnt
		schemas = ColumnSchemaCache.get('Project', None)
	else:
		# Get schemas for given project and entity type
		# This fails if entitylist contains shots from different projects,
		# but that's very rare, so don't care
		schemas = ColumnSchemaCache.get(enttype, entitylist[0]['project_id'])

	# Set primary key column to enttype with '_id' appended - for example `asset_id`
	pk = enttype.lower()+'_id'

	# If `all_entities` is True, fetch all custom columns for the specified enttype,
	# otherwise fetch only for those in given entitylist
	if all_entities:
		if enttype=='Project':
			ids = [[sch.id for sch in schemas]]
			fancyfilters = [['schema_id', 'is', ids]]
		else:
			entity_ids = [x['id'] for x in entitylist]
			fancyfilters = [[pk, 'is_not', None]]
	else:
		if enttype=='Project':
			ids = [[sch.id for sch in schemas]]
			fancyfilters = [['schema_id', 'is', ids]]
		else:
			entity_ids = [x['id'] for x in entitylist]
			fancyfilters = [[pk, 'is', entity_ids]]

	# Fetch CustomColumn objects with specified columns and filters
	coldata = _gui_find('CustomColumn',
                        columns = ['code', 'value', 'date_value', 'id', pk],
                        fancyfilters = fancyfilters,
                        map_entity=False,
                        query_name = 'q::fetchCustomColumns')
	coldata.execute()

	# Print  fetching took more than 0.2 seconds - that's too long
	tm = time.time()-tm
	if tm > 0.2:
		print('Fetched {} custom columns entries in {:.2f} sec'
		      .format(len(coldata), tm))

	def goober():
		# Make list of dicts keyed by parent entity
		custcols_per_entity = dict((s['id'],{}) for s in entitylist)
		custcols_per_entity, errors = {}, []

		for col in coldata:
			# Each coldata entry is a dict containing id of entity it belongs to, key and value
			# eg ``{'code': u'knerten5/Shot/camera', 'value': u'ARRI ALEXA Mini', 'shot_id': 41846}
			#
			# We turn this into a list of dicts keyed by parent entity's id and colname:
			# {41874 {'knerten5/Shot/camera': {'code': 'knerten5/Shot/camera',
			#                                   'entity_type': 'CustomColumn',
			#                                   'id': 12965L,
			#                                   'schema': <CachedEntity (ColumnSchema/knerten5/Shot/camera/404) at 0x12146fc8>,
			#                                   'shot_id': 41874L,
			#                                   'value': 'ARRI ALEXA Mini'},
			#   'knerten5/Shot/focal_length': {'code': 'knerten5/Shot/focal_length',
			#                                   ...
			#                                   'value': '25'}
			parent_id = col[pk]
			colname = col['code']
			custcols_per_entity.setdefault(parent_id, {})
			custcols_per_entity[parent_id][colname] = col

			# Add the corresponding CustomColumn schema to each column entry
			# FixMe: This may fail if column entries belong to a deprecated schema of type AssetList (kardemommeby/shoe_size)
			if isinstance(col, dict):
				col['schema'] = ColumnSchemaCache._schemas_by_code.get(colname)
			else:
				col.__dict__['schema'] = ColumnSchemaCache._schemas_by_code.get(colname)
			if not col['schema']:
				errors.append(colname)

		if errors and not qshot.database_config().test_db:
			errors = sorted(set(errors))
			msg = ('No ColumnSchema exists for propert%s %s'
					% ('y' if len(errors)==1 else 'ies', ', '.join(errors)))
			# Most likely error is schema has been deleted. Need to clean that up,
			# but just live with it for now
			try:
				qshot.report_message(msg, 'debug')
			except:
				# fails in qapi.fix later
				pass
		return custcols_per_entity

	custcols_per_entity = goober()

	asset_ids = []
	for s in entitylist:
		# For each entity, add existing CustomColumn values as if they were
		# normal attributes on the actual entity. When no CustomColumn record
		# exists for given entity, add the default value as defined by the
		# column's schema.
		#
		# For example, if we have a custom column named `foo`, with default
		# value 'bar' - for each shot we set shot.foo to the value of the
		# corresponding `foo` CustomColumn record - OR we set it to 'bar' on
		# any shot that has no CustomColumn entry for `foo`.
		#
		#    {'_custom_columns': {u'lens': {'_original_value': u'Cooke S4/i 32mm',
		#                                   'code': u'knerten5/Shot/lens',
		#                                   'entity_type': 'CustomColumn',
		#                                   'id': 18139L,
		#                                   'schema': <CachedEntity (ColumnSchema/knerten5/Shot/lens/403) at 0x17070d48>,
		#                                   'shot_id': 41613L,
		#                                   'value': u'Cooke S4/i 32mm'}},
		#     ...
		#     'code': u'q003.0_s001.0',
		#     'lens': u'Cooke S4/i 32mm',
		#     ...

		s['_custom_columns'] = {}
		for col_schema in schemas: # [col_schema['code'] for col_schema in schemas]
			code = col_schema['code'] # CustomColumns are named {projctname}/{entity_type}/{colname}
			colname = code.split('/')[-1]

			if code in custcols_per_entity.get(s['id'], {}):
				# CustomColumn record exists for current column on current entity
				col = custcols_per_entity[s['id']][code]
				s['_custom_columns'][colname] = col

				_convert_datatype(col['schema']['datatype'], col)['value']
				s[colname] = col['value']

			else:
				if col_schema.datatype=='list':
					s['_custom_columns'][colname] = None
				#	# Refactor coming up here so we can have default values on lists
				#	s[colname] = ''
				#else:
				# No value exists for current column on this entity.
				# Use default value, as defined in ColumnSchema
				s[colname] = col_schema['default_value']

			try:
				s._KoLuMnS[colname] = col_schema # Different in QShot 4!
			except:
				# gotta deal with this 2023
				pass
			if s[colname] and col_schema['datatype']=='assetlist':
				asset_ids.extend(s[colname])

	# For any assetlist columns, replace ids with cached asset data
	if asset_ids:
		_resolve_entities(asset_ids, entitylist, schemas)
fetch_custom_columns = fetch


def _resolve_entities(asset_ids, entitylist, schemas):
	# Make sure we have all affected assets in cache
	from . import cache
	assets = cache.AssetCache.get(set(asset_ids), columns=['project_id'])
	assets = dict((x['id'], x) for x in assets)

	for ent in entitylist:
		for entry in schemas:
			if entry['datatype'] == 'assetlist':
				code = entry['code']
				colname = code.split('/')[-1]
				hackadoodle = []
				for ass_id in ent[colname]:
					hackadoodle.append(
					    assets.get(ass_id, {'entity_type': 'Asset', 'id': -1,
					                        'code': 'UNKNOWN ASSET',
					                        'type': 'NO IDEA'}))
				ent[colname] = hackadoodle

def _convert_datatype(datatype, data, key='value', in_place=True):
	def handle_errors(datatype, value):
		if datatype in ('int', 'float'):
			# Maybe someone changed this from bool to int
			if data[key]=='True':
				return 1
			elif data[key]=='False':
				return 0
			else:
				# Maybe user changed datatype from str to int. If so, just remove the value.
				# We need a validator for this - or separate columns for each datatype,
				# but let's just hope no one does anything as silly as this
				return None
		return None

	if data[key]=='' and datatype in ('int', 'float', 'bool'):
		return None
	if datatype=='str':
		value = data[key]
	elif datatype=='int':
		try:
			value = int(data[key])
		except:
			value = handle_errors('int', data[key])
	elif datatype=='float':
		try:
			value = float(data[key])
		except:
			value = handle_errors('float', data[key])
	elif datatype=='bool':
		value = data[key] in ('True', '1')
	elif datatype=='assetlist':
		if data[key]:
			try:
				value = data[key].replace(', ', ',')
				value = map2(int, value.split(','))
			except:
				value = []
		else:
			value = []
	elif datatype in ('date','datetime'):
		value = data['date_value']
	else:
		value = data[key]

	if in_place:
		data['_original_'+key] = data[key]
		data[key] = value
		return data
	else:
		return value
