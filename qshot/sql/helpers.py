# -*- coding: utf-8-*-
__all__ = ['execute', 'replace_sessions', 'format_query', 'print_query',
           'setup_one_to_many', 'setup_many_to_many', 'equals_or_in']

import time, sys, os
import qshot
from qshot.lib.debug import typecheck
from qshot.sql import capitalize
from qshot.sql import TABLES_JOIN

import qshot.loggers2 as loggers
log = loggers.getLogger('qshot.api.sql.helpers')

SESSION_COUNT = 0


def execute(query_str,
            as_dict=True,
            scoped_session=False,
            print_query=False,  print_timing=False,
            session=None,
            caller='',
            inject = None,
            precommit = qshot.C.precommit):
	log.info(query_str)
	from qshot.sql.session import SESSION, init

	typecheck(query_str, basestring)
	typecheck(as_dict, bool)
	typecheck(scoped_session, bool)
	typecheck(print_query, bool)
	typecheck(print_timing, bool)
	typecheck(caller, bool)
	typecheck(precommit, bool)

	if inject:
		if not isinstance(inject[0], (list,tuple)):
			raise TypeError('inject must be a list of lists')

	if precommit and (scoped_session or session):
		raise qshot.ArgumentError('Cannot use precommit with pre-existing or scoped session')
	if scoped_session and session:
		raise qshot.ArgumentError('Cannot use pre-existing session and scoped session simultaneously')
	# -------------------------------------------------------------------------

	tm = time.time()
	global SESSION_COUNT
	if session and precommit:
		raise exception('session and precommit')

	if scoped_session:
		tm = time.time()
		session = init(event_logging=False)
		SESSION_COUNT += 1
		##session.execute('show processlist')
		##print 'Init session %i:' % SESSION_COUNT, round(time.time()-tm, 4)
	elif not session:
		session = SESSION
		if precommit is not False:
			# It's usually a good idea to commit before any transaction (unless
			# you're certain you don't want to). Otherwise, SqlAlchemy won't know
			# about changes made in the database to already loaded records
			try:
				session.commit()
			except Exception as err:
				print repr(err)
				if scoped_session:
					raise type(err), err, sys.exc_info()[2]
				else:
					session = replace_sessions('sqh.execute',err)

	result = session.execute(query_str)
##	except Exception as err:
##		print repr(err)
##		if not scoped_session:
##			session = reconnect_session(#)
##			result = session.execute(query_str)
##		else:
##			raise type(err), err, sys.exc_info()[2]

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

def replace_sessions(caller='', print_=True, exception=None):
	log.warn("Replace SQL session (caller='%s')")
	if os.getenv('QSHOT_SQLITE'):
		return
	tm = time.time()
	import session
	from base import Base
	import events
	if print_:
		print 'Replacing old sessions: %s' % session.SESSION
##	try:
	# Remove all object instances from session and close it.
	# `expunge_all()` supposedly deletes all objects, but some batch scripts
	# are still leaking memory like crazy
	for sess in [session.SESSION, session.EVENTLOG_SESSION]:
		sess.expunge_all()
		sess.close_all()

##	except Exception as err:
##		# hmm, so closing the session may fail as well?
##		try:
##			# Try one more time - don't know if theres any point
##			for sess in [session.SESSION, session.EVENTLOG_SESSION]:
##				sess.expunge_all()
##				sess.close_all()
##		except Exception as err:
##			import socket
##			if socket.gethostname().lower() in ('stasjon70','joju'):
##				# Don't bother if this is Jo's machines
##				pass
##			else:
##				errorlogger = qshot.get_rollbar()
##				errorlogger.report_message('sql close sessions error: %s' % repr(err),
##					                       'warning',
##					                       extra_data = qshot.get_environment())

	# Reload session, in order to reset global variables
	SHOW_DIALOG_HACK = getattr(session.SESSION, 'SHOW_DIALOG_HACK', None)
	reload(session)

	if Base._SESSION:
		Base._SESSION[0] = session.SESSION
	else:
		Base._SESSION = [session.SESSION]
	events.EventLog._SESSION = session.EVENTLOG_SESSION

	if SHOW_DIALOG_HACK:
		# Stupid hack used when testing this from the Qshot debug menu
		# Might wanna show this dialog to everyone? Or do we show something less
		# developer'y already?
		SHOW_DIALOG_HACK(('Lost connection to the database, so had to reconnect.'
		                  ' If you were in the middle of saving something, your'
		                  ' data may have been lost.'
		                  '<br><br><font color=grey>New session: %s<br>%s<br>%s</font>')
		                 % (round(time.time()-tm, 3),
		                    str(session.SESSION).replace('<','').replace('>',''),
		                    str(session.EVENTLOG_SESSION).replace('<','').replace('>','')))
	if print_:
		print 'New session: %s - %s, %s' % (round(time.time()-tm, 3),
	                                        session.SESSION, session.EVENTLOG_SESSION)

	return session.SESSION


