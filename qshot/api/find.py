import time
import datetime as _dt
import qshot
from qshot import ArgumentError, QueryError, FilterError
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.api._base as _base
import qshot.sql.model as m
import qshot.sql.helpers as sqh
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.api.query as _api_query

import qshot.loggers as _loggers
__debug    = _loggers.register_logger(_loggers.get_logname(__file__)).debug
__critical = _loggers.register_logger(_loggers.get_logname(__file__)).critical

"""
S:\pipeline\external\python\site-packages\sqlalchemy\sql\expression.py:1921:
SAWarning: The IN-predicate on "Version.shot_id" was invoked with an empty
sequence. This results in a contradiction, which nonetheless can be expensive
to evaluate. Consider alternative strategies for improved performance.

  return self._in_impl(operators.in_op, operators.notin_op, other)
"""
NO_VALUE = qshot.NO_VALUE

def fancyfind(*args, **kwargs):
	#kwargs['return2'] = True
	kwargs.setdefault('called_from', 'fancyfind')
	return find(*args, **kwargs)

def find(entity_type,
         magic = None,
         fancyfilters = None,
         conditions = None,
         text_search = '',
         # text_search_columns = ''
         linked = None,

         columns    = None,
         column_names = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,
         exclude_omitted = True,

         # simple clauses
         id         = NO_VALUE,
         code       = NO_VALUE,
         project    = NO_VALUE,

         # hacky clauses
         sequences  = NO_VALUE,

         # relational clauses
         asset      = NO_VALUE, # Task, Shot
         shot       = NO_VALUE, # Task

         # shot specific clauses
         master_versions = '',

         # task specific clauses
         step       = NO_VALUE,
         status     = NO_VALUE,
         usernames  = NO_VALUE,
         start_date = NO_VALUE,
         due_date   = NO_VALUE,
         duration   = NO_VALUE,
         link_type  = NO_VALUE,

         # what to return
         load_id        = None,
##         return_old      = None,
##         return_new      = True,
##         return2         = None,
##         return_query    = None,
##         extract_results = None,
         extract_thumbnails = None,
         called_from = 'api.find',

         *expressions,
         **kwargs
    ):
	# Resolve fancyfilters
	for k in ('return_old', 'return_new', 'return2', 'return_query', 'extract_results'):
		if k in kwargs:
			raise ArgumentError('Deprecated argument: '+k)
	if 'BinaryExpression' in str(magic):
		expressions = list(expressions)
		expressions.append(magic)
	elif magic is not None:
		fancyfilters, conditions, text_search = \
		    _resolve_magic_argument(magic, fancyfilters, conditions, text_search)

##	return_settings = {}
##	for k in ('load_id','return_old','return_new','return_query',
##	          'extract_results','extract_thumbnails','return2'):
##		return_settings[k] = locals().pop(k)

	total_time = time.time()
	query_start_date = _dt.datetime.now()
	expressions = list(expressions)
	initial_args = locals().copy()

	for k,v in initial_args.items():
		if v == -1:
			'no_value break'
			v = NO_VALUE
		if v==NO_VALUE:
			initial_args.pop(k)
##		if k in ('load_id', 'return_old', 'return_new',
##		         'return_query', 'extract_results'):
##			initial_args.pop(k)

	TABLE = m.TABLES[entity_type]

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs'):
			continue
		elif v == NO_VALUE: # 2014-06-22 exclude NO_VALUE args immediately
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'precommit', 'fancyfilters', 'text_search', 'sequences',
	          'columns', 'column_names', 'group_by', 'order_by', 'exclude_omitted',
	          'joinedload', 'expressions', 'linked', 'goddamn_linked_task_cocksucker'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		if ARGS.get('asset') and ARGS.get('link_type', '') not in ('Asset', ''):
			raise FilterError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
		if ARGS.get('shot') and ARGS.get('link_type', '') not in ('Shot', ''):
			raise FilterError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

		# Resolve links. This may fire off separate queries, so lots of optimisation
		# to do here. We should cache the entities, and use id if that is whats passed.
		# This ONLY works for one2many, eg tasks
		if isinstance(ARGS.get('asset'), (int,long)):
			QUERY_ARGS['expressions'].append(
				    TABLE.asset_id == ARGS['asset'])
		elif isinstance(ARGS.get('shot'), (int,long)):
			QUERY_ARGS['expressions'].append(
				    TABLE.shot_id == ARGS['shot'])

