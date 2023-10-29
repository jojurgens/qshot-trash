from __future__ import absolute_import
import qshot
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h
import qshot.api2.project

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

from . import db, _base
from . import validators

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

class CreateEntityError(Exception):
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


_create_entity = lambda *x, **xx: create(*x, **xx)

def create(entity_type,
		   code = '',
           project = None,
           assert_unique = None,
		   validate_columns_exist = True,
		   validate_code = True,
           add_to_session = True,
           commit = True,
		   return_type = 'record',
		   debug = None,
		   error_callback = None,
           **kwargs):
	"""
    Create and return a new record of the specified entity type.

    Parameters:
    entity_type (str):
	    The type of entity to create.
    code (str):
	     The code for the new entity. Some entity types - like  Project and User - require
	     that the code is unique, while many other types - Asset, Sequence, Shot etc - require that
	      the code be unique within the project it belongs to.
    project (str, int or Project):
	    Required for entity types that are linked to projects.
    assert_unique (bool):
	    Ensure that the code for the new entity is unique within the
		project. Defaults to True for entity types that require unique codes,
		and False for those that don't.
    validate_columns_exist (bool):
	    Ensure that passed values correspond to columns that actually exist
		in the entity's schema.
    add_to_session (bool):
	    If True, add the new entity to the database session. Defaults to True.
    commit (bool):
	    If True, commit the new entity to the database. Defaults to True.
    return_type (str):
	     The format in which to return the new entity. Must be 'record', 'dict',
		 or 'json'. Defaults to 'record'.
    debug (dict): Debugging information.

	validators.validate_code (bool): make a wild guess

    Returns:
    The newly created entity, in the format specified by `return_type`.
    """ # ai doc
	debug = debug or {}
	entity_type = entity_type.capitalize()
	#called_from_create_function = kwargs.pop('called_from_create_function', None)

	if (entity_type in CUSTOM_CREATE_FUNCTIONS
		and not kwargs.pop('called_from_create_function', None)
		):
		func = CUSTOM_CREATE_FUNCTIONS[entity_type]
		record = func(debug=debug, **kwargs)
		result = _base._return_entitity(record, return_type)
		return result

	if 'project' in kwargs and entity_type=='Project':
		# Pretty common error. Just pop it and pretend like nothing happened
		kwargs.pop('project')

	# .........................................................................
	# Do some quick validation of arguments
	if not code and entity_type!='Slate':
		return _handle_error(qshot.exc.ArgumentError, 'Missing code', error_callback)

	if entity_type in ('Assetfile', 'Movie'):
		_handle_error(CreateEntityError,
					  'Entity type %s not supported' % entity_type,
					  error_callback)
		return

	if entity_type not in m.TABLES:
		_handle_error(qshot.exc.SchemaError,
					  "No known entity type named '%s'" % entity_type,
					  error_callback)
		return

	if entity_type in m._PROJECTABLE and not project:
		# _PROJECTABLE is list of all db tables that are linked to Project table
		_handle_error(RequiredValueMissing,
					  'Missing project',
					  error_callback)
		return

	if entity_type in ENFORCE_SAFE_CODE and validate_code:
		code_validated, code_message = validators.validate_code(entity_type, code)
		if not code_validated:
			_handle_error(CreateEntityError,
						  "Code '%s' %s" % (code, code_message),
						  error_callback)
			return

	if assert_unique or (entity_type not in ALLOW_DUPLICATE_NAMES
						 and assert_unique is not False):
		# Most types must have unique names on a per-project basis
		code = validators.assert_unique_entity_code(entity_type, code, project, debug)

	# project specific hacky overrides - gonna refactor this
	if entity_type=='Project':
		if not kwargs.get('name'):
			kwargs['name'] = code

	validators.validate_columns(entity_type, kwargs,
								check_exists=validate_columns_exist,
								raise_exception=True)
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

	#if entity_type in CUSTOM_CREATE_FUNCTIONS:
	#	func = CUSTOM_CREATE_FUNCTIONS[entity_type]
	#	record = func(**args) # type: m.EntityBase
	#else:
	record = _do_create_entity(entity_type, project, code, **kwargs)

	if add_to_session or commit:
		record.add_to_session(commit)

	# hack - relations are flushed after commit, so fetch them again
	relation_columns = m.TABLES[entity_type].columns(relationships=True, columns=False)
	relation_columns2 = [col for col in relation_columns if col in kwargs]
	for col in relation_columns2:
		record[col]
	if project:
		record.project # type: ignore

	result = _base._return_entitity(record, return_type)
	return result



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

	return record # type: m.EntityBase

if 0:
	from qshot.api2.project import create
	create(
		des
	)