#!/usr/bin/python
# -*- coding: utf-8-*-
# FAEN

import time
from qshot.sql import whore

SESSION_COUNT = 0

def execute(query_str, as_dict=True, scoped_session=False,
            print_query=False, print_timing=False, session=None,
            caller='', inject = None):
	#print 'EXECUTE',locals()
	if inject:
		if not isinstance(inject[0], (list,tuple)):
			raise TypeError('inject must be a list of lists')
	tm = time.time()
	from qshot.sql.session import SESSION, init
	global SESSION_COUNT

	if scoped_session:
		tm = time.time()
		session = init(event_logging=False)
		SESSION_COUNT += 1
		#session.execute('show processlist')
		#print 'Init session %i:' % SESSION_COUNT, round(time.time()-tm, 4)
	else:
		# ALWAYS commit before any transaction. Otherwise, SqlAlchemy won't
		# know about changes made in the database to already loaded records
		session = SESSION
		SESSION.commit()

	result = session.execute(query_str)

	query_start = query_str.lower().strip().split(' ')[0]

	if query_start not in ('update','insert','delete'):
		if as_dict:
			data = []
			for row in result.fetchall():
				record = dict(zip(row.keys(), row.values()))
				if inject:
					for k,v in inject:
						record[k] = v
				data.append(record)
			result = data

	if print_query:
		if caller:
			print caller, round(time.time()-tm, 3), '-', query_str
		else:
			print query_str
	else:
		query_start

	if print_timing:
		print 'executed query in %s seconds; found %i records' \
		      % (round(time.time()-tm, 3), len(result))

	if scoped_session:
		session.commit()
		session.close()
		session.bind.dispose()

	return result



