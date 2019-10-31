# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['ColumnSchemaError', 'ColumnSchemaCache',
           'get_custom_column_schema', 'set_custom_column', 'fetch_custom_columns']

# 38601 36832 36830 36828
import time
from fnmatch import fnmatch
import qshot
from qshot import constants as c
import qshot.sql.model as m
from qshot.sql.model import CustomColumn, ColumnSchema

from _all import db, resolve_one # circle jerk: cache
from qshot.loggers2 import getLogger
LOG = getLogger('qshot.api.properties')
COMMIT = True

##class __CustomColumns(object):
##	def __init__(self, entity, schemas):
##		self.entity = entity
##		self.schemas = schemas
##		self.columns = []
##
##	def set(self, colname, value):
##		set_custom_column(self, entity, self.schemas[colname], value)
##
##	def fetch(self):

class ColumnSchemaError(qshot.exc.QshotError):
	pass


class ColumnSchemaCache(object):
	_schemas = {}
	_schemas_by_code = {}
	_schemas_by_project = {}

	@classmethod
	def get(self, link_type, project, column_name='', refresh=False, return_dict=False):
		from . import cache
		if not isinstance(project, cache.CachedEntity):
			project = cache.ProjectCache.get(project)
		key = (project.code, link_type)
		if refresh or key not in self._schemas:
			querystr = ("SELECT * FROM ColumnSchema"
				        " WHERE link_type='%s'"
				        " AND project_id=%i AND retired=0") % (link_type, project.id)
			schemas = db.execute_query(querystr)
			for sch in schemas:
				# Add some extra data to each schema record
				sch['project'] = project
				sch['entity_type'] = 'ColumnSchema'
				# Cast `default_value` to correct type (always stored as string in db)
				_convert_datatype(sch['datatype'], sch, key='default_value')

			# Cast to cache.CachedEntity
			schemas = map(cache.CachedEntity, schemas)

			# Keep track of all Project/entity_type schemas that have been
			# fetched from db, for caching use
			self._schemas[key] = schemas

			schema_dict = {}
			for entry in schemas:
				if entry['code'] in schema_dict:
					raise RuntimeError('duplicate schema key: %s' % entry['code'])
				schema_dict[entry['code']] = entry

			self._schemas_by_project[project.code] = schema_dict
			self._schemas_by_code.update(schema_dict)

		if column_name and return_dict:
			raise qshot.exc.ArgumentError("column_name and return_dict can't both be True")
		elif column_name:
			column_name = get_column_name(link_type, project, column_name)
			return self._schemas_by_code.get(column_name)
		elif return_dict:
			return self._schemas_by_project[project.code]
		else:
			return self._schemas[key]

	@classmethod
	def clear(cls):
		cls._schemas.clear()
		cls._schemas_by_code.clear()
		cls._schemas_by_project.clear()


def get_schema(link_type, project, code, datatype='', name='',
               default_value=None, default_visible=True, gui_visible=True,
               create_missing=False, commit=COMMIT, **args):
	from . import cache
	project = cache.ProjectCache.get(project)

	code = get_column_name(link_type, project, code)

	schema_cache = ColumnSchemaCache.get(link_type, project, return_dict=True)
	if code not in schema_cache:
		# Try once more, but refresh cache first - in case schema has just been created
		schema_cache = ColumnSchemaCache.get(link_type, project,
		                                             refresh=True, return_dict=True)
	schema = schema_cache.get(code)
	#schema = ColumnSchema.find(ColumnSchema.code==code, precommit=False)

	#if len(schema) > 1:
	#	raise qshot.exc.FindOneError('Found more than one ColumnSchema named '+code)
	if not schema and not create_missing:
		raise ColumnSchemaError("No ColumnSchema named '%s' exists" % code)
	elif not schema:
		if not fnmatch(code, '%s/%s/*' % (project.code, link_type)):
			if '/' in code or project.code.lower() in code or link_type in code:
				raise ColumnSchemaError('Incorrect ColumnSchema name')
			code = '%s/%s/%s' % (project.code.lower(), link_type, code.lower())

		if not name:
			name = code.split('/')[-1]
		if not datatype:
			raise qshot.exc.ArgumentError('datatype not specified')

		args.update({
		    'link_type': link_type, 'code': code, 'name': name,
		    'datatype': datatype, 'default_value':  default_value,
		    'gui_visible': gui_visible, 'default_visible':  default_visible,
		})
		if isinstance(project, (int, long)):
			args['project_id'] = project
		else:
			args['project_id'] = project['id']

		schema = ColumnSchema(**args)
		if commit:
			schema.add_to_session(True)
		ColumnSchemaCache.clear()

	return schema

