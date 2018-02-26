# -*- coding: utf-8-*-
__all__ = ['execute', 'replace_sessions', 'format_query', 'print_query',
           'setup_one_to_many', 'setup_many_to_many', 'equals_or_in']

import time, sys, os
import qshot
from qshot.sql import capitalize
from qshot.sql import TABLES_JOIN
import logging, logging.handlers
rootLogger = logging.getLogger('')

SESSION_COUNT = 0


def execute(query_str, as_dict=True, scoped_session=False,
            print_query=False, print_timing=False, session=None,
            caller='', inject = None, precommit = None):
	#print 'EXECUTE',locals()
	if precommit and (scoped_session or session):
		raise qshot.ArgumentError('Cannot use precommit with pre-existing or scoped session')
	if scoped_session and session:
		raise qshot.ArgumentError('Cannot use pre-existing session and scoped session simultaneously')
	if inject:
		if not isinstance(inject[0], (list,tuple)):
			raise TypeError('inject must be a list of lists')
	tm = time.time()
	from qshot.sql.session import SESSION, init
	global SESSION_COUNT
	if session and precommit:
		raise exception('session and precommit')

	if scoped_session:
		tm = time.time()
		session = init(event_logging=False)
		SESSION_COUNT += 1
		#session.execute('show processlist')
		#print 'Init session %i:' % SESSION_COUNT, round(time.time()-tm, 4)
	elif not session:
		session = SESSION
		#if precommit:
		# ALWAYS commit before any transaction (unless you're certain you don't
		# want to). Otherwise, SqlAlchemy won't know about changes made in the
		# database to already loaded records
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
	if os.getenv('QSHOT_SQLITE'):
		return
	errorlogger = qshot.get_rollbar()
	tm = time.time()
	import session
	from base import Base
	import events
	#assert Base._SESSION[0] is session.SESSION
	#assert events.EventLog._SESSION is session.EVENTLOG_SESSION
	if print_:
		print 'Replacing old sessions: %s' % session.SESSION

##	_old_sessions = [session.SESSION, session.EVENTLOG_SESSION]

	try:
		session.SESSION.close_all()
	except exception as err:
		# hmm, so closing the session may fail as well?
		try:
			# Try one more time - don't know if theres any point
			session.SESSION.close_all()
		except exception as err:
			import socket
			if socket.gethostname().lower() in ('stasjon70','joju'):
				# Don't bother if this is Jo's machines
				pass
			else:
				errorlogger.report_message('sql close sessions error: %s' % repr(err),
					                       'warning',
					                       extra_data = qshot.get_environment())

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
		SHOW_DIALOG_HACK('New session: %s\n%s\n%s' % (round(time.time()-tm, 3),
		                                               session.SESSION, session.EVENTLOG_SESSION))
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
	import qshot.sql.events as events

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
	import qshot.sql.events as _events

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
		text = text.replace(' AND ', '\n\tAND ').replace(' OR ', '\n\tOR ')
		text = text.replace(' INNER JOIN ', '\n\tINNER JOIN ').replace(' ORDER BY ', '\n\tORDER BY ')
		text = text.replace(' GROUP BY ', '\n\tGROUP BY ')

		#text = text.replace('retired = 0\n\tOR', 'retired = 0 OR')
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
	text = text.replace('"','') # hahahah - make me puke, mama
	return text


def print_query(statement, bind=None):
	"""Prints the result of ``format_query()``"""
	print format_query(statement, bind=bind)

