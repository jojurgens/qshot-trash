"""
Module for validating values before they are saved to the database:

- Correct entity type
- Uniqueness of entity codes
- Existence of required columns
- Conformity of entity properties to the database schema
- Proper formatting of entity codes

**Validators Overview**

The module uses checks for a number of things:
 - Checks for spaces or special characters in code.
 - Asserts that code is unique within a project or globally.
 - Asserts that given values have matching columns in the database schema (or matching custom column).
 - Checks data type (more forgiving than Python, since MySQL auto converts a lot of data types).

Most of the validators accept the following arguments (or a variation of them):

- ``entity_type`` (*str*): Type of the entity to validate (e.g., 'Project', 'Asset').
- ``values`` (*dict*): Dictionary of values to validate.
- ``raise_exception`` (*bool*): If `True`, raises an exception on validation failure. Default is `True`.
- ``error_callback`` (*callable* or *None*): Function to call on validation error instead of raising an exception.

They typically return a tuple (though the order may vary):

- `bool`: Indicates if the validation passed (`True`) or failed (`False`).
- `str`: A message describing the validation result.
- `list`: Valid keys in the provided values.
- `list`: Invalid or missing keys in the provided values.

See `vaidators.md` for more


TODO:
Return values are a bit different between functions. We need to standardise this
Parts of qshot.api.project.validate.ValidateProject can be reolaced with functions from this module
List how returns are done here
I think all should return list of errors, list of warings, a dict with optional extra data
Validators should be considered failed if any errors are returned
"""
import os
import string
import qshot
from qshot.qsix import long, basestring
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h

from qshot import loggers
LOG = loggers.getLogger(__name__)


if __name__=='__main__':
	if __name__=='__main__':
		if __name__=='__main__':
			from qshot.api.validators import *
			print(sorted([
				x for x in globals().copy()
				if not x.startswith('_')
				and any([x.startswith(c) for c in list('ABCDEFGHIHJKLMNOPQRSTUVWXYZ')])
				and callable(globals()[x])]))
			validate_entity(
				'Asset', {'code': 'Foo Foo Fiff', 'boom': 1},
				ignore=[ValidatorNames.unique_code],
				raise_exception = False
			)
			validate_entity

from . import db
if qshot.TYPE_CHECKING:
	from sqlalchemy.orm.properties import ColumnProperty
	from sqlalchemy.orm.relationships import RelationshipProperty
	from typing import Dict, Union

ENFORCE_SAFE_CODE = ('Project', 'Asset', 'Sequence', 'Shot')
ALLOW_DUPLICATE_NAMES = ('Slate',) #'Project', 'Asset', 'Sequence', 'Shot')

class RequiredValueMissing(Exception):
	"""Exception raised when a required value is missing from an entity's data."""
	pass

class ValidationError(Exception):
	"""Exception raised when entity data validation fails."""
	pass

REQUIRED_COLUMNS = {
	'Project': ['name'],
	'Shot':    ['sequence'],
	'Version': ['shot']
}

class ValidatorNames:
	validate_code = 'code'
	unique_code = 'unique_code'
	columns_exist = 'columns_exist'
	required_columns = 'required_columns'

class ValidatorExceptions:
	required_columns = RequiredValueMissing
	unsupported_entity_type = qshot.exc.CreateEntityError
	validate_code = ValidationError
	unknown_column = qshot.exc.SchemaError

