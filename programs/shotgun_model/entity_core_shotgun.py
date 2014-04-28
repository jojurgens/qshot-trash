import time
from apps.shotgun.query import Query, And
import entity_core
import sg_base as base
from sg_base import ArgumentError, SchemaError, ShotgunMissingEntity, \
     ShotgunFindError, ShotgunFindOneError, SessionFindError, SessionFindOneError

import sg_data
import schema

##class Schema(schema.Schema):
##	def __init__(self):
##		import apps.shotgun.cache.schema
##		schema.Schema.__init__(self, cache.schema.SCHEMA)
_schema = schema.ShotgunSchema()

STORE_QUERY_RESULTS = False

import UserDict
class Session(UserDict.UserDict):
	__shared_state__ = dict([(typ, {}) for typ in _schema.keys()])
	def __init__(self):
		self.data = self.__shared_state__
		self.queries = []

	def clear(self):
		for typ in _schema.keys():
			self[typ].clear()
		del(self.queries[:])

class Shotgun(object):
	__shared_state__ = {}
	#_queries = []
	def __init__(self):
		self.__dict__ = self.__shared_state__
		if not self.__shared_state__:
			self._queries = []
			self._shotgun = None
			self.connect()
			1

	def connect(self):
		print 'Connecting to Shotgun'
		try:
			import _dependencies.shotgun.api_json.shotgun_api3 as shotgun
			import _dependencies.shotgun.config as config
		except:
			import apps.shotgun_api as shotgun
			import apps.shotgun.config as config
		self._shotgun = shotgun.Shotgun(base_url = config.url,
	                              script_name = config.api[0],
	                              api_key = config.api[1],
	                              convert_datetimes_to_utc=True,
	                              http_proxy=None,
	                              ensure_ascii=True,
	                              connect=True)


	def sg(self):
		if not self._shotgun:
			self.connect()
		return self._shotgun


	def batch(self, requests):
		self._queries.append(requests)
		return self.sg().batch(requests)

	def find_one(self, entity_type, filters, fields=None, order=None,
	             filter_operator=None, retired_only=False):
		filters2 = self.validate_filters(filters)
		return self.sg().find_one(entity_type, filters2,
		                        fields, order, filter_operator, retired_only)

	def find(self, entity_type, filters, fields=None, order=None,
            filter_operator=None, limit=0, retired_only=False, page=0):
##		if isinstance(filters, Query):
##			prinxt '-'*80,'\n',entity_type,fields
##			filters.pprint()
##			prinxt '-'*80
##			1
		if entity_type=='Shot' and fields == ['code']:
			print 'Shotgun.find - code only'
		args = locals().copy()
		args.pop('self')
		self._queries.append(args)
		filters2 = self.validate_filters(filters)
		#if not order and 'code' in self.sc
		return self.sg().find(entity_type, filters2, fields,
		                      order, filter_operator, limit, retired_only, page)

	def validate_filters(self, filters):
		if filters is None:
			filters = []
		elif not isinstance(filters, (list, tuple, dict)):
			filters = filters.extract()
		return filters


	@classmethod
	def __get_fields(cls, kwargs, fields, entity_type, all_fields, auto_add_code):
		'''
		Get/validate list of fields to request from Shotgun

		Raise if fields_all or all argument passed (decrepated)
		Auto prefix field names with 'sg_' if needed
		Raise SchemaError if field doesn't exist in schema
		Automatically add code to list of fields to fetch
		'''
		if 'fields_all' in kwargs or 'all' in kwargs:
			raise DeprecationWarning('fields_all/all')

		# fields: list of Shotgun fileds to return.
		# Note: Shotgun always returns id and type even if fields argument is empty
		fields = fields or []
		fields = list(fields) # may be passed as tuple

		for i, f in enumerate(fields):
			# auto prefix field names with 'sg_' if
			key = cls.__schemas__[entity_type].key(f)
			if not key:
				# schema.key() returns None if field not found.
				raise SchemaError(f)
			fields[i] = key

		if all_fields:
			# todo: ignore stupid fields
			fields = cls.get_schema().keys()
		elif auto_add_code:
			# automatically add code to list of fields to fetch
			if 'code' in cls.get_schema() and 'code' not in fields: ## nooo, what if ent cachched already
				fields.append('code')
			if entity_type=='Project' and 'name' not in fields:
				fields.append('name')
		return fields