#!!! this is already implemented on queryset
##def add_project(self, project):
##	import qshot.api.scratch
##	clause = qshot.api.scratch.make_project_clause(self.table, project)

	if 1:# ENTITY_TYPE == 'Task':
		for k, v in ARGS.items():
			if k not in TABLE.columns():
				continue
			if v == -1:
				v # breakpoint
			if v not in (NO_VALUE, -1):
				if k == 'project':
					import qshot.api.query_helpers as qh
					project_id = qh.resolve_project_argument(v)
					QUERY_ARGS['expressions'].append(TABLE.project_id==project_id)
##					if v:
##						# you fuckmonkey; if id is passed, filter by project_id
####						if isinstance(project, dict):
####							project_id =
##						project = _base.resolve_entity('Project', ARGS['project'])
##						del(ARGS['project'])
##
####						ARGS['project'] = _base.resolve_entity('Project', ARGS['project'])
##						"""
##						something really isnt working here:
##						DOESNT WORK:
##						   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##						WORKS:
##						   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##						"""
##						QUERY_ARGS['expressions'].append(TABLE.project_id==project.id)
##
####						# huh, doing this again?
####						ARGS['project'] = _base.resolve_entity('Project', ARGS['project'])

				elif not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
					if isinstance(ARGS[k], (list,tuple,set)):
						# what the hell is this then
						QUERY_ARGS['expressions'].append(getattr(TABLE, k).in_(ARGS.pop(k)))
					else:
						# this part can be nicely extracted
						instrumented_attribute = getattr(TABLE, k)
						value = ARGS.pop(k)
						if value is None:
							# todo: check properly this is a string/varchar column
							"""
							>>> TABLE.dialogue.property.columns[0].type
							Unicode(length=512)
							>>> str(TABLE.dialogue.property.columns[0].type)
							'VARCHAR(512)'
							>>> TABLE.sched_anim.property.columns[0].type
							String(length=32)
							>>> str(TABLE.sched_anim.property.columns[0].type)
							'VARCHAR(32)'
							"""
							QUERY_ARGS['expressions'].append(
							    m.or_(instrumented_attribute==None,
							          instrumented_attribute==''))
						else:
							QUERY_ARGS['expressions'].append(
							    instrumented_attribute==value)

	queryset = _do_query(entity_type, QUERY_ARGS, ARGS, master_versions)

	queryresult_class =  QueryResult2
	if entity_type=='Shot':
		import qshot.api.shot
		queryresult_class = qshot.api.shot.ShotQueryResult
	return queryresult_class(queryset, initial_args, columns, load_id, extract_thumbnails)


##	return _do_return(queryset, return_settings, columns, total_time, query_start_date, initial_args)


def _resolve_magic_argument(magic, fancyfilters, conditions, text_search):
	if isinstance(magic, dict):
		text_search = magic.pop('text_search', None)
		conditions   = magic.pop('conditions', None)
		fancyfilters = magic.pop('fancyfilters', None)
		if any([x!='uuid' for x in magic.keys()]):
			raise ArgumentError('Unable to extract text_search, conditions or fancyfilters from first positional argument')
	elif isinstance(magic, list):
		fancyfilters = magic
	del(magic)
	return fancyfilters, conditions, text_search


