import time
from UserList import UserList
import qshot as _qshot
import qshot.api._base as _base
import qshot.api.find as _api_find
from qshot.api.find import find as _find
import qshot.api.db as _db
import qshot.sql.helpers as _sqh
import qshot.sql.model as m
import qshot.entities.version.model as vmodel

import qshot.api as _api
_api.RETURN_TYPE  = 2
DEFAULT_EXPIRE = False
AUTO_EXECUTE = True

import qshot.api.cache as api_cache
PROJECTCACHE = api_cache.ProjectCache()

class _basebase(object):
	@property
	def _table(self):
		return m.TABLES[self.entity_type]
	@property
	def _schema(self):
		return m.TABLES[self.entity_type].get_column_info()

class Entity(_basebase):
	entity_type = None

	def __init__(self, data):
		self.__dict__ = data
		self._columns = data.keys()
		self.NAME = '%s (%s/%s)' % (self.projectname, self.code, self.id)
		self.entity_type = self.entity_type

	def __repr__(self):
		classname = self.__class__.__name__
		if classname=='Entity':
			classname = 'Entity (%s)' % self.entity_type
		return '<%s %s (%s/%s)>' \
	           % (classname, self.code, self.projectname, self.id)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		else:
			raise AttributeError(key)

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __contains__(self, key):
		return key in self.__dict__

	def copy(self):
		data = self.__dict__.copy()
		entity = self.__class__(data)
		return entity

	def update(self, data):
		"""Similar to ``dict.update``"""
		self.__dict__.update(data)

	def get(self, key, default=9393820129):
		if key not in self.__dict__:
			if default != 9393820129:
				return default
			raise KeyError(key)
		else:
			return self.__dict__[key]

	@property
	def thumbnail(self):
		if isinstance(self._thumbnail, basestring):
			from qshot import Path
			import datetime
			self._thumbnail = eval(self._thumbnail)
		return self._thumbnail

class _List_BaseClass(object):
	def __repr__(self): return repr(self.data)
	def __lt__(self, other): return self.data <  self.__cast(other)
	def __le__(self, other): return self.data <= self.__cast(other)
	def __eq__(self, other): return self.data == self.__cast(other)
	def __ne__(self, other): return self.data != self.__cast(other)
	def __gt__(self, other): return self.data >  self.__cast(other)
	def __ge__(self, other): return self.data >= self.__cast(other)
	def __cast(self, other):
		if isinstance(other, UserList): return other.data
		else: return other
	def __cmp__(self, other):
		return cmp(self.data, self.__cast(other))
	__hash__ = None # Mutable sequence, so not hashable
	def __contains__(self, item): return item in self.data
##	def __len__(self): return len(self.data)
	def __getitem__(self, i): return self.data[i]
##	def __setitem__(self, i, item): self.data[i] = item
##	def __delitem__(self, i): del self.data[i]
	def __getslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		return self.__class__(self.data[i:j])
	def __setslice__(self, i, j, other):
		i = max(i, 0); j = max(j, 0)
		if isinstance(other, UserList):
			self.data[i:j] = other.data
		elif isinstance(other, type(self.data)):
			self.data[i:j] = other
		else:
			self.data[i:j] = list(other)
	def __delslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		del self.data[i:j]
##	def __add__(self, other):
##		if isinstance(other, UserList):
##			return self.__class__(self.data + other.data)
##		elif isinstance(other, type(self.data)):
##			return self.__class__(self.data + other)
##		else:
##			return self.__class__(self.data + list(other))
##	def __radd__(self, other):
##		if isinstance(other, UserList):
##			return self.__class__(other.data + self.data)
##		elif isinstance(other, type(self.data)):
##			return self.__class__(other + self.data)
##		else:
##			return self.__class__(list(other) + self.data)
##	def __iadd__(self, other):
##		if isinstance(other, UserList):
##			self.data += other.data
##		elif isinstance(other, type(self.data)):
##			self.data += other
##		else:
##			self.data += list(other)
##		return self
##	def __mul__(self, n):
##		return self.__class__(self.data*n)
##	__rmul__ = __mul__
##	def __imul__(self, n):
##		self.data *= n
##		return self

	def _type_check(self, other):
		if isinstance(other, (list,set,tuple)):
			for x in other:
				self._type_check(x)
		else:
			if self.entity_type != other.entity_type:
				raise TypeError(('Cannot add entities of type %s to an EntityList '
				                 'of type %s') % (other.entity_type, self.entity_type))

	def append(self, item):
		self._type_check(item)
		self.data.append(item)

	def insert(self, i, item):
		self._type_check(item)
		self.data.insert(i, item)