class Shotgun_EntityCore(object):

	__session__ = Session()
	__schemas__ = _schema

	#__untouched__ = False
	#__schemas__ = _schema
	__omit__ = ['sg_status_list','is_not', 'omt']
	__shotgun__ = None
	__steps__ = None

	if STORE_QUERY_RESULTS:
		_query_results_ = {}

	def __init__(self, *args, **kwargs):
		#prinxt 'Shotgun_EntityCore.__init___'
		#assert isinstance(self, entity_core.Entity)
		cls = self.__class__
		shotgun = cls._shotgun()
		self.__dict__.setdefault('_shared', {})
		self._shared.update({
		    'pending': cls.__pending__,
		    'pending_new': cls.__pending_new__,
		    'pending_thumbnails': cls.__pending_thumbnails__,
		    'session': cls.__session__,
		    'omit': cls.__omit__,
		    #'query': cls.__session__,
		    'schemas': cls.__schemas__,
		    'shotgun': shotgun,
		    'steps': cls.__steps__,
		    'queries': shotgun._queries
		})


	@classmethod
	def _shotgun(cls):
		if not cls.__shotgun__:
			cls.__shotgun__ = Shotgun()
		return cls.__shotgun__

	@property
	def shotgun(self):
		return self._shotgun()

	def _os_environ_getvar(cls):
		return cls.__schemas__[cls.type]
	_os_environ_getvar=classmethod(_os_environ_getvar)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	schema = _ClassProperty(_os_environ_getvar,None)


	@classmethod
	def _get_entity_class(cls, entity_type, entitylist):
		import entities_shotgun # avoid circular
		return entities_shotgun.get_entity_class(entity_type, entitylist)

	@classmethod
	def find(cls, filters=None, fields=None, all_fields=False, project=None,
	         order=None, filter_operator=None, retired_only=False, entity_type=None,
	         exclude_omt = True,
	         **kwargs):
		"""
		Return is an ``EntityList``, *except* when querying by id, which only
		returns the entity.
		Except when querying Project

		# TODO: REFACTOR BITCH: Thats really stupid and inconsequential. Find returns list, find_one returns one

		TODO: clean up omitted, exclude_omt

		 # returns ShotList of any shot with name *my_shot*:
		 shot = Shot.find('my_shot')

		 # returns Shot with id
		 Shot.find(524)
		 """
		find_one = False
		if entity_type:
			1
		entity_type = entity_type or cls.type

		# todo: THIS NEEDS TESTING
		# NOOO, MOVE DOWN
		if filter_operator=='any'\
		   and (isinstance(filters, Query) or isinstance(filters, list)):
			raise ValueError('Cannot use filter_operator argument with advanced queries')

		filtering_by_id = False
		if isinstance(filters, (int, long)):
			filtering_by_id = True
			filters = [['id', 'is', int(filters)]]
		elif isinstance(filters, basestring):
			if entity_type=='Project':
				# project names are unique, so retturn one
				find_one = True
			if 'code' in cls.schema:
				filters = [['code','is',filters]]

		filters = filters or []

		# auto append a filter to exclude entities with status omit
		# this is ONLY done if filter_operator isnt't 'any' (Shotgun default is 'all')
		# FUCK: Cant happen here: filters may be string or int, oh yeah, check for that maybe - NO , STUPID - if its int w just want 1
		if exclude_omt and not filtering_by_id:
			status_field = entity_type=='Project' and 'sg_status' or 'sg_status_list'
			if status_field in cls.__schemas__[cls.type]:
				if isinstance(filters, Query):
					exclude_omt = Query([status_field,'is_not', 'omt'])
					if filters.get_operator() != 'any':
						filters.add(
							Query(status_field,'is_not', 'omt'))
					else:
						filters = Query(filters, exclude_omt)

				elif isinstance(filters, list):
					if not any ([f[2]=='omt' for f in filters]):
						if filter_operator != 'any':
							filters.append([status_field,'is_not', 'omt'])
						else:
							print 'Warning: Omit filter not added'

				elif isinstance(filters, dict):
					filters['conditions'].append(
						{'path': status_field, 'values': ['omt'], 'relation': 'is_not'})

		if project and not filtering_by_id: # 2013-01
			if any([f[0]=='project' for f in filters]):
				#todo: check Query for thing as well
				raise ValueError('Cannot pass project argument when filters contain a project clause')

			if isinstance(project, basestring):
				filters.append(['project.Project.name', 'is', project])
			elif isinstance(project, dict):
				filters.append(['project', 'is', project])
			elif isinstance(project, int):
				filters.append(['project.Project.id', 'is', project])
			elif hasattr(project, 'ID'):
				filters.append(['project.Project.id', 'is', project.ID])
			else:
				raise TypeError('project')

		# if any filter values are entities:
		if isinstance(filter, list): # and not query, man. TODO: check qery for entities in clauses
			for f in filters:
				if isinstance(f[2], ShotgunEntity):
					print 1223
				if isinstance(f[2], ShotgunEntityList):
					raise TypeError('project clause is entity list: '+str(f[2]))

##			except Exception as err:
##				#if 'jj' in __file__:
##				#	prinxt 'find omit filters error', err
##				from apps.shotgun.query import And
##				filters2 = And
##				pass

		return cls.GET(entity_type, filters, fields, all_fields,
		               order=order, filter_operator=filter_operator,
		               retired_only=retired_only, find_one=find_one, **kwargs)


	@classmethod
	def GET(cls, entity_type=None, filters=None, fields=None, all_fields=False,
		    project=None, order=None, filter_operator=None, retired_only=False,
	        find_one=False, **kwargs): #  _force_fetch_=False,
		args = locals().copy()

		if project:
			print 'WARNING: project argument is decrepated in GET method',

		if filters and kwargs:
			raise ArgumentError('Cannot pass filters and keyword arguments at the same time')

		if kwargs:
			# we allow passing simple filters (ie [field, is, value])
			# as keyword arguments
			filters = []
			for k, v in kwargs.items():
				filters.append([k,'is', v])
			del(k, v)
		del(kwargs)

		filters = filters or []

		sg_find_args = {
			'all_fields': all_fields,
			'fields': fields or [],
			#'find_one': find_one,
			'order': order,
			'filter_operator': filter_operator,
			'retired_only': retired_only
		}
		is_condition = isinstance(filters, dict) and 'conditions' in filters
		if is_condition and filter_operator:
			raise ArgumentError("'filter_operator' cannot be used with condition queries")

		del(all_fields, fields, order, filter_operator, retired_only)

		# todo: decrepate this NOW ... but why
		if (isinstance(entity_type, dict) \
		    or isinstance(filters, dict)) and not is_condition: # only filters!
			id = None
			if not filters and ('id' in entity_type and 'type' in entity_type):
				id = entity_type['id']
			elif 'id' in filters:
				id = filters['id']
			if id:
## find_one by id
				return cls._find_one_by_id(entity_type, id, **sg_find_args)
			else:
				raise ArgumentError('entity_type/filters (id)')

		#cls.__session__.setdefault(entity_type, {}) # make sure theres an entry in session REDUNDANT
		#cached_entities = ShotgunEntity.__session__.get(entity_type, {})


		# ----------------------------------------------------------------------
		# todo: 163> filters have been turned into list already at this point
		# get by id. This always returns single ShotgunEntity
		# We check session entities first, since we don't always have to run a Shotgun query for this.
		if isinstance(filters, (int, long))\
		   or (isinstance(filters, list) and len(filters)==1 \
			   and filters[0][0]=='id' and filters[0][1]=='is'):
			# Return session entity (with or without running Shotgun query).
## find_one by id
			try:
				by_id = cls._find_one_by_id(entity_type, filters, **sg_find_args)
				return by_id
			except ShotgunFindError:
				# appearently, no entity with given id exists. Just finish quietly
				# todo: find by id: return None if nada - Is this a dangerous change?
				return None

		# get by name. This always returns single ShotgunEntity
		# todo: FIND BY NAME IF CODE IN FILTERS
		elif isinstance(filters, basestring): # filters is string, ie name of entity.
			# Return session entity (with or without running Shotgun query).
## find_one by name
			return cls._find_by_name(entity_type, filters, project=project, **sg_find_args)

		# ----------------------------------------------------------------------


