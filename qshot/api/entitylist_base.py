__all__ = ['Entity','EntityList']

import time, sys
from UserList import UserList
import warnings

import qshot as _qshot
from qshot import constants as c
from sqlalchemy.orm import class_mapper
from qshot.sql import TABLES_JOIN as _TABLES_JOIN
import qshot.sql.model as m
import qshot.sql.helpers as _sqh
from qshot.sql.schema import SCHEMA as _SCHEMA

import db as _db
from qshot import sdict as _sdict
from find import find as _find
from find import find_one as _find_one
import qshot.config_tasks as config_tasks
from query import QuerySet
try:
	import cache as _api_cache
except:
	import entities.cache as _api_cache

_DEFAULT_EXPIRE = False
_AUTO_EXECUTE = True
_MAX_REPR_LIST_LENGTH = 20
RELX = _qshot.RELX

class _basebase(object):
	_call_counter = 0
	@property
	def _table(self):
		return m.TABLES[self.entity_type]

	_projectcache = None
	@property
	def projectcache(self):
		if not self._projectcache:
			self._projectcache = _api_cache.ProjectCache()
		return self._projectcache

	#  2016.06-m2m
	def _fetch_one_to_many(self, link_type,
	                       filters_not_implemented = None,
	                       relation_column = '',
	                       set_attribute = True,
	                       set_backref = True,
	                       backref_attr_on_parent = '',
	                       #backref_attr_on_child = '',
	                       order_by = ''):
		"""
		** ``backref_attr_on_parent``**
		The column on this side that we are fetching linked entities for. This is
		set automatically to ``{link_type}s`` when not specified by user. For
		example, when calling ``ShotEntity._fetch_one_to_many('Task')``,
		it is set to ``tasks``."""
		import qshot.sql.util.introspect as _introspect # avoid circular dependency

		# TODO: Merge this with Entity.fetch_children()
		assert isinstance(link_type, str), TypeError('link_type')
		assert filters_not_implemented is None, TypeError('filters_not_implemented')
		if isinstance(self, EntityList) and self._raw == []:
			raise Exception('this %s is empty' % self.__class__.__name__)

		args = locals().copy()
		del(link_type, filters_not_implemented, relation_column, set_attribute,
		    set_backref, backref_attr_on_parent, order_by, args['self'])

		# attr_on_parent - eg self=Shot, args['link_type']='Versioons' > Shot.tasks
		# Should use inspection for this
		attr_on_parent = (args['backref_attr_on_parent'] \
	                      or args['link_type'].lower()+'s')

		# assert that the requested column is in fact a o2m column
		_introspect.is_one_to_many(self.entity_type, attr_on_parent, raise_on_error=True)

		if not args['order_by']:
			args['order_by'] = {'Version': 'newest',
		                        'Movie': 'file_date',}.get(args['link_type'], 'code')

		if not args['relation_column']:
			args['relation_column'] = self.entity_type.lower()+'_id' # shot_id
		this_side_ids = [x.id for x in self] if isinstance(self, EntityList) else [self.id]

		# Pass project as well, so that we can use project specific model settings
		# (deferred columns etc). Fo EntityLists, we only do this if all members of
		# EntityList belong to same project
		project = self._get_project(only_if_single=True)
		find_args = {'entity_type':  args['link_type'],
	                 'magic':        args['filters_not_implemented'],
	                 'fancyfilters': [[args['relation_column'], 'is', this_side_ids]],
	                 'query_magic':  {'project': project},
	                 'order_by':     args['order_by'],
	                 'query_name':   'q::_fetch_one_to_many'}
		other_side = _find(**find_args)

		prop = class_mapper(m.TABLES[self.entity_type]).get_property(attr_on_parent)
		if isinstance(self, Entity):
			# This is used when fetching from Entity, not EntityList
			if args['set_attribute']:
				self.set_relationship_attr(attr_on_parent, other_side)
			if args['set_backref']:
				for oth in other_side:
					oth.set_relationship_attr(prop.back_populates, self)
		else:
			if args['set_attribute'] or args['set_backref']:
				# Merge sequence and shots, so that each shot has a sequence entry,
				# and each sequence has shots entry
				# >>> merge_parents_children(one_list, one_key, many_list, many_key, match_on)
				import _base

				merge = {'parents':        self,
			             'children':       other_side,
			             'attr_on_parent': None,
			             'attr_on_child':  None,
			             'match_on':       args['relation_column']}

				if args['set_attribute']:
					merge['attr_on_parent'] = attr_on_parent

				if args['set_backref']:
					# If attr_on_parent is `Shot.tasks`, for example, attr_on_child is `Task.shots`
					merge['attr_on_child'] = prop.back_populates
			_base.merge_parents_children(**merge)
		return other_side

	def _fetch_many_other_side(self, link_type, return_class,
	                           relation_column='', connection=None):
		"""
		TaskList.fetch_assets()
		ShotList.fetch_sequences()
		"""
		if isinstance(self, EntityList) and self.data == []:
			return return_class(empty=True)

		relation_column = relation_column or link_type.lower()+'_id'
		linked_ids = [x[relation_column] for x in self if x[relation_column]]
		other_side = _find(link_type, [['id', 'is', linked_ids]])