##	def pop(self, i=-1): return self.data.pop(i)
##	def remove(self, item): self.data.remove(item)
##	def count(self, item): return self.data.count(item)
##	def index(self, item, *args): return self.data.index(item, *args)
##	def reverse(self): self.data.reverse()
	def sort(self, *args, **kwds): self.data.sort(*args, **kwds)

	def extend(self, other):
		if isinstance(other, UserList):
			other = other.data
		if not other.entity_type == self.entity_type:
			raise TypeError('Cannot add entities of type %s to an EntityList of type %s')
		self.data.extend(other)

import UserList
class EntityList(_List_BaseClass, _basebase):
	__entity_class__ = Entity
	entity_type = None

	def __init__(self,
	             queryset=None,
	             initial_args=None,
	             columns=None,
	             load_id=None,
	             extract_thumbnails=None,
	             _timing=None,
	             auto_execute = AUTO_EXECUTE,
	             empty = False):
		if empty:
			self._records, self._raw = [], []
			return
		#if not queryset:
##		if isinstance(queryset, list):
##			self._raw = queryset[:]
##			self.entity_type = queryset[0]['entity_type']
##			for k in ('_queryset','_config','_records','_connection'):
##				self.__dict__[k] = None
##				self.DICT = self.__dict__
##				return

		self._queryset = queryset
		if queryset:
			self.entity_type = self._queryset.entity_type
		else:
			self.entity_type = self.__class__.__name__.replace('List','')
			if self.entity_type == 'Entity':
				self.entity_type = None

		#self._columns = columns
		self._config = {'extract_thumbnails':extract_thumbnails,
		                'initial_args': initial_args,
		                'auto_execute': auto_execute,
		                'load_id': load_id}
		self._timing = _timing or {'execute':0, 'extract':0}

		self._records = None
		self._raw = None
		self._connection = None
		self.DICT = self.__dict__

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

	def __getitem__(self, key):
		if isinstance(key, (int,long)):
			if self._raw is None:
				if not self._config['auto_execute']:
					raise Exception('Query has not been executed') # wing silly
				else:
					self.execute()
			return self._raw[key]
		raise AttributeError(key)


	@property
	def data(self):
		if self._raw is None:
			if getattr(self, '_expired', None):
				raise QueryError('Query has expired')
			if self._config['auto_execute']:
				self.execute()
			else:
				raise QueryError('Query has not been executed')
		return self._raw

	def __len__(self):
		"""
		I have a class that contains a database query result, which inherits from UserList.
		The actual query is is executed when the user
		calls len(instance), instance[n] or iterates it
		"""
		#if self._raw is None and not self._config['auto_execute']:
		#	raise Exception('Query has not been executed')
		return len(self.data)

##	def __iter__(self):
##		return iter(self._DATA())

##	def __getslice__(self, i, j):
##		i = max(i, 0)
##		j = max(j, 0)
##		new = self.__class__(None, None, None, None, None)
##		new._raw = self._DATA()[i:j]
##		return new


	def __limit(self, limit):
		self.total_count = int(self._queryset.query.count())
		self._queryset.query = self._queryset.query.limit(limit)
		self._count = int(self._queryset.query.count())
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
		for d in self._raw:
			print d[keys[0]]


	def execute(self, expire=DEFAULT_EXPIRE, whats_this='',
		        session=None, connection=None):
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
		self._errorcheck(expire, whats_this)
		self._querystring = _sqh.format_query(self._queryset.query)

		self._connection = _db.ConnectionWrapper(self._querystring,
				                             whats_this,
				                             connection,
				                             session,
				                             _timing=self._timing)

		self._raw = self._connection.result

		self._add_some_shit_and_make_nice()
		if expire:
			self.expire()
		return self

	def execute2(self, connection_or_expire=True):
		print 'EXECUTE2'
		if connection_or_expire not in (None,True,False):
			self.execute(connection=connection_or_expire)
		else:
			self.execute(expire=connection_or_expire)
		return self


	def _add_some_shit_and_make_nice(self):
		#for row in self._raw:
		if self._raw:# and 'project_id' in self._raw[0].keys():
			# THIS IS GODDAMN FUCKING STUPID
			import qshot.api.cache as api_cache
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
			row['entity_type'] = self.entity_type