# OpenStack
def __paginate_query(query, model, limit, sort_keys, marker=None,
                   sort_dir=None, sort_dirs=None):
	"""Returns a query with sorting / pagination criteria added.

	Pagination works by requiring a unique sort_key, specified by sort_keys.
	(If sort_keys is not unique, then we risk looping through values.)
	We use the last row in the previous page as the 'marker' for pagination.
	So we must return values that follow the passed marker in the order.
	With a single-valued sort_key, this would be easy: sort_key > X.
	With a compound-values sort_key, (k1, k2, k3) we must do this to repeat
	the lexicographical ordering:
	(k1 > X1) or (k1 == X1 && k2 > X2) or (k1 == X1 && k2 == X2 && k3 > X3)

	We also have to cope with different sort_directions.

	Typically, the id of the last row is used as the client-facing pagination
	marker, then the actual marker object must be fetched from the db and
	passed in to us as marker.

	:param query: the query object to which we should add paging/sorting
	:param model: the ORM model class
	:param limit: maximum number of items to return
	:param sort_keys: array of attributes by which results should be sorted
	:param marker: the last item of the previous page; we returns the next
	                results after this value.
	:param sort_dir: direction in which results should be sorted (asc, desc)
	:param sort_dirs: per-column array of sort_dirs, corresponding to sort_keys

	:rtype: sqlalchemy.orm.query.Query
	:return: The query with sorting/pagination added.
	"""
	if 'id' not in sort_keys:
		# TODO(justinsb): If this ever gives a false-positive, check
		# the actual primary key, rather than assuming its id
		LOG.warning(_LW('Id not in sort_keys; is sort_keys unique?'))

	assert(not (sort_dir and sort_dirs))

	# Default the sort direction to ascending
	if sort_dirs is None and sort_dir is None:
		sort_dir = 'asc'

	# Ensure a per-column sort direction
	if sort_dirs is None:
		sort_dirs = [sort_dir for _sort_key in sort_keys]

	assert(len(sort_dirs) == len(sort_keys))

	# Add sorting
	for current_sort_key, current_sort_dir in zip(sort_keys, sort_dirs):
		try:
			sort_dir_func = {
				'asc': sqlalchemy.asc,
				'desc': sqlalchemy.desc,
				}[current_sort_dir]
		except KeyError:
			raise ValueError(_("Unknown sort direction, "
						       "must be 'desc' or 'asc'"))
		try:
			sort_key_attr = getattr(model, current_sort_key)
		except AttributeError:
			raise exception.InvalidSortKey()
		query = query.order_by(sort_dir_func(sort_key_attr))

	# Add pagination
	if marker is not None:
		marker_values = []
		for sort_key in sort_keys:
			v = getattr(marker, sort_key)
			marker_values.append(v)

		# Build up an array of sort criteria as in the docstring
		criteria_list = []
		for i in range(len(sort_keys)):
			crit_attrs = []
			for j in range(i):
				model_attr = getattr(model, sort_keys[j])
				crit_attrs.append((model_attr == marker_values[j]))

			model_attr = getattr(model, sort_keys[i])
			if sort_dirs[i] == 'desc':
				crit_attrs.append((model_attr < marker_values[i]))
			else:
				crit_attrs.append((model_attr > marker_values[i]))

			criteria = sqlalchemy.sql.and_(*crit_attrs)
			criteria_list.append(criteria)

		f = sqlalchemy.sql.or_(*criteria_list)
		query = query.filter(f)

	if limit is not None:
		query = query.limit(limit)

	return query

# OpenStack
def __drop_old_duplicate_entries_from_table(migrate_engine, table_name,
                                          use_soft_delete, *uc_column_names):
	"""Drop all old rows having the same values for columns in uc_columns.

	This method drop (or mark ad `deleted` if use_soft_delete is True) old
	duplicate rows form table with name `table_name`.

	:param migrate_engine:  Sqlalchemy engine
	:param table_name:      Table with duplicates
	:param use_soft_delete: If True - values will be marked as `deleted`,
	                        if False - values will be removed from table
	:param uc_column_names: Unique constraint columns
	"""
	meta = MetaData()
	meta.bind = migrate_engine

	table = Table(table_name, meta, autoload=True)
	columns_for_group_by = [table.c[name] for name in uc_column_names]

	columns_for_select = [func.max(table.c.id)]
	columns_for_select.extend(columns_for_group_by)

	duplicated_rows_select = sqlalchemy.sql.select(
		columns_for_select, group_by=columns_for_group_by,
		having=func.count(table.c.id) > 1)

	for row in migrate_engine.execute(duplicated_rows_select).fetchall():
		# NOTE(boris-42): Do not remove row that has the biggest ID.
		delete_condition = table.c.id != row[0]
		is_none = None  # workaround for pyflakes
		delete_condition &= table.c.deleted_at == is_none
		for name in uc_column_names:
			delete_condition &= table.c[name] == row[name]

		rows_to_delete_select = sqlalchemy.sql.select(
			[table.c.id]).where(delete_condition)
		for row in migrate_engine.execute(rows_to_delete_select).fetchall():
			LOG.info(_LI("Deleting duplicated row with id: %(id)s from table: "
						 "%(table)s"), dict(id=row[0], table=table_name))

		if use_soft_delete:
			delete_statement = table.update().\
				where(delete_condition).\
				values({
					'deleted': literal_column('id'),
					'updated_at': literal_column('updated_at'),
					'deleted_at': timeutils.utcnow()
				})
		else:
			delete_statement = table.delete().where(delete_condition)
		migrate_engine.execute(delete_statement)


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


def _execute_print_query():
	"""
	Patch into SqlAlchemy so that all queries to the database are printed.
	Obviously, there must be a proper way to do this, but since this is only for
	testing, and kind of silly hack will do.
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
		boring_statement = any([q in statement
		                        for q in ('SHOW VARIABLES LIKE', 'SELECT DATABASE',
		                                  'SHOW VARIABLES LIKE', 'show collation where',
		                                  'SELECT CAST', 'SELECT CONNECTION_ID',
		                                  'SHOW PROCESSLIST', 'INSERT INTO sessions')])
		try:
			statement_str = (statement % parameters).replace('`','')
			if ECHO:
				if not boring_statement:
					print '\n', statement_str + ';'
					statement_str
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

'''
OpenStack:
def index_exists(migrate_engine, table_name, index_name):
	"""Check if given index exists."""


def add_index(migrate_engine, table_name, index_name, idx_columns):
	"""Create an index for given columns."""


def drop_index(migrate_engine, table_name, index_name):
	"""Drop index with given name."""

def change_index_columns(migrate_engine, table_name, index_name, new_columns):
	"""Change set of columns that are indexed by given index."""

def column_exists(engine, table_name, column):
	"""Check if table has given column."""
'''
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
