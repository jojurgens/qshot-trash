from __future__ import absolute_import
if __name__=='__main__':
	from qshot import api
	project = api.find_one('Project', code='big_buck_bunny')
	list(sorted(api.schema('Project', names_only=True).keys()))


	asset = api.create('Asset', code='buck', type='prop', project=project)
	project = qshot.api.create('Asset', code='bobb2y', type='char', project=project, return_type='record')


import qshot
import qshot.constants as c
import qshot.sql.model as m
import qshot.lib.helpers as h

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


def create(entity_type,
           code = '',
           project = None,
           force = False,
           ignore_validators = None,
           add_to_session = True,
           commit = True,
           return_type = _base.ReturnTypes.entity,
           debug = None,
           error_callback = None,
           **kwargs):
	"""
	Create and return a new record of the specified entity type. This function handles
	all entity types supported by Qshot, and serves as a wrapper around SQLAlchemy's ORM
	capabilities. It creates an SqlAlchemy instance for given table type, sets column
	values (like `code` and `project`), and then commits the new entity to the database.

	Please read create.rst in the same folder as this script for a lot more explanation!
	"""

	if entity_type in CUSTOM_CREATE_FUNCTIONS:
		# We already have a custom functiom for creating this type.
		if kwargs.pop('called_from_create_function', None):
			# In some cases, the custom function may do a few things,
			# then call THIS function (`create_project()` so far)
			# If so, keep on truckin'
			pass
		else:
			func = CUSTOM_CREATE_FUNCTIONS[entity_type]
			record = func(code=code, debug=debug, **kwargs)
			result = _base._return_entitity(record, return_type)
			return result

	debug = debug or {}
	if entity_type[0] != entity_type[0].upper():
		raise qshot.exc.ArgumentError('entity_type not capitalized')
	#called_from_create_function = kwargs.pop('called_from_create_function', None)

	if entity_type=='Project':
		# fixme: merge standard validators and project validators
		from .project import validate as project_validate
		values = {'code': code}
		values.update(kwargs)
		pvalidate = project_validate.ValidateProject(values)
		del values
		if  pvalidate.errors:
			raise validators.ValidationError('; '.join(pvalidate.errors))
	else:
		vavava = validators.MegaValidator(
			entity_type, code, project,
			ignore = ignore_validators,
			force = force,
			error_callback = error_callback,
			debug = debug,
			**kwargs
		)
		if vavava.errors:
			raise validators.ValidationError('; '.join(vavava.errors))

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
_create_entity = create


def _do_create_entity(entity_type, project, code, **kwargs):
	# type: (str, m.Project, str, Any) -> m.EntityBase
	table = m.TABLES[entity_type]

	# separate nornmal columns on table from relational columns. Any
	# relational values will be set after the main entity has been created
	table = m.TABLES[entity_type]
	table_columns = [
		c for c in table.columns(relationships=False, columns=True)
		if c in kwargs
	]
	relation_columns = [
		c for c in table.columns(relationships=True, columns=False)
		if c in kwargs
	]
	values    = {k: kwargs.pop(k) for k in table_columns}
	relations = {k: kwargs.pop(k) for k in relation_columns}

	if relations:
		# Not tested!
		for col, linked_entities in relations.items():
			if isinstance(linked_entities, list):
				linked_entity_type = linked_entities[0]['entity_type']
			else:
				linked_entity_type = linked_entities['entity_type']

			linked_entities = _base.resolve(
				linked_entity_type, linked_entities, precommit=c.precommit_false
			)
			values[col] = linked_entities


	record = table(code, project=project, **values)
	return record # type: m.EntityBase
