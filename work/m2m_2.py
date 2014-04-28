def setup_many_to_many2(First, Second,
                        first_attr='', second_attr='',
                        secondary_table_name='',
                        join_table = None,
                        lazy='subquery', lazy_first='', lazy_second='',
                        prnt=False):
	"""Set up a many to many relationship. ::

	    >>> from qshot.model import Shot, Asset
		>>> setup_many_to_many(Shot, Asset, lazy='select')
		Table('x_Shot_Asset',
			  MetaData(bind=None),
			  Column('Shot_id', Integer(), ForeignKey('Shot.id'), table=<x_Shot_Asset>),
			  Column('Asset_id', Integer(), ForeignKey('Asset.id'), table=<x_Shot_Asset>),
			  schema=None)
		"""

	from sqlalchemy import Table, Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	from qshot.sql.base import DeclarativeBase
	import qshot.sql.events as events

	# todo: first_attr/second_attr arguments are confusing. second_att is set on
	# first table and vice versa

	first_name  = First.__tablename__
	second_name = Second.__tablename__

	first_plural  = '%ss' % first_name.lower()
	second_plural = '%ss' % second_name.lower()
	first_attr  = first_attr  or first_plural
	second_attr = second_attr or second_plural

	# lazy_first/lazy_second not tested yet!
	lazy_first = lazy_first or lazy
	lazy_second = lazy_second or lazy

	if second_plural=='medias':
		second_plural = 'media'

	secondary_table_name = secondary_table_name or 'x_%s_%s' % (first_name, second_name)

	if prnt:
		print '''setattr({First}, {second_attr},
	relationship({second_name},
	             back_populates = {first_attr},
	             secondary = {secondary_table_name},
	             post_update = True,
	             lazy = {lazy_first}))'''.format(**locals())

	doc = ('Relationship between ``%s.%s`` and ``%s.%s``'\
	       % (First.__tablename__, second_attr, second_name, first_attr))
	setattr(First, second_attr,
	        relationship(second_name,
	                     back_populates = first_attr,
	                     secondary = secondary_table_name,
	                     post_update = True,
	                     lazy = lazy_first,
	                     doc = doc))
	#getattr(First, second_attr).HELP = \
	#    ('Many to many relationship between %s.%s and %s.%s'\
	#    % (First.__tablename__, second_attr, second_name, first_attr))


	if prnt:
		print '''setattr({Second}, {first_attr},
	relationship({second_name},
	             back_populates = {second_attr},
	             extension = events.AttributeExtension_ManyToMany(),
	             secondary = {secondary_table_name},
	             lazy = {lazy_second}))'''.format(**locals())

	doc = ('Relationship between ``%s.%s`` and ``%s.%s``'\
	       % (Second.__tablename__, first_attr, first_name, second_attr))
	setattr(Second, first_attr,
	        relationship(first_name,
	                     back_populates = second_attr,
	                     extension = events.AttributeExtension_ManyToMany(),
	                     secondary = secondary_table_name,
	                     lazy = lazy_second,
	                     doc = doc))
	if join_table:
		return join_table
	else:
		return Table(secondary_table_name, DeclarativeBase.metadata,
		             Column(whore(first_name)+"_id", Integer, ForeignKey(first_name+".id")),
		             Column(whore(second_name)+"_id", Integer, ForeignKey(second_name+".id"))
		             )