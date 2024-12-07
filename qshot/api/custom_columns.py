# -*- coding: utf-8-*-
from __future__ import absolute_import
from qshot.qsix import basestring, long, map2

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
	"""
	A cache for storing column schema data from the database.

	Attributes:
        ``_schemas`` (dict):
           All schemas that have been fetched from the database, keyed by project code, link type.
        ``_schemas_by_code`` (dict):
           Schema records indexed by their column codes.
        ``_schemas_by_project`` (dict):
           Schema records indexed by their respective projects.
	"""
	_schemas = {} #  Caches all schemas by (project code, link type)
	_schemas_by_code = {} # Caches all schemas by column name
	_schemas_by_project = {} # Caches all schemas by project code

	@classmethod
	def get(self, link_type, project, column_name='', refresh=False, return_dict=False):
		"""
        Retrieve column schema data from the cache, or from the database if not present.

        Args:
            ``link_type`` (str):
              The type of entity to retrieve the schema for.
            ``project`` (str):
              The project to retrieve the schema for.
            ``column_name`` (str, optional):
              The name of the column to retrieve the schema for.
            ``refresh`` (bool, optional):
              Fetch the schema data from the database even if it is already present in the cache.
            ``return_dict`` (bool, optional):
              If True, the method will return a dict of schema records indexed by
              their respective column codes.

        Returns:
            A list of schema records, a single schema record indexed by its column code,
        	or a dict of schema records indexed by their respective column codes.

        Raises:
            ``qshot.exc.ArgumentError``: If both `column_name` and `return_dict` are True.

        """
		from . import cache, db

		# Create a unique key to identify a schema in the cache - usually `project.code + entity.code`
		if link_type == 'Project':
			key = 'Project'
		else:
			#if (
			#	project in (None, '', 'NO_PROJECT')
			#	or not isinstance(project, cache.CachedEntity)
			#	):
			#	# Get the project cache if not already a CachedEntity object
			if project=='NO_PROJECT':
				return {}

			try:
				project = cache.ProjectCache.get(project)
			except:
				qshot.report_exception()
				return {}
			key = (project['code'], link_type)

		if refresh or key not in self._schemas:
			# Build query to fetch schema from database
			if link_type == 'Project':
				querystr = ("SELECT * FROM ColumnSchema"
							" WHERE link_type='%s' AND retired=0"
							) % link_type
			else:
				querystr = ("SELECT * FROM ColumnSchema"
							" WHERE link_type='%s'"
							" AND project_id=%i AND retired=0"
							) % (link_type, project['id'])

			schemas = db.execute_query(querystr)

			# Add some extra data to each schema record
			for sch in schemas:
				if link_type != 'Project':
					# Add project reference to each schema
					sch['project'] = project
				sch['entity_type'] = 'ColumnSchema'
				# Cast `default_value` to correct type (always stored as string in db)
				if sch['datatype'] in ('date', 'datetime'):
					sch['default_value'] = None
				else:
					_convert_datatype(sch['datatype'], sch, key='default_value')

			# Cast fetched schemas into CachedEntity objects
			schemas = map2(cache.CachedEntity, schemas)
			self._schemas[key] = schemas

			# Create dicts to cache schemas by column name or project code
			schema_dict = {}
			for entry in schemas:
				if entry['code'] in schema_dict:
					raise RuntimeError('duplicate schema key: %s' % entry['code'])
				schema_dict[entry['code']] = entry
			if link_type != 'Project':
				self._schemas_by_project[project['code']] = schema_dict
			self._schemas_by_code.update(schema_dict)

		if column_name and return_dict:
			raise qshot.exc.ArgumentError("column_name and return_dict can't both be True")
		elif column_name:
			# Get schema by column name. Usually this follows the patterm
			# `projectname/entity_type/column_name` - for example `myMovie/shot1/megaSim`.
			# For custom columns on none-project entity types, its's entity/column_name -
			# for example Project/myColumn
			column_name = get_column_name(link_type, project, column_name)
			return self._schemas_by_code.get(column_name)
		elif return_dict:
			# Return dict of schemas by project code
			return self._schemas_by_project[project['code']]
		else:
			# Return all schemas by project code and link type
			return self._schemas[key]

	@classmethod
	def clear(cls):
		"""Clear all schema caches"""
		cls._schemas.clear()
		cls._schemas_by_code.clear()
		cls._schemas_by_project.clear()