##		if self.entity_type in ['V NO FUCK YOU ersion', 'Task']:
##			# this may fail if we're only fetching subset of columns
##			try:
##				self.sort_by(['link', 'step'], in_place=False)
##			except:# _qshot.FilterError:
##				pass

		if self.__entity_class__:
			for i, x in enumerate(self._raw):
				if not isinstance(x, self.__entity_class__):
					self._raw[i] = self.__entity_class__(x)

		self.by_id = {}
		self.by_code = {}
		for i, x in enumerate(self._raw):
			self.by_id[x['id']] = x
			self.by_code[x['code']] = x



	def _inject_data(self, data, raw=True, make_nice=True):
		self._raw = data
		self._expired = True
		self._count = len(data)
		if make_nice:
			self._add_some_shit_and_make_nice()
		else:
			raise Exception('always make nice')
		return self

	def expire(self):
		"""Remove references to the ``QuerySet``, ``ConnectionWrapper``, close any
		open database connections on object, and clear ``self._records``'"""
		if self._connection:
			tm = time.time()
			self._connection.close()
			self._connection = None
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

	def _errorcheck(self, expire, whats_this):
		if isinstance(whats_this, bool) or isinstance(expire, basestring):
			raise TypeError('expire/whats_this')

		if self._queryset.args['joinedload']==_qshot.NO_VALUE:
			self._queryset.args['joinedload'] = False # breakpoint

		if self._queryset.args['joinedload']:
			raise QueryError('Queries that have joinedload can only be executed through SqlALchemy')

	# silly helper methods
	@property
	def codes(self):
		return [x.code for x in self]
	@property
	def ids(self):
		return [int(x.id) for x in self]
##	@property
##	def by_project(self):
##		return [x.code for x in self]

	def collate(self, key):
		values = []
		for x in self:
			if key not in x:
				raise KeyError('%s key not in %s' % (key,x))
			value = x[key]
			if isinstance(value, list):
				values.extend(value)
			else:
				values.append(value)
		return values

def __mixins(): pass

class _TaskMixin(object):

	def fetch_tasks(self, print_=False, AND_THEN_SOME_MORE_COLUMNS=''): # todo: handle when wmpty shotlist, no tasks, etc
		if print_:
			print 'FETCH TASKS: '
		etype = self.entity_type.lower()
		import qshot.reader2 as read
		entities = self
		if isinstance(self, Entity):
			entities = [self]
		tasks_by_shot =\
		    read.__fetch_many_to_many_tasks(self.entity_type, entities, inject=False,
		                             caller='_TaskMixin.fetch_tasks',
		                             AND_THEN_SOME_MORE_COLUMNS=AND_THEN_SOME_MORE_COLUMNS)
		TM = time.time()
		tasks = []
		for fiskefett in tasks_by_shot.values():
			tasks.extend(fiskefett)

		tm = time.time()
		all_tasks = TaskList()._inject_data(tasks)
		if print_:
			print '    fetch_tasks A inject: %s sec' % (round(time.time()-tm, 3))
		tm = time.time()

		# merge tasks and shots so that tasks have a shot entry and shots have a task list
		enttype = self.entity_type.lower()
		_base.merge_one_to_many(one_list=entities, one_key='tasks',
		                        many_list=all_tasks, many_key=enttype, 
		                        match_on=enttype+'_id')
		if print_: print '    fetch_tasks B merge: %s sec' % (round(time.time()-tm, 3))
		tm = time.time()

		# map the 'tasks' entries on each shot to TaskList
		for x in entities:
			tasks = x.tasks
			x.tasks = TaskList()
			x.tasks._inject_data(tasks, make_nice=True)

			if 'qshot-dev' in tasks:
				x.TASKS = dict((t.step, t) for t in x.tasks) # just to make life easy
		if print_:
			print '    fetch_tasks C cast: %s sec' % round(time.time()-tm, 3)
			print 'fetch %i tasks: %s sec total' % (len(all_tasks), round(time.time()-TM, 3))
		return all_tasks