##		                    ['project_id','is',x['project_id']]])
		return other_side


	def _fetch_many_to_many(self, other_type):#, return_class=None, back_merge=False):
		"""
		Fetch entities that are linked to entities on this side in a many to many relationship.

		For example, when `self` is a list of shots and `other_type` is Asset, each shot entry
		is populated with an `asset` prtoperty, and so on. Explain more later.

		Currently this only takes the other side's type as argument, which assumes that the
		linked columns will always be named Shot.assets/Asset .shots or similar.

		other_type (str) - Entity type that we want to fetch. For example assets or notes if `self` is a shot
		here_backref (str) - Optional, not implemented. When `self` is *Task* and `other_type`
			is *User*, this is automatically set to `users`. This only needs to be specified when using
			none-standard column names.
		there_backref (str) - Optional, not implemented. The same on the other side of the relationship -
			 for example User.tasks
		"""
		# 2016-02-16 - BIGGY: put underscore first, ie ShotEntity._assets
		TM = tm = time.time()
		if isinstance(self, EntityList):
			this_by_id = dict((s.id,s) for s in self)
		else:
			this_by_id = {self.id: self}
		this_ids = this_by_id.keys()

		if not this_ids:
			return return_class(empty=True)

		#----------------------- GET LINKED ENTITIES ---------------------------
		# todo: could use linked entities here
		tm = time.time()

		there_backref = self.entity_type.lower()+'s'  # eg 'tasks' (User._tasks)
		here_backref  = other_type.lower()+'s'        # eg 'users' (Task._users)

		"""
		`all_linked_entities` - join query that fetches entities on other side
		that are linked to entities on this side, without regard to which should
		be linked to which on this side

		   _find('User', ['tasks>#>Task.id', 'is', [98297,98298,98299]])

		produces a query like this:

		    SELECT * FROM `User`
		    	INNER JOIN `x_Task_User` AS `x_Task_User_1` ON `User`.id = `x_Task_User_1`.`User_id`
		    	INNER JOIN `Task` ON `Task`.id = `x_Task_User_1`.`Task_id`
		    WHERE (`User`.retired != 1
		    		OR `User`.retired IS NULL)
		    	AND `Task`.id IN (98297,98298,98299))
		    	GROUP BY `User`.id ORDER BY `User`.code
		"""
		ugliness = there_backref + c.JOIN_OPERATOR + self.entity_type+'.id'
		all_linked_entities_filters = [[ugliness, 'is', this_ids]] # join2 - eg ['tasks>#>Task.id', 'is', [98297,98298,98299]]

		all_linked_entities = _find(other_type, all_linked_entities_filters,
		                            query_name='q::fetch_many_to_many')


		# ----------------------------------------------------------------------
		"""
		Do a join query to get the ids for entities on the other side.
		For example:

		SELECT `Task`.id AS this_id, `User`.id AS other_id
			   FROM `User`
				   INNER JOIN `x_Task_User` ON `User`.id = `x_Task_User`.`User_id`
				   INNER JOIN  `Task` ON `Task`.id = `x_Task_User`.`Task_id`
			   WHERE (`User`.retired != 1 OR `User`.retired IS NULL)
				   AND `Task`.id IN (98297,98298,98299)
		"""
		jointable          = _TABLES_JOIN[(self.entity_type, other_type)]
		jointable_this_col = self.entity_type+'_id'
		jointable_othr_col = other_type+'_id'

		format_values = dict(this = self.entity_type,
	                         other = other_type,
	                         jointable = jointable,
	                         jointable_this_col = jointable_this_col,
	                         jointable_othr_col = jointable_othr_col,
	                         this_side_ids = ','.join(map(str, this_ids)))
		m2m_query = (
	        '\nSELECT `{this}`.id AS this_id, `{other}`.id AS other_id'
	        '\n       FROM `{other}`'
	        '\n           INNER JOIN `{jointable}` ON `{other}`.id = `{jointable}`.`{jointable_othr_col}`'
	        '\n           INNER JOIN  `{this}` ON `{this}`.id = `{jointable}`.`{jointable_this_col}`'
	        '\n       WHERE (`{other}`.retired != 1 OR `{other}`.retired IS NULL)'
	        '\n           AND `{this}`.id IN ({this_side_ids})').format(**format_values)
		m2m_result = _db.execute(m2m_query)

		if isinstance(self, EntityList):
			this_by_id  = dict((x.id, x) for x in self) # all linked users, keyed by id
		else:
			this_by_id = {self.id: self}

		other_by_id = dict((x.id, x) for x in all_linked_entities) # all linked users, keyed by id
		connect_other_to_this = {} # dict of {'task_id': [user_id, user_id]}
		for rel in m2m_result:
			# m2m_result is pairs of ids - eg Task.id, User.id
			connect_other_to_this.setdefault(rel['this_id'], [])
			connect_other_to_this[rel['this_id']].append(rel['other_id'])

		for this_id, other_ids in connect_other_to_this.items():
			if not other_ids:
				raise Exception('not other_ids')

			other_entities = []
			for other_id in other_ids:
				other_entities.append(other_by_id[other_id])

			this_entity = this_by_id[this_id]
			# Set, eg, task.users to [<User bobby>, <User.billy>
			this_entity.set_relationship_attr(here_backref, other_entities)

		# Now we've connected existing `other_type` entities to entities in this
		# list, but for those that had no result, we need to set an empty
		# attribute.

		# For example, if fetching tasks on a shotlist, shot._tasks will be set
		# on each shot where corresponding tasks were found. But we must set
		# shot._tasks=[] on the ones without match.
		##self._by_code_['q001.0_s001.0'].takes
		backref_name = RELX + here_backref
		if isinstance(self, EntityList):
			for x in self:
				if backref_name not in x.__dict__:
					# todo: Return empty list of type here?
					x.__dict__[backref_name] = []
		else:
			if backref_name not in self.__dict__:
				assert len(all_linked_entities)==0
				self.__dict__[backref_name] = []

		return all_linked_entities


	def _get_project(self, only_if_single=True):
		if self.entity_type == 'Project':
			return self
		projects = [x.project for x in self] \
		    if isinstance(self, EntityList) else [self.project]
		if only_if_single and len(set(projects)) > 1:
			return None
		return projects[0]


