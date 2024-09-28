import os
import string
import qshot
from qshot.qsix import long, basestring
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h

from qshot import loggers
LOG = loggers.getLogger(__name__)

from . import db
if qshot.TYPE_CHECKING:
	from sqlalchemy.orm.properties import ColumnProperty
	from sqlalchemy.orm.relationships import RelationshipProperty
	from typing import Dict, Union

ENFORCE_SAFE_CODE = ('Project', 'Asset', 'Sequence', 'Shot')
ALLOW_DUPLICATE_NAMES = ('Slate',) #'Project', 'Asset', 'Sequence', 'Shot')

class RequiredValueMissing(Exception):
	pass
class ValidationError(Exception):
	pass

REQUIRED_COLUMNS = {
	'Project': ['name'],
	'Shot':    ['sequence'],
	'Version': ['shot']
}

class ValidatorNames:
	validate_code    = 'code'
	unique_code      = 'unique_code'
	columns_exist    = 'columns_exist'
	required_columns = 'required_columns'

class ValidatorExceptions:
	required_columns        = RequiredValueMissing
	unsupported_entity_type = qshot.exc.CreateEntityError
	validate_code           = ValidationError
	unknown_column          = qshot.exc.SchemaError

def validate_entity(entity_type, data, ignore=None, raise_exception=False):
	""" ::
    >>> validate_entity('Project', {'code': 'Foo Foo Fiff'})
    ['code cannot contain spaces',
     'Missing values for required column(s) on Project: name']

	>>> validate_entity('Asset', {'code': 'Foo Foo Fiff'})
    Traceback (most recent call last):
	...
    qshot.api.validators.RequiredValueMissing: Cannot check uniqueness of entity code when no project specified, or project hasn't been comitted yet

	>>> validate_entity(
    ...    'Asset', {'code': 'Foo Foo Fiff'},
    ...    ignore = [ValidatorNames.unique_code]
    ... )
    ['code cannot contain spaces']
	"""
	data = data.copy()
	valla_valla = MegaValidator(
		entity_type, data.pop('code'), data.pop('project', None),
		instant_raise=False, ignore=ignore, **data
	)
	if raise_exception and valla_valla.errors:
		raise ValidationError('; '.join(valla_valla.errors))
	return valla_valla.errors

class MegaValidator(object):
	def __init__(self, entity_type, code, project, instant_raise=True,
				 ignore=None, force=False, error_callback=None, debug=None, **kwargs):
		ignore = ignore or []
		exc = ValidatorExceptions
		self.errors = []
		self.warnings = []

		if project and entity_type=='Project':
			# Pretty common error. JMaybe just pop it and pretend like nothing happened
			if not os.getenv('RUNNING_UNITTEST'):
				qshot.RAISE_HELL('Project doesnt have a project column')
			project = None
			#raise qshot.exc.SchemaError('Project doesnt have a project column')

		# .........................................................................
		# Do some quick validation of arguments
		if entity_type in ('Assetfile', 'Movie'):
			raise exc.unsupported_entity_type('Entity type %s not supported' % entity_type)

		if entity_type not in m.TABLES:
			raise exc.unsupported_entity_type("No known entity type named '%s'" % entity_type)

		# ..............................................................................
		# Unique code
		if (
			not force
			and ValidatorNames.unique_code not in ignore
			and not project
			and entity_type in m._PROJECTABLE
			):
			# Ensure project is specified for entity types that require it.
			# _PROJECTABLE is list of all db tables that are linked to Project table
			if instant_raise:
				raise ValidatorExceptions.required_columns('Missing project')
			else:
				self.errors.append('Missing project')

		if not (
			force
			or ValidatorNames.unique_code in ignore
			or entity_type in ALLOW_DUPLICATE_NAMES
			):
			# Most types must have unique names on a per-project basis
			_, message = assert_unique_entity_code(
				entity_type, code, project, debug, raise_exception=instant_raise
			)

		# ..............................................................................
		# Code
		if not force and ValidatorNames.validate_code not in ignore:
			# and entity_type in ENFORCE_SAFE_CODE or validate_code):
			_, message = validate_code(entity_type, code)
			if message:
				if instant_raise:
					raise ValidatorExceptions.validate_code(message)
				self.errors.append(message)

		# ..................................................................................
		# Check that shit conforms to db schema
		if not force or ValidatorNames.columns_exist in ignore:
			passed, unknown, message = validate_columns_exist(
				entity_type, kwargs,
				error_callback = error_callback
				)
			if not passed:
				return False

		if not force or ValidatorNames.required_columns in ignore:
			_, __, message = validate_required_columns(
				entity_type, kwargs, False, error_callback
				)
			if message:
				self.errors.append(message)
		# .........................................................................

		# validate types. This validator is not terribly strict, since MySql is fairly flexible
		# about this. It is still in development, so we won't raise any errors found by it
		validate_types(entity_type, kwargs)

	def raise_if_errors(self):
		if self.errors:
			raise ValidationError('; '.join(self.errors))