def _do_query(entity_type, QUERY_ARGS, ARGS, master_versions):
	# --------------------------------------------------------------------------
	queryset = _api_query.QuerySet(entity_type, **QUERY_ARGS)
	q = queryset.query
	# -------------------------------------------------------------------------- # import qshot.sql.helpers as sqh;sqh.print_query(q)
	if entity_type == 'Task' and ARGS.get('dates'):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = _api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query._api_query

	queryset.query = q

	if entity_type=='Take':# and ARGS.get('master_versions'):
		from sqlalchemy.orm import joinedload
		try:
			queryset.query = q.options(joinedload('shots').joinedload('tasks')) # queryset.query = queryset.query.group_by(m.Take.id)
		except:
			print 'SQLALCHEMY ERROR',
			import sqlalchemy
			print sqlalchemy.__version__

	if entity_type=='Shot' and ARGS.get('master_versions'):
		assert isinstance(master_versions, basestring)
		shots = q.all()
		import qshot.api.shot as api_shot
		api_shot.add_master_version_to_shot_DEPRECATED(shots, ARGS['master_versions'], inject=True)
		if extract:
			return [s.extract() for s in shots]
		return shots
	return queryset


def _do_return(queryset, return_settings, columns, total_time, query_start_date, initial_args):
##		if return_settings['return_old']:
##			return queryset.all()
##
##		elif return_settings['return2'] :
	return QueryResult2(queryset, initial_args, columns,
                        return_settings['load_id'],
                        return_settings['extract_thumbnails'])

##		elif return_settings['return_query']:
##			return queryset
##
##		elif return_settings['extract_results']:
##			return [rec.extract() for rec in _api_query]
##
##		elif return_settings['return_new'] or return_settings['return_new'] :
##			records = queryset.all()
##			if columns:
##				# When ``columns`` are specified, result is a named tuple; not a
##				# DeclarativeBase instance with Columns. This is much faster, but we loose
##				# any relational magic and loose all the functionality for setting values
##				# on and committing database records
##
##				# todo: implement deferred loading, load_only etc
##				# http://docs.sqlalchemy.org/en/latest/orm/mapper_config.html#load-only-cols
##				data = []
##				for rec in records:
##					data.append(rec.__dict__)
##					del(data[-1]['_labels'])
##				timed = time.time()-total_time
##			else:
##				data = [r.extract(extract_thumbnails=return_settings['extract_thumbnails'])\
##			            for r in records]
##				timed = time.time()-total_time
##				for d in data:
##					d['load_id'] = '%s\n%s' % (round(timed,3), return_settings['load_id'])
##			result = {
##			    'api_version': qshot.__api_version__,
##		        'query':      queryset,
##		        'load_id':    return_settings['load_id'],
##		        'datatype':   'dict',
##		        'records':    records,
##		        'data':       data,
##		        'args':       initial_args,
##		        'time':       timed,
##		        'start_date': query_start_date,
##		        'end_date':   _dt.datetime.now()
##		    }
##			return result

from UserList import UserList
import qshot


def _cleanup(func):
	def wrapper(selfie, *args, **kw):
		res = func(selfie, *args, **kw)
		selfie._records = None
		selfie._data = None
		selfie._raw = None
		selfie._count = None
		return res
	return wrapper

class QueryResult2(object):
	def __init__(self, queryset, initial_args, columns, load_id, extract_thumbnails):
		self.load_id = load_id
		self._initial_args = initial_args
		self._queryset = queryset
		#self._columns = columns
		self._config = {'extract_thumbnails':extract_thumbnails}
		self._timing = {'execute':0, 'extract':0}
		self._SHITFUCK_ITER_HACK = False

		self._data = None
		self._records = None
		self._raw = None
		self._cunts = None
		self._count = None
		self._cunt = None

	def __getitem__(self, key):
		if key == 'data':
			return self.data
		elif key == 'records':
			return self.records
		elif isinstance(key, (int,long)):
			if self._SHITFUCK_ITER_HACK:
				return self.raw[key]
			raise TypeError("'QueryResult2' object does not support indexing. Use QueryResult2.data or QueryResult2.records")
		elif isinstance(key, slice):
			if self._SHITFUCK_ITER_HACK:
				return self.raw[key]
			raise TypeError("'QueryResult2' object is unsubscriptable. Use QueryResult2.data or QueryResult2.records")
		else:
			raise TypeError(str(key))

	def __iter__(self):
		if self._SHITFUCK_ITER_HACK:
			return iter(self.raw)
		raise TypeError("'QueryResult2' object is not iterable. Use QueryResult2.data or QueryResult2.records")