class Entity(_basebase):

	def __init__(self, data):
		self.__class__._call_counter += 1

		for k, v in data.items():
			self.__dict__[k] = v
		#self.__dict__['_schema'] = SCHEMA[self.entity_type]

		schema = _SCHEMA[self.entity_type]

		# Some ugly stuff that is used for the time being to raise exceptions
		# when the api is accessed in wrong way. Will be improved or removed
		self.__dict__['_KoLuMnS'] = dict((k, schema.get(k, None))
		                                 for k in data.keys())
		self.__dict__['_UnKn0Wn_bOogErs'] = []

		# self.NAME is just a helper property
		try:
			if hasattr(self, 'projectname'):
				self.__dict__['NAME'] = '%s (%s/%s)' % (self.projectname, self.code, self.id)
			elif 'code' in data and 'id' in data:
				self.__dict__['NAME'] = '%s %s/%s' % (self.entity_type, self.code, self.id)
		except:
			pass

		# Compatibility hack so we dont have to check if something is an Entity
		# or SqlAlchemy record all the time:
		self.__dict__['__tablename__'] = self.entity_type

		if not hasattr(self, '_meta'):
			self.__class__._meta = {}
		self._meta.setdefault('entity_type', self.entity_type)
		self._meta.setdefault('virtual_columns', [])
		self._meta.setdefault('custom_columns', [])

		if 'class' not in self._meta:
			self._meta.update({
			    'class': self.__class__,
			    'schema': schema,
			    'entity_type': self.entity_type,
			    'extra_shitbang': [
			        #'_schema',
			        'NAME',
			        '_KoLuMnS',
			        '_tasks',
			        'entity_type',

			        '  _loadProgressively 1',
			        '_debug_task_property',

			        'oldest_str',
			        'newest_str',
			        '_html_summary_dates',
			        '_html_summary_frames',
			        '_html_summary_data',
			        '_html_summary_frames',
			    ]})
##		if self._meta['virtual_columns']:
##			self.__dict__.update(dict((RELX+x,None) for x in self._meta['virtual_columns']))

##			self.__class__._meta = {
##			    'class': self.__class__,
##			    'virtual_columns': getattr(self, '_virtual_columns', []),
##			    'custom_columns': getattr(self, '_custom_columns', [])}



	def __setattr__(self, key, value):
		"""Monitor what attrs are set on object very strictly. This has no real
		purpose - it's just to track which attrs are set until the api design
		has been settled"""
		if key == '__dict__':
			self.__dict__ = value
		meta = self._meta
		if key not in meta['schema'] \
		   and key not in meta['custom_columns'] \
		   and key not in meta['extra_shitbang'] \
		   and not key.startswith('Version>')\
		   and key not in ('_fuckers','PATH','_path','_inject_debug_data',
		                   'thumbnail', '_thumbnail', 'source_path', 'set',
		                   '_thumbnail_decoded', 'version_latest','shot_count')\
		   and key not in ['So','SoSu','Lu','LuSu','Re',
		                   'Vi','ViSu','Wid','Plo','Em']:
			print 'Entity.__setattr__', key
		self.__dict__[key] = value

		# fastgrid
		if key in meta['schema']:
			if meta['schema'][key]['relationship']\
			   and key!='project':
				raise Exception('RELATIONSHIP ATTR: %s' % key)
			else:
				# /fastgrid
				self._KoLuMnS[key] = meta['schema'][key]

		elif key[1:] in meta['schema'] \
		     and meta['schema'][key[1:]]['type'] == 'RelationshipProperty':
			self._KoLuMnS[key] = 'relationship'

		elif key in meta['custom_columns']:
			self._KoLuMnS[key] = None

		elif key not in meta['extra_shitbang'] \
		     and key not in ('_fuckers','PATH','_inject_debug_data'):
			self._UnKn0Wn_bOogErs.append((key, value)) # bug d89381

	def _setattr(self, key, value):
		self.__dict__[key] = value
		self._KoLuMnS[key] = 'setattr'

	__setitem__ = __setattr__