class _ShotMixin(object):
	# Project.fetch_shots()
	# Sequence.fetch_shots()
	# Scene.fetch_shots()
	def _fetch_other_side(self, link_type, return_class,
	           relation_column='', connection=None):
		if self.data == []:
			return return_class(empty=True)
		relation_column = relation_column or self.entity_type.lower()+'_id' # shot_id
		this_side_ids = [x.id for x in self]
		other_side = _find(link_type,
		                   [[relation_column, 'is', this_side_ids]])
		return other_side

	def fetch_shots(self, connection=None):
		other_side = self._fetch_other_side('Shot', ShotList)

		# Merge sequence and shots, so that each shot has a sequence entry,
		# and each sequence has shots entry
		# >>> merge_one_to_many(one_list, one_key, many_list, many_key, match_on)
		_base.merge_one_to_many(self, 'shots',
		                        other_side, 'sequence', 'sequence_id')
		return other_side

def __entities(): pass

class ProjectEntity(Entity):
	entity_type = 'Project'
class ProjectList(EntityList):
	entity_type = 'Project'
	__entity_class__ = ProjectEntity

class UserEntity(Entity):
	entity_type = 'User'
class UserList(EntityList):
	entity_type = 'User'
	__entity_class__ = UserEntity


class AssetEntity(Entity, _TaskMixin):
	entity_type = 'Asset'

class AssetList(EntityList, _TaskMixin):
	entity_type = 'Asset'
	__entity_class__ = AssetEntity

	def fetch_shots(self):
		import qshot.api.entitylist_scratch
		return qshot.api.entitylist_scratch._fetch_many_to_many(self)

def __seq_shot_take_version(): pass

class SequenceEntity(Entity, _TaskMixin, _ShotMixin):
	entity_type = 'Sequence'
class SequenceList(EntityList, _TaskMixin, _ShotMixin):
	entity_type = 'Sequence'
	__entity_class__ = SequenceEntity



class ShotEntity(Entity, _TaskMixin):
	entity_type = 'Shot'

	def __init__(self, data):
		super(ShotEntity, self).__init__(data)
		FUCKERS = {}
		if data['projectname'] == 'knutsen':
			for k in data.keys():
				if any([k.startswith(x) for x in ('sm_','vfx_','sched_','shoot_')]):
					del(data[k])
			if k not in self._schema:
				FUCKERS[k] = data.pop(k)
		self._fuckers = FUCKERS


class ShotList(EntityList, _TaskMixin):
	entity_type = 'Shot'
	__entity_class__ = ShotEntity
	def __init__(self, *args, **kwargs):
		super(ShotList, self).__init__(*args, **kwargs)

##	def fetch_master_versions(self, step, all_columns = True,
##	                          inject=True, inject_thumbnail=None):
##		import qshot.reader_new as rd
##		versions = rd.add_master_version_to_shot(self.raw, step,
##		                                         all_columns = all_columns,
##		                                         inject = inject,
##		                                         inject_thumbnail = inject_thumbnail,
##		                                         caller = 'ShotQueryResult.fetch_master_versions')
##		return versions

	def fetch_versions(self):
##		versions = api_find.find('Version',
##	                     step = step,
##	                     shot_id = [s['id'] for s in self.shit]])
		versions = api_find.find('Version',
		                         ['shot_id', 'is', [s['id'] for s in self.shit]])
		versions_by_shot = {}
		for v in versions.shit:
			versions_by_shot.setdefault(v['shot_id'], [])
			versions_by_shot[v['shot_id']].append(v)
		for s in self.shit:
			s['versions'] = versions_by_shot.get(s['id'], [])

	def fetch_master_versions(self, step='date',
	                          columns = None,
	                          inject = True,
	                          inject_thumbnail = None,
	                          caller = ''):
		caller += 'ShotQueryResult.fetch_master_versions > '
		import qshot.reader_new as read
		reload(read)
##		if columns is None:
##			columns = True
##		elif columns not in (1,0,True,False):
##			raise qshot.ArgumentError('column fanciness not implemented')

		return read.add_master_version_to_shot(self, step, inject,
		                                       inject_thumbnail, columns, caller)

	def __fetch_takes_previous(self):
		import qshot.api.entitylist_scratch
		return qshot.api.entitylist_scratch.fetch_takes(self)

	def fetch_takes(self):
		import qshot.api.entitylist_scratch
		return qshot.api.entitylist_scratch._fetch_many_to_many(self, 'Take')

	@property
	def frames(self):
		dur = 0
		for x in self:
			if not x.cut_duration:
				raise ValueError('cut_duration not set on all shots')
			dur += x.cut_duration
		return int(dur)



