# -*- coding: utf-8-*-
from __future__ import absolute_import
from qshot.qsix import basestring, reload, long, unicode

import six
import datetime as dt
import time, sys, os
import re
from sqlalchemy import text as sqtext
import sqlalchemy.sql.elements
import qshot
from qshot.lib.qdebug import typecheck
from . import SQA_X
from . import config

from qshot import loggers
_LOG = loggers.getLogger('qshot.api.sql.helpers')

def my2pg(statement):
	if qshot._POSTGRES:
		for old, new in [
			('retired=0',   'retired=false'),
			('retired = 0', 'retired = false'),
			('retired=1',   'retired=true'),
			('retired = 1', 'retired = true'),
			('Project',     '"Project"'),
			('User',        '"User"'),
			]:
			statement = statement.replace(old, new)
	return statement


class _QUERY_NAMES:
	active_projects_with_tasks = 'q::ProjectCache.get_active_projects_with_tasks'
	database_version_warning = 'database_version_warning'
	assetsidebar_stuff = 'q::_asset_sidebar__get_stuff'
	get_tags1 = 'saldkokqsodik'

def execute_query(
	    query_str,
	    params = None,
	    query_name = '',
	    as_dict = True,
	    scoped_session = False,
	    auto_replace_session = True,
	    print_query = False,
	    print_timing=False,
	    session = None,
	    caller = '',
	    inject = None,
	    inject_entity_type = '',
	    commit = True,
	    precommit = False
	):
	try:
		if len(query_str) > 80:
			# Query string may be too long to show in RollBar
			from qshot.lib.helpers import wordwrap
			__STATEMENT_SPLIT = [
				wordwrap(query_str).split('FROM')[0].split('\n'),
				'FROM',
				wordwrap(query_str).split('FROM')[-1].split('\n')
			] # type: ignore
	except:
		qshot.report_exception()

	if qshot.REST_NO_SQLA:
		qshot.RAISE_HELL('rest')
	if not scoped_session and auto_replace_session:
		replace_sessions('_sq_exe')
	if precommit:
		qshot.RAISE_HELL('precommit')

	_LOG.debug(query_str.replace('\n', ' ').replace('\t', ' ').replace('  ', ' ')[:200])
	from qshot.sql.session import SESSION, init

	typecheck(query_str, basestring)
	typecheck(params, dict)
	typecheck(as_dict, bool)
	typecheck(scoped_session, bool)
	typecheck(print_query, bool)
	typecheck(print_timing, bool)
	typecheck(caller, basestring)
	typecheck(precommit, bool)
	typecheck(query_name, str)

	if inject:
		if not isinstance(inject[0], (list,tuple)):
			raise TypeError('inject must be a list of lists')

	if precommit and (scoped_session or session):
		raise qshot.exc.ArgumentError('Cannot use precommit with pre-existing or scoped session')
	if scoped_session and session:
		raise qshot.exc.ArgumentError('Cannot use pre-existing session and scoped session simultaneously')
	# -------------------------------------------------------------------------

	tm = time.time()
	if session and precommit:
		raise Exception('session and precommit')

	if scoped_session:
		tm = time.time()
		session = init(event_logging=False)
		##session.execute('show processlist')
		## print('Init session %i:' % config._SESSION_COUNT, round(time.time()-tm, 4))
	elif not session:
		session = SESSION
		if precommit is not False:
			# It's usually a good idea to commit before any transaction (unless
			# you're certain you don't want to). Otherwise, SqlAlchemy won't know
			# about changes made in the database to already loaded records
			try:
				session.commit()
			except Exception as err:
				_LOG.warn(repr(err))
				if scoped_session:
					six.reraise(*sys.exc_info())
				else:
					session = replace_sessions('_sq_exe')

	result = session.execute(sqtext(query_str), params)
	query_start = query_str.lower().strip().split(' ')[0]

	if query_start!='select' and commit:
		session.commit()

	if query_start not in ('update','insert','delete'):
		if as_dict:
			data = []
			for row in result.fetchall():
				# 'The Row.keys() method is considered legacy as of the 1.x series
				# of ' 'SQLAlchemy and will be removed in 2.0. Use the namedtuple
				# standard accessor Row._fields, or for full mapping behavior use
				# row._mapping.keys()
				if SQA_X:
					keys = row._fields
					values = row
				else:
					keys = list(row.keys())
					values = list(row.values())
				record = dict(zip(keys, values))
				if inject:
					for k, v in inject.items():
						record[k] = v
				if inject_entity_type:
					record['entity_type'] = inject_entity_type
				data.append(record)
			result = data

	if print_query:
		if caller:
			print('%s # (caller: %s)' % (query_str, caller))
		else:
			print(query_str)

	if print_timing:
		print('executed query in {:3f} seconds; found {} records'.format(
		      time.time()-tm, len(result)
		))

	if scoped_session:
		session.commit()
		session.close()
		session.bind.dispose()

	return result