def get_schema(
	    project,
	    link_type,
	    code,
	    datatype = '',
	    name = '',
	    category = '',
	    default_value = None,
	    default_visible = False,
	    gui_visible = True,
	    description = '',
	    list_values = None,
	    create_missing = False,
	    commit = COMMIT,
	    sqla_record = False,
	    **args
	):
	# type: (...) -> ColumnSchema
	""" Retrieve or create a `qshot.sql.model.ColumnSchema` object based on the provided parameters.

    Args:
        `project`: str
        Project code or entity that the custom column belongs to.
        `link_type`: str
            The entity type or table that the custom column is linked to,
            e.g., 'Shot' or 'Asset'.
        `code`: str
            Internal name. Usually projectname/entitytype/columnname,
            e.g., 'kutoppen/Shot/framing'.
        `datatype`: str
            The type of data stored in the column: 'str', 'int', 'float', 'bool' - or 'list' (unsupported).
        `name`: str, optional
            Pretty GUI display name. Not the same as `code`.
        `category`: str, optional
            Optional. Mainly for grouping columns into submenus in the QGrid column menus.
        `default_value`: str or None, optional
            The value used as default for entities that don't have an actual `CustomColumn`
            record for this schema. Can be an empty string or a preset default.
        `default_visible`: bool - default False
            Make column visible by default in relevant Qshot GUI.
        `gui_visible`: bool - default True
            If set to False, the column is hidden in the GUI but still exists in the database.
        `description`: str, optional
            Explanation of what the column is for.
            Primarily for display in the Custom Column editor GUI.
        `tagstr`: str, optional
            A list of tags separated by `#`. Not currently in use in the GUI.
        `editable`: bool - default True
            Whether the column value can be modified through the GUI.
            It is always editable with the API.
        `list_values`: List[str] or None, optional
            For use with columns with datatype `list`.
            Contains the possible list values as a comma-separated string.
            Not sure if this is supported...
        `create_missing`: bool - default False
        Whether to create a new column if one with the given code does not exist.
        `commit`: bool - default True
        Whether to commit the new schema to the database.
        `sqla_record`: bool - default False
        Whether to retrieve the schema from the database as a SQLA record.
        `args`: dict, optional
            DEPRECATED! Additional keyword arguments to be passed to the ColumnSchema constructor.

    Returns:
        `qshot.sql.model.ColumnSchema` object: The retrieved or newly created `ColumnSchema` record.
    """

	from . import cache, resolve
	ColumnSchema._dont_commit_shit = True

	project = cache.ProjectCache.get(project)

	# get the column name with format "project/code"
	code = get_column_name(link_type, project.code, code)

	# Get the ColumnSchema object from cache or database
	schema = ColumnSchemaCache.get(link_type, project, code, return_dict=False)

	if not schema:
		# Try once more, but refresh cache first - in case schema has just been created
		schema = ColumnSchemaCache.get(link_type, project, code,
		                               refresh=True, return_dict=False)

	if schema and len(schema) > 1:
		qshot.RAISE_HELL('Found more than one ColumnSchema named '+code) # qshot.exc.FindOneError

	if schema and sqla_record:
		# Resolve to SQLA record
		schema = resolve('ColumnSchema', schema)

	# if schema doesn't exist, create it or raise an Exception
	if not schema:
		if not datatype:
			raise qshot.exc.ArgumentError('datatype not specified')
		if not create_missing:
			raise ColumnSchemaError("No ColumnSchema named '%s' exists" % code)

		# Create a new ColumnSchema record with given attributes
		args.update({
			'link_type': link_type,
			'code': code,
			'name': name or code.split('/')[-1].replace('_', ' ').capitalize(),
			'datatype': datatype,
			'default_value': default_value,
			'gui_visible': gui_visible,
			'description': description,
			'category': category,
			'list_values': list_values,
			'default_visible': default_visible,
		})

		# if link_type is not 'Project', add 'project' attribute to args
		if link_type != 'Project':
			args['project'] = resolve_one('Project', project)

		unknown_columns = []
		for col in args.keys():
			if col not in ColumnSchema.columns():
				unknown_columns.append(col)

		# If there are unknown columns, raise SchemaError
		if unknown_columns:
			raise qshot.exc.SchemaError(
			    'Unknown column%s: %s' % ('s' if len(unknown_columns)>1 else '',
			                              ', '.join(unknown_columns)))

		# Create a new ColumnSchema object with given attributes
		schema = ColumnSchema(**args)

		# Explicit is better than implicit:
		"""
		schema = ColumnSchema(
			link_type=link_type,
			code=code,
			name=name or code.split('/')[-1].replace('_', ' ').capitalize(),
			datatype=datatype,
			default_value=default_value,
			gui_visible=gui_visible,
			description=description,
			category=category,
			list_values=list_values,
			default_visible=default_visible,
			project=project
		)
		"""

		ColumnSchema._dont_commit_shit = False
		if commit:
			# Add schema to session and clear cache
			schema.add_to_session(True)
			ColumnSchemaCache.clear()

	return schema