def validate_entity(entity_type, data, ignore=None, raise_exception=False):
	# type: (str, dict, list, bool) -> list
	"""
    Validate an entity's data against various rules and return errors or raise an exception.

    * ``entity_type`` (*str*)
      Type of the entity to be validated (e.g., 'Project', 'Asset').
    * ``data`` (*dict*)
      Dict containing the entity's properties and their values (e.g., `{'code': 'proj_001'}`).
    * ``ignore`` (*list[str]*, optional)
      List of validation checks to ignore, using names from `ValidatorNames`.
    * ``raise_exception`` (*bool*, optional)
      If `True`, an exception is raised immediately upon validation failure.
      If `False`, a list of errors is returned instead.

    **Returns** list of validation error messages (if any).

    **Example:** ::

        >>> validate_entity(
                'Asset', {'code': 'Foo Foo Fiff', 'boom': 1},
                ignore = [ValidatorNames.unique_code],
                raise_exception = False
            )
        ["code 'Foo Foo Fiff' contains spaces",
         'Table Asset has no column(s) named boom']

        >>> validate_entity('Project', {'code': 'Foo Foo Fiff'})
        ["code 'Foo Foo Fiff' contains spaces",
         'Missing values for required column(s) on Project: name']

        >>> validate_entity('Asset', {'code': 'Foo Foo Fiff'})
        Traceback (most recent call last):
        ...
        qshot.api.validators.RequiredValueMissing: Cannot check uniqueness of entity code when no project specified, or project hasn't been comitted yet

        >>> validate_entity(
		        'Asset', {'code': 'Foo Foo Fiff'}, ignore = [ValidatorNames.unique_code]
		)

    **Raises:**
      ValidationError: Raised if `raise_exception` is `True` and validation fails.
	"""
	data = data.copy()
	validator = MegaValidator(
		entity_type, data.pop('code'), data.pop('project', None),
		instant_raise=False, ignore=ignore, **data
	)
	if raise_exception and validator.errors:
		raise ValidationError('; '.join(validator.errors))
	return validator.errors

class MegaValidator(object):
	"""
    Validate an entity's data against a series of rules for uniqueness, code format,
    schema conformity, and type matching.

    This validator handles multiple checks to ensure the entity data adheres to
    the database schema and naming conventions, and it raises specific errors
    if any validation fails.
	"""
	def __init__(
		    self,
		    entity_type,  # type: str
		    code,  	# type: str
		    project,  # type: dict|int|None
		    instant_raise=True,
		    ignore=None,  # type: list|None
		    force=False,
		    error_callback=None,  # type: callable|None
		    **kwargs
		):
		"""
        Initialize the MegaValidator with entity properties and validation rules.

        **Parameters:**

        * ``entity_type`` (*str*)
          Type of the entity (e.g., 'Project', 'Asset').
        * ``code`` (*str*)
          Code representing the entity, which is subject to uniqueness and format validation.
        * ``project`` (*dict|None*)
          The project to which the entity belongs. Used for project-based uniqueness checks.
        * ``instant_raise`` (*bool*)
          If `True`, exceptions are raised immediately when a validation error is encountered.
        * ``ignore`` (*list|None*)
          List of validation checks to ignore. Uses names from `ValidatorNames`.
        * ``force`` (*bool*)
          If `True`, forces validation to proceed, even if some checks fail.
        * ``error_callback`` (*callable|None*)
          A callback function that is called when an error occurs.

		**Raises:** `ValidationError`: If `instant_raise` is `True` and a validation error is found.
		"""
		ignore = ignore or []
		exc = ValidatorExceptions
		self.errors = []
		self.warnings = []

		if project and entity_type=='Project':
			# Pretty common error. JMaybe just pop it and pretend like nothing happened
			if not os.getenv('RUNNING_UNITTEST'):
				qshot.RAISE_HELL('Project doesn\'t have a project column')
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
			unique, message = assert_unique_entity_code(
				entity_type, code, project, raise_exception=instant_raise
			)
			if not unique and message:
				if instant_raise:
					raise qshot.exc.UniqueNameError(message)
				else:
					self.errors.append(message)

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
		if kwargs and (not force or ValidatorNames.columns_exist in ignore):
			message, unknown, known = validate_columns_exist(
				entity_type, kwargs,
				error_callback = error_callback,
				raise_exception = instant_raise
				)
			if message:
				self.errors.append(message)
				# Running the last validators may fail when there are unknown columns,
				# so strip them (doing any further validation of them being completely
				# pointless in any case)
				kwargs = {k: v for k, v in kwargs.items() if k not in unknown}

		if not force or ValidatorNames.required_columns in ignore:
			_, __, message = validate_required_columns(
				entity_type, kwargs,
				error_callback=error_callback, raise_exception=False
				)
			if message:
				self.errors.append(message)
		# .........................................................................

		# validate types. This validator is not terribly strict, since MySql is fairly flexible
		# about this. It is still in development, so we won't raise any errors found by it
		validate_types(entity_type, kwargs)

	def raise_if_errors(self):
		"""Raise a `ValidationError` if anything found in ``self.errors``."""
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
	"""
    Ensure that the entity code is unique within the context of the given project.

    * ``entity_type`` (*str*) - Type of the entity to validate (e.g., 'Project', 'Asset').
    * ``code`` (*str*) - Code to be checked for uniqueness.
    * ``project`` (*dict|int|None*) - Project context for uniqueness.
	    Only required for entities associated with projects.
    * ``error_callback`` (*callable|None*) - Callback function to handle errors.
	    If provided, will be called on error instead of raising an exception.
    * ``raise_exception`` (*bool*) - If `True`, raises an exception on finding a duplicate code.

    Returns a tuple of True or False indicating if the code is unique, and a message text.

    Raises `UniqueNameError` if a duplicate code is found and `raise_exception` is `True`.
	"""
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
		project_id = project if isinstance(project, (int, long)) else project['id']
		querystr += ' AND project_id=%i' % project_id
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
			if not isinstance(project, (int, long)):
				msg += (" on project '%s'" % (
					project if isinstance(project, basestring)
					else (project['name'] or project['code'])
				))

		_handle_error(
			qshot.exc.UniqueNameError, msg, error_callback, raise_exception
		)
		return False, msg

	return True, ''