def get_column_name(link_type, project, code):
	if not fnmatch(code, '%s/%s/*' % (project.code, link_type)):
		if '/' in code or project.code.lower() in code or link_type in code:
			raise qshot.exc.SchemaError('Incorrect ColumnSchema name')
		code = '%s/%s/%s' % (project.code.lower(), link_type, code.lower())
	return code

def set_data(entity, schema, value, add_to_session=True, commit=COMMIT):
	##"""
	##``entity`` - a resolvable entity, hash or database id
	##
	##``schema`` can be any of the following:
	##
	## * A SqlAlchemy, CachedEntity or Entity instance
	## * The schema code (either *projectname/link_type/code* or just the code - eg
	##   *myproject/shot/myproperty* or simply *myproperty*
	## * The schema id
	##"""
	# todo: preserve db connection
	entity = resolve_one(entity['entity_type'], entity)

	if isinstance(schema, ColumnSchema):
		pass
	elif isinstance(schema, str):
		# Here we will allow resolving schemas based on their names, but we'll
		# make sure the rest of the system is stable first
		raise TypeError('schema')
		#schema = get_schema(entity.entity_type, entity.project, schema)
		###schema_name = schema
		###if '/' not in schema_name:
		###	schema_name = '%s/%s/%s' % (entity.project.code, entity.entity_type, schema_name)

		###schema = ColumnSchema.find(ColumnSchema.code==schema_name, precommit=COMMIT)
		###if not schema:
		###	raise qshot.exc.FindOneError('No ColumnSchema exists for '+schema_name)
		###elif len(schema) > 1:
		###		raise qshot.exc.FindOneError('Found more than one ColumnSchema for '+schema_name)
		###else:
		###	schema = schema[0]
	#else:
	#	schema = resolve_one('ColumnSchema', schema, project=None,  precommit=False)
	##if not schema:
	##	raise ColumnSchemaError('Found no schema for column %s' % code)
	# Look for existing property on entity and use that - or create new one
	propts = [x for x in entity[c.CUSTOM_COLUMNS] if x.code==schema.code]
	if len(propts) > 1:
		# Oh darn, something's not working
		raise qshot.exc.FindOneError("Found more than one CustomColumn named '%s' on entity '%s'"
		                         % (schema.code, entity.code))
	elif propts:
		# Use existing property
		propt = propts[0]
		propt.value = value
	else:
		# Create new property
		args = {
		    'schema': resolve_one('ColumnSchema', schema),
		    'project': entity.project,
		    'value': value,
		    entity.entity_type.lower(): entity
		}
		propt = CustomColumn(**args)
		if add_to_session or commit:
			propt.add_to_session(commit)

	return propt

