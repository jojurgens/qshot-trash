__all__ = ['find', 'find_user', 'baked_query']

import time, datetime as dt
from qshot.qsix import reload

import qshot
from ..find import find as api_find
from . import util
if 0:
    import qshot.sql.model


def find_user(name):
    from qshot.api import resolve_user
    record = resolve_user(name)  # type: qshot.sql.model.User
    data = record.extract()
    util.extract_thumbnail(data, in_place=True)
    for k in ('ID', '_HASH', '_read_notes', 'aliases', 'employee_id', 'retired', 'created_by_id', 'updated_by_id'):
        data.pop(k, None)
    return util.prepare_results(data)

def find(args: dict):
    tm = time.time()
    entity_type = args.get('entity_type', args.get('type', ''))

    get_thumbnail = None
    columns = args.get('columns', [])
    if columns:
        get_thumbnail = 'thumbnail' in columns
        columns = [x for x in args.get('columns', []) if x!='thumbnail']
        if get_thumbnail:
            columns.append('_thumbnail')

    if isinstance(args['filters'], dict):
        entities = api_find(entity_type.capitalize(),
                            columns = columns,
                            map_entity=False,
                            **args['filters'])
    else:
        entities = api_find(entity_type.capitalize(), args['filters'],
                            columns = columns,
                            map_entity=False)
    entities.execute()
    fetched = dt.datetime.now()

    entity_data = []
    for ent in entities:
        util.extract_thumbnail(ent)
        data = {k: v for k, v in ent.items() if not k.startswith('_')}
        if 'project' in data:
            data['project'] = qshot._entity_hash(ent)
        entity_data.append(data)

    debug_data = {}
    if args.get('debug'):
        entities._timing['total'] = time.time() - tm
        debug_data = {
            'query': entities._queryset.format_query(),
            'timing': entities._timing
        }
    result = util.prepare_results(entity_data, fetched,
                                  args.get('debug', False), debug_data)
    return result


def baked_query(args: dict):
    name = args.pop('name')
    debug = args.pop('debug', False)
    from .. import requests

    if hasattr(requests, name):
        data = getattr(requests, name)(**args)

    return util.prepare_results(data, debug=debug)


def get_csv(project, entity_type):
    from qshot.apps.export_data import export_entitylist
    reload(export_entitylist)
    text = export_entitylist.export_assets(project, entity_type.capitalize())
    return text