class MovieEntity(Entity):
	entity_type = 'Movie'
	@property
	def info(self):
		if self._info:
			return eval(self._info)
		return {}

	@property
	def size(self):
		if self.size_bytes:
			import qshot.lib.qpath.pathstr as pathstr
			return pathstr.size_pretty(None, self.size_bytes)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movie. Equivalent
		to ``api.movie.set_movie_info``."""
		import qshot.api.movie
		qshot.api.movie.set_movie_info(self)


class MovieList(EntityList):
	entity_type = 'Movie'
	__entity_class__ = MovieEntity

	def __init__(self, *args, **kwargs):
		super(MovieList, self).__init__(*args, **kwargs)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movies in list.
		Same as ``api.movie.set_movie_info``."""
		import qshot.api.movie
		qshot.api.movie.set_movie_info(self)

class VersionEntity(Entity):
	entity_type = 'Version'

	def __init__(self, *args, **kwargs):
		Entity.__init__(self, *args, **kwargs)
		self.PATH = vmodel.pathXX(self.__dict__)

	def edit_info(self, separator=''):
		from qshot.lib.edl import f2t
		if 'shot' in self:
			v,s = self, self.shot
			text = \
			"""{code}
	Shot/Version Start: {s_in}/{v_in} - {tc_s_in} / {tc_v_in}
	Shot/Version End:   {s_out}/{v_out} - {tc_s_out} / {tc_v_out}
	Shot Edit In:       {edit_in} - {tc_edit_in}
	Shot Edit Out:      {edit_out} - {tc_edit_out}""".format(
			    code = v.code,
			    s_in=s.cut_in,            s_out=s.cut_out,
			    v_in=v.source_in,         v_out=v.source_out,
			    edit_in=s.edit_in,        edit_out=s.edit_out,
			    tc_edit_in=f2t(s.edit_in or 0),tc_edit_out=f2t(s.edit_out or 0),
			    tc_s_in=f2t(s.cut_in or 0),    tc_s_out=f2t(s.cut_out or 0),
			    tc_v_in=f2t(v.source_in or 0), tc_v_out=f2t(v.source_out or 0))
			if v.length is not None and s.cut_duration is not None and v.length != s.cut_duration:
				text += '\n\tShot/Version Length: {0}/{1} - DIFFERENCE: {2}'.format(s.cut_duration, v.length,
				                                                                    (v.length-s.cut_duration))
			else:
				text += '\n\tLength: %s' % s.cut_duration
		else:
			text = \
			"""{code}
	Start: {v_in} - {tc_v_in}
	End: {v_out} - {tc_v_out}
	Length: {v_length}""".format(
			                 code = v.code,
			                 v_in=v.source_in,         v_out=v.source_out,
			                 tc_v_in=f2t(v.source_in), tc_v_out=f2t(v.source_out))

		if separator:
			text += '\n'+separator*50
		return text

class VersionList(EntityList):
	entity_type = 'Version'
	__entity_class__ = VersionEntity

	def __init__(self, *args, **kwargs):
		EntityList.__init__(self, *args, **kwargs)

##	def _add_some_shit_and_make_nice(self):
##		super(VersionList, self)._add_some_shit_and_make_nice()
##		import qshot.entities.version.model as vmodel
##		for v in self._raw:
##			# temp
##			v['PATH'] = vmodel.pathXX(v)


	def _fetch(self, link_type, return_class,
	           relation_column='', connection=None):
		if self.data == []:
			return []
		relation_column = relation_column or link_type.lower()+'_id' # shot_id

		this_side_versions = dict((x[relation_column],x) for x in self._raw)
		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])

		connection = connection or _db.ConnectionWrapper()
		statement = 'SELECT * FROM %s WHERE id IN (%s)'\
		              % (link_type, ','.join(map(str,ids)))

		other_side = connection.execute(statement, entity_type=link_type)
		entitylist = return_class()._inject_data(other_side)
		return entitylist

	def fetch_shots(self, connection=None):
		other_side = self._fetch('Shot', ShotList)

		orphans = [x for x in self._raw if not x['shot_id']]
		if orphans:
			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]

		# Merge versions and shot, so that each version has a shot entry.
		# DO NOT do the same on the shot side, since we can't be certain that we
		# have all versions
		_base.merge_one_to_many(other_side, None,
		                        self, 'shot', 'shot_id')
		return other_side

	def fetch_movies(self, connection=None):
		ids = [x['id'] for x in self._raw]
		movies = _api_find.find('Movie', version_id=ids).execute()
		_base.merge_one_to_many(self._raw, 'movie',
		                        movies._raw, 'version', 'version_id')
		for x in self._raw:
			if x['movie']:
				x['movie'] = x['movie'][0]
		return movies