##	def __len__(self):
##		# how to do this: return LIMIT length or length without limit?
##		print 'DEPRECATED METHOD: QueryResult2.__len__)'
##		if not self._count:
##			if not self._queryset:
##				self._count = len(self._raw)
##			else:
##				self._count = int(self._queryset.query.count())
##		return self._count

	@property
	def count(self):
		"""Total length of query result, without limits applied - NO, WITH, you fuckhead. Note that this is fires an
		sql count query each time it is called. To get the length of the current
		resultset, use ``length()``"""
		return int(self._queryset.query.count())

	def length(self):
		"""Length of current query result, including limits"""
		if self._raw is None and self._records is None:
			raise QueryError('query has not been executed yet')
		if self._raw is not None:
			return len(self._raw)
		return len(self._records)
	len = length

	@property
	def shit(self):
		if not self._raw and not self._records:
			return self.raw
		if self._raw:
			return self._raw
		return self.data


	@property
	def data(self):
		if not self._data:
			if self._raw:
				print 'WARNING: Already fetched raw data'
			self._data = self._get_data()
		return self._data


	@property
	def raw(self):
		if self._raw is None:
			if getattr(self, '_expired', None):
				raise QueryError('Query has expired')
			self.execute()
		return self._raw


	def _get_data(self):
		tm = time.time()
		if self._queryset._columns_used_in_query_fix_this():
			data = []
			for rec in self.records:
				data.append(rec.__dict__)
				del(data[-1]['_labels'])
		else:
			data = [r.extract(extract_thumbnails=self._config['extract_thumbnails'])\
			        for r in self.records]
		self._timing['extract']	= time.time()-tm

		return data


	def limit(self, limit):
		self.total_count = int(self._queryset.query.count())
		self._queryset.query = self._queryset.query.limit(limit)
		self._count = int(self._queryset.query.count())
		self._data = None
		self._raw = None
		self._records = None


	@property
	def records(self):
		if not self._records:
			tm = time.time()
			#self._queryset.query.count()
			#self._timing['count'] = time.time()-tm
			#tm = time.time()
			self._records = self._queryset.query_all()
			self._timing['query']	= time.time()-tm
		return self._records

	def print_query(self):
		self._queryset.print_()

	def print_(self, *keys):
		for d in self.data:
			print d[keys[0]]

	def execute(self, expire=False, whats_this='', session=None):
		if isinstance(whats_this, bool) or isinstance(expire, basestring):
			raise TypeError('expire/whats_this')
		executer = ExecuteQuerySet(self._queryset, whats_this, session)
		self._raw = executer.result

		if self._queryset.entity_type in ['Version', 'Task']:
			# this may fail if we're only fetching subset of columns
			try:
				self.sort_by(['link', 'step'], in_place=False)
			except KeyError:
				pass
		return self._raw

	def expire(self):
		self._queryset = None
		self._data = None
		self._records = None
		self._count = len(self._raw)
		self._expired = True


	@_cleanup
	def group_by(self, *columns):
		self._queryset.group_by(*columns)

	@_cleanup
	def order_by(self, *columns):
		self._queryset.order_by(*columns)

	@_cleanup
	def	add_expressions(self, *expressions):
		self._queryset.add_expressions(*expressions)

	@_cleanup
	def add_text_search(self, entity_type, text):
		self._queryset.add_expressions(entity_type, text)

	@_cleanup
	def add_project(self, project):
		self._queryset.add_project(project)

	@_cleanup
	def include_ids(self, ids):
		self._queryset.include_ids(ids)

	@_cleanup
	def add_linked(self, linked, goddamn_linked_task_cocksucker):
		self._queryset.add_linked(linked, goddamn_linked_task_cocksucker)

	@_cleanup
	def add_joins(self, joins):
		self._queryset.add_joins(add_joins)

	@_cleanup
	def add_filter(self, *args):
		self._queryset.filter(*args)

	@_cleanup
	def join(self, attrs, filters=None):
		self._queryset.join(*args)

