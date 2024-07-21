# MERGE MESS
from __future__ import print_function
import os, sys, time

if __name__ == '__main__':
	x = os.path.dirname(os.path.abspath(__file__))
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

from qshot.core.exceptions import SchemaError
import qshot.sql.model as m
import sqlalchemy.sql.schema
from sqlalchemy.orm import class_mapper, ColumnProperty, RelationshipProperty

DATA_TYPES = {
	'BigInteger': 'int',
	'Boolean':    'bool',
	'DECIMAL':    'float',
	'Date':       'date',
	'DateTime':   'datetime',
	'Float':      'float',
	'Integer':    'int',
	'PickleType': 'pickle',
	'String':     'str',
	'Text':       'str',
	'Unicode':    'str',
	'VARCHAR':    'str',
	'RelationshipProperty': 'RelationshipProperty'
}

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

_qs4_compatibility = True
# via attr.property.columns[0].type
# https://groups.google.com/forum/#!topic/sqlalchemy/4SPZWup1-iY
##if str(attr) != 'Shot.takes'\
##   and str(attr.property.columns[0].type) == 'DATETIME':
##	if E.__tablename__ != 'Version':
##		return _date(attr, comparison, value)

_qs4_compatibility = True

_qs4_compatibility = True

def get_column_metadata(class_, colname, detailed=True):

	""" 
    Retrieves metadata for a specified column, such as its type, default values, nullability, and relationship
    details, and packages this information into a dict. The level of detail in the returned metadata can be
    controlled by the `detailed` parameter.

    Parameters:
        class_ (Base): An SQLAlchemy model class from which to retrieve column metadata.
        colname (str): The name of the column for which metadata is requested.
        detailed (bool, optional): If True, returns detailed metadata, including relationship information and defaults.
                                   If False, returns basic metadata like name and type. Default is True.

    Returns a dict containing metadata about the column. 
	
	- 'name': The name of the column or relationship.
	- 'type': Data type of the column or the type of relationship.
	- 'nullable': Indicates if the column can have null values (True/False).
	- 'default': The default value set for the column, if any.
	- 'primaryjoin' (relationships only): Describes the SQL join condition for relationships.
	- 'uselist' (relationships only): Indicates if the relationship returns a list 
	   (True for one-to-many or many-to-many relationships).
	- 'many_to_many' (relationships only): Indicates if it is a many-to-many relationship (True/False).
	- 'relationship' (relationships only): A dict with detailed information about the relationship, such as:
		- 'other_side': The tablename of the related entity.
		- 'primaryjoin': A list describing the join condition.
		- 'backref': Name of the back-reference, if any.
		- 'back_populates': Which attribute in the related entity points back to this entity.
		- 'secondary': The secondary table involved in a many-to-many relationship.
		- 'relationship_type': Descriptive string of the relationship type ('one_to_many', 'many_to_one', etc.).
		
    Raises:
        AttributeError: If `colname` is not a valid column or attribute of `class_`.

    Examples:
        >>> get_column_metadata(User, 'email', False)
        {'name': 'email', 'type': 'String'}
        >>> get_column_metadata(User, 'email')
        {'name': 'email', 'type': 'String', 'nullable': True, 'default': None, 'primaryjoin': {}}
   
		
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

	"""
	def _get_column_metadata(class_, colname):
		mapper = class_mapper(class_)
		prop = class_mapper(class_).get_property(colname)
		name = prop.key
		m2m = False
		default = None
		nullable = None
		uselist = False
		collection = None
		proptype = type(prop)
		relationship = {}
		relationship_data = {}
		_instr = mapper.all_orm_descriptors[colname]

		if proptype is ColumnProperty:
			coltype = type(prop.columns[0].type).__name__
			default = prop.columns[0].default # this failed for a while. Then it didn't

			if default:
				default = default.arg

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
				# Not sure we're getting the right one here, or if we even need it.
				nullable = list(prop.local_columns)[0].nullable

			back_populates = str(prop.back_populates) if prop.back_populates else None
			#children = prop.primaryjoin.get_children(){
			primary_join_first, primary_join_second = \
			    _get_primary_join_both_sides(class_.__tablename__, prop)

			relationship_data = get_relationship_type(class_, name, True)
			relationship = {
				'other_side': relationship_data['other_side'].__tablename__,
				'primaryjoin': [primary_join_first, primary_join_second],
				'backref': None,
			    'uselist': prop.uselist,
				'back_populates': str(prop.back_populates) if prop.back_populates else None,
				'secondary': str(prop.secondary) if prop.secondary is not None else None
			}
			if m2m:
				relationship['primaryjoin2'] = [
					primary_join_first,
					[_instr.property.mapper.class_.__name__, back_populates]
				]
			if isinstance(prop.backref, tuple):
				relationship['backref'] = prop.backref[0]
			elif prop.backref:
				relationship['backref'] = prop.backref

			if prop.collection_class is not None:
				collection = type(prop.collection_class()).__name__
				raise Exception('collection')
			else:
				collection = "list"
		else:
			return None

		info = {'type':        coltype,
		        #'reltype':     'x',
	            'name':        str(name),
	            'default':     default,
	            #'many_to_many':m2m,
	            'relationship':relationship,

	            'doc':         prop.__doc__,
	            'nullable':    nullable,
		        'relationship_type': relationship_data.get('type'),
	            #'uselist':     uselist,

	            #'collection':  collection
		        }
		try:
			info['doc'] = prop.columns[0].doc
		except:
			info['doc'] = ''

		if coltype != 'RelationshipProperty':
			info['column_info'] = prop.columns[0].info
			try:
				info['length'] = prop.columns[0].type.length
			except:
				info['length'] = None
		else:
			info['column_info'] = None
			info['length'] = None
		# huh?
		if info.get('info'):
			raise Exception("'info' in info")
		return info

	#prop = class_mapper(class_).get_property(colname)
	md = _get_column_metadata(class_, colname)
	if md is None:
		raise ValueError("Not a column name: %r." % (colname,))
	return md

