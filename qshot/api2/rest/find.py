__all__ = ['find', 'find_user', 'baked_query', 'entity_dump']

import time, datetime as dt
from qshot.qsix import reload
import qshot.config

if __name__=='__main__':
    if 'api2' in __file__:
        import qshot.api2.rest as this# <- this file
    else:
        import qshot.api.rest as this# <- this file

        fekk = this.find({
            "add_custom_columns": True,
            "filters": [["year", "larger_or_equal", 2022]],
            "columns": ["id", "code", "name", "year", "project_type", "status", "qshot"],
            "debug": True,
            "entity_type": 'Project'
        })
        import sys
        sys.exit(0)

import qshot
from ..find import find as api_find
from . import util
if 0:
    import qshot.sql.model


def find_user(name):
    from qshot.api import resolve_user
    record = resolve_user(name)  # type: qshot.sql.model.User
    data = record.extract()

    try:
        util.extract_thumbnail(data, in_place=True)
    except Exception as err:
        data['thumbnail'] = {}

    for k in (
        'ID', '_HASH', '_read_notes', 'aliases', 'employee_id', 'retired',
        'created_by_id', 'updated_by_id'
        ):
        data.pop(k, None)
    return util.prepare_results(data)

def find(args):# dict):
    # type: (dict) -> list[dict]
    tm = time.time()
    entity_type = args.get('entity_type', args.get('type', ''))

    get_thumbnail = None
    columns = args.get('columns', [])
    filters = args.get('filters', [])
    if 'add_custom_columns' in args:
        add_custom_columns = args['add_custom_columns']
    else:
        add_custom_columns = not columns
    if columns:
        get_thumbnail = 'thumbnail' in columns
        columns = [x for x in args.get('columns', []) if x!='thumbnail']
        if get_thumbnail:
            columns.append('_thumbnail')

    if isinstance(filters, dict):
        entities = api_find(
            entity_type,
            columns = columns,
            add_custom_columns = add_custom_columns,
            map_entity=False,
            **filters
        )
    else:
        entities = api_find(
            entity_type,
            filters,
            columns = columns,
            add_custom_columns = add_custom_columns,
            map_entity=False
        )
    if args.get('add_custom_columns'):
        entities2 = []
        # hack: we're only looking for as few counts columns at the moment
        for i, ent in enumerate(entities):
            ent2 = {}
            for k, v in ent.items():
                if k.startswith('count_'):
                    if v != 0:
                        ent2[k] = v
                else:
                    ent2[k] = v
            entities2.append(ent2)
        entities._raw = entities2

    else:
        entities.execute() # cust cols disappear when executing, should move it down to execute, I guess
    fetched = dt.datetime.now()

    entity_data = util.cleanup_entities(entities)

    debug_data = {}

    if args.get('debug'):
        entities._timing['total'] = time.time() - tm
        debug_data = {
            #'query': entities._queryset.format_query(),
            'timing': entities._timing
        }
    result = util.prepare_results(
        entity_data, fetched, args.get('debug', False), debug_data
    )
    return result


def baked_query(args):
    name = args.pop('name')
    debug = args.pop('debug', False)
    from .. import requests

    if hasattr(requests, name):
        data = getattr(requests, name)(**args)

    return util.prepare_results(data, debug=debug)

def get_user_software(user_id): # do we need this?
    from ..software import get_user_software
    data = get_user_software(user_id)
    return util.prepare_results(data)


def get_csv(project, entity_type):
    from qshot.apps.export_data import export_entitylist
    reload(export_entitylist)
    text = export_entitylist.export_assets(project, entity_type)
    return text

def get_csv(project, entity_type):
    from qshot.apps.export_data import export_entitylist
    reload(export_entitylist)
    text = export_entitylist.export_assets(project, entity_type)
    return text

def entity_dump(project, entity_type):
    from qshot.apps.export_data import export_entitylist
    reload(export_entitylist)
    text = export_entitylist.export_assets(project, entity_type.capitalize())
    result = {
        'data': exporter.serialize(),
        'fetched': exporter._datetime,
        'timing': exporter._timing
    }
    return text