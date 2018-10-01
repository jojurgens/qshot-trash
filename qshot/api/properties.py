# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['ColumnSchemaError', 'ColumnSchemaCache',
           'get_custom_column_schema', 'set_custom_column', 'fetch_custom_columns']

import time
from fnmatch import fnmatch
import qshot
import qshot.sql.model as m
from qshot.sql.model import CustomColumn, ColumnSchema

from _all import db, resolve_one # circle jerk: cache
from qshot.loggers import register_logger
LOG = register_logger('qshot.api.properties')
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
			schemas = db.execute(querystr)
			for sch in schemas:
				sch['project'] = project
				sch['entity_type'] = 'ColumnSchema'

			schemas = map(cache.CachedEntity, schemas)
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
			return  self._schemas_by_project[project.code]
		else:
			return self._schemas[key]

	@classmethod
	def clear(cls):
		cls._schemas.clear()
		cls._schemas_by_code.clear()
		cls._schemas_by_project.clear()


def get_schema(link_type, project, code, datatype='', name='',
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
		    'link_type': link_type,
		    'code': code,
		    'name': name,
		    'datatype': datatype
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

def set_data(entity, schema, value, commit=COMMIT):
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
	###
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
	propts = [x for x in entity[qshot.C.properties] if x.code==schema.code]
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
		if commit:
			propt.add_to_session(True)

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
	coldata = db.execute(querystr)
	#print('{0:.2f} sec: {1}'.format(time.time()-tm, querystr))
	#print('Custom columns: {0:.2f} sec'.format(time.time()-tm))

	coldata_dict = dict((s['id'],{}) for s in entitylist)
	errors = []
	for prop in coldata:
		coldata_dict[prop['shot_id']][prop['code']] = prop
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
		s['_properties'] = {}
		s['_property_schema'] = {}
		for entry in schemas:
			code = entry['code']
			colname = code.split('/')[-1]
			if code in coldata_dict[s['id']]:
				propt = coldata_dict[s['id']][code]
				s['_properties'][colname] = propt
				s[colname] = _convert_datatype(propt)['value']
			else:
				s['_properties'][colname] = None
				s[colname] = ''
			if s[colname] and entry['datatype']=='assetlist':
				asset_ids.extend(s[colname])

	# For any assetlist columns, replace ids with caced asset data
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



def _convert_datatype(propt, in_place=True):
	schema = propt['schema']
	if schema['datatype']=='str':
		value = propt['value']
	elif schema['datatype']=='int':
		value = int(propt['value'])
	elif schema['datatype']=='float':
		value = float(propt['value'])
	elif schema['datatype']=='bool':
		value = propt['value']=='True'
	elif schema['datatype']=='assetlist':
		if propt['value']:
			try:
				value = propt['value'].replace(', ', ',')
				value = map(int, value.split(','))
			except:
				value = []
		else:
			value = []
	elif schema['datatype'] in ('date','datetime'):
		#raise NotImplementedError('date/daatetime')
		value = None

	if in_place:
		propt['_original_value'] = propt['value']
		propt['value'] = value
		return propt
	else:
		return value

get_custom_column_schema = get_schema
set_custom_column = set_data
fetch_custom_columns = fetch
