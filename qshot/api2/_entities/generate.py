"""
Generate setter and getter methods for each database column. These are written to
entities.py, which are then iherited by the Entity classes. We could of course achieve
the same result with som magic factory stuff, but writigthe methods to a file has the
advantage of giving us syntax completion out of the box.
"""

if __name__ == '__main__':
    import os, sys, imp
    _here = os.path.dirname(__file__)
    if _here == '': _here = os.getcwd()
    _x = os.path.dirname(_here)
    while os.path.basename(_x) != 'qshot':
        _x = os.path.dirname(_x)
    imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot.lib.helpers import str_plural
from qshot.sql.schema import SCHEMA
try:
    from . import templates
except:
    import templates as tpl

def entity_classes(entity_type):
    # baseclasses - What will the generated class inherit from
    baseclasses_entitylist = ['EntityList']
    baseclasses_entity = ['Entity']

    if 'tasks' in SCHEMA[entity_type].keys():
        # Add mixin classes. We probably won't need these for long
        baseclasses_entitylist.append('_TaskMixin')
        baseclasses_entity.append('_TaskMixin')

    CLASS_ENTITYLIST = [tpl.CLASS_ENTITYLIST.format(
                                    entity_type = entity_type,
                                    baseclasses = ', '.join(baseclasses_entitylist))]
    CLASS_ENTITY = [tpl.CLASS_ENTITY.format(
                                    entity_type = entity_type,
                                    baseclasses = ', '.join(baseclasses_entity))]

    del baseclasses_entity, baseclasses_entitylist

    for col in sorted(SCHEMA[entity_type]):
        if ((entity_type=='Shot' and col in ('parent','children'))
            or col in ('_thumbnail-XXXXX','_thumbnail2')):
            continue
        schema = SCHEMA[entity_type][col]

        if schema['type'] == 'RelationshipProperty':
            entlist_method, entity_method = _get_relational_methods(schema, entity_type, col)
            if entlist_method:
                CLASS_ENTITYLIST.append(entlist_method)
            if entity_method:
                CLASS_ENTITY.append(entity_method)
        else:
            # None-relational column (id, code, etc)
            CLASS_ENTITY.append(tpl.METHOD.format(entity_type=entity_type, # used for debug
                                                  colname=col))

    return ['\n'.join(CLASS_ENTITYLIST),
            '\n'.join(CLASS_ENTITY)]

def _get_relational_methods(schema, entity_type, col):
    if schema['relationship_type'] == 'm2o':
        entitylist_method, entity_method = m2o_column(entity_type, col)

    elif schema['relationship_type'] == 'o2m':
        entitylist_method, entity_method = o2m_column(entity_type, col)

    elif schema['relationship_type'] == 'm2m':
        entitylist_method, entity_method = m2m_column(entity_type, col)

    elif schema['relationship_type'] == 'o2o':
        # damnit - not implemented
        ##play_item playlist version cut cutlist _thumbnail_data audio_file etc
        #entitylist_method, entity_method = None, None
        knug = '\n    # NOTIMPLEMENTED {entity_type}.{col} - o2o'.format(**locals())
        return (knug + ' entitylist_method -------------------------------------------',
                knug + ' entity_method -------------------------------------------')

    elif schema['relationship_type'] == 'one_sided':
        entitylist_method, entity_method = one_sided_column(entity_type, col)
    return entitylist_method, entity_method


def m2o_column(entity_type, col):
    schema = SCHEMA[entity_type][col]
    pr_join = schema['relationship']['primaryjoin']
    assert pr_join[0][0] == entity_type
    if pr_join[1][0] != col.capitalize():
        print('m2o name mismatch: %s %s' % (pr_join[1], col.capitalize()))

    comment, doc = _generate_doc(entity_type, col, schema)
    args = {
        'colname':         col,
        'colname-plural':  str_plural(col),
        'link_type':       pr_join[1][0],
        'relation_column': pr_join[0][1],
        'doc':             doc,
        'entity_type':    entity_type
    }
    entitylist_method = tpl.METHOD_ENTITYLIST_M2O.format(**args)
    entity_method = tpl.METHOD_ENTITY_M2O.format(Colname = col.capitalize(), **args)
    return entitylist_method, entity_method


def one_sided_column(entity_type, col): # almost same as m2o_column
    schema = SCHEMA[entity_type][col]

    import qshot.sql.model as m
    attr = getattr(m.TABLES[entity_type], col) # sqlalchemy.orm.attributes.InstrumentedAttribute
    prop = attr.property
    local_remote_pairs = prop.local_remote_pairs
    assert len(local_remote_pairs)==1 and len(local_remote_pairs[0])==2
    local_column = prop.local_remote_pairs[0][0]
    remote_column = prop.local_remote_pairs[0][1]

    #pr_join = schema['relationship']['primaryjoin']
    #assert pr_join[0][0] == entity_type
    #if pr_join[1][0] != col.capitalize():
    #    print('m2o name mismatch: %s %s' % (pr_join[1], col.capitalize()))

    comment, doc = _generate_doc(entity_type, col, schema)
    args = {
        'colname':         col,
        'colname-plural':  col if col.endswith('_by') else str_plural(col),
        'remote_table':    remote_column.table.name,
        'remote_column':   remote_column.name,
        'doc':             doc,
        'entity_type':    entity_type
    }
    entity_method = tpl.METHOD_ENTITY_ONE_SIDED.format(Colname = col.capitalize(), **args)
    return '', entity_method

