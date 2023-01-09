import qshot
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h

from . import db, _base
from .project  import create_project  as _create_project # will be deprecated
from .asset    import create_asset    as _create_asset # will be deprecated
from .shot     import create_shot     as _create_shot # not used
from .slate    import create_slate    as _create_slate
from .take     import create_take     as _create_take
from .task     import create_task     as _create_task
from .user     import create_user     as _create_user
from .version  import create_version  as _create_version
from .gallery  import create_galleryitem as _create_galleryitem # not implemented
from .sm_setup import create_light_setup as _create_light_setup

ENFORCE_SAFE_CODE = ('Project', 'Asset', 'Sequence', 'Shot')
ALLOW_DUPLICATE_NAMES = ('Slate',) #'Project', 'Asset', 'Sequence', 'Shot')

CUSTOM_CREATE_FUNCTIONS = {
	'Project': _create_project,
	'Slate':   _create_slate,
	'Take':    _create_take,
	'Task':    _create_task,
	'User':    _create_user,
	'Version': _create_version,
	'SmLightSetup': _create_light_setup,

}

class RequiredValueMissing(Exception):
	pass

REQUIRED_COLUMNS = {
	'Shot': ['sequence'],
	'Version': ['shot']
}

def create(entity_type, code,
           project = None,
           assert_unique = None,
           add_to_session = True,
           commit = True,
		   return_type = 'record',
		   debug = None,
           **kwargs):
	"""
    Create and return a new record of the specified entity type.

    Parameters:
    entity_type (str):
	    The type of entity to create.
    code (str):
	     The code for the new entity. Must be unique within the project if the
		 entity type requires it.
    project (str or Project):
	    The project to which the new entity belongs. Required for entity types
		that are linked to the Project table.
    assert_unique (bool):
	    If True, ensure that the code for the new entity is unique within the
		project. Defaults to True for entity types that require unique codes,
		and False for those that don't.
    add_to_session (bool):
	    If True, add the new entity to the database session. Defaults to True.
    commit (bool):
	    If True, commit the new entity to the database. Defaults to True.
    return_type (str):
	     The format in which to return the new entity. Must be 'record', 'dict',
		 or 'json'. Defaults to 'record'.
    debug (dict): Debugging information.

    Returns:
    The newly created entity, in the format specified by `return_type`.
    """ # ai doc

	debug = debug or {}
	entity_type = entity_type.capitalize()

	# .........................................................................
	# Do some quick validation of arguments
	if not code:
		if entity_type=='Slate':
			# code will be generated automatically later on for slates
			pass
		else:
			raise qshot.exc.ArgumentError('Missing code')

	if entity_type in ('Assetfile', 'Movie'):
		raise NotImplementedError(entity_type)

	if entity_type not in m.TABLES:
		raise qshot.exc.SchemaError("No entity type named %s" % entity_type)

	if entity_type in m._PROJECTABLE and not project:
		# _PROJECTABLE is list of all db tables that are linked to Project table
		raise RequiredValueMissing('project')

	if entity_type in ENFORCE_SAFE_CODE:
		# Most types have strict naming rules. Need to add to this list
		code2 = h.str_safe(code, allow='_.-')
		if code != code2:
			raise Exception('code contains illegal characters - only AZaz_-.09 allowed')

	if assert_unique or (entity_type not in ALLOW_DUPLICATE_NAMES
						 and assert_unique is not False):
		# Most types must have unique names on a per-project basis
		code = assert_unique_entity_code(entity_type, code, project, debug)

	validate_columns(entity_type, kwargs, raise_exception=True)
	# .........................................................................

	if project:
		project = _base.resolve('Project', project, precommit=c.precommit_false)

	args = kwargs.copy()
	args = {
        'code': code,
        'add_to_session': False,
        'commit': False
    }
	args.update(kwargs)
	if entity_type in m._PROJECTABLE:
		args['project'] = project

	elif entity_type in CUSTOM_CREATE_FUNCTIONS:
		func = CUSTOM_CREATE_FUNCTIONS[entity_type]
		record = func(**args)

	else:
		record = _do_create_entity(entity_type, project, code, **kwargs)

	if add_to_session or commit:
		record.add_to_session(commit)

	# hack - relations are flushed after commit, so fetch them again
	relation_columns = m.TABLES[entity_type].columns(relationships=True, columns=False)
	relation_columns2 = [col for col in relation_columns if col in kwargs]
	for col in relation_columns2:
		record[col]
	if project:
		record.project

	result = _base._return_entitity(record, return_type)
	return result

_create_entity = create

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

def validate_columns(entity_type, columns, raise_exception=True):
	if isinstance(columns, dict):
		columns = list(columns.keys())
	table_columns = m.TABLES[entity_type].columns()
	unknown_colums = [k for k in columns if k not in table_columns]
	if unknown_colums and raise_exception:
		raise qshot.exc.SchemaError('Table %s has no column(s) named %s'
									% (entity_type, ', '.join(unknown_colums)))

	required_columns = REQUIRED_COLUMNS.get(entity_type)
	if required_columns:
		missing_columns = [c for c in required_columns if c not in columns]
		if missing_columns:
			raise RequiredValueMissing(', '.join(missing_columns))
	return not unknown_colums


def _do_create_entity(entity_type, project, code, **kwargs):
	table = m.TABLES[entity_type]

	# separate nornmal columns on table from relational columns. Any
	# relational values will be set after the main entity has been created
	table = m.TABLES[entity_type]
	table_columns    = [c for c in table.columns(relationships=False, columns=True)
						if c in kwargs]
	relation_columns = [c for c in table.columns(relationships=True, columns=False)
						if c in kwargs]
	values = {k: kwargs.pop(k) for k in table_columns}
	relations = {k: kwargs.pop(k) for k in relation_columns}

	record = table(code, project=project, **values)

	if relations:
		for col, linked_entities in relations.items():
			if isinstance(linked_entities, list):
				linked_entity_type = linked_entities[0]['entity_type']
			else:
				linked_entity_type = linked_entities['entity_type']
			linked_entities = _base.resolve(linked_entity_type,
											linked_entities,
											precommit=c.precommit_false)
			record[col] = linked_entities
	return record