def _get_primary_join_both_sides(this_side_tablename, prop):
	primaryjoin = [x for x in prop.primaryjoin.get_children()]
	assert len(primaryjoin) == 2

	if primaryjoin[0].table.key == this_side_tablename:
		primary_join_first = [primaryjoin[0].table.key, primaryjoin[0].key]
	else:
		primary_join_first= [primaryjoin[1].table.key, primaryjoin[1].key]

	if primaryjoin[1].table.key == this_side_tablename:
		primary_join_second = [primaryjoin[0].table.key, primaryjoin[0].key]
	else:
		primary_join_second = [primaryjoin[1].table.key, primaryjoin[1].key]
	return primary_join_first, primary_join_second

def get_table_metadata(table, detailed=True):
	if isinstance(table, str):
		table = getattr(m, table)
	result = {}
	for column_name in table.columns():
		result[column_name] = get_column_metadata(table, column_name, detailed)
	return result

##def is_m2o(table, column):
##	"""Returns True if table.column is on the many side of a one to many
##	relationship. For example, testing Sequence.shots will return False,
##	while Shot.sequence is True"""
##	if not isinstance(table, basestring):
##		table = table.__tablename__
##	if not isinstance(column, basestring):
##		column = column.key
##	schema = SCHEMA[table][column]
##	table = m.TABLES[table]
##	column = getattr(table, column)
##	return schema.get('collection') and not schema.get('uselist')