def _handle_error(exception_type, message, error_callback, raise_exception):
	if error_callback:
		error_callback(message)
	elif raise_exception:
		raise exception_type(message)
	else:
		LOG._log(loggers.ERROR, message, None)

def assert_unique_entity_code(entity_type, code, project=None,
							  error_callback=None, raise_exception=True):
	tables_with_project = [t.__tablename__ for t in m._PROJECTABLE]
	# project is optional on some types
	#
	if entity_type in tables_with_project:
		if not project or not isinstance(project, (int, long)) and project['id'] is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise ValidatorExceptions.required_columns(
				'Cannot check uniqueness of entity code when no project specified,'
				' or project hasn\'t been comitted yet'
			)

	querystr = "SELECT id FROM %s WHERE code='%s'" % (entity_type, code)
	if entity_type in tables_with_project:
		querystr += ' AND project_id=%i' % project['id']
	existing = db.execute_query(querystr)

	msg = ''
	if existing:
		msg = (
			"{a_an} {ent} named '{code}' already exists".format(
				a_an = 'An' if entity_type.lower()[0] in ('e','i','o','a') else 'A',
				ent  = entity_type.lower(),
				**locals()
			)
		)
		if entity_type in tables_with_project:
			msg += " on project'%s'" % (project['name'] or project['code'])

		_handle_error(
			qshot.exc.UniqueNameError, msg, error_callback, raise_exception
		)

	return not existing, msg

def validate_code(entity_type, code, detailed_message=False):
	if ' ' in code:
		return False, "code '%s' contains spaces" % code

	allowed_chars = '_'
	if entity_type=='Asset':
		errors, warnings = validate_asset_code(code)
		if warnings:
			warnings_str = ', '.join(warnings).capitalize()
			print("Asset code '%s' may contain wrongness: %s" % (code, warnings_str))
			LOG.warning("Asset code '%s' may contain wrongness: %s" % (code, warnings_str))
		if errors:
			return False, ', '.join(errors)
		else:
			return True, ''

	elif entity_type=='Sequence':
		allowed_chars = '.'
	elif entity_type=='Shot':
		allowed_chars = '_.'
	elif entity_type=='Version':
		allowed_chars = '_.-'
	else:
		allowed_chars = '_'

	code_cleaned = h.str_safe(code, allow=allowed_chars)
	if code != code_cleaned:
		return False, (
			"code '%s' contains illegal characters. Only A-Z, 0-9%s allowed"
			% (code, ' and %s' % allowed_chars if allowed_chars else '')
		)

	if entity_type == 'Project' and code != code.lower():
		return False, "code '%s' contains upper case characters" % code

	return True, ''

def validate_asset_code(code):
	errors = []
	warnings = []
	if ' ' in code:
		errors.append("Asset code '%s' contains spaces" % code)

	if '_' in code:
		warnings.append("Asset code '%s' contains underscores" % code)

	if code[0].isdigit():
		errors.append("Asset code '%s' starts with a number" % code)

	if code[0] in list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
		warnings.append("Asset code '%s' starts with a capital letter" % code)

	allowed = list(string.ascii_letters + string.digits + '_')
	code2 = code.replace(' ', '').replace('_', '') # dont warn about same thing twice
	illegal = [x for x in list(code2) if x not in allowed]
	if illegal:
		errors.append(
			"Asset code '%s' contains illegal characters. Only A-Z, underscore and 0-9 allowed" % code
		)
	return errors, warnings