def get_column_name(link_type, projectname, code):
	"""Get schema by column name.

	Usually this is ``projectname/entity_type/column_name`` - for example
	``Movie/shot/megaSim``.

	For custom columns on none-project entity types, its's ``entity/column_name``
	- for example ``Project/myColumn``.
	"""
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
	Looks for existing custom column entry on given entity and updates it if it exists - or creates a new one
	"""
	# todo: preserve db connection
	# Removed resolving schemas based on their names - sha1: 8bd6111f5cd8a92674e3a126f1fdcb73b6e8e032
	CustomColumn._dont_commit_shit = True
	if not resolved:
		entity = resolve_one(entity['entity_type'], entity)

	# Look for existing custom column entry on given entity and use that - or create new one
	custcols = [x for x in entity[c.CUSTOM_COLUMNS]
	            if x.code==schema.code]
	if len(custcols) > 1:
		# Waaaay too many
		raise qshot.exc.FindOneError("Found more than one CustomColumn named '%s' on entity '%s'"
		                             % (schema.code, entity.code))
	elif custcols:
		# Use existing CustomColumn record for this entity/column
		custcol = custcols[0]
	else:
		# Create new CustomColumn record for this entity/column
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

	# Set the value
	if schema.datatype in ('int', 'float'):
		if value is not None:
			assert isinstance(value, (int, long, float)), TypeError('Expected int, long, float')
		custcol.number_value = value
		custcol.value = str(value)
	elif schema.datatype in ('date', 'datetime'):
		if value:
			custcol.value = value.strftime('%Y-%m-%d'
			                               if schema.datatype=='date'
			                               else '%Y-%m-%d %H.%M.%S') # type: ignore
		custcol.date_value = value
	else:
		custcol.value = value

	CustomColumn._dont_commit_shit = False
	if add_to_session or commit:
		custcol.add_to_session()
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
		project_id = entitylist[0]['project_id']
		if not project_id:
			qshot.report_message(
				'No project id on {entity_type} {code} {id}'.format(**entitylist[0])
			)
			return
		schemas = ColumnSchemaCache.get(enttype, entitylist[0]['project_id'])

	# Set primary key column to enttype with '_id' appended - for example `asset_id`
	pk = enttype.lower()+'_id'

	# If `all_entities` is True, fetch all custom columns for the specified enttype,
	# otherwise fetch only for those in given entitylist
	if all_entities:
		if enttype=='Project':
			ids = [[int(sch.id) for sch in schemas if sch.id]] # py2 long fix
			fancyfilters = [['schema_id', 'is', ids]]
		else:
			entity_ids = [int(x['id']) for x in entitylist if x['id']] # py2 long fix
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
                        api2=0,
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
			#   {41874: {
			#       'knerten5/Shot/camera': {
			#           'code': 'knerten5/Shot/camera',
			#           'entity_type': 'CustomColumn',
			#           'id': 12965L,
			#           'schema': <CachedEntity (ColumnSchema/knerten5/Shot/camera/404) at 0x12146fc8>,
			#           'shot_id': 41874L,
			#           'value': 'ARRI ALEXA Mini'
			#           },
			#     'knerten5/Shot/focal_length': {
			#         'code': 'knerten5/Shot/focal_length',
			#         ...
			#         'value': '25'}
			#   parent_id = col[pk]
			#   colname = col['code']
			#
			# If the parent entity's id is not in custcols_per_entity, add it as
			# a key with an empty dict value
			parent_id = col[pk]
			colname = col['code']
			custcols_per_entity.setdefault(parent_id, {})

			# Add the column data as a value for the parent entity's ID key and column name key
			custcols_per_entity[parent_id][colname] = col

			# Add the corresponding CustomColumn schema to each column entry
			# This may fail if column entries belong to a deprecated schema
			# of type AssetList (kardemommeby/shoe_size)
			if isinstance(col, dict):
				col['schema'] = ColumnSchemaCache._schemas_by_code.get(colname)
			else:
				col.__dict__['schema'] = ColumnSchemaCache._schemas_by_code.get(colname)

			# If no schema exists for the column, add the column name to the errors list
			if not col['schema']:
				errors.append(colname)

		# If errors exist and not in test mode, report a message with the list of missing schemas
		if errors and not qshot.database_config().test_db:
			errors = sorted(set(errors))
			msg = ('No ColumnSchema exists for propert%s %s'
					% ('y' if len(errors)==1 else 'ies', ', '.join(errors)))
			# Most likely error is schema has been deleted. Need to clean that up,
			# but just live with it for now
			try:
				qshot.report_message(msg, 'debug')
				qshot.RAISE_HELL(msg)
			except:
				# fails in qapi.fix later
				pass

		# Return the dict of custom columns per entity
		return custcols_per_entity

	custcols_per_entity = goober()

	asset_ids = []
	# Loop through each entity in entitylist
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
		#     {'_custom_columns': {
		#         'lens': {
		#             '_original_value': u'Cooke S4/i 32mm',
		#             'code': u'knerten5/Shot/lens',
		#             'entity_type': 'CustomColumn',
		#             'id': 18139L,
		#             'schema': <CachedEntity (ColumnSchema/knerten5/Shot/lens/403) at 0x17070d48>,
		#             'shot_id': 41613L,
		#             'value': u'Cooke S4/i 32mm'
		#         }
		#     },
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
				# Add custom column to entity s
				s['_custom_columns'][colname] = col
				# Convert datatype to correct value and add to entity s
				_convert_datatype(col['schema']['datatype'], col)['value']
				s[str(colname)] = col['value']

			else:
				if col_schema.datatype=='list':
					s['_custom_columns'][colname] = None
				#	# Refactor coming up here so we can have default values on lists
				#	s[colname] = ''
				#else:
				# No value exists for current column on this entity.
				# Use default value, as defined in ColumnSchema
				s[str(colname)] = col_schema['default_value']
			# Add column schema to the entity s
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

	if data.get(key)=='' and datatype in ('int', 'float', 'bool'):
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