def fetch(entitylist, inject=True):
	enttype = entitylist[0]['entity_type']
	if enttype != 'Shot':
		return

	# This fails if Shotlist contains shots from different projects,
	# but that's very rare, so don't worry
	schemas = ColumnSchemaCache.get(enttype, entitylist[0]['project_id'])

	querystr = ("SELECT `code`, `value`, `{pk}`, `id` FROM CustomColumn"
                " WHERE {pk} IN ({ids}) AND retired=0"
                ).format(pk = enttype.lower()+'_id',
                         ids = ','.join([str(x['id']) for x in entitylist]))
	tm = time.time()
	coldata = db.execute_query(querystr)
	#print('{0:.2f} sec: {1}'.format(time.time()-tm, querystr))
	#print('Custom columns: {0:.2f} sec'.format(time.time()-tm))

	cols_per_shot = dict((s['id'],{}) for s in entitylist)
	errors = []
	for prop in coldata:
		cols_per_shot[prop['shot_id']][prop['code']] = prop
		col_schema = ColumnSchemaCache._schemas_by_code.get(prop['code'])
		prop['schema'] = col_schema
		if not col_schema:
			errors.append(prop['code'])

	if errors:
		errors = sorted(set(errors))
		msg = ('No ColumnSchema exists for propert%s %s'
		       % ('y' if len(errors)==1 else 'ies', ', '.join(errors)))
		import qshot.lib.error_reporting as reporter
		reporter.report_message(msg, 'critical')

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
		# any shot that has no CustomCOlumn entry for `foo`.
		s['_properties'] = {}
		s['_property_schema'] = {}
		for col_schema in schemas:
			code = col_schema['code'] # CustomColumns are named {projctname}/{entity_type}/{colname}
			colname = code.split('/')[-1] # breakpoint: colname in ('sword_belt','hands','cloth_sim')

			if code in cols_per_shot[s['id']]:
				# CustomColumn record exists for current column on current entity
				col = cols_per_shot[s['id']][code]
				s['_properties'][colname] = col

				_convert_datatype(col['schema']['datatype'], col)['value']
				s[colname] = col['value']

			else:
				# No value exists for current column on this entity. Use default
				# value, as defined in ColumnSchema
				s['_properties'][colname] = None
				s[colname] = col_schema['default_value']

			if s[colname] and col_schema['datatype']=='assetlist':
				asset_ids.extend(s[colname])

	# For any assetlist columns, replace ids with cached asset data
	if asset_ids:
		_resolve_entities(asset_ids, entitylist, schemas)

def _resolve_entities(asset_ids, entitylist, schemas):
	# Make sure we have all affected assets in cache
	from . import cache
	assets = cache.AssetCache.get(set(asset_ids), columns=['project_id'])
	assets = dict((x['id'], x) for x in assets)
	# Ugly hack - make it so that ed80h

	for ent in entitylist:
		for entry in schemas:
			if entry['datatype'] == 'assetlist':
				code = entry['code']
				colname = code.split('/')[-1]
				listvalue = ent[colname]
				hackadoodle = []
				for ass_id in ent[colname]:
					hackadoodle.append(
					    assets.get(ass_id, {'entity_type': 'Asset', 'id': -1,
					                        'code': 'UNKNOWN ASSET',
					                        'type': 'NO IDEA'}))
				ent[colname] = hackadoodle

def _convert_datatype(datatype, data, key='value', in_place=True):
	if data[key]=='' and datatype in ('int', 'float', 'bool'):
		#qshot.RAISE_HELL('CustomColumn value doesnt match schema datatype') Doesnt really matter, does it?
		return None
	if datatype=='str':
		value = data[key]
	elif datatype=='int':
		value = int(data[key])
	elif datatype=='float':
		value = float(data[key])
	elif datatype=='bool':
		value = data[key] in ('True', '1')
	elif datatype=='assetlist':
		if data[key]:
			try:
				value = data[key].replace(', ', ',')
				value = map(int, value.split(','))
			except:
				value = []
		else:
			value = []
	elif datatype in ('date','datetime'):
		qshot.RAISE_HELL('date/daatetime')
		value = None

	if in_place:
		data['_original_'+key] = data[key]
		data[key] = value
		return data
	else:
		return value

get_custom_column_schema = get_schema
set_custom_column = set_data
fetch_custom_columns = fetch