##	def inject_buggers(self, data):
##		for k,v in data.items():
##			self.__setattr__(k, v)

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		return getattr(self, key)

	def __repr__(self):
		classname = self.__class__.__name__
		if classname=='Entity':
			classname = 'Entity (%s)' % self.entity_type
		if hasattr(self, 'projectname'):
			return '<%s %s (%s/%s)>' \
			       % (classname, self.code, self.projectname, self.id)
		else:
			return '<%s %s (%s)>' \
			       % (classname, self.code, self.id)

	def __contains__(self, key):
		return key in self.__dict__

	def __iter__(self):
		columns = self._KoLuMnS
		#schema = self._schema
		#keys = sorted(self.__dict__.keys())
		for k in self._KoLuMnS:
			if k not in self.__dict__:
				warnings.warn('key in _KoLuMnS but not in dict: %s' % k)
			else:
				yield (k, self.__dict__[k])

	def __eq__(self, other):
		"""Entity instances are considered to be equal if they are of same type and
		have same id. They don't need to be the *same* instance, and so may hold
		different data, depending on what has been fetched from database."""
		if not isinstance(other, self.__class__):
			return False
		return self.entity_type == other.entity_type\
		       and self.id == other.id

	def keys(self):
		return self._KoLuMnS

	def items(self):
		"""Dict-like method. Yields key and value"""
		for k,v in self:
			yield (k, v)

	def copy(self):
		data = self.__dict__.copy()
		entity = self.__class__(data)
		return entity

	def copy_data(self):
		return self.__dict__.copy()

	def extract(self, depth=0, pop=None):
		def do_extract(data, depth, pop=None):
			if hasattr(data, '__dict__'):
				data = data.__dict__.copy()

			pop = pop or []
			pop2 = pop + ['NAME', 'DICT', '_UPDATES', '_KoLuMnS', '_meta', '_ID',
			                '_UnKn0Wn_bOogErs', '__tablename__', '_overrides']
			for k in pop2:
				data.pop(k,None)

			for k, v in data.items():
				if isinstance(v, (Entity, EntityList)):
					if depth > 0:
						del(data[k])
					else:
						if k.startswith('_'):
							data[k[1:]] = v.extract(depth+1, pop=pop)
							del(data[k])
						else:
							data[k] = v.extract(depth+1, pop=pop)
				elif hasattr(v, '__dict__') or isinstance(v, dict):
					data[k] = do_extract(v, depth+1, pop=pop)
			return data
		data = do_extract(self, depth, pop)
		return data

	def update_data(self, data):
		"""Similar to ``dict.update``"""
		self.__dict__.update(data)

	def get(self, key, default=_qshot.NULL):
		# todo: move most of this up to __getattr__
		if key == 'tasks' and 'tasks' not in self.__dict__:# and hasattr(self, 'tasks') and callable(self.tasks):
			key = '_tasks'
		if key=='ID':
			from qshot.sql.base import _set_id
			# hmmm... isnt this set somewhere else already?
			self.__dict__['ID'] = _set_id(self.entity_type, self.__dict__)
			return self.ID
		#return self.__dict__.get(key, default)
		if hasattr(self, key):
			return getattr(self, key)
		if default != _qshot.NULL:
			return default
		if key=='note_count':
			warnings.warn('Missing note_count')
			return None
		raise KeyError(key)


	def _get_parent(self, parent_type, use_cache=True, caller=''):
		"""
		Task.shot
		"""
		link_column = parent_type.lower()
		schema = self._meta['schema'][link_column]
		assert schema['type'] == 'RelationshipProperty'
		assert schema['relationship_type'] == 'm2o'#in ('m2o','o2o','m2m')
		#assert not schema.get('many_to_many') == 'list'

		if not use_cache or not hasattr(self, RELX+link_column):
			parent_ent = _find_one(parent_type,
			                       id=self[link_column+'_id'])
			self.set_relationship_attr(link_column, parent_ent, use_list=False)
			return parent_ent
		return self[RELX+link_column]


	def _fetch_children(self, child_type,
	                    relation_column='',
	                    use_cache = False,
	                    set_attribute = True,
	                    set_backref  =True,
	                    backref_attribute=''):
		link_column = child_type.lower() + 's'                                  # versions
		relation_column = relation_column or self.entity_type.lower()+'_id'     # take_id

		if use_cache and hasattr(self, RELX+link_column):
			return self[RELX+link_column]

		other_side = _find(child_type,
		                   [[relation_column, 'is', self.id]],
		                   #project = self._get_project(),
		                   query_name = 'q::fetch_children')

		if set_attribute:
			self.set_relationship_attr(link_column, other_side)                 # Take.versions

		# set backref to self on child entities.
		# This relationship is o2m, so it's safe
		if set_backref is not False:
			backref_attribute = backref_attribute or self.entity_type.lower()   # take
			for oth in other_side:
				oth.set_relationship_attr(backref_attribute, self)              # Version.take = self
		return other_side


	_UPDATES = {}
	def setattr(self, column, value, commit=False, compare=None, precision=5):
		"""
		Sets given ``column`` to ``value``. Changes are not saved to the
		database until ``commit()`` is called.

		If ``compare``, the passed value is checked against the current value (on
		the entity instance - not in the database) and the change is ignored if the
		value is the same.

		When comparing values, float numbers are rounded to the number of decimals
		specified by ``precision``.
		"""
		# TODO: TimeZone date compare
		entity_key = (self.entity_type, self.id)
		if compare:
			if precision and isinstance(value, float) and isinstance(self[column], float):
				if round(value, precision) == round(self[column],precision):
					return
			if compare and value==self[column]:
				return
		self._UPDATES.setdefault(entity_key, {'entity_type': self.entity_type,
		                                      'id': self.id,})
		self._UPDATES[entity_key][column] = value
		self[column] = value

	def add_tag(self, tag):
		tags = self.tagstr.split('#')
		if tag not in tags:
			tags.append(tag)
			self.setattr('tagstr', '#'.join(tags))
		return tags

	@classmethod
	def commit(self, events=None,
	           callback = None,
	           commit_for_real = True,
	           batch_update_activity = None):
		"""
		Commits changes to *all* entities of all types, that have been modified with ``setattr``
		"""
		if not self._UPDATES:
			warnings.warn('No changes to save')
			return {}
		result = _db.batch_update2(self._UPDATES.values(),
		                           events = events,
		                           callback = callback,
		                           commit_for_real = commit_for_real,
		                           batch_update_activity = batch_update_activity)
		self._UPDATES.clear()
		return result


	def set_relationship_attr(self, key, value, use_list=False):#, inject_hack_shit=False):
		if RELX and key.startswith(RELX):
			warnings.warn("Entity.set_relationship_attr() - key shouldn't start with underscore")
			key = key[1:]

		if use_list:
			# $list_class bugfix
			# Passing EntityList instance with no members would lead to
			# attr being set as [], which is not what we may expect in other places
			if isinstance(value, EntityList):
				elist = value
			elif not value:
				elist = []
			else:
				import qshot.api as api
				entitylist_class, entity_class = api.ENTITY_TYPES[value[0]['entity_type']]
				if not isinstance(value, entitylist_class):
					for i, ent in enumerate(value):
						# some kind of import prioblem here that makes isinstance fail
						##if not isinstance(ent, entity_class):
						if ent.__class__.__name__ != entity_class.__name__:
							value[i] = entity_class(ent)
				elist = value[0].__entitylist_class__()
				elist._inject_data(value)
			self.__dict__[RELX+key] = elist
			self._KoLuMnS[key] = 'set_relationship_attr'
			return elist
		else:
