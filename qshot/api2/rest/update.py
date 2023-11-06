
__all__ = ['update', 'update_computer']

import qshot
##if 'api2' in __file__:
##    import qshot.api2 as api
##else:
##    import qshot.api as api

from qshot.core import exceptions as exc
from qshot.qsix import reload
from qshot.sql.model import TABLES, commit
from .. import create as api_create
from .. import validators
from . import util
if 0:
    from qshot.sql.model import EntityBase

def update(changes):
    # type: (list) -> dict
    """
    Update the specified entities with the supplied data.

    ``changes`` is a list of type/entity_type, id and any keys/values that will be updated...::

    	  [
             {'type': 'Task', 'id': 1, 'status': 'ip'},
             {'type': 'Task', 'id': 2, 'comment': 'hello', 'status': 'wtg'},
             {'entity_type': 'Shot', 'id': 221, 'cut_in': 22}]
    """
    from qshot import api
    by_type = {}
    if isinstance(changes, dict):
        changes = [changes]

    for change in changes:
        change = change.copy()
        if 'entity_type' not in change:
            change['entity_type'] = change.pop('type')
        entity_type = change.pop('entity_type')
        by_type.setdefault(entity_type, [])
        by_type[entity_type].append(change)

    result = []
    for entity_type, entries in by_type.items():
        records = api.resolve(entity_type, entries) # type: list[EntityBase] | EntityBase | None
        entries_by_id = {x['id']: x for x in entries}

        for record in records: # type: ignore
            entity_result = {'id': record.id, 'entity_type': entity_type}
            entity_new_data = entries_by_id[record.id]
            for column, new_value in entity_new_data.items():
                if column in record.columns():
                    old_value = record[column]
                    if old_value != new_value:
                        record[column] = new_value
                        entity_result[column] = record[column]
            if len(entity_result)>2:
                result.append(entity_result)
    if result:
        commit()
    entity_data = util.cleanup_entities([record.extract() for record in records])
    return util.prepare_results(entity_data,
                                extra_data={'changes': result, 'success': True})


def update_computer(hostname, column, value):
    """
    qapi/qclock is allowed to modiify Computer records. We just have out own function for that for the time being"""
    ""
    from qshot.sql.model import Computer
    puters = Computer.find(Computer.code==hostname)
    if not puters:
        puter = Computer(code=hostname, name=hostname)
        puter.add_to_session()
    else:
        puter = puters[0]

    puter[column] = value
    puter.commit()
    return util.prepare_results(puter.extract())