##	def _get_things(self):
##		if self._raw:
##			return self._raw
##		elif

	def sort_by(self, keys=None, data=None, in_place=True): # raw only
		data = data or self._raw
		if not data:
			return
		if isinstance(keys, basestring):
			what = [keys]
		#if what != ['step']:
		#	raise ArgumentError('Only step supported')
		entity_type = [e['entity_type'] for e in data][0]

		data_sorted = []
		for x in data:
			entry_sortkey = []
			for key in keys:
				if entity_type=='Version' and key=='link':
					#if self._get_version_linktype(x) ==
					#link_name_hack = '_'.join(x['code'].split('_')[:-1])
					link_name_hack = x['code'][:13]
					entry_sortkey.append(link_name_hack)
				elif entity_type=='Task' and key=='link':
					if x['link_type'] == 'Shot':
						# TASK LINKED ENTITY_ NAME!!!
						entry_sortkey.append(x['code'][:13])
					elif x['link_type'] == 'Sequence':
						entry_sortkey.append(x['code'][:6])
					elif x['link_type'] == 'Asset':
						entry_sortkey.append(x['code'].lower())
				elif not x[key]:
					entry_sortkey.append('999999999')
				else:
					if key == 'step':
						if x['entity_type']=='Task':
							link_type = x['link_type']
						elif x['entity_type']=='Version':
							link_type = self._get_version_linktype(x)

							if x['projectname'] and 'solan' in x['projectname']:
								if x['step'] == 'animatic':
									entry_sortkey = ['z99999'+x['code']]
								else:
									# hack hack hack
									steps = {'animatic':19, 'shoot':3,'resize':5,
										     'denoise':7,'cleanup':8, 'comp':9,
										     '':666, None:666}
									entry_sortkey.append('%09d' % steps[x['step']])
								continue
						else:
							raise QueryError('link')


						step = config_tasks.STEPS3[link_type].get(x['step'])

						if step:
							entry_sortkey.append('%09d' % step.weight)
						else:
							entry_sortkey.append('999999999')
					else:
						if isinstance(x[key], (int,long)):
							entry_sortkey.append('%09d' % x[key])
						elif isinstance(x[key], float):
							raise TypeError('float')
						else:
							entry_sortkey.append(unicode(x[key]))

			data_sorted.append([unicode(entry_sortkey), x])

		#data_sorted = [('-'.join(x[0], x[1] for x in data_sorted]
		data_sorted = sorted(data_sorted, key=lambda x: x[0])

		result = []
		for key, entry in data_sorted:
			result.append(entry)
			entry['SORT_FIELD'] = key

		if in_place:
			self._raw = result
		self._magic_sort = keys
		return result

	def _get_version_linktype(self, x):
		if x['take_id']:
			link_type = 'Take'
		elif x['shot_id']:
			link_type = 'Shot'
		else:
			raise FilterError('link_type')
		return link_type

