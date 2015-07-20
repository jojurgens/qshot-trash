__all__ = ['find', 'fancyfind', 'QueryResult2']

import time
import datetime as _dt
import qshot as _qshot
from qshot import ArgumentError, QueryError, FilterError, FindOneError

import qshot._config as _CONFIG
import qshot.config_tasks as _config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as _sqh
import qshot.api.db as db
from sqlalchemy.sql.expression import _BinaryExpression

import qshot.api.cache as api_cache
PROJECTCACHE = api_cache.ProjectCache()

import qshot.loggers as _loggers
__debug    = _loggers.register_logger(_loggers.get_logname(__file__)).debug
__critical = _loggers.register_logger(_loggers.get_logname(__file__)).critical

_NO_VALUE = _qshot.NO_VALUE
_DEFAULT_EXPIRE = True

def fancyfind(*args, **kwargs):
	kwargs.setdefault('caller', 'fancyfind')
	return find(*args, **kwargs)


def find_one(entity_type, *args, **kwargs):
	entitylist = find(entity_type, *args, **kwargs)
	if len(entitylist)==0:
		raise FindOneError('Found no matching %ss' % entity_type.lower())
	if len(entitylist)>1:
		raise FindOneError('Found %i matching %ss'\
		                   % (len(entitylist), entity_type.lower()))
	return entitylist[0]


def find(entity_type,
         magic = None,
         fancyfilters = None,
         conditions = None,
         text_search = '',
         linked = None,

         columns    = None,
         column_names = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,

         # simple clauses
         id         = _NO_VALUE,
         code       = _NO_VALUE,
         project    = _NO_VALUE,

         # hacky clauses
         sequences  = _NO_VALUE,

         # relational clauses
         asset      = _NO_VALUE, # Task, Shot
         shot       = _NO_VALUE, # Task

         # what to return
         load_id        = None,
         extract_thumbnails = None,
         caller = 'api.find',

         *expressions,
         **kwargs
         ):
	tm = time.time()
	for k in ('exclude_omitted', 'master_versions', 'return_old', 'return_new',
	          'return2', 'return_query', 'extract_results'):
		if k in kwargs:
			raise qshot.ArgumentError("Deprecated argument: '%s'" % k)

	# Resolve diferent ways of calling, with first arg a fancyfilter
	# or an SqlALchemy binary expression
	if 'BinaryExpression' in str(magic):
		expressions = list(expressions)
		expressions.append(magic)
	elif magic is not None:
		fancyfilters, conditions, text_search = \
			_resolve_magic_argument(magic, fancyfilters, conditions, text_search)

	if conditions and conditions.keys() == ['conditions']:
		conditions['operator'] = 'all'
	if project != _NO_VALUE:
		if not conditions:
			conditions = {'conditions':[]}
		_inject_project_condition(project, conditions)
		project = _NO_VALUE

	expressions = list(expressions)
	initial_args = locals().copy()

	for k,v in initial_args.items():
		if v == -1:
			raise qshot.ArgumentError('-1')
		if v==_NO_VALUE:
			initial_args.pop(k)

	TABLE = m.TABLES[entity_type]

	ARGS = {}
	for k, v in initial_args.items():
		if k in ('entity_type', 'kwargs'):
			continue
		elif v == _NO_VALUE: # 2014-06-22 exclude _NO_VALUE args immediately
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'precommit', 'fancyfilters', 'text_search', 'sequences',
		      'columns', 'column_names', 'group_by', 'order_by', 'caller',
		      'joinedload', 'expressions', 'linked', 'goddamn_linked_task_cocksucker'):
		if k in ARGS:
			QUERY_ARGS[k] = ARGS.pop(k)

	if entity_type == 'Task':
		# TASK SPECIFIC sanity check
		_filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE)

	_make_binary_expressions_from_keyword_args(ARGS, TABLE, QUERY_ARGS, entity_type)

	#print ' -- TIME find()', round(time.time()-tm, 3)
	tm = time.time()
	queryset = _do_query(entity_type, QUERY_ARGS, ARGS)
	#print ' -- TIME queryset', round(time.time()-tm, 3)
	return _do_return(entity_type, queryset, initial_args, columns, load_id, extract_thumbnails)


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

def _inject_project_condition(project, conditions):
	project = PROJECTCACHE.get(project)
	if not project:
		raise qshot.FilterError('project')
	project_condition = {'operator': 'all', # this suuuucks - need dict for this too
	                     'conditions': [['project_id', 'is', project['id']]]}
	#project_condition = [['project_id', 'is', project['id']]]
	if conditions.get('operator', 'all') == 'all':
		conditions['conditions'].append(project_condition)
	else:
		conditions = {'operator': 'all',
		              'conditions': [project_condition,
		                             conditions]}
	return project_condition