# Many to Many: Project/Tag
def setup_many_to_many(First, Second,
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

	doc = ('Relationship between ``%s.%s`` and ``%s.%s``'\
	        % (First.__tablename__, second_attr, second_name, first_attr))

	if prnt:
		print '''setattr({first_name}, '{second_attr}',
		    relationship({second_name},
	                     back_populates = '{first_attr}',
	                     secondary = '{secondary_table_name}',
	                     post_update = True,
	                     lazy = '{lazy_first}',
	                     doc = '{doc}'))'''.format(**locals())

	setattr(First, second_attr,
		    relationship(second_name,
		                 back_populates = first_attr,
		                 secondary = secondary_table_name,
		                 post_update = True,
		                 lazy = lazy_first,
	                     doc = doc))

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

'''
def setup_one_to_many(one, many):
	"""Set up a one to many relationship.

	For example: ::

	  setup_one_to_many(Sequence, Shot)

	...will create a ``sequence_id`` column on the Shot table. Sequence will have
	a *shots* attribute (returns list), and Shot will have a *sequence* attribute
	(returns single sequence)"""

	Sequence, Shot = one, many

	from sqlalchemy import Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	import qshot.sql.events as _events

	one_name  = Sequence.__tablename__
	many_name = Shot.__tablename__
	one_lower  = one_name.lower()
	many_lower = many_name.lower()
	one_plural  = '%ss' % one_lower
	many_plural = '%ss' % many_name.lower()

	doc = 'Many to one: ``%s.%s`` - ``%s.%s``' \
	    % (many_name, one_lower, one_name, many_plural)
	setattr(Shot, one_lower+'_id',
		    Column(one_lower+'_id', Integer,
		           ForeignKey(one_name+'.id', use_alter=True,
		                      name='%s_%s_ik'%(many_name, one_name))))
	getattr(Shot, one_lower+'_id').__doc__ = doc

	doc = 'One to many: ``%s.%s`` - ``%s.%s``' \
	    % (one_name, many_plural, many_name, one_lower)
	setattr(Shot, one_lower,
		    relationship(one_name,
		                 primaryjoin='{many_name}.{one_lower}_id=={one_name}.id'.format(**locals()),
		                 extension = _events.ChildrenAttributeExtension(),
		                 post_update=True, uselist=False , backref = many_plural))
	getattr(Shot, one_lower).__doc__ = doc
'''

def setup_one_to_many(One, Many, print_=False):
	"""Set up a one to many relationship.

	For example: ::

		setup_one_to_many(Sequence, Shot)

	is equivalent to ::

		Shot.sequence_id = Column('sequence_id', Integer,
		                          ForeignKey('Sequence.id', use_alter=True,
		                          name='Shot_Sequence'))

		Shot.sequence = relationship(Sequence,
		                             primaryjoin='Shot.sequence_id==Sequence.id',
		                             extension = _events.ChildrenAttributeExtension(),
		                             post_update = True,
		                             uselist = False,
		                             backref = 'shots'))

	This will create a foreign key column - ``sequence_id`` - on the Shot table.
	Aditionally, Sequence will have a *shots* attribute, and Shot will have a
	*sequence* attribute. These are 'virtual' attributes that do not exist on
	the tables themself - SqlAlchemy does the join queries required automatically
	when accessing shots on a Sequence or sequence on a Shot."""

	from sqlalchemy import Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	import qshot.sql.events as _events

	one_name  = One.__tablename__
	many_name = Many.__tablename__
	one_lower  = one_name.lower()
	many_lower = many_name.lower()

	if one_lower.endswith('y'):
		one_plural  = '%sies' % one_lower[:-1]
	else:
		one_plural  = '%ss' % one_lower

	if many_lower.endswith('y'):
		many_plural  = '%sies' % many_lower[:-1]
	else:
		many_plural  = '%ss' % many_lower

	x = locals()

	if print_:
		prent = "{many_name}.{one_lower}_id = Column('".format(**x)
		x['space'] = ' '*len(prent)
		prent += """{one_lower}_id', Integer,
{space}ForeignKey('{one_name}.id', use_alter=True,
{space}            name='{many_name}_{one_name}'))""".format(**x)
		print prent

	# --------------------------------------------------------------------------
	setattr(Many, one_lower+'_id',
	        Column(one_lower+'_id', Integer,
	               ForeignKey(one_name+'.id', use_alter=True,
	                          name='{many_name}_{one_name}'.format(**x))))
	# --------------------------------------------------------------------------
	if print_:
		prent = '{many_name}.{one_lower} = relationship('.format(**x)
		x['space'] = ' '*len(prent)
		prent += """{one_name},
{space}primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id',
{space}extension = _events.ChildrenAttributeExtension(),
{space}post_update = True, uselist = False,
{space}backref = '{many_plural}'))""".format(**x)
		print prent
	# --------------------------------------------------------------------------
	setattr(Many, one_lower,
	        relationship(one_name,
	                     primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id'.format(**x),
	                     extension = _events.ChildrenAttributeExtension(),
	                     post_update = True,
	                     uselist = False ,
	                     backref = many_plural,
	                     order_by = 'desc(%s.code)' % many_name)) # @3922 order_by doesnt work
	# --------------------------------------------------------------------------

	doc = 'One to many: ``%s.%s`` / ``%s.%s``' \
	    % (one_name, many_plural, many_name, one_lower)

	getattr(Many, one_lower+'_id').__doc__ = doc + ' (foreign key)'
	getattr(Many, one_lower).__doc__ = doc + ' (relationship)'
	# titfuck, anal style





##
####def Shot_Sequence(Shot, Sequence):
####	Shot.sequence_id = Column('sequence_id', Integer,
####		                      ForeignKey('Sequence.id', use_alter=True,
####		                                 name='shot_sequence_idik'))
####
####	Shot.sequence = relationship('Sequence', primaryjoin='Shot.sequence_id==Sequence.id',
####		                         extension = _events.ChildrenAttributeExtension(),
####		                         post_update=True, uselist=False , backref = 'shots')


import logging, logging.handlers
rootLogger = logging.getLogger('')

def format_query(statement, bind=None):
	"""
	http://stackoverflow.com/questions/5631078/sqlalchemy-print-the-actual-query

	Prints a nicely formatted query, with values inserted into the query statement.

	This function is quite slow, so don't use it in production code!

		>>> from qshot.sql.model import Project
		>>> query = Project.query().filter(Project.code=='big_buck_bunny')
		>>> print query
		SELECT "Project".id AS "Project_id", "Project".code AS "Project_code",  (...)
		FROM "Project"  WHERE ("Project".retired != :retired_1 OR "Project".retired IS NULL) AND "Project".code = :code_1
		...
		>>> print format_query(query)
		SELECT `Project`.id, `Project`.code, `Project`.created_by_str,  (...)
		FROM `Project`
		WHERE (`Project`.retired != 1 OR `Project`.retired IS NULL)
			AND `Project`.code = 'big_buck_bunny'


		# or simply:
		print self.query.statement.compile(compile_kwargs={"literal_binds": True})

	http://sqlformat.org/
	"""

	class SwallowStdOut(object):
		def write(self, string):
			pass
		def close(self):
			pass
		def flush(self):
			pass

	#stderr = sys.stderr
	#sys.stderr = SwallowStdOut

	#rootLogger.setLevel(logging.INFO)

	import warnings
	from sqlalchemy import exc as sa_exc
	from sqlalchemy.orm import Query

	with warnings.catch_warnings():
		a = 1
		if a:
			warnings.simplefilter("ignore", category=sa_exc.SAWarning)
		if isinstance(statement, Query):
			if bind is None:
				bind = statement.session.get_bind(
					statement._mapper_zero_or_none()
				)
			statement = statement.statement
		elif bind is None:
			bind = statement.bind

		dialect = bind.dialect
		compiler = statement._compiler(dialect)
		class LiteralCompiler(compiler.__class__):
			def visit_bindparam(
				self, bindparam, within_columns_clause=False,
				literal_binds=False, **kwargs
				):
				return super(LiteralCompiler, self).render_literal_bindparam(
					bindparam, within_columns_clause=within_columns_clause,
					literal_binds=literal_binds, **kwargs
				)

		compiler = LiteralCompiler(dialect, statement)
		text = compiler.process(statement)

##	if 'jj' in __file__:
##		rootLogger.setLevel(logging.DEBUG)
##		socketHandler = logging.handlers.SocketHandler('localhost', 9020)
##		rootLogger.addHandler(socketHandler)
##	elif 'maya' in sys.executable:
##		rootLogger.setLevel(logging.ERROR)
##	else:
##		rootLogger.setLevel(logging.INFO)
	text = text.replace(' AND ', '\n\tAND ').replace(' OR ', '\n\tOR ')
	text = text.replace(' INNER JOIN ', '\n\tINNER JOIN ').replace(' ORDER BY ', '\n\tORDER BY ')
	text = text.replace(' GROUP BY ', '\n\tGROUP BY ')

	text = text.replace('retired != 1\n\tOR', 'retired != 1 OR')
	text = text.replace("status != 'omt'\n\tOR", "status != 'omt' OR")

	lines = text.split('\n')

	bracket = False
	#prinxt '\n'.join(lines)

	for i, l in enumerate(lines):

		if '(' in l and ')' in l:
			continue

		if '(' in l:
			bracket = True
			continue

		if ')' in l:
			lines[i] = '\t'+l
			bracket = False

		if bracket:
			lines[i] = '\t'+l

	return '\n'.join(lines)


def print_query(statement, bind=None):
	"""Prints the result of ``format_query()``"""
	print format_query(statement, bind=bind)




if __name__=='__main__':
	# execute once to open first connection to db.
	# This is slower, so we don't want it to affect the numbers
	# Same session is 6 times faster on local machine
	USERS = execute('SELECT id, `code`, `name` FROM `User` ORDER BY active DESC, firstname', scoped_session=True)
	USERS = dict((u['id'], u) for u in USERS)
	name = USERS[12]['name'].decode('utf8').encode('iso-8859-1')
	name = killgremlins(USERS[12]['name'])#.encode('utf8')
	print name

	print '\n'.join([unicode(u) for u in USERS])
	print
	# test speed of 100 queries with individual sessions per query, and same session
	for scoped in(True, False):
		TM = time.time()
		for i in range(100):
			tm = time.time()
			execute('SELECT id, code, name FROM Project', scoped_session=scoped)
			#prinxt i, round(time.time()-tm, 5)
		print ('Same Session:', 'Individual Sessions:')[scoped], time.time()-TM