##			# fastgrid
##			if inject_hack_shit:# @ent_or_dict
##				self.__dict__[RELX+key] = value
##				# /fastgrid
##			else:
##				self.__dict__[RELX+key] = value
			self.__dict__[RELX+key] = value
			self._KoLuMnS[key] = 'set_relationship_attr'
			return value

	@property
	def thumbnail(self):
		if not hasattr(self, '_thumbnail_decoded'):
			if not hasattr(self,'_thumbnail'):
				return {}
			if self._thumbnail:
				from qshot import Path
				import datetime
				try:
					self._thumbnail_decoded = eval(self._thumbnail)
				except:
					self._thumbnail_decoded = {}
			else:
				self._thumbnail_decoded = {}
		return self._thumbnail_decoded

	def thumbnail_path(self, size=None):
		thm = self.thumbnail
		if thm:
			return thm['thumbnail_path']
		else:
			return "C:/qvisten_pipeline/qshot-dev/icons/gui/transparent.png"
		return ''

class _List_BaseClass(object):
	def __repr__(self):
		return self.repr(_MAX_REPR_LIST_LENGTH)
##		if not self._raw:
##			return '<%s at %s> (query not executed)'\
##			       % (self.__class__.__name__,
##			          str(hex(id(self)).upper().replace('X', 'x'))[0:-1])

	def repr(self, max_length=None):
		if not max_length:
			max_length = 9999999
		txt = []
		for x in self.data[:max_length]:
			try:
				txt.append(repr(x))
			except:
				txt.append(str(type(x)) + ' unicode error')
		if len(self.data)>max_length:
			txt.append('... (trunctated)')

##		if len(self.data) > 100:
##			return '
		return repr(txt)

	def repr_object(self, html=False):
		text = ('{RELX}{name} ({count} items) at {address}{suffix}'\
		        .format(RELX = '&lt;'if html else '<',
		                suffix = '&gt;'if html else '>',
		                name = self.__class__.__name__,
		                address = hex(id(self)).upper().replace('X', 'x'),
		                count = len(self)))
		return text

	def __lt__(self, other): return self.data <  self.__cast(other)
	def __le__(self, other): return self.data <= self.__cast(other)
	def __eq__(self, other): return self.data == self.__cast(other)
	def __ne__(self, other): return self.data != self.__cast(other)
	def __gt__(self, other): return self.data >  self.__cast(other)
	def __ge__(self, other): return self.data >= self.__cast(other)
	def __cast(self, other):
		if isinstance(other, (_List_BaseClass, UserList)):
			return other.data
		else:
			return other
	def __cmp__(self, other):
		return cmp(self.data, self.__cast(other))
	__hash__ = None # Mutable sequence, so not hashable
	def __contains__(self, item):
		return item in self.data
	def __getitem__(self, i): return self.data[i]

	def _type_check(self, other):
		if isinstance(other, (list,set,tuple)):
			for x in other:
				self._type_check(x)
		else:
			if self.entity_type != other['entity_type']:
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
		# todo: use self._type_check; match with append
		if isinstance(other, UserList):
			other = other.data
		if any([not isinstance(x, Entity) for x in other]):
			raise TypeError('Can only add instances of Entity to EntityList')
		if any([x.entity_type != self.entity_type for x in other]):
			raise TypeError('Cannot add entities of type %s to an EntityList of type %s')
		self.data.extend(other)

