# -*- coding: utf-8-*-
__all__ = ['ColumnSchemaError', 'ColumnSchemaCache', 'get_schema', 'create_property']
from fnmatch import fnmatch
import qshot
import qshot.sql.model as m
from   qshot.sql.model import Property, PropertySchema

from _all import db, resolve_one # circle jerk: cache
from qshot.loggers import register_logger
LOG = register_logger('qshot.api.properties')
COMMIT = False

class ColumnSchemaError(qshot.QshotError):
	pass


class ColumnSchemaCache(object):
	_schemas = {}
	_schemas_by_code = {}
	_schemas_by_project = {}

	@classmethod
	def get(self, link_type, project, refresh=False, return_dict=False):
		from . import cache
		if not isinstance(project, cache.CachedEntity):
			project = cache.ProjectCache.get(project)
		key = (project.code, link_type)
		if refresh or key not in self._schemas:
			querystr = ("SELECT * FROM PropertySchema"
				        " WHERE link_type='%s'"
				        " AND project_id=%i AND retired=0") % (link_type, project.id)
			schemas = db.execute(querystr)
			for sch in schemas:
				sch['project'] = project
				sch['entity_type'] = 'PropertySchema'

			schemas = map(cache.CachedEntity, schemas)
			self._schemas[key] = schemas

			schema_dict = {}
			for entry in schemas:
				if entry['code'] in schema_dict:
					raise RuntimeError('duplicate schema key: %s' % entry['code'])
				schema_dict[entry['code']] = entry

			self._schemas_by_project[project.code] = schema_dict
			self._schemas_by_code.update(schema_dict)

		if return_dict:
			return  self._schemas_by_project[project.code]
		return self._schemas[key]


def get_schema(link_type, project, code, datatype='', name='',
               create_missing=False, commit=COMMIT):
	from . import cache
	project = cache.ProjectCache.get(project)

	if not fnmatch(code, '%s/%s/*' % (project.code, link_type)):
		if '/' in code or project.code.lower() in code or link_type in code:
			raise qshot.SchemaError('Incorrect PropertySchema name')
		code = '%s/%s/%s' % (project.code.lower(), link_type, code.lower())

	schema_cache = ColumnSchemaCache.get(link_type, project, return_dict=True)
	if code not in schema_cache:
		# Try once more, but refresh cache first - in case schema has just been created
		schema_cache = ColumnSchemaCache.get(link_type, project,
		                                             refresh=True, return_dict=True)
	schema = schema_cache.get(code)
	#schema = PropertySchema.find(PropertySchema.code==code, precommit=False)

	#if len(schema) > 1:
	#	raise qshot.FindOneError('Found more than one PropertySchema named '+code)
	if not schema and not create_missing:
		raise ColumnSchemaError("No PropertySchema named '%s' exists" % code)
	elif not schema:
		if not fnmatch(code, '%s/%s/*' % (project.code, link_type)):
			if '/' in code or project.code.lower() in code or link_type in code:
				raise ColumnSchemaError('Incorrect PropertySchema name')
			code = '%s/%s/%s' % (project.code.lower(), link_type, code.lower())

		if not name:
			name = code.split('/')[-1]
		if not datatype:
			raise qshot.ArgumentError('datatype not specified')

		args = {
		    'link_type': link_type,
		    'code': code,
		    'name': name,
		    'datatype': datatype
		}
		if isinstance(project, (int, long)):
			args['project_id'] = project
		else:
			args['project'] = project
		schema = PropertySchema(**args)

		if commit:
			schema.add_to_session(True)
	return schema

def create(entity, schema, value, commit=COMMIT):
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

	if isinstance(schema, PropertySchema):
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
		###schema = PropertySchema.find(PropertySchema.code==schema_name, precommit=COMMIT)
		###if not schema:
		###	raise qshot.FindOneError('No PropertySchema exists for '+schema_name)
		###elif len(schema) > 1:
		###		raise qshot.FindOneError('Found more than one PropertySchema for '+schema_name)
		###else:
		###	schema = schema[0]
	#else:
	#	schema = resolve_one('PropertySchema', schema, project=None,  precommit=False)
	##if not schema:
	##	raise ColumnSchemaError('Found no schema for column %s' % code)
	# Look for existing property on entity and use that - or create new one
	propts = [x for x in entity.properties if x.code==schema.code]
	if len(propts) > 1:
		# Oh darn, something's not working
		raise qshot.FindOneError("Found more than one Property named '%s' on entity '%s'"
		                         % (schema.code, entity.code))
	elif propts:
		# Use existing property
		propt = propts[0]
		propt.value = value
	else:
		# Create new property
		args = {
		    'schema': resolve_one('PropertySchema', schema),
		    'project': entity.project,
		    'value': value,
		    entity.entity_type.lower(): entity
		}
		propt = Property(**args)
		if commit:
			propt.add_to_session(True)

	return propt

create_property = create