_sq_exe = execute_query


class GoddamnSqlAlchemyError(Exception):
	pass

# MySQL features an automatic connection close behavior, for connections that
# have been idle for a fixed period of time, defaulting to eight hours.
# To circumvent having this issue, use
# the :paramref:`.create_engine.pool_recycle` option which ensures that
# a connection will be discarded and replaced with a new one if it has been
# present in the pool for a fixed number of seconds::
#
#     engine = create_engine('mysql+mysqldb://...', pool_recycle=3600)
#
# For more comprehensive disconnect detection of pooled connections, including
# accommodation of  server restarts and network issues, a pre-ping approach may
# be employed.  See :ref:`pool_disconnects` for current approaches.
#
# .. seealso::
#
#     :ref:`pool_disconnects` - Background on several techniques for dealing
#     with timed out connections as well as database restarts.

def disaster_recovery(message):
	try:
		replace_sessions(message, print_=True, _log_warning=True)
		raise GoddamnSqlAlchemyError(message)
	except:
		qshot.report_exception()

def recycle_session(caller='', print_=config.PRINT_SESSION_ID, _log_warning=False):
	"""Replace sessions after they have reached a certain age"""
	replace_sessions(caller, print_, _log_warning)

def replace_sessions(caller='', print_=config.PRINT_SESSION_ID, _log_warning=False):
	"""
	Replaces the current SQL session with a new one.

	Parameters:
	- caller (str):
	    the name of the calling function (optional)
	- print_ (bool):
	    whether to print debug information (optional, default is False)
	- exception (Exception):
	    an exception to raise if the assertion fails (optional)
	- _log_warning (bool):
	    whether to log a warning message (optional, default is False)
	"""
	from . import model
	# Check if QSHOT_SQLITE environment variable is set, if so, do nothing
	if os.getenv('QSHOT_SQLITE'):
		return

	from . import session
	from . import events
	from . import base
	tm = time.time()

	# Log a message indicating that the session is being replaced
	msg = ("Replace SQL session (caller='%s')" % caller
	       if caller else "Replace SQL session")
	_LOG.warn(msg) if _log_warning else _LOG.nag(msg)

	assert caller is None or isinstance(caller, basestring), TypeError
	assert print_ is None or isinstance(print_, bool), TypeError
	assert _log_warning is None or isinstance(_log_warning, bool), TypeError

	# Get the current session object as string, for logging later
	old_session = str(session.SESSION).split(' at')[-1].split('>')[0].strip()

	# Remove all object instances from the session and close it
	## Note: `expunge_all()` supposedly deletes all objects, but some batch scripts
	## are still leaking memory like crazy
	for sess in [session.SESSION, session.EVENTLOG_SESSION]:
		if sess is not None:
			try:
				sess.expunge_all()
				sess.close_all()
			except Exception as err:
				print(repr(err))
				qshot.report_exception()

	# Reload session, in order to reset global variables
	SHOW_DIALOG_HACK = getattr(session.SESSION, 'SHOW_DIALOG_HACK', None)
	reload(session)
	session.SHOW_DIALOG_HACK = SHOW_DIALOG_HACK

	# Update the session objects for the base and event log classes
	base.Base._session = session.SESSION
	events.EventLog._session = session.EVENTLOG_SESSION
	for table in model.TABLES.values():
		table._session = session.SESSION

	# If SHOW_DIALOG_HACK is set, show a Qt dialog to indicate that the session was lost
	if SHOW_DIALOG_HACK:
		msg = (
		    'Lost connection to the database, so had to reconnect.'
		    ' If you were in the middle of saving something, your'
		    ' data may have been lost.'
		    '<br><br><font color=grey>New session: %s<br>%s<br>%s</font>'
			% (
				round(time.time()-tm, 3),
				str(session.SESSION).replace('<','').replace('>', ''),
				str(session.EVENTLOG_SESSION).replace('<','').replace('>','')
			)
		)
		SHOW_DIALOG_HACK(msg)

	# Log a message indicating that the session was replaced
	new_session = str(session.SESSION).split(' at')[-1].split('>')[0]
	msg = '%s>replace_sessions(): NEW SESSION in %s sec: %s (replacing %s)' % (
		caller, round(time.time() - tm, 3), new_session, old_session,
	)
	if print_:
		print(msg)
		_LOG.info(msg)
	else:
		_LOG.nag(msg)

	# Remove saved user from LoggedInUser, since it belongs to an expired session?
	qshot.LoggedInUser.clear()
	return session.SESSION