# SHOTGUN QUERY
		if find_one:
			sg_result = cls._shotgun_find_one(entity_type, filters, **sg_find_args)
			return cls._get_entity_object(sg_result)

		else:
			sg_result = cls._shotgun_find(entity_type, filters, **sg_find_args)

# RETURN ENTITYLIST
		entity_objects = []
		for sg_ent in sg_result:
			# for each entity we got from Shotgun - 1. Check if entity exists in session already. 2. If it does, add Shotgun data to that entity's cached object, then add that object to what we'll return. If it doesn't exist in session, instance a new objct,. add it to session and to the list of returns.
			entity = cls._get_entity_object(sg_ent)
			entity_objects.append(entity)

		# return an EntityList of whatever entities we got
		result = cls._get_entitylist_object(entity_type, entity_objects, filters)

		if STORE_QUERY_RESULTS:
			cls._query_results_[str(filters)] = result
		return result


	@classmethod
	def _shotgun_find(cls, entity_type, filters, fields=None, all_fields=False,
	                  auto_add_code=True, **kwargs):

		#Get/validate list of fields to request from Shotgun
		fields = cls._shotgun_find__get_fields(kwargs, fields, entity_type,
		                                        all_fields, auto_add_code)

		# filtes typecheck > move to shotgun class AND exctract
		#if filters and

		# ----------------------------------------------------------------------
		# Make sure we don't try to query a newly created entity that hasn't been
		# submitted to Shotgun yet
		# Todo: Check conditional queries as well?
		if isinstance(filters, list):
			for filt in filters:
				if isinstance(filt, dict):
					# new style query banana
					continue

				if filt[0] == 'id':
					entity = cls.__session__[entity_type].get(filt[2])
					if entity and entity.__dict__.get('new'):
						#name = getattr(entity, 'code', getattr(entity, 'name', ''))
						# fix this: always 'code'. also on new ents
						raise Exception("The %s with name '%s' and id %s has not been saved to Shotgun yet."\
							            % (entity_type, entity.code, entity.id))
					del(entity)

				# If any filter entries are ShotgunEntity objects, use ShotgunEntity.ID
				# as the filter - eg Shot.ID > ({'entity_type':'Shot', 'id':123}
				if isinstance(filt[2], ShotgunEntity):
					filt[2] = filt[2].ID

		# ----------------------------------------------------------------------
		# temp omit hack - fix in 1.5.2
		# if not any ([f[2]=='omt' for f in filters]):
		#	filters.append(['sg_status_list','is_not', 'omt'])

		# do shotgun query
		tm = time.time()
		SG_RESULT = cls._shotgun().find(entity_type, filters, fields, **kwargs)

		# ----------------------------------------------------------------------

		# prinxt misc info - for example:
		# Project.find Shot: 2.3 seconds, 268 entities - [['project', 'is', {'type': 'Project', 'id': 324}], ['sg_status_list', 'is_not', 'omt']]
		filters_str = str(filters)
		fields_str = str(fields)
		if len(filters)>8:
			filters_str = str(filters[:8])[:-1] + ('...(%s more)' % (len(filters)-8))
			filters_str = filters_str.replace(' ','')
		if len(filters_str)>400:
			filters_str = filters_str.replace(' ','')[:400] + ' ... }'
		if len(fields)>10:
			fields_str = str(fields[:8])[:-1] + ('...(%s more)' % (len(filters)-8))
			fields_str = fields_str.replace(' ','')
		print '%s.find %s: %s seconds, %s entities - filters: %s, fields: %s' % \
		      (cls.__name__, entity_type, round(time.time()-tm, 4), len(SG_RESULT), filters_str, fields_str)

		# decrepate this:
		cls.__session__.queries.append((entity_type, filters, fields, kwargs, SG_RESULT))

		return SG_RESULT

	@classmethod
	def _shotgun_find__get_fields(cls, kwargs, fields, entity_type, all_fields, auto_add_code):
		'''
		Get/validate list of fields to request from Shotgun

		Raise if fields_all or all argument passed (decrepated)
		Auto prefix field names with 'sg_' if needed
		Raise SchemaError if field doesn't exist in schema
		Automatically add code to list of fields to fetch

		TODO: Move this to Shotgun class OR schema, but then self.shotgun must
		be classproperty - no make it separate function
		'''
		if 'fields_all' in kwargs or 'all' in kwargs:
			raise DeprecationWarning('fields_all/all')

		# fields: list of Shotgun fileds to return.
		# Note: Shotgun always returns id and type even if fields argument is empty
		fields = fields or []
		fields = list(fields) # may be passed as tuple

		for i, f in enumerate(fields):
			if '.' in f:
				# todo: linkattr.Entity.attr - bump down to schema
				# TODO: Querying foreign attributes probably works only with Query, not filter list
				key = cls.__schemas__[entity_type].key(f.split('.')[0])
				if not key:
					# schema.key() returns None if field not found.
					raise SchemaError(f)
				fields[i] = '%s.%s'  % (key, '.'.join(f.split('.')[1:]))
			else:
				# auto prefix field names with 'sg_' if
				key = cls.__schemas__[entity_type].key(f)
				if not key:
					# schema.key() returns None if field not found.
					raise SchemaError(f)
				fields[i] = key

		if all_fields:
			# todo: ignore stupid fields
			fields = cls.get_schema().keys()
		elif auto_add_code:
			# automatically add code to list of fields to fetch
			if 'code' in cls.get_schema() and 'code' not in fields: ## nooo, what if ent cachched already
				fields.append('code')
			if entity_type=='Project' and 'name' not in fields:
				fields.append('name')
		return fields

	@classmethod
	def get_schema(cls):
		# todo: Make this ClassProperty
		#prinxt 'get_schema is decrepated'
		return cls.__schemas__[cls.type]

	@classmethod
	def _shotgun_find_one(cls, entity_type, filters, fields=None, all_fields=False, *args, **kwargs):
		# shouldn't this be off in the shotgun class. Well, we call find on this one don't we
		RESULT  = cls._shotgun_find(entity_type, filters, fields, all_fields, **kwargs)

		if not RESULT:
			raise ShotgunFindError("Found no %s matching filter %s"\
						           % (entity_type, str(filters)))
		if len(RESULT)>1:
			raise ShotgunFindOneError("More than one %s matched filter %s"\
						              % (entity_type, str(filters)))
		return RESULT[0]


	@classmethod
	def _find_one_by_id(cls, entity_type, filters, **kwargs):
		# filters is int, list [['id','is',0]], entity dict or object
		# todo: 163> isnt't filters already list at this point. It should be. Which ways do we get here?
		if (isinstance(filters, list) and len(filters)==1 \
			   and filters[0][0]=='id' and filters[0][1]=='is'):
			id = filters[0][2]
		else:
			id = isinstance(filters, int) and filters or filters['id']

		session_entity = cls._find_session_entity(entity_type, 'id', id)

		if session_entity:
			return session_entity
		else:
			# shotgun filters
			filters = [['id', 'is', id]]

			# get single entity from Shotgun
			RESULT = cls._shotgun_find_one(entity_type, filters, **kwargs)

			# init entity object and return that
			return cls._get_entity_object(RESULT)#, filters, filter_operator)


	@classmethod
	def find_by_id(cls, *ids):
		'''Find multiple entitities by their id'''
		if len(ids)==1 and isinstance(ids[0], (list,tuple)):
			ids = ids[0]
		found = []
		fetch = []
		for id in ids:
			session_entity = cls._find_session_entity(cls.type, 'id', id)
			if session_entity:
				# requested entity already exists in session
				found.append(session_entity)
			else:
				# not found; fetch from shotgun
				fetch.append(id)

		if fetch:
			# shotgun filters
			filters = [['id', 'is', i] for i in ids]

			# get single entity from Shotgun
			sg_result = cls._shotgun_find(cls.type, filters, filter_operator='any')
			found.extend(sg_result)

		# init entitylist object and return that
		return cls._get_entitylist_object(cls.type, found, ids)


	@classmethod
	def _find_by_name(cls, entity_type, entity_name, project='', filter_operator='all', **kwargs):

		# DECREPATE multiple name fields functionality.
		# Move special shit to Project, HumanUSer
		# way too much magic

		# this should not have entity_type arygument: expose on each class

		if entity_type=='Project':
			name_keys = ('code', 'name', 'sg_shortname')
		elif 'code' in cls.get_schema():
			name_keys = ['code']
		else:
			raise SchemaError('don\'t know what name key to use')

		# user may pass project argument as Project instance, name, id or ID. #238873
		if project and not isinstance(project, dict):# EXTRACT
			# todo: combine this with similar code in GET - self.resolve_questionable_filter_argument()
			if isinstance(project, ShotgunEntity):
				project = project.ID
			else:
				if isinstance(project, basestring):
					project = cls._find_by_name('Project', project)
				elif isinstance(project, int):
					project = cls._find_one_by_id('Project', project)
				else:
					raise TypeError('Expected project argument to be Project object, '+\
					                'str, int or dict. Got '+base.typestr(project))
				if project:
					project = project.ID
				else:
					raise ArgumentError('Could not figure out project argument')

		session_entity = None
		# Look in session for previously fetched version of this entity, but only
		# if we know which project it belongs to. There may be multiple
		# entities with same name, but only one in session, so we can't be sure
		# we're getting the right one without the project
		if project or entity_type=='Project':
			session_entity = cls._find_session_entity(
			    entity_type, name_keys, entity_name, project, errors='ignore')

			if session_entity:
				if isinstance(session_entity, list):
					if not project:
						raise SessionFindOneError('More than one found. Need project name')
					raise SessionFindError('More than one found. Need project name')
				else:
					return session_entity

		# Didnt find a match in session, so go ask Shotgun
		if entity_type=='Project':
			filters = [[key, 'is', entity_name] for key in name_keys]
			filter_operator = 'any'
		else:
			filters = [[name_keys[0], 'is', entity_name] for key in name_keys]
			if project:
				filters.append(['project', 'is', project])

		# get single entity from Shotgun
		try:
			RESULT = cls._shotgun_find_one(entity_type, filters,
						                   filter_operator=filter_operator, **kwargs)
		except ShotgunFindOneError:
			raise ShotgunFindOneError('More than one found. Need project name.')
		except ShotgunFindError:
			return None # empty entity? nah

		# init entity object and return that
		return cls._get_entity_object(RESULT)#, filters, filter_operator)


	# TODO: PROJECTNAME
	# what if task asset with code unique PER PROJECT. We'll need  the project as well then
	@classmethod
	def _find_session_entity(cls, entity_type, keys, value, project=None, errors='strict'):
		'''Looks for entitity whose ``key``(usually ``id`` or ``code``) matches ``value``.
		TODO: Maybe expose this.'''
		session = cls.__session__.get(entity_type)
		if not session:
			return None

		session_matches = []
		if keys=='id':
			# find entity of type matching given id (if it exists)
			session_matches = [ent for ent in session.values() if ent.id==value]
		else:
			# find by name (code, name, shortname, project)
			if isinstance(keys, basestring): # always loop keys
				keys = keys,

			for entity in session.values():
				for k in keys:
					if entity.data.__dict__.get(k) == value:
						session_matches.append(entity)
						break

		# IMPORTANT VIP TODO: match on project as well - REQUIRED IF code
		if session_matches:
			# found the requested entity among the already loaded ones
			if len(session_matches)>1 and keys!='id':
				# Duplicate names; need to get the one belonging to given project (if any)
				if project:
					# do all entries have project entry
					if not all([e.data.project for e in session_matches]):
						# nah, gonna have to ask Shotgun about this
						return None
					project_entity = [e for e in session_matches if e.get('project')==project]
					if len(project_entity)==1:
						return project_entity[0]

				if errors=='strict': # find_by_name handles errors itself
					# If the code field is set to unique in Shotgun, we shouldn't ever get
					# duplicate when filtering by code. But we can never be sure, so raise
					# hell here if we get more than one
					raise Exception("More than one %s named '%s' found"
									% (base.plural(entity_type).lower(), entity_name))
				else:
					return session_matches
			return session_matches[0]
		return None


	@classmethod
	def _get_entitylist_object(cls, entity_type, entities, filters):
		'''Given a list of Shotgun entity dicts, returns an EntityList object of
		the same type as the Shotgun entities (ShotList, AssetList, etc).'''
		for i, e in enumerate(entities):
			if not isinstance(e, ShotgunEntity):
				entities[i] = cls._get_entity_object(e)

		import entities_shotgun # avoid circular
		cls = entities_shotgun.get_entity_class(entity_type, True)

		entitylist = cls(entities) # recurse error starts here
		entitylist.__dict__['filters'] = filters
		return entitylist


	@classmethod
	def __has_unique_code(self, entity_type):
		return True

	#def setattr(self, key, value):
	#	self.__dict__[key] = value

	@classmethod
	def _update_data(self, entity, data):
		entity.data.update(data)