def _make_binary_expressions_from_keyword_args(ARGS, TABLE, QUERY_ARGS, entity_type):
	# move/merge to api.query
	# BUG f387: Match against empty list
	for k, v in ARGS.items():
		if k not in TABLE.columns():
			continue
		if v == -1:
			raise ArgumentError('-1')
		if v != _NO_VALUE:
			if k == 'project':
				raise DeprecationWarning('project')
				#import qshot.api.query_helpers as _qh
				#project_id = _qh.resolve_project_argument(v)
				#QUERY_ARGS['expressions'].append(TABLE.project_id==project_id)
			elif not (entity_type == 'Task' and k in ('asset', 'shot', 'project')):
				if isinstance(ARGS[k], (list,tuple,set)):
					# what the hell is this then
					QUERY_ARGS['expressions'].append(getattr(TABLE, k).in_(ARGS.pop(k)))
				else:
					# this part can be nicely extracted
					instrumented_attribute = getattr(TABLE, k)
					value = ARGS.pop(k)
					if value in (None,'$NULL'):
						# todo: check properly this is a text column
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
						if value is None:
							print ValueError("None value; should use '$NULL'")
						QUERY_ARGS['expressions'].append(
					        m.or_(instrumented_attribute==None,
					              instrumented_attribute==''))
					else:
						QUERY_ARGS['expressions'].append(
					        instrumented_attribute==value)

def _filter_tasks_by_linked_entity(ARGS, QUERY_ARGS, TABLE):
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