def setup_many_to_many(First, Second,
                       first_attr='', second_attr='',
                       secondary_table_name='',
                       join_table = None,
                       lazy='subquery', lazy_first='', lazy_second='',
                       print_=False):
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
	##import qshot.sql.events as events

	# todo: first_attr/second_attr arguments are confusing. second_attr is set on
	# first table and vice versa

	x = {}
	##x['first_name']    = First if isinstance(First, str) else First.__tablename__
	##x['second_name']   = Second if isinstance(First, str) else Second.__tablename__
	x['first_name']    = First.__tablename__
	x['second_name']   = Second.__tablename__
	x['first_plural']  = '%ss' % x['first_name'].lower()
	x['second_plural'] = '%ss' % x['second_name'].lower()
	x['first_attr']    = first_attr  or x['first_plural']
	x['second_attr']   = second_attr or x['second_plural']

	# lazy_first/lazy_second not tested yet!
	lazy_first = lazy_first or lazy
	lazy_second = lazy_second or lazy

	if x['second_plural']=='medias':
		x['second_plural'] = 'media'

	secondary_table_name = secondary_table_name or 'x_%s_%s' % (x['first_name'], x['second_name'])

	doc = ('Relationship between ``{first_name}.{second_attr}``'
	       'and ``{second_name}.{first_attr}``').format(**x)

	if print_:
		x.update({'secondary_table_name':secondary_table_name, 'lazy':lazy_first})
		print ('-'*80),('\n#setup_many_to_many: {first_name}.{second_attr} > '
		                '{second_name}.{first_attr}').format(**x)
		print '''setattr({first_name}, '{second_attr}',
		relationship({second_name},
		             back_populates = '{first_attr}',
		             secondary = '{secondary_table_name}',
		             post_update = True,
		             lazy = '{lazy}'))'''.format(**x)

	setattr(First, x['second_attr'],
		    relationship(x['second_name'],
		                 back_populates = x['first_attr'],
		                 secondary = secondary_table_name,
		                 post_update = True,
		                 lazy = lazy_first,
	                     doc = doc))

	if print_:
		x.update({'Second':Second, 'secondary_table_name':secondary_table_name,
		          'lazy_second':lazy_second})
		print '''setattr({second_name}, {first_attr},
		relationship({second_name},
		             back_populates = {second_attr},
		             extension = events.AttributeExtension_ManyToMany(),
		             secondary = {secondary_table_name},
		             lazy = {lazy_second}))'''.format(**x)

	doc = ('Relationship between ``{second_name}.{first_attr}``'
	       'and ``{first_name}.{second_attr}``').format(**x)

	setattr(Second, x['first_attr'],
		    relationship(x['first_name'],
		                 back_populates = x['second_attr'],
		                 #extension = events.AttributeExtension_ManyToMany(),
		                 secondary = secondary_table_name,
		                 lazy = lazy_second,
	                     doc = doc))
	if not join_table:
		join_table = Table(secondary_table_name, DeclarativeBase.metadata,
		                   Column(capitalize(x['first_name'])+"_id", Integer, ForeignKey(x['first_name']+".id")),
		                   Column(capitalize(x['second_name'])+"_id", Integer, ForeignKey(x['second_name']+".id")))

	TABLES_JOIN[(x['first_name'], x['second_name'])] = join_table
	TABLES_JOIN[(x['second_name'], x['first_name'])] = join_table
	return join_table