from UserList import UserList
class EntityList(_List_BaseClass, _basebase):
	__entity_class__ = Entity
	entity_type = None
	_repr_columns = ['id', 'code', 'projectname', 'updated_at']

	def __init__(self,
	             queryset = None,
	             initial_args = None,
	             columns = None,
	             load_id = None,
	             extract_thumbnails = None,
	             _timing = None,
	             auto_execute = _AUTO_EXECUTE,
	             empty = False):
		if empty:
			self._records, self._raw = [], []
			return
		self.__class__._call_counter +=1
		#if not queryset:
##		if isinstance(queryset, list):
##			self._raw = queryset[:]
##			self.entity_type = queryset[0]['entity_type']
##			for k in ('_queryset','_config','_records','_connection'):
##				self.__dict__[k] = None
##				self.DICT = self.__dict__
##				return

		self._queryset = queryset
		if queryset is not None: # bug: using 'if queryset' calls __len__
			assert isinstance(self._queryset, QuerySet)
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
		self._timing = _timing or {}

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
		if isinstance(key, int):
			raw = self._iter_or_len_or_fuck(True)
			if not raw:
				raise Exception('no shit found')
			return raw[key]
		else:
			raise AttributeError(key)

	def __slice__(self, key):
		if isinstance(key, int):
			return self._iter_or_len_or_fuck(True)[key]
		else:
			raise AttributeError(key)

	def __len__(self):
		if self._raw is None and not self._config['auto_execute']:
			# The best thing would be to execute the query automatically when
			# __len__ is called, but this may result in queries when stopping
			# at a breakpoint in WingIde (and probably other IDEs as well,
			# which makes debugging problematic
			raise Exception('Query has not been executed')
		return len(self._iter_or_len_or_fuck())

	def __iter__(self):
		# executes lazy queries automatically when called
		raw = self._iter_or_len_or_fuck(True)
		return iter(raw)

	iteritems = __iter__

	def _html(self, header='', footer='',
	          columns=None, append_columns=None, insert_columns=None):
		"""Pretty print html of EntityList children in Jupyter"""
		import qshot._ipython
		return qshot._ipython.entitylist_html(self, header, footer, columns,
		                                      append_columns, insert_columns)

	@property
	def data(self):
		if self._raw is None:
			raw = self._iter_or_len_or_fuck()
		return self._raw

	def extract(self, depth=0, pop=None):
		return [x.extract(depth=depth, pop=pop) for x in self]

	def _iter_or_len_or_fuck(self, force=False):
		if self._raw is None:
			if not force and not self._config['auto_execute']:
				raise QueryError('Query has not been executed (api.LAZY_EXECUTE)')
			if getattr(self, '_expired', None):
				raise QueryError('Query has expired')
			#if self._config['auto_execute']:
			self.execute()
		return self._raw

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

	def print_query(self, pretty=True, separator=''):
		if self._queryset is None:
			qshot.RAISE_HELL('Query has expired')
			return
		self._queryset.print_query(pretty, separator)

	def __execute(): pass

	def execute(self, expire=_DEFAULT_EXPIRE, query_name='',
	            session=None, connection=None, map_to_entity=True):
		"""
		Compile a ``QuerySet`` to a standard Sql SELECT statement and execute it.
		This is significantly faster than using SqlAlchemy.

		By default, a new connection is opened and closed for each query.
		You can save a small amount of time (usually less than a tenth of a second)
		by passing a previosly used connection. If ``connection`` isn't None, it
		will not be closed, and you have to close it yourself (CHECK THIS)

		If ``expire`` is True, no references to the connection or the
		``QuerySet`` is kept on the returned ``EntityList`` instance.

		This method uses MySQLdb unless an SqlALchemy ``session`` instance is passed.
		"""
		self._errorcheck(expire)
		self._querystring, self._connection, self._raw = \
		    self.execute_raw(query_name, session, connection, return_result_only=False)

		self._cast_to_entity(map_to_entity)

		if expire:
			self.expire()
		return self

	def execute_raw(self, query_name='', session=None, connection=None, return_result_only=True):
		"""
		Execute query without any funky magic - just return dicts,
		not entity instances, and don't add any custom data to result."""
		querystring = _sqh.format_query(self._queryset.query, pretty=False)

		connection = _db.ConnectionWrapper(connection = connection,
		                                   session = session,
		                                   _timing=self._timing)

		result = connection.execute(querystring,
		                            query_name = query_name or self._queryset._query_name)
		if return_result_only:
			return result
		return querystring, connection, result
##	def execute2(self, connection_or_expire=True):
##		"""Same as ``execute()`` but auto expires queries"""
##		if connection_or_expire not in (None,True,False):
##			self.execute(connection=connection_or_expire)
##		else:
##			self.execute(expire=connection_or_expire)
##		return self


	def _cast_to_entity(self, map_to_entity=True):
		len(self)
##		self._timing['add projectcache/init entities'] = time.time()
##		for row in self._raw:
		for row in self._raw:
			row['entity_type'] = self.entity_type
		if self._raw:
			import cache as _api_cache
			tm = time.time()
			for row in self._raw:
				if self.entity_type not in ('Project', 'Candidate')\
				   and 'project_id' in row:
					if row['project_id']:
						row['project'] = self.projectcache.get(row['project_id'])
					else:
						row['project'] = None
					if 'projectname' not in row and row['project']:
						row['projectname'] = row['project']['code']
			self._timing['projectcache'] = time.time()-tm

