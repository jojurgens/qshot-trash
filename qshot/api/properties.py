# -*- coding: utf-8-*-
__all__ = ['ColumnSchemaError', 'ColumnSchemaCache', 'get_schema', 'create_property']
from fnmatch import fnmatch
import qshot
import qshot.sql.model as m
from   qshot.sql.model import Property, PropertySchema

from api import db, resolve_one
from qshot.loggers import register_logger
LOG = register_logger('qshot.api.properties')

COMMIT = False

def get_schema(link_type, project, datatype, code, name='', create_missing=False, commit=COMMIT):
	schema = PropertySchema.find(PropertySchema.code==code, precommit=False)

	if len(schema) > 1:
		raise qshot.FindOneError('Found more than one PropertySchema named '+code)
	elif schema:
		return schema[0]
	else:
		if not create_missing:
			raise qshot.FindOneError("No PropertySchema named '%s' exists" % code)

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

		if not fnmatch(code, '%s/%s/*' % (project.code, link_type)):
			if '/' in code or project.code.lower() in code or link_type in code:
				raise qshot.SchemaError('Incorrect PropertySchema name')
			code = '%s/%s/%s' % (project.code.lower(), link_type, code.lower())

		if not name:
			name = code.split('/')[-1]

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
	# todo: preserve db connection
	entity = resolve_one(entity['entity_type'], entity)

	if isinstance(schema, PropertySchema):
		pass
	elif isinstance(schema, str):
		schema_name = schema
		if '/' not in schema_name:
			schema_name = '%s/%s/%s' % (entity.project.code, entity.entity_type, schema_name)

		schema = PropertySchema.find(PropertySchema.code==schema_name, precommit=COMMIT)
		if not schema:
			raise qshot.FindOneError('No PropertySchema exists for '+schema_name)
		elif len(schema) > 1:
				raise qshot.FindOneError('Found more than one PropertySchema for '+schema_name)
		else:
			schema = schema[0]
	else:
		schema = resolve_one('PropertySchema', schema, project=None,  precommit=False)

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
		    'schema': schema,
		    'project': entity.project,
		    'value': value,
		    entity.entity_type.lower(): entity
		}
		propt = Property(**args)
		if commit:
			propt.add_to_session(True)

	return propt