def setup_one_to_many(One, Many, print_=False, backref='', one_attr='', many_attr='', **kwargs):
	"""
	Set up a one to many relationship.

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
	when accessing shots on a Sequence or sequence on a Shot.
	"""
	# todo: Check import sqlalchemy.util.langhelpers.public_factory
	# c:\Python27\Lib\site-packages\sqlalchemy\util\langhelpers.py

	# C:\qvisten_pipeline\python\py27-x64\sqlalchemy\orm\relationships.py

	# Inverstigate these arguments:

	# ForeignKey - use_alter
	# http://docs.sqlalchemy.org/en/latest/core/constraints.html#sqlalchemy.schema.ForeignKeyConstraint.params.use_alter
	# Changed in version 1.0.0: Automatic resolution of foreign key cycles has been added, removing the need to use the ForeignKeyConstraint.use_alter in typical use cases.

	from sqlalchemy import Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship
	##import qshot.sql.events as _events

	x = {}
	x['one_name']   = One.__tablename__
	x['many_name']  = Many.__tablename__
	x['one_lower']  = one_attr  or x['one_name'].lower()
	x['many_lower'] = many_attr or x['many_name'].lower()

	if x['one_lower'].endswith('y'):
		x['one_plural']  = '%sies' % x['one_lower'][:-1]
	elif x['one_lower'].endswith('s'):
		x['one_plural']  = x['one_lower']
	else:
		x['one_plural']  = '%ss' % x['one_lower']

	#if not many_attr:
	if x['many_lower'].endswith('y'):
		x['many_plural']  = '%sies' % x['many_lower'][:-1]
	elif x['many_lower'].endswith('s'):
		x['many_plural']  = x['many_lower']
	else:
		x['many_plural']  = '%ss' % x['many_lower']
	if backref:
		x['many_plural']  = backref

	# $787844
	"""
	Strange bug with Config.project - trying to change the below to what works

	if print_:
		prent = "{many_name}.{one_lower}_id = Column('".format(**x)
		x['space'] = ' '*len(prent)
		prent += ("{one_lower}_id', Integer,"
		          "\n{space}ForeignKey('{one_name}.id'))").format(**x)
		print ('-'*80),'\n#setup_one_to_many\n',prent

	# --------------------------------------------------------------------------
	setattr(Many, x['one_lower']+'_id',
	        Column(x['one_lower']+'_id', Integer,
	               ForeignKey(x['one_name']+'.id')))
	# --------------------------------------------------------------------------
	if print_:
		prent = '{many_name}.{one_lower} = relationship('.format(**x)
		x['space'] = ' '*len(prent)
		prent += ("{one_name},"
		          "\n{space}primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id',"
		          #"\n{space}extension = _events.ChildrenAttributeExtension(),"
		          #"\n{space}post_update = True, uselist = False,"
		          "\n{space}backref = '{many_plural}'))").format(**x)
		print prent
	# --------------------------------------------------------------------------
	# TODO: Should we infact use post_update here? The default is False. Will it affect events?
	# TODO: What's the deal with ChildrenAttributeExtension?
	setattr(Many, x['one_lower'],
	        relationship(x['one_name'],
	                     primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id'.format(**x),
	                     #extension = _events.ChildrenAttributeExtension(),
	                     backref = x['many_plural'])) # @3922 order_by doesnt work
	# --------------------------------------------------------------------------
	"""
	if print_:
		prent = "{many_name}.{one_lower}_id = Column('".format(**x)
		x['space'] = ' '*len(prent)
		prent += ("{one_lower}_id', Integer,"
		          "\n{space}ForeignKey('{one_name}.id', use_alter=True,"
		          "\n{space}            name='{many_name}_{one_name}'))").format(**x)
		print ('-'*80),'\n#setup_one_to_many\n',prent

	# --------------------------------------------------------------------------
	setattr(Many, x['one_lower']+'_id',
	        Column(x['one_lower']+'_id', Integer,
	               ForeignKey(x['one_name']+'.id', use_alter=True,
	                          name='{many_name}_{one_name}'.format(**x))))
	# --------------------------------------------------------------------------
	if print_:
		prent = '{many_name}.{one_lower} = relationship('.format(**x)
		x['space'] = ' '*len(prent)
		prent += ("{one_name},"
		          "\n{space}primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id',"
		          "\n{space}extension = _events.ChildrenAttributeExtension(),"
		          "\n{space}post_update = True, uselist = False,"
		          "\n{space}backref = '{many_plural}'))").format(**x)
		print prent
	# --------------------------------------------------------------------------
	# TODO: Should we infact use post_update here? The default is False. Will it affect events?
	# TODO: What's the deal with ChildrenAttributeExtension?
	setattr(Many, x['one_lower'],
	        relationship(x['one_name'],
	                     primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id'.format(**x),
	                     #extension = _events.ChildrenAttributeExtension(),
	                     post_update = True,
	                     uselist = False ,
	                     backref = x['many_plural'],
	                     order_by = 'desc(%s.code)' % x['many_name'])) # @3922 order_by doesnt work
	# --------------------------------------------------------------------------

	doc = 'One to many: ``%s.%s`` / ``%s.%s``' \
	    % (x['one_name'], x['many_plural'], x['many_name'], x['one_lower'])

	getattr(Many, x['one_lower']+'_id').__doc__ = doc + ' (foreign key)'
	getattr(Many, x['one_lower']).__doc__ = doc + ' (relationship)'