class ExecuteQuerySet(object):
	"""
	Execute a query using standard SQL instead of SqlAlchemy.
	The query string is executed by compiling ``self._queryset.query``
	to a SELECT statement.

	Result is a list of dicts.

	**expire** (bool): If True, immediately delete session and do not store
	any SqlAlchemy objects in QueryResult2 object.

	**whats_this**: Used for debug and logging

	**session**: Execute query on given session, rather than opening a new
	MySQLdb session. Note that the session will not be auto committed.
	"""
	def __init__(self, queryset, whats_this='', session=None, lazy=False, _timing=None):
		self.queryset = queryset
		self.whats_this = whats_this
		self.session = session
		self._timing = _timing
		self.result = None
		self._execute__errorcheck()

		if not lazy:
			self.execute()

	def execute(self):
		queryset, whats_this, session = \
		    self.queryset, self.whats_this, self.session
		tm = time.time()
		querystring = sqh.format_query(self.queryset.query)

		if session:
			self.result = sqh.execute(querystring, session=session)
		else:
			self.result = execute_query(querystring, self._timing)

		if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
			tm = time.time()
			sqh.execute('SHOW PROcessLIST', scoped_session=True)
			self._timing['session']	= time.time()-tm

		# KNOWN ERRORS:
		# Lost connection to MySQL server

		self._debug__execute(whats_this)

		if self.result and 'project_id' in self.result[0].keys():
			# THIS IS GODDAMN FUCKING STUPID
			from qshot.api.project import ProjectCache
			tmxx = time.time()
			for row in self.result:
				if row['project_id']:
					project = ProjectCache().get_project(row['project_id'])
					row['project'] = project
				else:
					row['project'] = None

				#row['project'] = self.cache('Project', row['project_id'])
			print 'STUPID PROJECT CACHE', round(time.time()-tmxx, 3)

		for row in self.result:
			row['entity_type'] = self.queryset.table.__tablename__

		return self.result

	def _execute__errorcheck(self):
		if self.queryset.args['joinedload']==qshot.NO_VALUE:
			self.queryset.args['joinedload'] = False # breakpoint

		if self.queryset.args['joinedload']:
			raise QueryError('Queries that have joinedload can only be executed through SqlALchemy')

		if CONFIG.OLD_SCHOOL:
			print 'no no no you shit'

	def _debug__execute(self, whats_this):
		if CONFIG.FANCY_EXECUTE_COMPARE:
			import database_config
			if 'query' not in self._timing:
				self.data
			if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
				print whats_this+': session', round(self._timing['session'], 4), '>', round(self._timing['session']-self._timing['connect'], 4)
				print whats_this+': connect', round(self._timing['connect'], 4)

			if CONFIG.FANCY_PRINT:
				print whats_this+': query  ', round(self._timing['query'], 4), '#', round(self._timing['query']-self._timing['raw'], 4)
				print whats_this+': extract', round(self._timing['extract'], 4)
				both = self._timing['query']+self._timing['extract']
				print whats_this+': both   ', round(both, 4)
				print whats_this+': raw    ', round(self._timing['raw'], 4), '#', round(both-self._timing['raw'], 4)

			old_dict = dict((v.id, v)    for v in self._records)
			new_dict = dict((v['id'], v) for v in self._raw)
			assert sorted(old_dict.keys()) == sorted(new_dict.keys())
			if CONFIG.FANCY_PRINT:
				print 'fucking great, man'
		elif CONFIG.FANCY_PRINT:
			if CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
				print whats_this+': session', round(self._timing['session'], 4), '>', round(self._timing['session']-self._timing['connect'], 4)
				print whats_this+': connect', round(self._timing['connect'], 4)
				print whats_this+': raw    ', round(self._timing['raw'], 4)
				print whats_this+': total  ', round(self._timing['raw']+self._timing['connect'], 4)
			else:
				print whats_this, round(self._timing['raw'], 4), '(%s)'%len(self._raw)

		if CONFIG.FANCY_PRINT and (CONFIG.FANCY_EXECUTE_COMPARE or CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB):
			print '-'*80

		def _connect():
			tm = time.time()
			import database_config as db
			import MySQLdb
			import MySQLdb.cursors
			DB['connection'] = MySQLdb.connect(host = db.mysql_hostname,
		                                       port = db.mysql_port,
		                                       user = db.mysql_user,
		                                       passwd = db.mysql_password,
		                                       db='qshot3',
		                                       cursorclass=MySQLdb.cursors.DictCursor)
			DB['cursor'] = DB['connection'].cursor()
			DB['cursor'].execute('SELECT 1')
			print '--CONNECT--',round(time.time()-tm, 3),'\n'
			#return connection, cursor
		##	if not DB['cursor'] and CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
		##		cursor.execute('SELECT 1')
		##		cursor.fetchall()
		##		timing['connect']	= time.time()-tm
		##		print 'CONNECT',timing['connect']

		"""
		queries:
		reader._fetch_linked_tasks #348239
		"""
		def execute_query(querystring, cursor=None, timing=None, called_from=''):
			"""Execute a query using MySQLdb directly.
			Connecting with MySQLdb is slightly faster than using an SqlALchemy session."""
			#print 'host', db.mysql_hostname
			if DB['connection']:
				tm = time.time()
				DB['connection'].commit()
				DB['connection'] = None
				print ' --COMMIT---',round(time.time()-tm, 3)
			if not DB['connection']:
				_connect()

			DB['cursor'].execute(querystring)
			records = DB['cursor'].fetchall()

			tm = time.time()

		##	if AUTO_CLOSE:
		##		DB['connection'].close()
		##		DB['connection'], DB['cursor'] = None, None

			if timing is not None:
				timing['raw']	= time.time()-tm
			return list(records)

