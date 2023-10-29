__all__ = ['create']

import qshot
import qshot.api2
from qshot.core import exceptions as exc
from qshot.qsix import reload
from qshot.sql.model import TABLES
from .. import create as api_create
from .. import validators
from . import util

def create(args):
    entity_type = args.pop('entity_type', args.get('type', '')).capitalize()
    if entity_type.lower() not in ('project', 'user', 'taskgroup'):
        raise NotImplementedError('Unsuppotd entity type: ' + entity_type)

    debug = args.pop('debug', {})
    data = args.get('data', args)
    if 'id' in data:
        raise qshot.exc.ArgumentError('id')

    # We allow sendiong unknown columns from forms and similar. Normally,
    # this will make create() raise a SchemaError, so weed those out first
    unknown_columns = validators.unknown_columns(entity_type, list(data.keys()))
    from qshot.sql.model import _DANGER_ZONE
    for k in data.keys():
        if k in _DANGER_ZONE.get(entity_type, []):
            raise NotImplementedError('Column not supported: %s' % k)
    data2 = {k: v for k, v in data.items() if k not in unknown_columns}

    try:
        # Do it!
        entity = api_create._create_entity(entity_type,
                                           debug = debug,
                                           **data2)
    except (
        exc.SchemaError,
        exc.ArgumentError,
        exc.UniqueNameError,
        api_create.CreateEntityError,
        api_create.RequiredValueMissing
        ) as err:
        # Handle validation errors raised by create().
        # Any other errors will be raised normally
        result = {
            'data': data,
            'error': err.__class__.__name__,
            'message': str(err),
            'success': False
        }
        if unknown_columns:
            result['unknown_columns'] = unknown_columns
        return util.prepare_results(result)

    # Construct return data
    # Extract json-safe data from SqlAlchemy record
    entity_data = entity.extract()
    for c in entity.columns(relationships=True, columns=False):
        if c in entity_data:
            entity_data[c] = qshot._entity_hash(entity_data[c],
                                                include_projectname=False)

    if 'project' in entity_data:
        entity_data['project'] = qshot._entity_hash(entity_data)
    elif entity_data.get('project_id'):
        project = qshot.api2.ProjectCache.get(entity_data['project_id'])
        entity_data['project'] = qshot._entity_hash(project)

    util.extract_thumbnail(entity_data)

    extra_data = {
        'success': True
    }
    if unknown_columns:
        extra_data['unknown_columns'] = unknown_columns
    return util.prepare_results(entity_data, extra_data=extra_data)