def format_query(statement, bind=None, pretty=True):
	"""
	http://stackoverflow.com/questions/5631078/sqlalchemy-print-the-actual-query

	Prints a nicely formatted query, with values inserted into the query statement.

	This function is quite slow, so don't use it in production code!

		>>> from qshot.sql.model import Project
		>>> query = Project.query().filter(Project.code=='big_buck_bunny')
		>>> print query
		SELECT "Project".id AS "Project_id", "Project".code AS "Project_code",  (...)
		FROM "Project"  WHERE "Project".retired != :retired_1 AND "Project".code = :code_1
		...
		>>> print format_query(query)
		SELECT `Project`.id, `Project`.code, `Project`.created_by_str,  (...)
		FROM `Project`
		WHERE `Project`.retired = 0
			AND `Project`.code = 'big_buck_bunny'
		# or simply:
		print self.query.statement.compile(compile_kwargs={"literal_binds": True})

	http://sqlformat.org/
	"""

##	class SwallowStdOut(object):
##		def write(self, string):
##			pass
##		def close(self):
##			pass
##		def flush(self):
##			pass
##
##	#stderr = sys.stderr
##	#sys.stderr = SwallowStdOut
##
##	#rootLogger.setLevel(logging.INFO)

	import warnings
	from sqlalchemy import exc as sa_exc
	from sqlalchemy.orm import Query

	with warnings.catch_warnings():
		a = 1
		if a:
			warnings.simplefilter("ignore", category=sa_exc.SAWarning)
		if isinstance(statement, Query):
			if bind is None:
				try:
					bind = statement.session.get_bind(
						statement._mapper_zero_or_none()
					)
				except AttributeError:
					def _mapper_zero_or_none(slef):
						# `_mapper_zero_or_none` was removed from slalchemy
						# at some point after v 0.9.8
						if slef._primary_entity:
							return slef._primary_entity.mapper
						else:
							return None
					bind = statement.session.get_bind(
						_mapper_zero_or_none(statement)
					)
			statement = statement.statement
		elif bind is None:
			bind = statement.bind

		dialect = bind.dialect
		compiler = statement._compiler(dialect)
		class LiteralCompiler(compiler.__class__):
			def visit_bindparam(self, bindparam, within_columns_clause=False,
			                    literal_binds=False, **kwargs):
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

	if 'SQLite' in str(dialect):
		import model as m
		for tablename in m.TABLES.keys():
			# This is such a hack
			text = text.replace('"%s".'%tablename, '`%s`.'%tablename)
		text = text.replace('"Asset"', 'Asset')
		text = text.replace('"Asset"', 'Asset')
	elif pretty:
		text = text.replace(' AND ', '\n\tAND ').replace(' OR ', '\n\tOR ')\
		           .replace(' INNER JOIN ', '\n\tINNER JOIN ')\
		           .replace(' LEFT OUTER JOIN ', '\n\tLEFT OUTER JOIN ')\
		           .replace(' ORDER BY ', '\n\tORDER BY ')\
		           .replace(' GROUP BY ', '\n\tGROUP BY ')

		#text = text.replace('retired = 0\n\tOR', 'retired = 0 OR')
		#text = text.replace("status != 'omt'\n\tOR", "status != 'omt' OR")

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
	text = text.replace('"','') # hahahah - make me puke, mama
	return text