##	def purge_entities(self, entity_types=None):
##		'''Remove all entities, or entities of given type, from session. When this
##		is done, all entity objects will be recreated, with the latest data from
##		Shotgun.
##
##		Note that when doing this, entity objects that are already in use, will not
##		be the same as those subsequently returned by qBrain. Most of the time, it
##		is better to use ``purge_data`` (not implemented), which will preserve the
##		entity objects, but remove all existing data from them.'''
##		if not entity_types:
##			entity_types = self.__session__.keys()
##		elif isinstance(entity_types, basestring):
##			entity_types = [entity_types]
##		for typ in entity_types:
##			if typ in self._session___:
##				del(self._session___[typ])
##
##	def purge_data(self):


	def commit(self, _MOCK=None):
		'''Submits any pending updates to Shotgun.'''
		# TODO: Before comitting anything, make sure project has been added to
		# all new entities that require them

		self.__dict__['cunt'] = Cunt(self.__pending__, self.__pending_new__,
		                             self.__session__, self.__schemas__,
		                             shotgun_obj = _MOCK or self.shotgun)

		# TODO: if fail, gotta clear failed entity from pending and roll back?
		# Or maybe not, uiser must set correct data
		# TODO: catch and raise exception here?
		# perhaps optin to commit each individually, so we're left with those
		# that are fucked in pending
		result = self.cunt.commit()

		assert self.__class__.__pending__ is self.cunt.pending
		assert self.__class__.__pending_new__ is self.cunt.pending_new

		for k in self.__class__.__pending__.keys():
			del(self.__class__.__pending__[k])
		for k in self.__class__.__pending_new__.keys():
			del(self.__class__.__pending_new__[k])

		assert self.__class__.__pending__ is self.__pending__
		assert self.__pending__ is self.cunt.pending
		assert self.__pending__ is self._shared['pending']

		return result


	def rollback(self):
		# todo: set code everywhere
		for (type_, id_), data in self.__pending__.items():
			entity = self._find_one_by_id(type_, id_)
			entity.data.rollback()
			#for k, v in data.items():
			#	#if k=='code'
			#	entity.data.setattr(k, v['orig_value'], vetted=True, secret_argument=4523)
			del(self.__pending__[(type_, id_)])
		for k in self.__pending_new__.keys():
			del(self.__pending_new__[k])


	def print_pending(self):
		pending = {'new': {'all':{}}, 'update': {'all':{}}, 'print':[]}
		prints = []
		for pnd in self.__pending_new__.values():
			pending['new'].setdefault(pnd.type, {})
			pending['new'][pnd.type][pnd.code] = pnd.data.extract()
			pending['new']['all'][pnd.type, pnd.code] = pnd

			pending['print'].append(u'new %s: %s - %s' % (pnd.type.ljust(10), pnd.code.ljust(30), unicode(pnd.data.extract() )))

		for (type, id), data in self.__pending__.items():
			ent = self.GET(type, id)
			pending['update']['all'][type, ent.code] = data
			pending['update'].setdefault(type, {})
			pending['update'][type][ent.code] = ent, data

			#dadada = dict([(k, ('%s > %s' % (v['orig_value'], v['value'] ))) for k, v in data.items()])
			pending['print'].append(u'update %s: %s - %s' % (ent.type.ljust(10), ent.code.ljust(30), unicode(data)))

		#if prnt:
		print '\n'.join(sorted(pending['print']))
		return pending


	def get_pending_new(self, prnt=True):
		new = [e for e in self.__pending_new__.values() if e.type == self.type]
		entitylist_class = self._get_entity_class(self.type, True)
		return entitylist_class(new)


