

def get_column_metadata(class_, colname):
    '''Returns dict with various info about a column.
    Adapted from http://stackoverflow.com/a/6040291/378409

    '''
    from sqlalchemy.orm import class_mapper, ColumnProperty, RelationshipProperty
    def _get_column_metadata(prop):
        name = prop.key
        m2m = False
        default = None
        nullable = None
        uselist = False
        collection = None
        proptype = type(prop)
        primaryjoin = {}
        relationship = {}
        if proptype is ColumnProperty:
            coltype = type(prop.columns[0].type).__name__
            try:
                default = prop.columns[0].default
            except AttributeError:
                default = None
            else:
                if default is not None:
                    if isinstance(default.arg, int):
                        default = default.arg
                    else:
                        default = default.arg(None)
            nullable = prop.columns[0].nullable
        elif proptype is RelationshipProperty:
            coltype = RelationshipProperty.__name__
            m2m = prop.secondary is not None
            nullable = prop.local_side[0].nullable
            uselist = prop.uselist
            #children = prop.primaryjoin.get_children(){
            primaryjoin = map(str, prop.primaryjoin.get_children())
            relationship = {
                'primaryjoin': prop.primaryjoin.get_children(),
                'backref': prop.backref,
                'back_populates': prop.backref,
                'secondary': prop.secondary
                }

            if prop.collection_class is not None:
                collection = type(prop.collection_class()).__name__
            else:
                collection = "list"
        else:
            return None
        return {'type': coltype,
                'name': str(name),
                'default':default,
                'many_to_many':m2m,
                'primaryjoin':primaryjoin,
                'nullable':nullable,
                'uselist':uselist,
                'collection':collection}

    prop = class_mapper(class_).get_property(colname)
    md = _get_column_metadata(prop)
    if md is None:
        raise ValueError("Not a column name: %r." % (colname,))
    return md

def get_table_metadata(table):
    result = {}
    for column_name in table.columns():
        result[column_name] = get_column_metadata(table, column_name)
    return result

if __name__=='__main__':
    import qshot.sql.model as m
    asset = get_table_metadata(m.Asset)
    shot = get_table_metadata(m.Shot)
    task = get_table_metadata(m.Task)
    print get_column_metadata(m.Asset, 'shots')
    c