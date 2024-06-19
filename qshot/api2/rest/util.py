import datetime as dt
import qshot
import qshot.thumbnail
from qshot.qsix import map2
import qshot.sql.model as m
from ..entitylist import EntityList, Entity

def cleanup_entities(entities):
    import qshot.api
    got_list = isinstance(entities, (list, tuple, set, EntityList))
    if not got_list:
        entities = [entities]

    entity_data = []
    for ent in entities:
        if isinstance(ent, m.Base):
            ent = ent.serialize()
        elif isinstance(ent, Entity):
            if qshot.__version__.startswith('3'):
                ent = ent.__dict__.copy()
            else:
                ent = ent.DATA.copy()
        _remove_debug_data(ent)
        try:
            extract_thumbnail(ent)
        except Exception as err:
            ent['thumbnail'] = 'error'
        data = {}
        for k, v in ent.items():
            if not k.startswith('_'):
                data[k] = v
        if 'project' in data:
            data['project'] = qshot._entity_hash(data['project'])
        entity_data.append(data)

    return entity_data if got_list else entity_data[0]

def extract_thumbnail(data, in_place=True):
    if '_thumbnail' not in data:
        return

    try:
        thumbnail = qshot.thumbnail.extract_thumbnail(data, inject=False) # type: dict
    except Exception as err:
        return str(err)

    thumb2 = {
        'thumbnail': thumbnail.get('thumbnail_path', ''),
        'filmstrip': thumbnail.get('filmstrip_path', ''),
        'thumbnail_sizes': thumbnail.get('thumbnail_sizes', []),
    }
    if thumb2['filmstrip']:
        if '%' in thumb2['filmstrip']:
            thumb2['filmstrip'] = thumb2['filmstrip'] % 320
    else:
        thumb2.pop('filmstrip')

    if thumb2['thumbnail_sizes']:
        if thumb2['thumbnail_sizes']==[(320, 320)]:
            if '%' in thumb2['thumbnail']:
                thumb2['thumbnail'] = thumb2['thumbnail'] % 320
            thumb2.pop('thumbnail_sizes')
        else:
            thumb2['thumbnail_sizes'] = map2(int, thumb2['thumbnail_sizes'].split(','))
    else:
        thumb2.pop('thumbnail_sizes')

    if in_place:
        data['thumbnail'] = thumb2
        data.pop('_thumbnail', None)
        data.pop('_thumbnail2', None)
    return thumbnail

def _remove_debug_data(data):
    if isinstance(data, dict):

        for k in (
            'hello', 'helloo', 'hellooo', 'helloooo', '_HASH', 'ID', 'DICT', '_thumbnail2',
            # more qshot3 poop:
            '_KoLuMnS', 'NAME', '_UnKn0Wn_bOogErs', '__tablename__',
            ):
            data.pop(k, None)

        for k, v in data.items():
            if isinstance(v, (list, tuple, dict)):
                _remove_debug_data(v)

    elif isinstance(data, (list, tuple)):
        for x in data:
            _remove_debug_data(x)

def prepare_results(data,
                    fetched = None,  # type: dt.datetime
                    debug = False, # type: bool
                    extra_data=None # type: dict | None
                    ):
    from qshot import database_config

    fetched = fetched or dt.datetime.now()
    if isinstance(data, dict) and 'data' in data:
        result = data.copy()
    else:
        result = {'data': data}
    _remove_debug_data(result['data'])

    result.update({
        'fetched': fetched,
        'qshot_version': qshot.__version__
        })

    if database_config().test_db:
        result['test_db'] = True

    if extra_data:
        result.update(extra_data)
    return result