class ShotgunEntityList(Shotgun_EntityCore, entity_core.EntityList):
	def __init__(self, data):
		Shotgun_EntityCore.__init__(self)
		entity_core.EntityList.__init__(self, data) # super

	def get(self, code_id_filters, default=None):
		if isinstance(code_id_filters, list):
			code_id_filters.extend([['id','is',e.id] for e in self.data])
			return self.find(code_id_filters, filter_operator='any')
		else: # super
			return entity_core.EntityList.get(self, code_id_filters, default=None)

	def fetch(self, *fields):
		if len(fields)==1 and isinstance(fields[0], (list, tuple)):
			fields = fields[0]

		#fields = map(self.schema.key, fields) # add sg_ to field names where needed

		ids = [['id','is',e.id] for e in self.data]
		fetch_fields = []
		for f in fields:
			if not all([f in e.data for e in self.data]):
				fetch_fields.append(f)

		if not fetch_fields:
			return self

		result = self._shotgun_find(self.type, ids, fetch_fields,
		                            filter_operator='any',
		                            auto_add_code=False) # separate base class!
		result_by_id = dict([(e['id'], e) for e in result])

		for ent in self.data:
			# todo: what if number of items have changed on the server since we first got this
			ent.data.update(result_by_id[ent.id])

		return self

	def fetch_all(self):
		fields = [c for c in self.schema \
				  if not c.startswith('smart_') and not c.startswith('step_') and c!='image']
		self.fetch(*fields)
		return self

	def has_fetched(self, key):
		'''Returns True if given Shotgun field has already been fetched'''
		#piss = [e for e in self]
		return all([e.has_fetched(key) for e in self])

	def sorted(self, key):
		'''Returns list of entities sorted (case insensitively) by given key'''
		key = self.schema.key(key, True)
		if not self.has_fetched(key):
			self.fetch(key)
		return entity_core.EntityList.sorted(key) # super