def print_query(statement, bind=None):
	"""Prints the result of ``format_query()``"""
	print format_query(statement, bind=bind)


def equals_or_in(entity_type, key, value, joinedload, extract):
	import qshot.sql.model as m
	table = m.TABLES[entity_type]
	attr = getattr(table, key)

	if isinstance(value, (int,long)):
		records = table.find(attr==value, joinedload=joinedload)
	elif len(value)==1:
		records = table.find(attr==value[0], joinedload=joinedload)
	else:
		records = table.find(attr.in_(value), joinedload=joinedload)

	if extract:
		return [r.extract() for r in records]
	return records


def _execute_query_with_print():
	"""
	Patch into SqlAlchemy so that all queries to the database are printed.
	There's probably a proper way to do this, but since this is only for
	testing, this kind of silly hack will do.
	"""
	if os.getenv('QSHOT_SQLITE','') == 'True':
		raise Exception('This wont work with SqLite')
	from sqlalchemy.engine.default import DefaultDialect
	_DO_EXECUTE_ORIG = DefaultDialect.do_execute
	_DO_EXECUTE_MANY_ORIG = DefaultDialect.do_executemany
	ECHO = True
	QUERIES = (None, [])['qshot-dev' in __file__]
	QUERY_CALLBACK = None

	def do_execute(self, cursor, statement, parameters, context=None):
		ignore = any([q in statement
		              for q in ('SHOW VARIABLES LIKE', 'SELECT DATABASE',
		                        'SHOW VARIABLES LIKE', 'show collation where',
		                        'SELECT CAST', 'SELECT CONNECTION_ID',
		                        'SHOW PROCESSLIST', 'INSERT INTO sessions')])
		try:
			statement_str = (statement % parameters).replace('`','')
			if ECHO and not ignore:
				print '\n', statement_str + ';'
		except:
			statement_str = 'TypeError: not all arguments converted during string formatting'

		result = cursor.execute(statement, parameters)

		if QUERY_CALLBACK is not None:
			QUERY_CALLBACK(statement_str, statement, parameters, result)

		if QUERIES is not None:
			QUERIES.append((statement_str, statement, parameters))

	# maybe dont need this?
	def do_executemany(self, cursor, statement, parameters, context=None):
		statement_str = statement % parameters

		if ECHO:
			try:
				print '\ndo_executemany', self, statement
			except:
				pass
		result = cursor.execute(statement, parameters)

		if QUERY_CALLBACK is not None:
			QUERY_CALLBACK(statement_str, statement, parameters, result)

		if QUERIES is not None:
			QUERIES.append((statement_str, statement, parameters, result))

	def __override_queries(state):
		if state:
			DefaultDialect.do_execute = do_execute
			DefaultDialect.do_executemany = do_executemany
		else:
			DefaultDialect.do_execute = _DO_EXECUTE_ORIG
			DefaultDialect.do_executemany = _DO_EXECUTE_MANY_ORIG

	__override_queries(True)


def _get_columns(table_name, columns, OLD_COLUMNS_CRAPSHIT):
	"""
	Returns a list of SqlAlchemy ``InstrumentedAttribute`` instances.
	Input can be list of column names - either in the form
	``['Table.id','Table.code']`` or just ``['id','code']`` - or a mix of the two.

	When the table name is included in the column string, the ``table_name``
	argument is simply ignored, so it is safe to get columns from different
	tables simultaneously.
	"""
	# todo: This function should perhaps be in sql.introspect, but it is total
	# shit and needs to be refactored in any case
	import model as m
	if not isinstance(columns, (list, tuple)):
		columns = [columns]
	for i,c in enumerate(columns):
		if isinstance(c, basestring):
			if 'Version.' in c and c in OLD_COLUMNS_CRAPSHIT:
				columns[i] = OLD_COLUMNS_CRAPSHIT[c]
			elif '.' in c:
				table = m.TABLES[c.split('.')[0]]
				columns[i] = getattr(table, c.split('.')[1])
			else:
				if not table_name:
					raise qshot.ArgumentError('table_name not specified')
				table = m.TABLES[table_name]
				columns[i] = getattr(table, c)