##		if self.entity_type in ['V NO FUCK YOU ersion', 'Task']:
##			# this may fail if we're only fetching subset of columns
##			try:
##				self.sort_by(['link', 'step'], in_place=False)
##			except:# _qshot.FilterError:
##				pass

		tm = time.time()
		ENTITIES = False
		if self.__entity_class__ and map_to_entity:
			for i, x in enumerate(self._raw):
				if _qshot.QGRID_ENTITY:
					if not isinstance(x, self.__entity_class__):
						self._raw[i] = self.__entity_class__(x)
				else:
					_qshot.QGRID_ENTITY # breakpoint
##				else:
##					x['_KoLuMnS'] = x.keys()
		self._timing['init entities'] = round(time.time()-tm, 3)

		tm = time.time()
		self._by_id = {}
		self._by_code_ = {}
		# if we're doing none standard queries, like counting results for use in
		# filter boxes, id and code may not be included
		has_code = all(['code' in x for x in self._raw])
		has_id   = all(['id'   in x for x in self._raw])

		for i, x in enumerate(self._raw):
			if has_id:
				self._by_id[x['id']] = x
			if has_code:
				# This dict *may* be incomplete, if multiple members have same code
				# no worries; it's only used for debug (haha)
				self._by_code_[x['code']] = x

##		self._timing['add projectcache/init entities'] = \
##		    round(time.time()-self._timing['add projectcache/init entities'], 3)


	def _inject_data(self, data, raw=True, make_nice=True):
		"""
		assets = [a.extract() for a in assets]
		import api.entitylist
		asset_entities = map(api.entitylist.AssetEntity, assets)
		assetlist = api.entitylist.AssetList()
		assetlist._inject_data(asset_entities)
		"""
		self._raw = data
		self._expired = True
		self._count = len(data)
		if make_nice:
			self._cast_to_entity()
		else:
			raise Exception('always make nice')
		return self

	def _inject_properties(self):
		if self.entity_type!='Shot':
			return

		# This fails if Shotlist contains shots from diffrent projects,
		# but that's very rare, so don't worry
		import qshot.api.cache as cache
		schema = cache.PropertySchemaCache.get('Shot', self[0]['project'])

		querystr = (("SELECT `code`, `value`, `shot_id` FROM Property"
			        " WHERE shot_id IN (%s) AND retired=0")
			        % (','.join([str(s['id']) for s in self]))) # project_id=%i AND shotlist[0]['project_id'],
		properties = _db.execute(querystr)

		propdict = dict((s['id'],{}) for s in self)
		for prop in properties:
			propdict[prop['shot_id']][prop['code']] = prop
			prop['schema'] = cache.PropertySchemaCache._schema_dict[prop['code']]

		for s in self:
			s['_properties'] = {}
			for entry in schema:
				code = entry['code']
				colname = code.split('/')[-1]
				if code in propdict[s['id']]:
					propt = propdict[s['id']][code]
					s['_properties'][colname] = propt
					s[colname] = self._cast_property(propt)['value']
				else:
					s['_properties'][colname] = None
					s[colname] = 'anal'

	def _cast_property(self, propt, in_place=True):
		schema = propt['schema']
		if schema['datatype']=='str':
			value = propt['value']
		elif schema['datatype']=='int':
			value = int(propt['value'])
		elif schema['datatype']=='float':
			value = float(propt['value'])
		elif schema['datatype']=='bool':
			value = propt['value']=='True'
		elif schema['datatype'] in ('date','datetime'):
			#raise NotImplementedError('date/daatetime')
			value = None
		if in_place:
			propt['_original_value'] = propt['value']
			propt['value'] = value
		else:
			return value
		return propt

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

	def __queryset_methods(): pass