class ShotgunEntity(Shotgun_EntityCore, entity_core.Entity):
	__name_key__ = 'code'

	def __init__(self, data=None, **kwargs):
		# super calls Shotgun_EntityCore.__init__, which sets self._shared
		# then Shotgun_EntityCore.__init__ super calls EntityCore.__init__
		# It inherits from Entity, but that doesnt hav any constructor
		'''
		Inheritance:

		EntityCore
		  Entity
		  Shotgun_EntityCore
		    ShotgunEntity <-- this
		'''
		# call Shotgun_EntityCore constructor
		# only sets the self._shared attr
		Shotgun_EntityCore.__init__(self, data=data, **kwargs)

		# todo: maybe we don't want to do this?
		entity_core.Entity.__init__(self, data=data, **kwargs)

		self.__dict__.update({
			'sg': None,
		    #'new': False,
		    'links': {},
		    #'schema': self.__schemas__[self.type],
			'linked_entities': {}
		})

		# ----------------------------------------------------------------------
		'''
		Set a couple of standard things on entity. Explain better later

		The ID field is used by other links and shit, persistant, you know
		Should be named something else. sg:?

		'''
##		self.__dict__.update({
##		    'ID': {'type': self.type, 'id': data['id']},
##		    '_id': data['id'],
##		    '_code': data.get('code',data.get('name'))
##		})
##
##		# Add this entity to the session
##		self.__session__[self.type][self._id] = self
##
##		self._set_data(data, **kwargs)

##	def _set_data(self, data, **kwargs):
##		if isinstance(data, basestring):
##			'''If first argument is a string, eg Asset('chair').
##			We'll assume user wants to create a new entity of that name.
##			Todo: Which entities do *not* have names but may take a single argument as well?
##			'''
##			if 'code' in self.schema:
##				data = {'code': data} # only add code here; rest is added below
##				if self.type=='Project':
##					data['name'] = data['code'] # any others?
##			else:
##				raise SchemaError('Cannot pass string when creating entity of type '+self.type)
##		elif isinstance(data, dict) and kwargs:
##			raise ValueError('Cannot pass data as dict *and* keyword arghuments at the same time')
##		#entity_type = self.type
##
##		'''
##		User may pass entity data as dict, or as arbitrary arguments.
##		The following gives the same result: ::
##
##		  Asset({'code': 'chair', 'asset_type': 'prop'})
##		  Asset(code = 'chair', asset_type = 'prop'})
##		  Asset('chair', asset_type = 'prop')
##		'''
##		if data:
##			for k,v in kwargs.items():
##				data[k] = v
##		else:
##			data = kwargs
##
##		''' When creating new entities, no id exists yet,
##		so use Python object's memory adress'''
##		if 'id' not in data:
##			data['id'] = id(self)
##			self.__dict__['new'] = True
##			self.__pending_new__[id(self)] = self
##
##		if not isinstance(data, dict):
##			raise TypeError(("'data' argument is of wrong type. "
##			                 "Expected dict; got %s" % base.typestr(data)))
##
##		# ----------------------------------------------------------------------
##		'''Instance the data class, which holds all Shotgun/database data. We do not set data yet, that is done below by Data.setattr so that we can run validification on it'''
##		self.__dict__['data'] = self.__data_class__(
##		        data = {},
##		        type = self.type,
##		        schema = self.schema,
##		        new = self.new,
##		        daddy = self
##		    )
##
##		if self.new: # move this whole thing to Data.__init__?
##			for k, v in data.items():
##				# Set each attr on data. If id, bypass validation
##				self.data.setattr(k, v, vetted=(k=='id'), secret_argument=238)
##		else: # data is straight out of shotgun, so no need for validating
##			self.data._set_data(data)
##
##		isinstance(self.data, sg_data.Data)

##	def set_code(self, value):
##		self.data.setattr('code', value, secret_argument=987)
##		self._old_code = self.code
##		self.code = value
##		self.named[value] = self.named[self._old_code]


	"""
	def __setattr__(self, key, value):
##		if key=='code':
##			self.set_code(value)

		self.data.setattr(key, value, secret_argument=123)
		##		if key in self.schema:
		##			self.data.setattr(key, value)
		##		elif 'sg_'+key in self.schema:
		##			self
		##		else:
		##			raise SchemaError(key)
	setdata = __setattr__

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		return self.__getattr__(key)

	def __setitem__(self, key, value):
		if key in self.__dict__:
			self.__dict__[key] = value
		else:
			return self.data.setattr(key, value, secret_argument=2210)

	def __repr__(self):
		if 'code' in self._schema:
			return "%s(code='%s', id=%s)" % (self.type, self._code, self._id)
		else:
			return "%s(id=%s)" % (self.type, self.id)
	"""

	def __getattr__(self, key):
##		if key=='code':
##			self.__class__.ask_code += 1
##			return self.data.__dict__['code'] # oooh
##		if key=='id':
##			self.__class__.ask_id += 1
##			return self.data.__dict__['id'] # oooh

		if isinstance(key, int):
			raise TypeError(key)
		#if key =='name' and 'code' in self.__dict__:
		#	return self.code+


		if key not in self.data.__dict__:
			if 'sg_'+key in self.data.__dict__:
				return self.data.__dict__['sg_'+key]
			elif key in self.schema:
				if self.new:
					# if this is a new shot, data hasnt been set yet
					return None
				else:
					# fetch from shotgun
					self.fetch(key)
			elif 'sg_'+key in self.schema:
				if self.new:
					return None
				self.fetch('sg_'+key)
			else:
				raise AttributeError(key)

		if key in('seq', 'sg_sequence', 'sequence'):
			key = 'sg_sequence'

		if key in self.schema:
			data_type = self.schema[key]['data_type']
			if data_type in ('entity', 'multi_entity'):
				valid_types = self.schema[key]['valid_types']
				if len(valid_types)>1:
					# todo: mixed EntityList
					return self.data.__getattr__(key)
				else:
					entity_type = valid_types[0]

			if data_type == 'entity':
				return self._get_linked_entity(entity_type, key)
			elif data_type == 'multi_entity':
				# todo: FAIL ON Project.users
				return self._get_linked_entitylist(entity_type, key)

		return self.data.__getattr__(key)

	def get(self, key, default=-666):
		if default==-666:
			return getattr(self, key)
		else:
			try:
				return getattr(self, key)
			except:
				return default


	def _get_linked_entity(self, entity_type, linkfield):
		link = (entity_type, linkfield)
		if not linkfield in self.data:
			self.fetch(linkfield)
		if link in self.links:
			return self.links[link]
		else:
			sg_link = self.data[linkfield]
			if sg_link:
				# assume that name==code
				if self.__name_key__ and self.__name_key__ not in sg_link:
					if self.__name_key__:
						sg_link[self.__name_key__] = sg_link['name']
						if not 'name' in self.schema:
							del(sg_link['name'])

				return self._get_entity_object(sg_link)
		return None

	def _get_linked_entitylist(self, entity_type, linkfield, cached=False):
		'''Returns EntityList of linked entities. For example, Shot.tasks > TaskList'''
		"""
		Once an EntityList of linked entities has been created, it can be stored on
		this entity, so that the same EntityList gets returned in the future.
		Decrepated for now."""