def validate_columns_exist(entity_type, columns, raise_exception=True, error_callback=None):
	if isinstance(columns, dict):
		columns = list(columns.keys())
		message = ''
		table_columns = m.TABLES[entity_type].columns()

		# We also have to check custom columns. Currently only used when creating
		# project, so won't worry about not knowing the project here
		from .custom_columns import ColumnSchemaCache
		custom_columns = [
			col.code.split('/')[-1] for col in ColumnSchemaCache.get(entity_type, project='')
		]

		unknown_colums = [
			k for k in columns if k not in table_columns and k not in custom_columns
		]
		if unknown_colums and raise_exception:
			raise qshot.exc.SchemaError(
				'Table %s has no column(s) named %s' % (entity_type, ', '.join(unknown_colums))
			)
	else:
		# huh, this gonna fail yo
		return not unknown, unknown, message

def validate_required_columns(entity_type, columns, raise_exception=True, error_callback=None):
	message, missing = '', []
	required_columns = REQUIRED_COLUMNS.get(entity_type)

	if required_columns:
		missing = [c for c in required_columns if c not in columns]
		# fixme: check for None values?
		if missing:
			message = 'Missing values for required column(s) on %s: %s' % (
			    entity_type, ', '.join(missing)
			)
			_handle_error(
				ValidatorExceptions.required_columns, message, error_callback, raise_exception
			)
	return not missing, missing, message


def validate_types(entity_type, values, raise_exception=True, error_callback=None):
	"""
	Assert that value types match types expected by table. Note that this validations
	is very loose, as MySql is not overly anal about types. For example, a string column
	can take a number, and a number column can take a string containing a number."""
	import datetime as dt
	table_schema = m.SCHEMA[entity_type]

	all_types = []
	for table in m.SCHEMA.values():
		all_types.extend([x['type'] for x in table.values()])
	#print(sorted(set(all_types)))
	# all_types: [
	#   'BigInteger', 'Boolean', 'DECIMAL', 'Date', 'DateTime', 'Float', 'Integer',
	#   'PickleType', 'RelationshipProperty', 'String', 'Text', 'Unicode', 'VARCHAR'
	# ]

	corrected_values = {}
	errors, warnings = [], []
	for name, val in values.items():
		schema = table_schema[name]
		coltype = schema['type']

		if isinstance(val, basestring):
			if coltype in ('String', 'Text', 'Unicode', 'VARCHAR'):
				corrected_values[name] = val
			elif coltype in ('DECIMAL', 'Float') and all([x.isdigit() or x=='.' for x in val]):
				warnings.append([name, coltype])
				corrected_values[name] = float(val)
			elif coltype == 'Integer' and all([x.isdigit() or x=='.' for x in val]):
				warnings.append([name, coltype])
				corrected_values[name] = int(val)
			else:
				errors.append((name, coltype))

		elif isinstance(val, (int, long, float)) and coltype in ('String', 'Text', 'Unicode', 'VARCHAR'):
			corrected_values[name] = str(val)
			warnings.append([name, coltype])

		elif coltype=='Boolean':
			if val in (True, False):
				corrected_values[name] = bool(val)
			elif val in (1, 0, None):
				corrected_values[name] = bool(val)
			elif val=='0':
				corrected_values[name] = False

		elif coltype=='RelationshipProperty':
			if isinstance(val, m.Base):
				if val.__tablename__ != schema['relationship']['other_side']:
					errors.append([name, coltype])
			else:
				# ToDo: Simply attempt to resolve the desired record. Or too much magic?
				errors.append([name, coltype])
		elif (
			isinstance(val, (int, long)) and coltype in ('BigInteger', 'Integer')
			or isinstance(val, float) and coltype == 'Float'
			or isinstance(val, dt.date) and coltype == 'Date'
			or isinstance(val, dt.datetime) and coltype == 'DateTime'
			):
			corrected_values[name] = val
		else:
			errors.append([name, coltype])
	if errors:
		qshot.RAISE_HELL('datatype wrongness: %s' % errors)
	if warnings:
		qshot._BREAKPOINT




def unknown_columns(entity_type, columns):
	if isinstance(columns, dict):
		columns = list(columns.keys())
	table_columns = m.TABLES[entity_type].columns()

	unknown_colums = [k for k in columns if k not in table_columns]
	return unknown_colums