def get_relationship_type(table, colname, return_all=False):
	"""
	* ``one`` - One way relationship to another table, where the other table has
	   no link back to this one. The `created_by` and `updated_by` attributes,
	   for example, have no such backref on the User table.
	* ``o2m`` (*one to many*) - given column is a parent with multiple children.
	    For example ``Project.tasks``, ``Sequence.shots``, ``Shot.versions``.
	* ``m2o`` (*many to one*) - given column is one of many children of
	    corresponding column on other side of relationship. For example ``Task.project``,
	    ``Shot.sequence``, ``Version.shot``.
	* ``m2m`` (*many to one*) - given column can be linked to many records on
	   other side, and corresponding column on other side can be linked to this
	   any many others. For example ``Asset.shots`` and ``Shot.assets``.
	"""
	from qshot.sql.model import Shot
	properties = {}
	prop = class_mapper(table).get_property(colname)
	reverse_property = list(prop._reverse_property)

	# Set `propdata`, to figure out type of relationship.
	# Most of the entries in `propdata` serve no purpose and are only
	# included for printing and unittesting. We also do a few assertions to make
	# sure we got this thing right. This is all a big hack, I admit.

	if not reverse_property and not prop.uselist:
		assert not prop.back_populates
		# no backref at all, eg `created_by
		propdata = {'type': 'one_sided',
	                'key':    colname,
	                'property': prop,
	                'other_side': prop.mapper.class_,
	                'secondary': None,
	                'reverse_class': None,
	                'reverse_class_name': None,
	                'reverse_property': None,
	                'reverse_key': None,
	                'reverse_uselist': None,
	                'reverse_secondary': None,
	                'reverse_mapper': None,
	                'reverse_back_populates': None,
	                'uselist': prop.uselist,
	                'back_populates': prop.back_populates}
	else:
		assert prop.back_populates
		reverse_property = reverse_property[0]
		assert reverse_property.back_populates==colname

		x= propdata = {'key':    colname,
	                   'property': prop,
	                   'other_side': prop.mapper.class_,
	                   'secondary': prop.secondary,
	                   'reverse_class': prop.mapper.class_,
	                   'reverse_class_name': prop.mapper.class_.__name__,
	                   'reverse_property': reverse_property,
	                   'reverse_key': reverse_property.key,
	                   'reverse_uselist': reverse_property.uselist,
	                   'reverse_secondary': reverse_property.secondary,
	                   'reverse_mapper': reverse_property.mapper,
	                   'reverse_back_populates': reverse_property.back_populates,
	                   'uselist': prop.uselist,
	                   'back_populates': prop.back_populates}

		if x['secondary'] is not None:
			assert x['uselist'] and x['reverse_uselist']
			x['type'] = 'm2m'
		elif not x['uselist'] and not x['reverse_uselist']:
			x['type'] = 'o2o'
		elif x['uselist']:
			x['type'] = 'o2m'
		else:
			x['type'] = 'm2o'


	if return_all:
		return propdata
	else:
		return propdata['type']


def is_one_to_many(table_name, attr_on_parent, raise_on_error=False):
	"""Assert that given table/column is one to many."""
	# unittest: Test_api_Entity__fetch_one_to_many.test_assert_is_one_to_many

	attr = getattr(m.TABLES[table_name], attr_on_parent, None)
	if not attr:
		if raise_on_error:
			raise SchemaError("Found no property named '%s' on table '%s'" \
			                  % (attr_on_parent, table_name))
		return False

	prop = class_mapper(m.TABLES[table_name])\
	    .get_property(attr_on_parent)

	if not isinstance(prop, RelationshipProperty):
		if raise_on_error:
			raise SchemaError(str(attr)+' is not a RelationshipProperty')
		return False

	relation_type = get_relationship_type(m.TABLES[table_name],
	                                      attr_on_parent)
	if relation_type == 'm2o':
		if raise_on_error:
			raise SchemaError(("'%s' is on the 'many' side of a"
			                   " one-to-many relationship") % (prop))
		return False
	elif relation_type == 'm2m':
		if raise_on_error:
			raise SchemaError(("'%s' is a 'many to many' relationship") % (prop))
		return False
	elif relation_type == 'one':
		# this doesn't count as an error
		#if raise_on_error:
		#	print SchemaError(("'%s' has no backref") % (prop))
		return False
	elif relation_type != 'o2m':
		if raise_on_error:
			raise SchemaError(("%s: no idea, man") % (prop))
		return False
	return True