"""
def _transfer_sqla_objects(old_session, new_session):
	from sqlalchemy.orm import make_transient

	old_objects = list(old_session.identity_map.values())
	for obj in old_objects:
		make_transient(obj)
		new_session.add(obj)
"""

def setup_many_to_many(First, Second,
                       first_attr='', second_attr='',
                       secondary_table_name='',
                       join_table = None,
                       lazy='subquery', lazy_first='', lazy_second='',
                       print_=False,
                       return_attrs=False):
	"""Set up a many to many relationship. ::

	    >>> from qshot.model import Shot, Asset
		>>> setup_many_to_many(Shot, Asset, lazy='select')
		Table('x_Shot_Asset',
			  MetaData(bind=None),
			  Column('Shot_id', Integer(), ForeignKey('Shot.id'), table=<x_Shot_Asset>),
			  Column('Asset_id', Integer(), ForeignKey('Asset.id'), table=<x_Shot_Asset>),
			  schema=None)
	"""
	# todo: first_attr/second_attr arguments are confusing. second_attr is set on
	# first table and vice versa
	# todo 2021: Seriously, it needs to be fixed. Just wasted an hour on this

	from sqlalchemy import Table, Column, Integer, ForeignKey
	from sqlalchemy.orm import relationship, backref
	from qshot.sql.base import DeclarativeBase

	x = {}
	##x['first_name']    = First if isinstance(First, str) else First.__tablename__
	##x['second_name']   = Second if isinstance(First, str) else Second.__tablename__
	x['first_name']    = First.__tablename__
	x['second_name']   = Second.__tablename__
	#x['first_plural']  = '%ss' % x['first_name'].lower()
	#x['second_plural'] = '%ss' % x['second_name'].lower()
	x['first_attr']    = first_attr or '%ss' % x['first_name'].lower()
	x['second_attr']   = second_attr or '%ss' % x['second_name'].lower()

	# lazy_first/lazy_second not tested yet!
	lazy_first = lazy_first or lazy
	lazy_second = lazy_second or lazy

	secondary_table_name = secondary_table_name or 'x_%s_%s' % (x['first_name'], x['second_name'])

	doc = ('Relationship between ``{first_name}.{second_attr}``'
	       'and ``{second_name}.{first_attr}``').format(**x)

	if print_:
		x.update({'secondary_table_name': secondary_table_name, 'lazy': lazy_first})
		print('{sep}\n#setup_many_to_many: {first_name}.{second_attr} > '
		                '{second_name}.{first_attr}'.format(sep='-'*80, **x))
		print('''setattr({first_name}, '{second_attr}',
		relationship({second_name},
		             back_populates = '{first_attr}',
		             secondary = '{secondary_table_name}',
		             post_update = True,
		             lazy = '{lazy}'))'''.format(**x))

	if return_attrs:
		first_attr = relationship(x['second_name'],
								  back_populates = x['first_attr'],
								  secondary = secondary_table_name,
								  post_update = True,
								  lazy = lazy_first,
								  doc = doc)
	else:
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
		print('''setattr({second_name}, '{first_attr}',
		relationship({second_name},
		             back_populates = '{second_attr}',
		             extension = events.AttributeExtension_ManyToMany(),
		             secondary = '{secondary_table_name}',
		             lazy = {lazy_second}))'''.format(**x))

	doc = ('Relationship between ``{second_name}.{first_attr}``'
	       'and ``{first_name}.{second_attr}``').format(**x)

	if return_attrs:
		second_attr = relationship(x['first_name'],
								   back_populates = x['second_attr'],
								   #extension = events.AttributeExtension_ManyToMany(),
								   secondary = secondary_table_name,
								   lazy = lazy_second,
								   doc = doc)
	else:
		setattr(Second, x['first_attr'],
				relationship(x['first_name'],
							 back_populates = x['second_attr'],
							 #extension = events.AttributeExtension_ManyToMany(),
							 secondary = secondary_table_name,
							 lazy = lazy_second,
							 doc = doc))
	if not join_table:
		if print_:
			print("Table('{secondary_table_name}', <DeclarativeBase.metadata>,\n"
				  "      Column('{x[first_name]}_id', Integer, ForeignKey('{x[first_name]}.id')),\n"
				  "      Column('{x[second_name]}_id', Integer, ForeignKey('{x[second_name]}.id')))"
				  .format(**locals()))

		join_table = Table(secondary_table_name, DeclarativeBase.metadata,
		                   Column(_capitalize(x['first_name'])+"_id", Integer, ForeignKey(x['first_name']+".id")),
		                   Column(_capitalize(x['second_name'])+"_id", Integer, ForeignKey(x['second_name']+".id")))

	config.TABLES_JOIN[(x['first_name'], x['second_name'])] = join_table
	config.TABLES_JOIN[(x['second_name'], x['first_name'])] = join_table

	if return_attrs:
		return first_attr, second_attr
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

	x = {}
	x['one_name']   = One.__tablename__
	x['many_name']  = Many.__tablename__
	x['one_lower']  = one_attr or x['one_name'].lower()
	x['many_lower'] =  x['many_name'].lower()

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
		stmnt = "{many_name}.{one_lower}_id = Column('".format(**x)
		x['space'] = ' '*len(stmnt)
		stmnt += ("{one_lower}_id', Integer,"
		          "\n{space}ForeignKey('{one_name}.id'))").format(**x)
		print('%s\n\n#setup_one_to_many\n%s' % ('-'*80), stmnt)

	# --------------------------------------------------------------------------
	setattr(Many, x['one_lower']+'_id',
	        Column(x['one_lower']+'_id', Integer,
	               ForeignKey(x['one_name']+'.id')))
	# --------------------------------------------------------------------------
	if print_:
		stmnt = '{many_name}.{one_lower} = relationship('.format(**x)
		x['space'] = ' '*len(stmnt)
		stmnt += ("{one_name},"
		          "\n{space}primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id',"
		          #"\n{space}extension = _events.ChildrenAttributeExtension(),"
		          #"\n{space}post_update = True, uselist = False,"
		          "\n{space}backref = '{many_plural}'))").format(**x)
		print stmnt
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
		stmnt = "{many_name}.{one_lower}_id = Column('".format(**x)
		x['space'] = ' '*len(stmnt)
		stmnt += ("{one_lower}_id', Integer,"
		          "\n{space}ForeignKey('{one_name}.id', use_alter=True,"
		          "\n{space}            name='{many_name}_{one_name}'))").format(**x)
		print('%s\n\n#setup_one_to_many\n%s' % (('-'*80), stmnt))

	# --------------------------------------------------------------------------
	setattr(Many, x['one_lower']+'_id',
	        Column(x['one_lower']+'_id', Integer,
	               ForeignKey(x['one_name']+'.id', use_alter=True,
	                          name='{many_name}_{one_name}'.format(**x))))
	# --------------------------------------------------------------------------
	if print_:
		stmnt = '{many_name}.{one_lower} = relationship('.format(**x)
		x['space'] = ' '*len(stmnt)
		stmnt += ("{one_name},"
		          "\n{space}primaryjoin = '{many_name}.{one_lower}_id=={one_name}.id',"
		          "\n{space}extension = _events.ChildrenAttributeExtension(),"
		          "\n{space}post_update = True, uselist = False,"
		          "\n{space}backref = '{many_plural}'))").format(**x)
		print(stmnt)
	# --------------------------------------------------------------------------
	# TODO: Should we in fact use post_update here? The default is False.
	# Will it affect events?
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

	#return getattr(Many, x['one_lower']), getattr(Many, x['one_lower']+'_id')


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
	# The old version of this function fails in SqlAlchemy 1.4, which is kind'a
	# problematic (meaning, whole api is broken). Trying a new way
	if isinstance(statement, sqlalchemy.sql.elements.BooleanClauseList):
		return (
			str(statement.compile(compile_kwargs={"literal_binds": True}))
			.replace('OR ', '\n\tOR ')
			.replace('AND ', '\n\tAND ')
		)
	if SQA_X:
		# tryng out this new way
		# https://docs.sqlalchemy.org/en/14/faq/sqlexpressions.html#rendering-bound-parameters-inline
		statement.statement
		compiled = statement.statement.compile(compile_kwargs={"literal_binds": True})
		text = compiled.string.replace('"', '`')
	else:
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
								# <sqlalchemy.orm.query._MapperEntity> - fails in SQlAlchemy 1.4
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

		if 'SQLite' in str(dialect):
			from . import model as m
			for tablename in m.TABLES.keys():
				# This is such a hack
				text = text.replace('"%s".'%tablename, '`%s`.'%tablename)
			text = text.replace('"Asset"', 'Asset')
			text = text.replace('"Asset"', 'Asset')
	if pretty:
		text = text.replace(' AND ', '\n\tAND ').replace(' OR ', '\n\tOR ')\
		           .replace(' INNER JOIN ', '\n\tINNER JOIN ')\
		           .replace(' LEFT OUTER JOIN ', '\n\tLEFT OUTER JOIN ')\
		           .replace(' ORDER BY ', '\n\tORDER BY ')\
		           .replace(' GROUP BY ', '\n\tGROUP BY ')

		lines = text.split('\n')

		bracket = False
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


