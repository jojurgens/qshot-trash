import qshot
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h

from . import db, _base

ENFORCE_SAFE_CODE = ('Project', 'Asset', 'Sequence', 'Shot')
ALLOW_DUPLICATE_NAMES = ('Slate',) #'Project', 'Asset', 'Sequence', 'Shot')

class RequiredValueMissing(Exception):
	pass

REQUIRED_COLUMNS = {
	'Project': ['name'],
	'Shot': ['sequence'],
	'Version': ['shot']
}

def _handle_error(exception_class, message, callback):
	if callback:
		callback(message)
	else:
		raise exception_class(message)

def assert_unique_entity_code(entity_type, code, project=None, debug=None):
	querystr = "SELECT id FROM %s WHERE code='%s'" % (entity_type, code)
	if entity_type in m._PROJECTABLE:
		querystr += ' AND project_id=%i' % project['id']
	existing = db.execute_query(querystr)

	if existing:
		if debug and debug.get('randomize_name'):
			import uuid
			code2 = code + '__%s' % uuid.uuid1()
			return code2
		else:
			a_an = 'An' if entity_type.lower()[0] in ('e','i','o','a') else 'A'
			msg = ("%s %s named '%s' with id %i already exists"
			   % (a_an, entity_type.lower(), code, existing[0]['id']))
			if entity_type in m._PROJECTABLE:
				msg += " on project'%s'" % project['name'] or project['code']
			raise qshot.exc.UniqueNameError(msg)
	return code

def validate_code(entity_type, code):
	if ' ' in code:
		return False, 'cannot contain spaces'

	allowed_chars = '_'
	if entity_type=='Sequence':
		allowed_chars = '.'
	elif entity_type=='Shot':
		allowed_chars = '_.'
	elif entity_type=='Version':
		allowed_chars = '_.-'
	else:
		allowed_chars = '_'

	code_cleaned = h.str_safe(code, allow='_')
	if code != code_cleaned:
		return False, ('contains illegal characters.'
					   ' Only A-Z, 0-9 and %s allowed' % allowed_chars)

	if entity_type == 'Project' and code != code.lower():
		return False, 'contains upper case characters'
	elif entity_type in ('Asset',):
		if code[0] != code[0].lower():
			return False, 'cannot start with upper case character'

		code_cleaned = h.str_safe(code, allow='_')
		if code != code_cleaned:
			return False, 'contains illegal characters. Only A-Z, 0-9 and underscore allowed'

	return True, ''


def validate_columns(entity_type, columns, check_exists=True, raise_exception=True):
	if isinstance(columns, dict):
		columns = list(columns.keys())

	if check_exists:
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
		unknown_colums = []

	required_columns = REQUIRED_COLUMNS.get(entity_type)
	if required_columns:
		missing_columns = [c for c in required_columns if c not in columns]
		if missing_columns:
			from .create import RequiredValueMissing
			raise RequiredValueMissing(', '.join(missing_columns))
	return not unknown_colums


def unknown_columns(entity_type, columns):
	if isinstance(columns, dict):
		columns = list(columns.keys())
	table_columns = m.TABLES[entity_type].columns()

	unknown_colums = [k for k in columns if k not in table_columns]
	return unknown_colums