##	for name, prp in properties.items():
##		print name, 'prp.secondary', prp.primaryjoin
##	property



def print_table(schema):
	from qshot.lib.prettytable import PrettyTable
	headers = 'name type default length info uselist collection many_to_many primaryjoin nullable'.split(' ')
	tbl = PrettyTable(headers)
	tbl.sortby = "name"
	for h in headers:
		tbl.align[h] = 'l'
	tbl.align['length'] = 'r'

	for x in schema.values():
		row = [x[k] for k in headers]
		for i, c in enumerate(row):
			if c in (None,{},False):
				row[i] = ''
			if c is True:
				row[i] = 'x'
			if c=='RelationshipProperty':
				row[i] = 'Relationship'
		tbl.add_row(row)
	print(tbl)

____RELATION_ATTRS = []
____ATTRS = []

def cleanup(data):
	for col,entry in data.items():
		____ATTRS.extend(entry.keys())
		if not entry['doc'] \
		   or any([x in entry['doc']
				   for x in ("String(256) - The entity's name",
							 'If 1, record should be considered deleted')]):
			del entry['doc']

		if entry['nullable'] is True:
			del(entry['nullable'])

		for k in ('many_to_many', 'uselist'):
			if k in entry:
				raise DeprecationWarning(k)

		if entry['relationship']:
			for k, v in entry['relationship'].copy().items():
				____RELATION_ATTRS.append(k)
				if v is None:
					del(entry['relationship'][k])
		else:
			del(entry['relationship'])
			del(entry['relationship_type'])

		if not entry['column_info']:
			del(entry['column_info'])


		for k, v in entry.copy().items():
			if v is None:
				del(entry[k])
	return data



# We dont save default data to schema.py, in order to save some space
# Restore any keys that have been removed
def restore_attrs(schema):
	for typ, columns in schema.items():
		for name, data in columns.items():
			if 'nullable' not in data:
				data['nullable'] = True

			if data['type']=='RelationshipProperty':
				for k in ['_primaryjoin', 'back_populates', 'backref', 'primaryjoin', 'secondary']:
					if k not in data['relationship']:
						data['relationship'][k] = None
			else:
				data['relationship'] = None
			for k in ['column_info', 'default', 'length']:
				if k not in data:
					data[k] = None
			#if 'default' not in data:
			#	data['default'] = None
	return schema


def qshot_schema(entity_type):
	from qshot.sql.schema import SCHEMA
	schema = SCHEMA[entity_type.capitalize()]
	for col, entry in schema.copy().items():
		if col=='_thumbnail2':
			continue
		if entry is None:
			schema.pop(col)
		if entry.get('relationship'):
			entry['relationship'].pop('primaryjoin')
			entry['relationship'].pop('_primaryjoin')
			for k, v in entry['relationship'].copy().items():
				if v is None:
					entry['relationship'].pop(k)
		return schema


# schema = {
#     'foo1': {'type': 'BigInteger'},
#     'foo2': {'type': 'Boolean'},
#     'foo3': {'type': 'DECIMAL'},
#     'foo4': {'type': 'Date'},
#     'foo5': {'type': 'DateTime'},
#     'foo6': {'type': 'Float'},
#     'foo7': {'type': 'Integer'},
#     'foo8': {'type': 'PickleType'},
#     'foo9': {'type': 'RelationshipProperty'},
#     'foo10': {'type': 'String'},
#     'foo11': {'type': 'Text'},
#     'foo12': {'type': 'Unicode'},
#     'foo13': {'type': 'VARCHAR'}
# }