##		link_type = 'Shot'
##		relation_column = link_type.lower()+'_id' # shot_id
##
##		this_side_versions = dict((x[relation_column],x) for x in self._raw)
##		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])
##
##		orphans = [x for x in self._raw if not x[relation_column]]
##		if orphans:
##			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]
##
##		connection = connection or _db.ConnectionWrapper()
##
##		other_side = connection.execute('SELECT * FROM Shot WHERE id IN (%s)'\
##		                                % ','.join(map(str,ids)),
##		                                entity_type = 'Shot')
##
##		# Merge versions and shot, so that each version has a shot entry.
##		# DO NOT do the same on the shot side, since we can't be certain that we
##		# have all versions
##		_base.merge_one_to_many(other_side, None,
##		                        self._raw, 'shot', 'shot_id')
##		#by_code = dict((v['code'],v) for v in self._raw)
##		for v in self._raw:
##			v['shot']['project'] = v['project']
##		shotlist = ShotList()
##		shotlist._raw = other_side
##		return shotlist


class TakeEntity(Entity):
	entity_type = 'Take'
class TakeList(EntityList):
	entity_type = 'Take'
	__entity_class__ = TakeEntity

def __gallery_task_note_tag(): pass


class GalleryEntity(Entity):
	entity_type = 'Assetfile'
class GalleryList(EntityList):
	entity_type = 'Assetfile'
	__entity_class__ = GalleryEntity


class TaskEntity(Entity):
	entity_type = 'Task'

class TaskList(EntityList):
	entity_type = 'Task'
	__entity_class__ = TaskEntity

	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)


class NoteEntity(Entity):
	entity_type = 'Note'

class NoteList(EntityList):
	entity_type = 'Note'
	__entity_class__ = NoteEntity

	"""Just trying out"""
##	def __init__(self, data):
##		super(NoteList, self).__init__(data)
##		import datetime as dt
##		self._object_created = dt.datetime.now()

	def fetch_replies(self, connection=None):
		if not self._raw:
			return self
		notedict = dict((x['id'],x) for x in self._raw)
		connection = connection or _db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
			                         % ','.join(map(str,notedict.keys())))
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self

def __ENTITY_TYPES(): pass

ENTITY_TYPES = {
    'Project':  [ProjectList,  ProjectEntity],
    'User':     [UserList,     UserEntity],
    'Asset':    [AssetList,    AssetEntity],
    'Sequence': [SequenceList, SequenceEntity],
    'Shot':     [ShotList,     ShotEntity],
    'Assetfile':[GalleryList,  GalleryEntity],
    'Version':  [VersionList,  VersionEntity],
    'Note':     [NoteList,     NoteEntity],
    'Movie':    [MovieList,    MovieEntity],
    'Task':     [TaskList,     TaskEntity],
    'Take':     [TakeList,     TakeEntity]
}

def _get_class(entity_type, entitylist=True):
	if entity_type in ENTITY_TYPES:
		listclass, entityclass = ENTITY_TYPES[entity_type]
	else:
		listclass, entityclass = EntityList, Entity
	if entitylist:
		return listclass or EntityList
	else:
		return entityclass or Entity

if __name__=='__main__':
	assets = _api_find.find('Asset', projectname='knutsen',
	                       type='char')
	tasks =  assets.fetch_tasks()
	assets[1]
	for s in assets:
		print s['code']
	assets

##if __name__=='__main__':
##	shots = _api_find.find('Shot', projectname='knutsen',
##	                       seqname='q002.0')
##	shot_tasks =  shots.fetch_tasks()
##	shots[1]
##	for s in shots:
##		print s['code']
##	shots