def validate_code(entity_type, code, detailed_message=False):
	"""
    Validate the format of an entity code based on its type.

    * ``entity_type`` (*str*) - Type of the entity to validate (e.g., 'Project', 'Asset').
    * ``code`` (*str*) - Code to be checked for uniqueness.
    * ``detailed_message`` (*bool*) - Whether to return a detailed validation message.

	Returns a tuple of True or False indicating if the code is unique, and a message text. ::

        >>> validate_code('Project', 'Hello World')
        (False, "code 'Hello World' contains spaces")

        >>> validate_code('Project', 'HelløWørld')
        (False, "code 'HelløWørld' contains illegal characters. Only A-Z, 0-9 and _ allowed")

	"""
	if ' ' in code:
		return False, "code '%s' contains spaces" % code

	allowed_chars = '_'
	if entity_type=='Asset':
		valid, errors, warnings = validate_asset_code(code)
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
	# type: (str) -> tuple[bool, list[str], list[str]]
	"""
    Validate an asset `code`. Returns validation bool and two list of any error and warning messages. ::

       >>> validate_asset_code('Invalid Code')
       (["Asset code 'Invalid Code' contains spaces"], [])
	"""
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
	return not errors, errors, warnings


def validate_columns_exist(entity_type, columns, raise_exception=True, error_callback=None):
	# type: (str, list[str], bool, callable) -> tuple[str, list[str], list[str]]
	"""Check for unknown columns in a table.
    If any orphans found hanging around, raise `SchemaError` or return a message.

    **Limitation**: If a custom column is passed, that will be accepted if entity_type
    is 'Project', but will cause a failed validator on other types. ::

    * ``entity_type`` (*str*) - Type of the entity to validate.
    * ``columns`` (*list]*) - List of columns to validate against the table schema.
    * ``raise_exception`` (*bool*, optional) - Raise an exception on unknown column detection.
    * ``error_callback`` (*callable|None*) - Callback function to handle errors.
	    If provided, will be called on error instead of raising an exception.

        >>> validate_columns_exist(
            'Asset', ['type', 'subtype', 'myWWrongColunk!'], raise_exception=False
           )
        ('Table Asset has no column(s) named myWWrongColunk!',
         ['type', 'subtype'], ['myWWrongColunk!'])

    **Returns**
        `bool` - True if all columns are known.
        `str` - Message if any unknown columns found.
        `list` - Known columns.
        `list` - Unknown columns.
	"""
	message = ''
	table_columns = m.TABLES[entity_type].columns()

	if entity_type=='Project':
		# We also have to check custom columns. Currently only used when creating
		# project, so won't worry about not knowing the project yet
		from .custom_columns import ColumnSchemaCache
		custom_columns = [
			col.code.split('/')[-1] for col in ColumnSchemaCache.get(entity_type, project='')
		]
	else:
		custom_columns = []

	message = ''
	known_columns = [k for k in columns if k in table_columns or k in custom_columns]
	unknown_columns = [k for k in columns if k not in known_columns	]
	if unknown_columns:
		message = 'Table %s has no column(s) named %s' % (entity_type, ', '.join(unknown_columns))
		if raise_exception:
			raise qshot.exc.SchemaError(message)
	return (
		not unknown_columns, message, known_columns, unknown_columns
	)