##		link_key = '%s.%s' % (entity_type, linkfield)
##
##		if cached and link_key in self.links:
##			return self.links[link_key]

		# If data for linkfield hasnt been fetched from Shotgun, get it now
		if linkfield not in self.data:
			self.fetch(linkfield)

		sg_links = self.data[linkfield] # [{id:x,name:x,type:x}]
		sg_links_w_code = [] # modified data that will be used on entity, includes code
		# assume that name==code.

		if 'code' not in self.__schemas__[entity_type]:
			# todo: fails when looping users
			raise Exception('code')

		#if self.__name_key__\
		#   and not any([self.__name_key__ in e for e in self.data[linkfield]]):
		# The original link data on each Shotgun has the format {name:x,id:0,type:whatev}
		# If we need to create new entities for any of those linked, we use 'code'
		# instead of 'name', and not 'type'. So make a new list of links formatted as
		# {code:x,id:0}
		for e in self.data[linkfield]:
			sg_links_w_code.append({'code': e['name'], 'id': e['id'], 'type': e['type']})
##			e = e.copy()
##			e[self.__name_key__] = e['name']
##			if not 'name' in self.schema: # blahhrggg
##				del(e['name'])

		# get EntityList for the links - eg ShotList if entity_type is 'Shot'
		entitylist = self._get_entitylist_object(entity_type,
	                                             sg_links_w_code, None) #jdjsks93
		entitylist.setattr('owner', (self, linkfield))
		#self.links[link] = entitylist

		return entitylist

	#def is_virtual(self):
	#	return self.id == id(self)

	def has_fetched(self, key):
		'''Returns True if given Shotgun field has already been fetched'''
		return key in self.data.keys()

##	def update(self, data):
##		for k, v in data.items():
##			self.data.setattr(k, v, secret_argument=644)

	def fetch(self, *fields):
		if len(fields)==1 and isinstance(fields[0], (list, tuple)):
			fields = fields[0]

		# BUG: data not defined yet on new entities
		isinstance(self.data, sg_data.Data) # wing
##		if self.id == id(self):
##			raise Exception('This entity does not exist in Shotgun yet')
		if not fields:
			raise ArgumentError('fields')
		result = self._shotgun_find_one(self.type, [['id','is',self.id]], fields)
		self.data.update(result)
		return self

	def fetch_all(self, *fields):
		return self.fetch(*self.schema.keys())

	#@isVirtual
	def url(self, load=False):
		'''Returns the Shotgun URL for this entity. If ``load``, opens page in web browser.'''
		if self.id == id(self):
			raise Exception('This entity does not exist in Shotgun yet')
		url = '%s/detail/%s/%s' % (
			self.shotgun.base_url, self.type, self.id)
		if load:
			import webbrowser
			webbrowser.load_new_tab(url)
		return url


class Cunt(object):
	def __init__(self, pending, pending_new, session, schemas, shotgun_obj=None):
		self.pending = pending # same as on entity class
		self.pending_new = pending_new
		self.session = session
		self.schemas = schemas
		self.shotgun = shotgun_obj
		self.results = []


	def shotgun_batch(self, requests):
		return self.shotgun.batch(requests)


##	def _commit_new_projects(self):
##		'''If any of the new entities are a Project, commit those first, as the
##		subsequent entities may be linked to new projects.'''
##		# commit any pending projects first
##		# todo: other required entity fields, eg new seq on new shot
##		new_projects =[]
##		for prj in self.get_pending(new=True, type='Project'):
##			.append({
##						        'entity_type': entity.type,
##						        'request_type': 'create',
##						        'data': data_submit
##						    })
##
##		if new_projects:
##			self._commit_new_do_it(new_projects)

	def commit(self, mock=None):
		new_entities = self.get_pending(new=True)
		pending_before_submit_new = self.pending.copy()

		if new_entities:
			# Submit new entities, then add any entity links to pending.
			pending_updates = self._commit_new(new_entities)
			if pending_updates:
				if any([k in self.pending for k in pending_updates.keys()]):
					raise Exception('Now, what the fuck')
				self.pending.update(pending_updates)


		# used by return
		new_and_updated_entities = self.pending.values()
		new_and_updated_entities.extend(self.pending_new.values())

		#-----------------------------------------------------------------------
		if self.pending:
			UPDATES = []
			for (typ, id_), data in self.pending.items():
				if not data:
					# empty entry in pending. Something's gone wrong somewhere
					print ('WARNING: pending contains empty entries. '
					       'These have been ignored while committing')
					continue

				pending_data = dict([(k, v) for k, v in data.items()])
				submit_data = {}
				for k, v in pending_data.items():
					if k == 'sg_custom_data':
						submit_data[k] = str(v['value'])
					else:
						submit_data[k] = v['value']

				UPDATES.append({
					    'entity_type': typ,
					    'request_type': 'update',
					    'entity_id': id_,
					    'data': submit_data
					})

			sg_result = self.shotgun_batch(UPDATES) # todo: also return result of comitting new ents


			# update entities with shit returned from Shiotgun. Do we need this?