DB = {'auto_close': False,
      'connection': None,
      'cursor': None}

def _connect():
	tm = time.time()
	import database_config as db
	import MySQLdb
	import MySQLdb.cursors
	DB['connection'] = MySQLdb.connect(host = db.mysql_hostname,
	                             port = db.mysql_port,
	                             user = db.mysql_user,
	                             passwd = db.mysql_password,
	                             db='qshot3',
	                             cursorclass=MySQLdb.cursors.DictCursor)
	DB['cursor'] = DB['connection'].cursor()
	DB['cursor'].execute('SELECT 1')
	print '--CONNECT--',round(time.time()-tm, 3),'\n'
	#return connection, cursor
##	if not DB['cursor'] and CONFIG.FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB:
##		cursor.execute('SELECT 1')
##		cursor.fetchall()
##		timing['connect']	= time.time()-tm
##		print 'CONNECT',timing['connect']

"""
queries:
reader._fetch_linked_tasks #348239
"""
def execute_query(querystring, cursor=None, timing=None, called_from=''):
	"""Execute a query using MySQLdb directly.
	Connecting with MySQLdb is slightly faster than using an SqlALchemy session."""
	#print 'host', db.mysql_hostname
	if DB['connection']:
		tm = time.time()
		DB['connection'].commit()
		DB['connection'] = None
		print ' --COMMIT---',round(time.time()-tm, 3)
	if not DB['connection']:
		_connect()

	DB['cursor'].execute(querystring)
	records = DB['cursor'].fetchall()

	tm = time.time()

##	if AUTO_CLOSE:
##		DB['connection'].close()
##		DB['connection'], DB['cursor'] = None, None

	if timing is not None:
		timing['raw']	= time.time()-tm
	return list(records)


def repr_(entity):
	print "%s(code='%s', id=%s)" \
	      % (entity['entity_type'], entity['code'][:20], entity['id'])



##	def to_dict(self, key):
##		"""Returns an ordered dict of records by key"""
##		from qshot.lib.dicts import odict
##		records = odict()
##		for rec in self.records:
##			value = getattr(rec, key)
##			if value in records:
##				raise KeyError('Multiple ocurrennenenen')
##			records[key] = value
##		return records
##
##	def to_dictlist(self, key):
##		"""Returns an ordered dict with lists of records by key"""
##		from qshot.lib.dicts import odict
##		records = odict()
##		for rec in self.records:
##			value = getattr(rec, key)
##			if value in records:
##				raise KeyError('Multiple ocurrennenenen')
##			records[key] = value
##		return records