def validate_required_columns(entity_type, columns, error_callback=None, raise_exception=True):
	"""
	Ensure that all required columns for an entity type are present in the provided data.

	* ``entity_type`` (*str*): Type of the entity to validate.
	* ``columns`` (*dict*): Dict of columns and their values.
	* ``error_callback`` (*callable|None*): Callback function to handle errors.
	* ``raise_exception`` (*bool*, optional): If `True`, raises an exception on missing required columns. Default True.
	  If provided, will be called on error instead of raising an exception.

	**Returns:**

	  * (*bool*, *list[str]*, *str*) - A tuple indicating success, list of missing columns, and an error message.
	"""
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


def validate_types(
	    entity_type, values,
	    raise_exception=True, error_callback=None,
	    allow_lazy_ass_conversion=True
	):
	"""
	Assert that value types match types expected by the table schema.

	**Note**: Validation is loose because MySQL is lenient with data
	types. For example, a string column can take a number, and a number
	column can take a string containing a number. However, this is only
	allowed for backwards compaytibility and will be very deprecated!

	* ``entity_type`` (*str*): Type of the entity whose values are being validated.
	* ``values`` (*dict*): Dict of values to validate against the table schema.
	* ``raise_exception`` (*bool*): If `True`, raises an exception on type mismatch. Default True.
	* ``error_callback`` (*callable|None*): Function to call on validation error, instead of raising an exception.

	No return value. Provided `values` dict is modified in place.
	FIXME: That is sooo ugly
	"""
	import datetime as dt
	table_schema = m.SCHEMA[entity_type]

	all_types = []
	for table in m.SCHEMA.values():
		all_types.extend([x['type'] for x in table.values()])

	corrected_values = {}
	errors, warnings = [], []
	for name, val in values.items():
		schema = table_schema[name]
		coltype = schema['type']

		if isinstance(val, basestring):
			if coltype in ('String', 'Text', 'Unicode', 'VARCHAR'):
				corrected_values[name] = val
			elif (
				allow_lazy_ass_conversion
				and coltype in ('DECIMAL', 'Float')
				and all([x.isdigit() or x=='.' for x in val])
			):
				warnings.append([name, coltype])
				corrected_values[name] = float(val)
			elif  (
				allow_lazy_ass_conversion
				and coltype == 'Integer'
				and x.isdigit()
			):
				warnings.append([name, coltype])
				corrected_values[name] = int(val)
			else:
				errors.append((name, coltype))

		elif (
			allow_lazy_ass_conversion
			and isinstance(val, (int, long, float))
			and coltype in ('String', 'Text', 'Unicode', 'VARCHAR')
		):
			corrected_values[name] = str(val)
			warnings.append([name, coltype])

		elif coltype=='Boolean':
			if val is None:
				corrected_values[name] = None
			elif val in (True, False):
				corrected_values[name] = bool(val)
			elif allow_lazy_ass_conversion:
				if val in (1, 0, None):
					corrected_values[name] = bool(val)
				elif val=='0':
					corrected_values[name] = False
				elif val=='1':
					corrected_values[name] = True
				else:
					errors.append([name, coltype])
			else:
				errors.append([name, coltype])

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
		if raise_exception:
			raise TypeError(str(errors))
		qshot.RAISE_HELL('datatype wrongness: %s' % errors)
	if warnings:
		qshot._BREAKPOINT
	return corrected_values


def unknown_columns(entity_type, columns):
	"""
	Identify unknown columns in the provided list that are not part of the entity's table schema.

	* ``entity_type`` (*str*): Type of the entity.
	* ``columns`` (*list[str]* | *dict*): List or dict of columns to check.

	**Returns** (*list[str]*) - List of unknown columns.
	"""
	if isinstance(columns, dict):
		columns = list(columns.keys())
	table_columns = m.TABLES[entity_type].columns()

	unknown_columns = [k for k in columns if k not in table_columns]
	return unknown_columns