def o2m_column(entity_type, col):
    schema = SCHEMA[entity_type][col]
    rel = schema['relationship']
    schema['relationship']['primaryjoin']
    pr_join = schema['relationship']['primaryjoin']
    comment, doc = _generate_doc(entity_type, col, schema)
    args = {'colname':           col,
            'Colname':           col.capitalize(),
            'child_type':        pr_join[1][0],
            'relation_column':   pr_join[1][1],
            'backref_attribute': schema['relationship']['back_populates'],
            'backref_attr_on_parent': col,
            'entity_type':       entity_type,
            'doc': doc
            }

    entitylist_method = tpl.METHOD_ENTITYLIST_O2M.format(**args)
    entity_method = tpl.METHOD_ENTITY_O2M.format(**args)
    return entitylist_method, entity_method

def m2m_column(entity_type, col):
    schema = SCHEMA[entity_type][col]
    rel = schema['relationship']

    schema['relationship']['primaryjoin']
    if 'primaryjoin2' not in schema['relationship']:
        qshot.RAISE_HELL('No primaryjoin2: %s.%s' % (entity_type, schema['name']))
        return None,None

    pr_join2 = schema['relationship']['primaryjoin2']
    comment, doc = _generate_doc(entity_type, col, schema)
    args = {
        'colname':       col,
        'other_type':    schema['relationship']['primaryjoin2'][1][0],
        'here_backref':  schema['name'],
        'there_backref': pr_join2[1][1],
        'jointable':     schema['relationship']['secondary'],
        'entity_type':   entity_type,
        'doc':           doc
    }

    # Shitty debug-------------------------------------------------
    if args['colname'] != args['here_backref']:
        print('m2m mismatch 1: %s/%s' % (args['colname'], args['here_backref']))
    if (args['colname'] != args['other_type'].lower()+'s'
        and args['other_type'].lower()+'s' not in ('projectfiles','publishevents')):
        print('m2m mismatch 2: %s/%s' % (args['colname'], args['other_type'].lower()+'s'))
    # -------------------------------------------------------------

    entitylist_method = tpl.METHOD_ENTITYLIST_M2M.format(**args)
    entity_method = tpl.METHOD_ENTITY_M2M.format(**args)
    return entitylist_method, entity_method

def _generate_doc(entity_type, col, schema):
    if 'primaryjoin2' in schema['relationship']: # m2m
        other_side = schema['relationship']['primaryjoin2'][1][0]
        ##direction = '<-->'
    else:
        other_side = schema['relationship']['primaryjoin'][1][0]
        ## if schema['relationship_type'] == 'm2o':
        ##     direction = '-->'
        ## elif schema['relationship_type'] == 'o2m':
        ##     direction = '<--'
        ## else:
        ##     direction = 'NISSEBOLLE'

    if schema['relationship']['back_populates']:
        comment = '{entity_type}.{col} / {other_side}.{schema[relationship][back_populates]}'
    else:
        comment = '{entity_type}.{col} (no backref)'
    if (entity_type, col) == ('Note', 'slates'):
        qshot._BREAKPOINT

    if schema['relationship_type']=='m2m':
        docstr = """
        {comment_str}

        * Relationship Type: {schema[relationship_type]}
        * Secondary table:   {secondary}
        """
        secondary = schema['relationship']['secondary']
    else:
        docstr = """
        {comment_str}

        * Relationship Type: {schema[relationship_type]}
        * Primary Join:      {primaryjoin_str}
        * Back Populates:    {schema[relationship][back_populates]}
        """
        secondary = ''

    return comment, docstr.format(
        comment_str = comment.format(**locals()),
        primaryjoin_str = (
            '{x[0][0]}.{x[0][1]} / {x[1][0]}.{x[1][1]} '
            .format(x=schema['relationship']['primaryjoin'])
        ), **locals()
    )

def main():
    classlist = []
    _all = ["'GalleryList', 'GalleryEntity'"]
    for entity_type in sorted(SCHEMA):
        classlist.append("    '{0}': [{0}List, {0}Entity],".format(entity_type))
        _all.append("'{0}List', '{0}Entity'".format(entity_type))

    TEXT = [tpl.HEADER.format(all=', '.join(_all))]

    for entity_type in sorted(SCHEMA):
        CLASS_ENTITYLIST, CLASS_ENTITY = entity_classes(entity_type)
        TEXT.append(CLASS_ENTITYLIST)
        TEXT.append(CLASS_ENTITY)

    TEXT.append(tpl.FOOTER.format(classlist = '\n'.join(classlist)))

    with open(qshot.ROOT + '/api/_entities/entities.py', 'w') as f:
        f.write('\n'.join(TEXT))

if __name__=='__main__':
    main()