def _do_query(entity_type, QUERY_ARGS, ARGS):
	# --------------------------------------------------------------------------
	import qshot.api.query as _api_query
	queryset = _api_query.QuerySet(entity_type, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
##	import qshot.sql.helpers as _sqh;_sqh.print_query(q)
	if entity_type == 'Task' and ARGS.get('dates'):
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = _api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query._api_query

	queryset.query = q

	if entity_type=='Take':# and ARGS.get('master_versions'):
		import qshot.api
		if qshot.api.RETURN_TYPE == 1: # stupid old way of getting the shots and tasks on takes
			from sqlalchemy.orm import joinedload
			queryset.query = q.options(joinedload('shots').joinedload('tasks'))
	return queryset


def _do_return(entity_type, queryset, initial_args, columns, load_id, extract_thumbnails):
	tm = time.time()
	import qshot.api as _api_init
	if _api_init.RETURN_TYPE == 2:
		import qshot.api.entitylist as ent
		queryresult_class = ent._get_class(entity_type)
	else:
		if entity_type == 'Shot':
			import qshot.api.shot as api_shot
			queryresult_class = api_shot.ShotQueryResult
		else:
			queryresult_class = QueryResult2

	print ' -- TIME queryresult', round(time.time()-tm, 3)
	return queryresult_class(queryset, initial_args, columns, load_id, extract_thumbnails)

from UserList import UserList
import qshot


def _cleanup_(func):
	def wrapper(selfie, *args, **kw):
		if getattr(selfie, '_expired', False):
			raise Exception('Expired')
		res = func(selfie, *args, **kw)
		selfie._records = None
		selfie._data = None
		selfie._raw = None
		selfie._count = None
		return res
	return wrapper

class QueryResult2(object):
	def __init__(self, queryset, initial_args, columns, load_id, extract_thumbnails, _timing=None):
		self.load_id = load_id
		self._initial_args = initial_args
		self._queryset = queryset
		#self._columns = columns
		self._config = {'extract_thumbnails':extract_thumbnails}
		self._timing = _timing or {'execute':0, 'extract':0}
		self._SHITFUCK_ITER_HACK = False

		self._data = None
		self._records = None
		self._raw = None
		self._cunts = None
		self._count = None
		self._cunt = None

		self.connection = None

	def __getitem__(self, key):
		if key == 'data':
			return self.data
		elif key == 'records':
			return self.records
		elif isinstance(key, (int,long)):
			return self.raw[key]
		elif isinstance(key, slice):
			return self.raw[key]
		else:
			raise TypeError(str(key))

	def __iter__(self):
		if self._raw is None:
			raise Exception('query hasnt been executed; cant iterate')
		return iter(self.raw)

	def iter(self):
		"""temp backwards compat hack"""
		return iter(self.raw)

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

	def format_query(self, pretty=True):
		return self._queryset.format_query(pretty=pretty)

	def print_query(self, pretty=True, separator=''):
		self._queryset.print_query(pretty, separator)

##	def print_(self, *keys):
##		for d in self.data:
##			print d[keys[0]]


	def execute(self, expire=_DEFAULT_EXPIRE, whats_this='',
		        session=None, connection=None, overwrite=False):
		"""
		Compile a ``QuerySet`` to a standard SQL SELECT statement and execute it.
		This is significantly faster than using SqlAlchemy.

		By default, a new connection is opened and closed for each query.
		You can save a small amount of time (usually less than a tenth of a second)
		by reusing the same database connection.

		Also by default, the QueryResult is expired imediately once the data has
		been fetched. This means that no references to the connection or the
		``QuerySet`` is kept on the ``QueryResult`` object.

		This method uses MySQLdb unless an SqlALchemy ``session`` object is passed.
		"""
		self._errorcheck(expire, whats_this, overwrite)
		self._querystring = _sqh.format_query(self._queryset.query)

		self._wrapper = db.ConnectionWrapper(self._querystring,
				                             whats_this,
				                             connection,
				                             session,
				                             _timing=self._timing)

		self._raw = self._wrapper.result

		self._add_some_shit_and_make_nice()
		if expire:
			self.expire()
		return self

	def execute2(self, connection_or_expire=True):
		if connection_or_expire not in (None,True,False):
			self.execute(connection=connection_or_expire)
		else:
			self.execute(expire=connection_or_expire)
		return self


	def _add_some_shit_and_make_nice(self):
		if self._raw and 'project_id' in self._raw[0].keys():
			# THIS IS GODDAMN FUCKING STUPID
			tmxx = time.time()
			for row in self._raw:
				if row['project_id']:
					project = PROJECTCACHE.get(row['project_id'])
					row['project'] = project
				else:
					row['project'] = None

				#row['project'] = self.cache('Project', row['project_id'])
			#print '            STUPID PROJECT CACHE', round(time.time()-tmxx, 3)

		for row in self._raw:
			row['entity_type'] = self._queryset.table.__tablename__

		if self._queryset.entity_type in ['V NO FUCK YOU ersion', 'Task']:
			# this may fail if we're only fetching subset of columns
			try:
				self.sort_by(['link', 'step'], in_place=False)
			except qshot.FilterError:
				pass

	def expire(self):
		"""Remove references to the ``QuerySet``, ``ConnectionWrapper``, close any
		open database connections on object, and clear ``self._records``'"""
		if self._wrapper:
			tm = time.time()
			self._wrapper.close()
			self._wrapper = None
			self._timing['close'] = round(time.time()-tm, 3)

		for k in ('_queryset', '_data', '_records'):
			if hasattr(self, k):
				setattr(self, k, None)

		self._count = len(self._raw)
		self._expired = True


	@_cleanup_
	def group_by(self, *columns):
		self._queryset.group_by(*columns)

	@_cleanup_
	def order_by(self, *columns):
		self._queryset.order_by(*columns)

	@_cleanup_
	def	add_expressions(self, *expressions):
		self._queryset.add_expressions(*expressions)

	@_cleanup_
	def add_text_search(self, entity_type, text):
		self._queryset.add_expressions(entity_type, text)

	@_cleanup_
	def add_project(self, project):
		self._queryset.add_project(project)

	@_cleanup_
	def include_ids(self, ids):
		self._queryset.include_ids(ids)

	@_cleanup_
	def add_linked(self, linked, goddamn_linked_task_cocksucker):
		self._queryset.add_linked(linked, goddamn_linked_task_cocksucker)

	@_cleanup_
	def add_joins(self, joins):
		self._queryset.add_joins(add_joins)

	@_cleanup_
	def add_filter(self, *args):
		self._queryset.filter(*args)

	@_cleanup_
	def join(self, attrs, filters=None):
		self._queryset.join(*args)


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
			if 'count_1' in x:
				# taskbox count shit
				continue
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


						step = _config_tasks.STEPS3[link_type].get(x['step'])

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

	def _errorcheck(self, expire, whats_this, overwrite):
		if self._raw is not None and not overwrite:
			raise QueryError('Query has already been executed')
		if isinstance(whats_this, bool) or isinstance(expire, basestring):
			raise TypeError('expire/whats_this')

		if self._queryset.args['joinedload']==_NO_VALUE:
			self._queryset.args['joinedload'] = False # breakpoint

		if self._queryset.args['joinedload']:
			raise QueryError('Queries that have joinedload can only be executed through SqlALchemy')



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
	#print '--CONNECT--',round(time.time()-tm, 3)
	#return connection, cursor

"""
queries:
reader._fetch_linked_tasks #348239
"""
def execute_query(querystring, cursor=None, timing=None, caller=''):
	"""Execute a query using MySQLdb directly.
	Connecting with MySQLdb is slightly faster than using an SqlALchemy session."""
	#print 'host', db.mysql_hostname
	timing = timing or {}
	tm_total = time.time()
	if DB['connection']:
		tm = time.time()
		DB['connection'].commit()
		DB['connection'] = None
		timing['execute_query > commit'] = round(time.time()-tm, 4)
		#print ' --COMMIT---',round(time.time()-tm, 3)
	if not DB['connection']:
		_connect()

	tm = time.time()
	DB['cursor'].execute(querystring)
	timing['execute_query > cursor.execute'] = round(time.time()-tm, 4)

	tm = time.time()
	records = DB['cursor'].fetchall()
	timing['execute_query > cursor.FETCH'] = round(time.time()-tm, 4)
	#print '--FETCH--',round(time.time()-tm, 3),'\n'

##	tm = time.time()

##	if AUTO_CLOSE:
##		DB['connection'].close()
##		DB['connection'], DB['cursor'] = None, None

	if timing:
		timing['execute_query total']	= time.time()-tm_total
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