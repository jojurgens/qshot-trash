

def get_column_metadata(class_, colname, detailed=True):
	'''Returns dict with various info about a column.
	Adapted from http://stackoverflow.com/a/6040291/378409 ::

	    >>> get_column_metadata(m.Asset, 'code', False)
	    {'name': 'code', 'type': 'String'}
	    ...
	    >>> get_column_metadata(m.Asset, 'code')
	    {'collection': None,
	     'default': None,
	     'many_to_many': False,
	     'name': 'code',
	     'nullable': True,
	     'primaryjoin': {},
	     'type': 'String',
	     'uselist': False}
	    ...
	    >>> get_column_metadata(m.Asset, 'shots', False)
	    {'name': 'shots',
	     'primaryjoin': ['Asset.id', 'x_Shot_Asset.Asset_id'],
	     'type': 'many_to_many'}
	    ...
	    >>> get_column_metadata(m.Asset, 'project', False)
	    {'name': 'project',
	     'primaryjoin': ['Asset.project_id', 'Project.id'],
	     'type': 'one_to_many'}

	'''
	from sqlalchemy.orm import class_mapper, ColumnProperty, RelationshipProperty
	def _get_column_metadata(class_, colname):
		prop = class_mapper(class_).get_property(colname)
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
			default = prop.columns[0].default # this failed for a while. Then it didnt
			"""try:
				default = prop.columns[0].default
			except AttributeError:
				default = None
			else:
				if default is not None:
					if isinstance(default.arg, int):
						default = default.arg
					else:
						default = default.arg(None)
			"""
			nullable = prop.columns[0].nullable
		elif proptype is RelationshipProperty:
			coltype = RelationshipProperty.__name__
			m2m = prop.secondary is not None

			"""
			Appearently RelationshipProperty.local_side changed to local_columns
			somwhere between sqlalchemy 0.7 and 0.9 (no idea about 0.8).
			We expect to get
			   OrderedSet([Column('id', Integer(), table=<Asset>, primary_key=True, nullable=False),
			               Column('id', Integer(), table=<Sequence>, primary_key=True, nullable=False)])
			"""
			try:
				nullable = prop.local_side[0].nullable
			except:
				# not sure we're getting the right one here, or if we even need it
				nullable = list(prop.local_columns)[0].nullable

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
		#if coltype=='RelationshipProperty
		if detailed:
			return {'type': coltype,
			        'name': str(name),
			        'default':default,
			        'many_to_many':m2m,
			        'primaryjoin':primaryjoin,
			        'doc':prop.__doc__,
			        'nullable':nullable,
			        'uselist':uselist,
			        'collection':collection}
		else:
			data = {'type': coltype,
			        'name': str(name)}
			if coltype=='RelationshipProperty':
				data['type'] = ['one_to_many','many_to_many'][m2m]
				data['primaryjoin'] = primaryjoin
			return data

	#prop = class_mapper(class_).get_property(colname)
	md = _get_column_metadata(class_, colname)
	if md is None:
		raise ValueError("Not a column name: %r." % (colname,))
	return md

def get_table_metadata(table, detailed=True):
	result = {}
	for column_name in table.columns():
		result[column_name] = get_column_metadata(table, column_name)
	return result


from sqlalchemy import inspect
import qshot.sql.model as m
mapper = inspect(m.Shot)

"""
# attrs - a namespace of all mapped attributes. The attributes themselves are
# instances of MapperProperty, which contain additional attributes that can
# lead to the mapped SQL expression or column, if applicable.
attrs = mapper.attrs

# column_attrs - the mapped attribute namespace limited to column and SQL
# expression attributes. You might want to use Mapper.columns to get at the
# Column objects directly.
column_attrs = mapper.column_attrs

# relationships - namespace of all RelationshipProperty attributes.
relationships = mapper.relationships

# relationships - namespace of all RelationshipProperty attributes.
relationships = mapper.relationships

# all_orm_descriptors - namespace of all mapped attributes, plus user-defined
# attributes defined using systems such as hybrid_property, AssociationProxy
# and others.
all_orm_descriptors = mapper.all_orm_descriptors

# columns - A namespace of Column objects and other named SQL expressions
# associated with the mapping.
columns = mapper.all_orm_descriptors

# mapped_table - The Table or other selectable to which this mapper is mapped.
mapped_table = mapper.mapped_table

# local_table - The Table that is "local" to this mapper; this differs
# from Mapper.mapped_table in the case of a mapper mapped using inheritance
# to a composed selectable.
local_table = mapper.local_table
"""

if __name__=='__main__':
	import qshot.sql.model as m
	asset = get_table_metadata(m.Asset)
	shot = get_table_metadata(m.Shot)
	task = get_table_metadata(m.Task)
	import pprint
	print pprint.pformat(get_column_metadata(m.Asset, 'code'))
	print pprint.pformat(get_column_metadata(m.Asset, 'code', True))
	print pprint.pformat(get_column_metadata(m.Asset, 'shots'))
	print pprint.pformat(get_column_metadata(m.Asset, 'project'))
	c