##			for k, v in sg_result.items():
##				entity = self.session[
##				if entity.schema[k]['data_type']=='entity':
##					#assert v['id'] == entity['data'][k]['id'], (k, v['id']
##					pass # different id, bitch
##				elif entity.schema[k]['data_type']=='multi_entity':
##					pass
##				elif isinstance(v, dict) and 'local_path' in v:
##					pass # cant be bothered
##				elif k != 'id':
##					if v in ('',None):
##						assert entity.data[k] in ('',None)
##					else:
##						assert entity.data[k] == v
			#del(k,v)

		return new_and_updated_entities

	def _commit_new(self, new_entities):
		'''
		Submit new entities before submitting any updates.

		self._commit_new() only creates the entities and saves data for fields
		that aren't entity links.

		The new entities are updated with any entity link data after they've
		been created. Otherwise, we'd just get errors when trying to link to
		another new entity that hasnt been created in Shotgun yet.'''
		e, errors = None, []
		# Assert that all new entities have project set (if they need it). # EXTRACT THIS
		for e in new_entities:
			if 'project' in e.schema and 'project' not in e.data:
				errors.append(e)
		if errors:
			wrongs = ', '.join([str(e) for e in errors])
			if len(errors)==1:
				message = str(errors[0])+' has not been assigned to a project'
			else:
				message = '%i entities have not been assigned to a project: %s' \
				    % (len(errors), ', '.join(sorted([str(e) for e in errors])))

			raise SchemaError(message)
		del(e, errors)

		NEW_PROJECTS, BATCH, POSTPONE = [], [], []
		for entity in new_entities:
			# Get all of entity's data. Also auto converts any entity links to entity
			# IDs.
			# Fixed bug: don't deepcopy - we need the entity ids to be the same
			# reference, so that temp ids on links to newly created entities are
			# replaced with the ones returned from Shotgun
			# Todo: Perhaps should make the new entity thing clearer
			entity_data = entity.data.extract_data(deepcopy=False)

			# none entity data that will be submitted to Shotgun as part of the creation request.
			data_submit = {}

			# entity links on new entities are not submitted until *all* new entities
			# have been created (except links to Project)
			data_postpone = {}

			for k, v in entity_data.items():
				if entity.schema[k].is_entity(): # entity, multi_entity
					if entity.schema[k]['valid_types'] == ['Project']:
						# project is a required field on a lot of entity types, so always submit that
						data_submit[k] = v
					else:
						# entity links are not submitted until *all* new entities
						# have been created.  We could have sorted out which entities
						# are new and which already exist, then submitted links to
						# existing entities as we create the new entity, but too much hassle
						data_postpone[k] = v
				else:
					# just a normal field, ie not entity link, so submit that now
					data_submit[k] = v

			if data_postpone:
				# Entity columns that will be added to self.__pending__ once the entity has been submitted/created in Shotgunpush to normal pending
				POSTPONE.append([entity.ID, data_postpone])

			if entity.type=='Project':
##				NEW_PROJECTS.append({'entity_type': entity.type,
##				                     'request_type': 'create', 'data': data_submit})
				NEW_PROJECTS.append((entity, data_submit))
			else:
##				BATCH.append({'entity_type': entity.type,
##					    'request_type': 'create', 'data': data_submit})
				#BATCH.append(data_submit)
				BATCH.append((entity, data_submit))
			del(entity, entity_data, data_submit, data_postpone, k, v)

		if NEW_PROJECTS:
			# If any of the new entities are a Project, commit those first, as the
			# subsequent entities may be linked to the new project(s).
			self._commit_new_do_it(NEW_PROJECTS)

		if BATCH:
			self._commit_new_do_it(BATCH)

		# remove the entities that were created from list of pending new entities. Note that we don't just replace with a new dict; lots of objects use this particular dict instance
		for id_, entity in self.pending_new.items():
			if not entity.new:
				del(self.pending_new[id_])

		postponed_updates = {}
		if POSTPONE:
			# Now that we have the Shotgun ids for the new entities, add any
			# remaining entity link data for them to the normal list of pending changes
			for (ID, data) in POSTPONE:
				id_type = (ID['type'], ID['id'])
				postponed_updates.setdefault(id_type, {})
				for sg_field, value in data.items():
					postponed_updates[id_type][sg_field] = {
					                               'value': value,
					                               'orig_value': None}
		return postponed_updates


	def get_pending(self, new=False, type=None):
		'''Get list of new and/or changed entities that will be submitted
		to Shotgun'''
		if type and new:
			return [ent for ent in self.pending_new.values() if ent.type==type]
		elif type:
			return [ent for ent in self.pending.values() if ent.type==type]
		elif new:
			return [ent for ent in self.pending_new.values()]
		else:
			return [ent for ent in self.pending.values()]


	def _commit_new_do_it(self, pending):
		batch = []
		for entity, request in pending:
			batch.append({
		        'entity_type': entity.type,
		        'request_type': 'create',
		        'data': request#entity.data.extract_data()
		    })

		diggadoo = dict([((e['entity_type'],e['data'].get('code')), e['data']) for e in batch])
		self.results.append({'request_flattened': diggadoo,
		                     'pending':pending,
		                     'request': batch})
		del(entity, request, diggadoo)

		result = self.shotgun_batch(batch)
		self.results[-1]['result'] = result

		for i, sg_data in enumerate(result):
			entity = pending[i][0]

			# sg_data: the entity data returned from Shotgun
			# entity: the original entity object

			if 'type' in sg_data and 'type' not in self.schemas[sg_data['type']]:
				# shotgun returns 'type' when creating entities, although that
				# isn't part of schema
				del(sg_data['type'])

			# checking that returned sg_data is the same
			# maybe decrepate this
			for k, v in sg_data.items():
				if not entity.data._is_same_value(k, entity.data[k], v):
					vv = (k, entity.data[k], v)
					entity.data._is_same_value(k, entity.data[k], v)
					del(vv)
			del(k,v)

			# update entity's data with what was returned from Shotgun.
			# This includes the id thats been assigned by Shotgun
			entity.data._set_data(sg_data)

			# So far, the new entity has had a placeholder id.
			# Set the one it was assigned in Shotgun
			# Use entity.setattr to set on entity itself, NOT entity.data
			entity.setattr('id', sg_data['id'])

			# Also set sg id on link ID field. This ensures that other new entities
			# with links that point to this one are updated correctly
			entity.ID['id'] = sg_data['id']

			# housekeeping
			entity.setattr('new', False)
			entity.data.__dict__['_new'] = False

			# replace the entry for the entity in session with proper Shotgun id
			sess = entity.__session__
			del(sess[entity.type][id(entity)]) # remove temporary entry (uses old temporary id)
			sess[entity.type][entity.id] = entity # add entity again (same object) with new id



if __name__=='__main__':
	users = get_users()
	from entities_shotgun import Project
	pp = Project.find('pelle2')
	pps = Project.GET('Project', [['name', 'is', 'big_buck_bunny']])
	pp.description = 'ansik'
	pp.commit()