def print_query(statement, bind=None, skip_columns=False):
	"""Prints the result of ``format_query()``"""
	text = format_query(statement, bind=bind)
	if 'JOIN' not in text:
		print('SELECT ... FROM %s' % text.split('FROM ')[-1])
	else:
		print(text)


def equals_or_in(entity_type, key, value, joinedload, extract):
	from . import model as m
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
	QUERIES = (None, [])[qshot.DEV]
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
				print('```sql\n%s\n```' % statement)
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
				print('```sql\n%s\n```' % statement)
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


def _capitalize(x):
	return x[0].upper() + x[1:]

def _lowercase(x):
	"""
	Make life easier when switching to PostGres. We will probably prefer to
	switch to lower case table names at that point"""
	return x


import json as _json
def json_encode(data, force_json=False): # type: ignore
	if not data:
		return None

	if isinstance(data, basestring):
		data = json_decode(data, force_json)

	text = _json.dumps(data,
					  default=json_serialize,
					  sort_keys=True)
	_json.loads(text) # make sure it can be re-encoded. Quick hack until change to _json is done
	return text

import re
def json_decode(data, force_json=False, errors='warn'): # type: ignore
	import datetime # type: ignore
	from qshot import Path # type: ignore
	wrongnesses = []
	try:
		if isinstance(data, basestring):
			data2 = _json.loads(data)
			return data2 or {}
		else:
			return data
	except ValueError as GodDamnIt:
		wrongnesses.append('1: ' + repr(GodDamnIt))

	try:
		# Avoid "Invalid \uXXXX escape: line "
		return _json.loads(data, cls=LazyDecoder)
	except Exception as GodDamnIt:
		wrongnesses.append('2: ' + repr(GodDamnIt))

	try:
		# Avoid Invalid control character at: line...
		# eg 'c:\\usersfrodeu0007ppdata' should'a been c:\\users\\frode\\appdata
		return _json.loads(data, cls=LazyDecoder, strict=False)
	except Exception as bloodyAmateur:
		wrongnesses.append('3: ' + repr(bloodyAmateur))

	try:
		#text = data.replace("\\", '/')
		text = re.sub(r'(\d+)L([,\]])', r'\1\2', data)
		return _json.loads(text)
	except Exception as faen:
		wrongnesses.append('4: ' + repr(faen))

	if "'" in text:
		try:
			text = text.replace("'", '"')
			data = _json.loads(text)
			return data or {}
		except Exception as go_to_hell:
			wrongnesses.append('5: ' + repr(go_to_hell))

	# If we made it here, it means we've failed miserably
	print('\n'.join(wrongnesses))
	print(data)
	if errors=='warn':
		qshot.report_exception(level='warn')
		return {}
	elif errors=='strict':
		# Once more, in anger
		_json.loads(data)

def json_serialize(obj):
	if isinstance(obj, dt.datetime):
		return obj.strftime('%Y-%m-%d %H:%M:%S.%f')
	elif isinstance(obj, qshot.Path):
		return unicode(obj).replace('\\', '/')
	return obj

class LazyDecoder(_json.JSONDecoder):
	def decode(self, s, **kwargs):
		regex_replacements = [
		    (re.compile(r'([^\\])\\([^\\])'), r'\1\\\\\2'),
		    (re.compile(r',(\s*])'), r'\1'),
		]
		for regex, replacement in regex_replacements:
			s = regex.sub(replacement, s)
			return super(LazyDecoder, self).decode(s, **kwargs)