##	@_cleanup_
##	def gr oup_by(self, *columns):
##		se lf._queryset.group_by(*columns)
##	@_clea nup_
##	def or der_by(self, *columns):
##		se lf._queryset.order_by(*columns)
##	@_clea nup_
##	def	ad d_expressions(self, *expressions):
##		se lf._queryset.add_expressions(*expressions)
##	@_clea nup_
##	def ad d_text_search(self, entity_type, text):
##		se lf._queryset.add_expressions(entity_type, text)
##	@_clea nup_
##	def ad d_project(self, project):
##		se lf._queryset.add_project(project)
##	@_clea nup_
##	def in clude_ids(self, ids):
##		se lf._queryset.include_ids(ids)
##	@_clea nup_
##	def ad d_linked(self, linked, goddamn_linked_task_hack):
##		se lf._queryset.add_linked(linked, goddamn_linked_task_hack)
##	@_clea nup_
##	def ad d_joins(self, joins):
##		se lf._queryset.add_joins(add_joins)
##	@_clea nup_
##	def ad d_filter(self, *args):
##		se lf._queryset.filter(*args)
##	@_clea nup_
##	def jo in(self, attrs, filters=None):
##		se lf._queryset.join(*args)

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

	def _errorcheck(self, expire, query=None):
		if isinstance(query, bool) or isinstance(expire, basestring):
			raise TypeError('expire/query')

		joinedload = self._queryset.args.get('joinedload')
		if joinedload==_qshot.NO_VALUE:
			raise Exception("self._queryset.args['joinedload'] = _qshot.NO_VALUE")

		if joinedload:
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

	def to_dict(self, key='code', use_list=False, sort_by='code'):
		"""
		Convert an entitylist to a dict ordered by given keys.
		"""
		if use_list:
			data = {}
			for x in self:
				data.setdefault(x[key], [])
				data[x[key]].append(x)
			if sort_by:
				for k in data.keys():
					data[k] = sorted(data[k], key=lambda x: x[sort_by])
		else:
			if sort_by not in (None,'','code'):
				warnings.warn("The 'sort_by' argument is only used when 'use_list' is True")
			if len(self.collate(key)) != len(set(self.collate(key))):
				raise KeyError("More than one entity in list has same value for key '%s'. Pass 'use_list=True' for that to work." % key)
			data = dict((x[key],x) for x in self)
		return data

	def to_dict2(self, keys='code', use_list=False, sort_by='code', string_keys=False):
		"""
		Convert an entitylist to a dict ordered by given keys.
		(Attempt at funkier version of `to_dict()` - not properly tested.)

		If more than one entry exists with the same key value, a `KeyError` will
		be raised unless a multi-column key is used, or `use_list` is True.

		For example, when dealing with a list consisting of the following elements (pseudo code): ::

		    assetlist(Asset(code='bunny', id=1),
		              Asset(code='bunny', id=2),
		              Asset(code='squirrel', id=3))

		    # The following will fail, since more than one entry has the same code
		    assetlist.to_dict('code')

		    # While this works:
		    >> assetlist.to_dict('code', to_list=True)
		    {'bunny':   [Asset(code='bunny', id=1), Asset(code='bunny', id=2)],
			'squirrel': [Asset(code='squirrel', id=3)]

		    # As does this:
		    >> assetlist.to_dict(['code','id'])
		    {('bunny',1): Asset(code='bunny', id=1),
			 ('bunny',2): Asset(code='bunny', id=2),
			 ('squirrel', 3): Asset(code='squirrel', id=3)}
		"""
		# FIXME: 'key1/key2' format is lame. Support both string and tuple or only one?
		if isinstance(keys, (tuple, list)) and len(keys)==1:
			keys = keys[0]
		elif isinstance(keys, (tuple, list)) and use_list:
			raise NotImplementedError('use_list cannot be used with multi-column keys')

		if use_list:
			data = {}
			for x in self:
				keystr = x[keys].lower() if lowercase else x[keys]
				data.setdefault(keystr, [])
				data[keystr].append(x)
			if sort_by:
				for k in data.keys():
					data[k] = sorted(data[k], key=lambda x: x[sort_by])
		else:
			if sort_by not in (None,'','code'):
				warnings.warn("The 'sort_by' argument is only used when 'use_list' is True")

			if isinstance(keys, basestring):
				if len(self.collate(keys)) != len(set(self.collate(keys))):
					raise KeyError(("More than one entity in list has the same value for keys '%s'."
					                " Try to pass 'use_list=True'.") % keys)
				data = dict((x[keys],x) for x in self)
			else:
				data = {}
				for entry in self:
					if string_keys:
						key = u'/'.join([unicode(entry[k]) for k in keys])
					else:
						key = tuple([entry[x] for x in keys])
					if key in data:
						print KeyError(("More than one entity in list has same value for key %s."
					                    " Try to pass 'use_list=True'.") % ('%s'%key if string_keys else key))
					data[key] = entry
##				for entry in self:
##					key_tuple = [entry[k] for k in keys]
##					if lowercase:
##						key_tuple = [x.lower() for x in key_tuple if isinstance(x, basestring) else x]
##					key_tuple = tuple(key_tuple)
##					if key_tuple in data:
##						print KeyError("More than one entity in list has same value for key '%s'. Pass 'use_list=True' for that to work." % key_tuple)
##					data[key_tuple] = entry
		return data

	def _fetch_or_return_fetched(self, key):
		if not hasattr(self, RELX+key):
			func = getattr(self, 'fetch_'+key)
			data = func()
			if hasattr(self, RELX+key):
				raise qshot.QueryRefactorError(RELX+key)
			setattr(self, RELX+key, func())
		return getattr(self, RELX+key)


##if __name__=='__main__':
##	import qshot.api as api
##	#asses = find('Asset', projectname='odd')
##	#print asses._repr_html_()
##	assets = api.find('Asset', projectname='olsenbanden_2016')
##	print ', '.join([ass.code for ass in assets])
##	tasks = assets.fetch_tasks(status='fin', step='model')
##	print tasks

if __name__=='__main__':
	# TEST m2m REFACTOR
	import qshot.api as api
	projectname = 'elias'
##	db_tasks = m.Task.find(m.Task.projectname==projectname,
##	                       #m.Task.usernames != None,
##	                       #m.Task.usernames != '',
##	                       joinedload=['users'])
	api_1_tasks = api.find('Task', [['projectname','is',projectname]])
##	api_1_users = api_1_tasks._fetch_many_to_many('User', JUST_REDO_THIS_FUCKING_HACK=False)
	print
	api_2_tasks = api.find('Task', [['projectname','is',projectname]])
	api_2_users = api_2_tasks._fetch_many_to_many('User', JUST_REDO_THIS_FUCKING_HACK=True)


##	users = m.User.find()
##	users = dict((usr.shortname.lower(), usr) for usr in users)
##
##	users2 = api.find('User')
##
##	assert len(task2) == len(tasks)
##	assert len(users2) == len(users)
##	usrs = task2.users
##	def prent(x):
##		if print_:
##			print x
##
##	changed = []
##	errors = []