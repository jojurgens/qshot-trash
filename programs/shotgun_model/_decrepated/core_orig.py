import time

import UserList
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import sg_base as base
from sg_base import ArgumentError, SchemaError, ShotgunMissingEntity, \
     ShotgunFindError, ShotgunFindOneError, SessionFindError, SessionFindOneError
import sg_data
from schema import Schema


_PROJECT_KEYS = ['code', 'id', 'sg_root', 'sg_shortname', 'sg_status', 'sg_type']


import UserDict
class Session(UserDict.UserDict):
	_shared_state__ = dict([(typ, {}) for typ in base._schema.keys()])
	def __init__(self):
		self.data = self._shared_state__
		self.queries = []

	def clear(self):
		for typ in base._schema.keys():
			self[typ].clear()
		del(self.queries[:])


class Shotgun(object):
	_shared_state__ = {}
	def __init__(self):
		self.__dict__ = self._shared_state__
		if not self._shared_state__:
			try:
				import _dependencies.shotgun.api_json.shotgun_api3 as shotgun
				import _dependencies.shotgun.config as config
			except:
				import apps.shotgun_api as shotgun
				import apps.shotgun.config as config
			self.sg = shotgun.Shotgun(base_url = config.url,
				                      script_name = config.api[0],
				                      api_key = config.api[1],
				                      convert_datetimes_to_utc=True,
				                      http_proxy=None,
				                      ensure_ascii=True,
				                      connect=True)


	def batch(self, requests):
		return self.sg.batch(requests)

	def find_one(self, entity_type, filters, fields=None, order=None,
	                    filter_operator=None, retired_only=False):
		return self.sg.find_one(entity_type, filters, fields, order,
		                    filter_operator, retired_only)

	def find(self, entity_type, filters, fields=None, order=None,
            filter_operator=None, limit=0, retired_only=False, page=0):
		return self.sg.find(entity_type, filters, fields, order,
		                    filter_operator, limit, retired_only, page)

##class SingleParameter(object):
##	'''http://stackoverflow.com/questions/412951/how-to-implement-property-with-dynamic-name-in-python'''
##	def __init__(self, name):
##		self.name = name
##
##	def get(self, entity):
##		key = entity.schema.key(self.name)
##		if key not in entity.data.__dict__.keys():
##			entity.fetch(key)
##		return entity.data.__dict__[key]
##
##	def set(self, entity, value):
##		entity.data.setattr(self.name, value)
##
##	v = property(fget=get, fset=set, doc='value of parameter')
##
##class EntityCore(object):
##	def __new__(cls, data=None, **kwargs):
##		for k in cls.__schemas__[cls.type].keys():
##			par = SingleParameter(k)
##			setattr(cls, k, property(fget=par.get, fset=par.set))


class EntityCore(object):
	_session_ = Session()
	'''Shared between all objects. Holds single instance of each entity object,
	to ensure that we never create more than one instance of each entity.'''

	__untouched__ = False
	__pending__ = {}
	__pending_new__ = {}
	__pending_thumbnails__ = []
	__schemas__ = base._schema
	__omit__ = ['sg_status_list','is_not', 'omt']
	__shotgun__ = None

	@classmethod
	def _shotgun(cls):
		if not cls.__shotgun__:
			cls.__shotgun__ = Shotgun()
		return cls.__shotgun__

	@property
	def shotgun(self):
		return self._shotgun()

	def __new__(cls, data=None, **kwargs):

		if not data: # empty entity
			return object.__new__(cls)

		# Entity type is derrived from classname - eg Asset, AssetList = Asset
		cls.type = cls.__name__.replace('List', '')

		# Look for any existing copy of this entity (entity_type/id) in session.
		# Return that if any found, instead of making a new one
		entities = cls._session_[cls.type]
		if isinstance(data, dict) and data.get('id') in entities:
			return entities[data['id']]

		return object.__new__(cls) # didnt exist in session; return new


	@classmethod
	def new_session(cls):
		cls._session_.clear()
		# todo: Do we ant to keep these the same?
		# cls._session_.clear()
		# del(cls._shotgun_queries_[:])
		return cls._session_

	@classmethod
	def _get_entity_class(cls, entity_type, entitylist):
		import entities as e # avoid circular
		return e.get_entity_class(entity_type, entitylist)

	@classmethod
	def _shotgun_find(cls, entity_type, filters, fields=None, all_fields=False,
	                  auto_add_code=True, **kwargs):

		#Get/validate list of fields to request from Shotgun
		fields = cls._shotgun_find__get_fields(kwargs, fields, entity_type,
		                                        all_fields, auto_add_code)

		# ----------------------------------------------------------------------

		for filth in filters:
			# raise if trying to query a newly created entity
			if filth[0] == 'id':
				entity = cls._session_[entity_type][filth[2]]
				if entity.__dict__.get('new'):
					#name = getattr(entity, 'code', getattr(entity, 'name', ''))
					# fix this: always 'code'. also on new ents
					raise Exception("The %s with name '%s' and id %s has not been saved to Shotgun yet."\
					                % (entity_type, entity.code, entity.id))

			# If any filter entries are Entity objects, use Entity.ID as the filter
			# ({'entity_type':'Shot', 'id':123} etc)
			if isinstance(filth[2], Entity):
				filth[2] = filth[2].ID

		# ----------------------------------------------------------------------

		# do shotgun query
		tm = time.time()
		SG_RESULT = cls._shotgun().find(entity_type, filters, fields, **kwargs)

		# ----------------------------------------------------------------------

		# prinxt misc info - for example:
		# Project.find Shot: 2.3 seconds, 268 entities - [['project', 'is', {'type': 'Project', 'id': 324}], ['sg_status_list', 'is_not', 'omt']]
		filters_str = str(filters)
		if len(filters)>8:
			filters_str = str(filters[:8])[:-1] + ('...(%s more)' % (len(filters)-8))
			filters_str = filters_str.replace(' ','')
		print '%s.find %s: %s seconds, %s entities - %s' % \
		      (cls.__name__, entity_type, round(time.time()-tm, 4), len(SG_RESULT), filters_str)

		# decrepate this:
		cls._session_.queries.append((entity_type, filters, fields, kwargs, SG_RESULT))

		return SG_RESULT

	@classmethod
	def _shotgun_find__get_fields(cls, kwargs, fields, entity_type, all_fields, auto_add_code):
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
			if not f:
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
	def find(cls, filters=None, **kwargs):
		return cls.GET(cls.type, filters, **kwargs)
	#get = find

	#def get(self, *args, **kwargs):
	#	in_list=False,

	@classmethod
	def GET(cls, entity_type=None, filters=None, fields=None, all_fields=False,
		    project=None, order=None, filter_operator=None, retired_only=False,
		    _force_fetch_=False, find_one=False, **kwargs):
		args = locals().copy()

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
		del(all_fields, fields, order, filter_operator, retired_only)

		if isinstance(entity_type, dict) or isinstance(filters, dict): # only filters!
			id = None
			if not filters and 'id' in entity_type and 'type' in entity_type:
				id = entity_type['id']
			elif 'id' in filters:
				id = filters['id']
			if id:
## find_one by id
				return cls._find_by_id(entity_type, id, **sg_find_args)
			else:
				raise ArgumentError('entity_type/filters (id)')

		#cls._session_.setdefault(entity_type, {}) # make sure theres an entry in session REDUNDANT
		#cached_entities = Entity._session_.get(entity_type, {})


		# ----------------------------------------------------------------------

		# get by id. This always returns single Entity
		# We check session entities first, since we don't always have to run a Shotgun query for this.
		if isinstance(filters, int)\
		   or (isinstance(filters, list) and len(filters)==1 \
			   and filters[0][0]=='id' and filters[0][1]=='is'):
			# Return session entity (with or without running Shotgun query).
## find_one by id
			return cls._find_by_id(entity_type, filters, **sg_find_args)

		# get by name. This always returns single Entity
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
		return cls._get_entitylist_object(entity_type, entity_objects, filters)


	@classmethod
	def _find_by_id(cls, entity_type, filters, **kwargs):
		if filters:
			# decrepated
			pass
		# filters is int (id) entity dict or object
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
	def _find_by_name(cls, entity_type, entity_name, project='', filter_operator='all', **kwargs):

		# DECREPATE multiple name fields functionality.
		# Move special shit to Project, HumanUSer
		# way too much magic

		if entity_type=='Project':
			name_keys = ('code', 'name', 'sg_shortname')
		elif 'code' in cls.get_schema():
			name_keys = ['code']
		else:
			raise SchemaError('don't know what name key to use')

		# user may pass project argument as Project instance, name, id or ID. #238873
		if project and not isinstance(project, dict):# EXTRACT
			if isinstance(project, Entity):
				project = project.ID
			else:
				if isinstance(project, basestring):
					project = cls._find_by_name('Project', project)
				elif isinstance(project, int):
					project = cls._find_by_id('Project', project)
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

		# Didnt find a math in session, so go ask Shotgun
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
		session = cls._session_.get(entity_type)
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

		if session_matches:
			# found the requested entity among the already loaded ones
			if len(session_matches)>1:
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
	def _get_entity_object(cls, sg_ent):
		'''Takes a Shotgun entity and returns the corresponding sg_model.Entity object.
		If Entity object is from session cache, updates it with the Shotgun data.
		For example

		1. We have previosuly fetched a bunch of sequences, so we have a cached
		   list of sequences stored in session - for example...

		      {'code': 'seq1, 'id': 29, 'title': 'Opening Credits'},
				 {'code': 'seq2, 'id': 30, 'title': 'Rabbit Happy'}},
			     {'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil'}}]

		2. We perform a Shotgun query for certain sequences, specifying that we
		  want to return the 'title' and 'status' fields. In this particular case,
		  the result of the query is three sequences: ::

			 {'code': 'seq2, 'id': 30, 'title': 'Rabbit Dancing with Joy', 'status': 'ip'}}
			 {'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}
			 {'code': 'seq4, 'id': 32, 'title': 'Rabbit eating', 'status': 'cmpt'}}

			Notice that in this example, the title field on seq2 has changed since
			we made our original query

		3. Once we got the Shotgun result, we look in session for
		   existing entries for the sequences that were returned. In this case,
		   we'll find that seq 2 and 3 already exists in the session, while seq4
		   does not.

		4. We apply the returned Shotgun data to the corresponding sequences in
		   session, so that it is up to date with the latest result from Shotgun
		  (at least for the fields we requested). ::

			{'code': 'seq2, 'id': 30, 'title': 'Rabbit Dancing with Joy', 'status': 'ip'}}
			{'code': 'seq3, 'id': 31, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}
			{'code': 'seq4, 'id': 32, 'title': 'Squirrels planning evil', 'status': 'cmpt'}}

		5. If any of the returned sequences are not in session (in this case, seq4),
		   we'll create Sequence instances of them and add those to session.

		6. Finally, we'll return a ``SeqList`` containing the Sequence objects
		   for those sequences that were returned from Shotgun.
		'''
		entity_type = sg_ent['type']
		#cls._session_.setdefault(sg_ent['type'], {})
		entity = cls._session_[entity_type].get(sg_ent['id'])

		if entity:
			# This entity has already been requested previously in current session,
			# so it has been stored in _session_. Update the existing, session entity
			# with whatever data we just got from Shotgun.
			cls._update_data(entity, sg_ent)
		else:
			# The entity we jut got from Shotgun wasn't found among the ones in session.
			# Most likely, it has not been included in previous search results - or
			# it has just been created in Shotgun. Instance the Entity object now

			# which Entity class to use (Project, Asset, Seq etc)
			entity_class = cls._get_entity_class(entity_type, False)

			# instance the entity
			entity = entity_class(sg_ent)

			# add to session
			cls._session_[entity_type][sg_ent['id']] = entity

		return entity


	@classmethod
	def _get_entitylist_object(cls, entity_type, entities, filters):
		'''Given a list of Shotgun entity dicts, returns an EntityList object of
		the same type as the Shotgun entities (ShotList, AssetList, etc).'''
		for i, e in enumerate(entities):
			if not isinstance(e, Entity):
				entities[i] = cls._get_entity_object(e)

		import entities as ent # avoid circular
		cls = ent.get_entity_class(entity_type, True)

		entitylist = cls(entities) # recurse error starts here
		entitylist.__dict__['filters'] = filters
		return entitylist


	@classmethod
	def __has_unique_code(self, entity_type):
		return True


	def setattr(self, key, value):
		self.__dict__[key] = value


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
##			entity_types = self._session_.keys()
##		elif isinstance(entity_types, basestring):
##			entity_types = [entity_types]
##		for typ in entity_types:
##			if typ in self._session___:
##				del(self._session___[typ])
##
##	def purge_data(self):


	def commit(self, _MOCK=None):
		'''Submits any pending updates to Shotgun.'''
		#if 'cunt' not in self.__dict__:
		# TODO: Before comitting anything, make sure project has been added to
		# all new entities that require them

		self.setattr('cunt', Cunt(self.__pending__, self.__pending_new__,
	                            self._session_, self.__schemas__,
	                            shotgun_obj = _MOCK or self.shotgun))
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
			entity = self._find_by_id(type_, id_)
			entity.data.rollback()
			#for k, v in data.items():
			#	#if k=='code'
			#	entity.data.setattr(k, v['orig_value'], vetted=True, secret_argument=4523)
			del(self.__pending__[(type_, id_)])
		for k in self.__pending_new__.keys():
			del(self.__pending_new__[k])


class Cunt(object):
	def __init__(self, pending, pending_new, session, schemas, shotgun_obj=None):
		self.pending = pending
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

		if new_entities:
			self._commit_new(new_entities)

		# used by return
		new_and_updated_entities = self.pending.values()
		new_and_updated_entities.extend(self.pending_new.values())

		#-----------------------------------------------------------------------
		if self.pending:
			UPDATES = []
			for (typ, id_), data in self.pending.items():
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

		errors = []
		# Assert that all new entities have project set (if they need it).
		for e in new_entities:
			if 'project' in e.schema and 'project' not in e.data:
				errors.append(e)
		if errors:
			wrongs = ', '.join([str(e) for e in errors])
			if len(errors)==1:
				message = errors[0]+' has not been assigned to a project'
			else:
				message = '%i entities have not been assigned to a project: %s' \
				    % (len(errors), ', '.join(sorted([str(e) for e in errors])))

			raise SchemaError(message)

		NEW_PROJECTS, BATCH, POSTPONE = [], [], []
		for entity in new_entities:
			# extract_data() extracts the attributes in the entity.data that are actual
			# database fields, not just behind the scenes stuff (ie is defined in Schema)
			entity_data = entity.data.extract_data()

			# data that will be submitted to Shotgun as part of the creation request
			data_submit = {}

			# entity links are not submitted until *all* new entities have been created
			data_postpone = {}

			for k, v in entity_data.items():
				if entity.schema[k].is_entity():
					if entity.schema[k]['valid_types'] == ['Project']:
						# project is a required field on a lot of entity types, so always submit that
						data_submit[k] = v
					else:
						# entity links are not submitted until *all* new entities have been
						# created We could have sorted out which entities are new and which
						# already exist, then submitted links to existing entities as we create
						# the new entity, but too much hassle
						data_postpone[k] = v
				else:
					# just a normal field, ie not entitylink, so submit that now
					data_submit[k] = v

			if data_postpone:
				# push to normal pending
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

##		__diggadoo = {
##		    'projects': dict([((e['entity_type'],e['data']['code']), e['data']) for e in NEW_PROJECTS]),
##		    'batch':    dict([((e['entity_type'],e['data']['code']), e['data']) for e in BATCH]),
##		    'postpone': dict([((e[0]['type'],e[0]['id']), e[1]) for e in POSTPONE])}

		if NEW_PROJECTS:
			# If any of the new entities are a Project, commit those first, as the
			# subsequent entities may be linked to new projects.
			self._commit_new_do_it(NEW_PROJECTS)

		if BATCH:
			self._commit_new_do_it(BATCH)

		# remove the entities that were created from list of pending new entities. Note that we don't just replace with a new dict; lots of objects use this particular dict instance
		for id_, entity in self.pending_new.items():
			if not entity.new:
				del(self.pending_new[id_])

		if POSTPONE:
			# now that we have the Shotgun ids for the new entities, add pending data
			# to the normal list of pending changes
			for (ID, data) in POSTPONE:
				self.pending[(ID['type'], ID['id'])] = \
				    {'value': data, 'orig_value': None} # def setpending

	#def _set_pending_value(self, type, id, value, orig_value):
	#	self.pending[(type, id] = {'value': data, 'orig_value': None}

	def get_pending(self, new=False, type=None):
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
			#if isinstance(entity, dict):
			#	data = entity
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
				if entity.schema[k]['data_type']=='entity':
					#assert v['id'] == entity['data'][k]['id'], (k, v['id']
					pass # different id, bitch
				elif entity.schema[k]['data_type']=='multi_entity':
					pass
				elif isinstance(v, dict) and 'local_path' in v:
					pass # cant be bothered
				elif k != 'id':
					if v in ('',None):
						assert entity.data[k] in ('',None)
					else:
						assert entity.data[k] == v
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
			sess = entity._session_
			del(sess[entity.type][id(entity)]) # remove temporary entry (uses old temporary id)
			sess[entity.type][entity.id] = entity # add entity again (same object) with new id


class _Thumbnail_mixin(object):

	def thumbnail_add(self, frame_path, errors='warn', check_exists=True, queue=True):
		# Do hollabaloo with thumbnail here

		if check_exists and not Path(frame_path).exists():
			message =('Thumbnail error: %s does not exist' % frame_path)
			if errors=='strict':
				raise OSError(message)
			elif errors=='warn':
				print message
			return

		if Path(frame_path).ext.lower() not in ('.png', '.jpg'):
			message =('Thumbnail for %s %s has wrong format. Only PNG and JPG allowed (%s).'\
		              % (self.type, self._code, frame_path))
			if errors=='strict':
				raise OSError(message)
			elif errors=='warn':
				print message
			return

		# disabled for now:
		##		if self.custom_data and '{' in self.custom_data:
		##			custom_data = eval(self.custom_data)
		##			thumb_create_date = Path(frame_path).created().str
		##		else:
		##			custom_data = {}

		custom_data = {}

		thumb_create_date = Path(frame_path).created().str

		if custom_data.get('thumbnail_date') == thumb_create_date:
			return False

		if queue:
			# only queuing thumbnails for upload at this point. Add to pending and returm
			self.__pending_thumbnails__.append((self, frame_path))
			return

		#def thumbnail_upload(self, frame_path, errors='warn', check_exists=True):
		# do the upload
		# upload thumbnail right away
		# Note that we should use thumbnail_batchupload when we have a lot of thumbs
		#return self._do_upload_thumbnail
		return self._do_upload_thumbnail(self.type, self.id, frame_path, thumb_create_date, commit=True)

	def _upload_thumbnail(self, frame_path, commit=False, prnt=True):
		tm = time.time()
		if prnt:
			print 'Uploading "%s"' % frame_path

		# do shotgun upload
		upload_id = self.shotgun.upload_thumbnail(self.type, self.id, str(frame_path))

#thumb_create_date = Path(frame_path).created().str
##		custom_data = {}
##		custom_data.update({
##				'thumbnail': unicode(frame_path),
##				'thumbnail_date': thumb_create_date or Path(frame_path).created().str,
##				'thumb_id': upload_id
##			})
##		#self.data.set_value('custom_data', str(custom_data))

		if commit:
			self.commit()

		if prnt:
			print 'Uploaded %s to %s in %s seconds' % (Path(frame_path).name,
		                                               self._code, round(time.time()-tm, 5))
		return upload_id

	def thumbnail_batch_upload(self):
		tm = time.time()
		pending = self.__pending_thumbnails__
		if not pending:
			# Nothing to do here
			return []
		#queue = [(entity, path) for (entity, path, filedate) in self.__pending_thumbnails__]

		import apps.shotgun.upload_thumbnails as thmb
		uppers = thmb.batch_upload(pending)
		self.__class__.__pending_thumbnails__ = []

		print '\nUploaded %s thumbnails in %s seconds' % (len(uppers), round(time.time()-tm, 3))

		# DO COMMIT CUSTOM DATA HERE
		return uppers

class Entity(EntityCore):
	__name_key__ = 'code'

	def __init__(self, data=None, **kwargs):
		c = self.__class__
		self.__dict__.update({
			'sg': None,
		    'new': False,
		    'links': {},
		    'schema': self.__schemas__[self.type],
			'linked_entities': {},
		    '_shared': {'pending': c.__pending__, 'pending_new': c.__pending_new__,
		                 'pending_thumbnails': c.__pending_thumbnails__,
		                 'session':c._session_, 'omit':c.__omit__}
		})
		del(c)

		# ----------------------------------------------------------------------
		# Figure out what entity data was passed

		if isinstance(data, basestring):
			'''If first argument is a string, eg Asset('chair').
			We'll assume user wants to create a new entity of that name.
			Todo: Which entities do *not* have names but may take a single argument as well?
			'''
			if 'code' in self.schema:
				data = {'code': data} # only add code here; rest is added below
				if self.type=='Project':
					data['name'] = data['code'] # any others?
			else:
				raise SchemaError('Cannot pass string when creating entity of type '+self.type)
		elif isinstance(data, dict) and kwargs:
			raise ValueError('Cannot pass data as dict *and* keyword arghuments at the same time')
		#entity_type = self.type

		'''
		User may pass entity data as dict, or as arbitrary arguments.
		The following gives the same result: ::

		  Asset({'code': 'chair', 'asset_type': 'prop'})
		  Asset(code = 'chair', asset_type = 'prop'})
		  Asset('chair', asset_type = 'prop')
		'''
		if data:
			for k,v in kwargs.items():
				data[k] = v
		else:
			data = kwargs

		''' When creating new entities, no id exists yet,
		so use Python object's memory adress'''
		if 'id' not in data:
			data['id'] = id(self)
			self.__dict__['new'] = True
			self.__pending_new__[id(self)] = self

		if not isinstance(data, dict):
			raise TypeError(("'data' argument is of wrong type. "
			                 "Expected dict; got %s" % base.typestr(data)))

		# ----------------------------------------------------------------------
		'''Instance the data class, which holds all Shotgun/database data. We do not set data yet, that is done below by Data.setattr so that we can run validification on it'''
		self.__dict__['data'] = sg_data.Data(
		        data = {},
		        type = self.type,
		        schema = self.schema,
		        new = self.new,
		        daddy = self
		    )

		if self.new: # move this whole thing to Data.__init__?
			for k, v in data.items():
				if k=='id':
					# Set id on entity.data, bypassing validation
					self.data.setattr('id', v, vetted=True)
				else:
					self.data.setattr(k, v)
		else: # data is straight out of shotgun, so no need for validating
			self.data._set_data(data)

		# ----------------------------------------------------------------------
		'''
		Set a couple of standard things on entity. Explain better later

		The ID field is used by other links and shit, persistant, you know

		'''
		self.__dict__.update({
		    'ID': {'type': self.type, 'id': data['id']},
		    '_id': data['id'],
		    '_code': data.get('code',data.get('name'))
		})

		# Add this entity to the session
		self._session_[self.type][self.id] = self

		isinstance(self.data, sg_data.Data)

##	def set_code(self, value):
##		self.data.setattr('code', value, secret_argument=987)
##		self._old_code = self.code
##		self.code = value
##		self.named[value] = self.named[self._old_code]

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

	def __getitem__(self, key):
		if key in self.__dict__:
			return self.__dict__[key]
		return self.__getattr__(key)

	def __setitem__(self, key, value):
		if key in self.__dict__:
			self.__dict__[key] = value
		else:
			return self.data.setvalue(key)

	def __repr__(self):
		if 'code' in self._schema:
			return "%s(code='%s', id=%s)" % (self.type, self._code, self._id)
		else:
			return "%s(id=%s)" % (self.type, self.id)


	def __getattr__(self, key):
		if isinstance(key, int):
			raise TypeError(key)
		#if key =='name' and 'code' in self.__dict__:
		#	return self.code

		if key not in self.data.__dict__:
			if 'sg_'+key in self.data.__dict__:
				return self.data.__dict__['sg_'+key]
			elif key in self.schema:
				self.fetch(key)
			elif 'sg_'+key in self.schema:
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
				return self._get_linked_entitylist(entity_type, key)

		return self.data.__getattr__(key)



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

	def _get_linked_entitylist(self, entity_type, linkfield):
		link = '%s.%s' % (entity_type, linkfield)
		if not linkfield in self.data:
			self.fetch(linkfield)

		if not link in self.links:
			sg_links = self.data[linkfield]

			# assume that name==code.
			if self.__name_key__ and not any([self.__name_key__ in e for e in sg_links]):
				for e in sg_links:
					e[self.__name_key__] = e['name']
					if not 'name' in self.schema:
						del(e['name'])

			entitylist = self._get_entitylist_object(entity_type, self.data[linkfield], None) #jdjsks93
			entitylist.owner = (self, linkfield)
			self.links[link] = entitylist
		else:
			entitylist = self.links[link]

		return entitylist

	def is_virtual(self):
		return self.id == id(self)

	def has_fetched(self, key):
		'''Returns True if given Shotgun field has already been fetched'''
		return key in self.data.keys()

	def update(self, data):
		for k, v in data.items():
			self.data.setattr(k, v, secret_argument=644)

	def fetch(self, *fields):
		if len(fields)==1 and isinstance(fields[0], (list, tuple)):
			fields = fields[0]

		# BUG: data not defined yet on new entities
		isinstance(self.data, sg_data.Data) # wing
##		if self.is_virtual():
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
		if self.is_virtual():
			raise Exception('This entity does not exist in Shotgun yet')
		url = '%s/detail/%s/%s' % (
			self.shotgun.base_url, self.type, self.id)
		if load:
			import webbrowser
			webbrowser.load_new_tab(url)
		return url


class EntityList(EntityCore):
	__name_equals_code__ = True

	def __init__(self, data):
		self.sg = self.shotgun
		self.schema = base._schema[self.type]
		c = self.__class__
		self._shared = {'pending': c.__pending__, 'pending_new': c.__pending_new__,
		                 'pending_thumbnails': c.__pending_thumbnails__,
		                 'session':c._session_, 'omit':c.__omit__}

		if not all([isinstance(d, Entity) for d in data]):
			#data = map(self.entity_class, data)
			raise TypeError('Expected entity')

		if not data:
			self.data = []
			self.named = {}
			return

		self.data = list(data)

		self.named = {}
		str(data[0].data)

		if 'code' in self.schema:
			self.named = sdict(dict([(e['code'], e) for e in data]))



	def __getattr__(self, key):
		if isinstance(key, int):
			return self.data[key]
		elif key in self.named:
			return self.named[key]

		if key in dir(self.entity_class):
			typ = self.type
			raise AttributeError("'%s' is a method or property on the %s class; not on this class (%sList)"\
			                     % (key, self.type,self.type))

		raise AttributeError(key)

	def __iter__(self):
		'''Makes EntityList iterable.
		This is the same as ``for e in self.data``
		'''
		return iter(self.data)

	def __getitem__(self, key):
		key = self.schema.key(key)
		if key in self.__dict__:
			return self.__dict__[key]
		return self.__getattr__(key)

	def __repr__(self):
		return str([e.__repr__() for e in self.data])


	def get(self, code_id_filters, default=None):
		if isinstance(code_id_filters, list):
			code_id_filters.extend([['id','is',e.id] for e in self.data])
			return self.find(code_id_filters, filter_operator='any')
		elif isinstance(code_id_filters, basestring):
			entities = [e for e in self.data if e.code==code_id_filters]
		elif isinstance(code_id_filters, int):
			entities = [e for e in self.data if e.id==code_id_filters]
		elif isinstance(code_id_filters, dict) \
		     and 'id' in code_id_filters\
		     and code_id_filters.get('type')==self.type:
			entities = [e for e in self.data if e.id==code_id_filters['id']]
		else:
			raise TypeError(str(type(code_id_filters)))

		if not entities:
			return default
		if len(entities)>1:
			raise Exception('Found more than one matching entity: ' +\
			                ', '.join([repr(e) for e in entities]))
		return entities[0]


	def fetch(self, *fields):
		if len(fields)==1 and isinstance(fields[0], (list, tuple)):
			fields = fields[0]

		#fields = map(self.schema.key, fields) # add sg_ to field names where needed

		ids = [['id','is',e.id] for e in self.data]
		result = EntityCore._shotgun_find(self.type, ids, fields, filter_operator='any', auto_add_code=False) # separate base class!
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

	def extract(self):
		return [e.data.extract() for e in self]

	def names(self):
		return sorted([unicode(e.code) for e in self.data], key=unicode.lower)

	def has_fetched(self, key):
		'''Returns True if given Shotgun field has already been fetched'''
		#piss = [e for e in self]
		return all([e.has_fetched(key) for e in self])

	def sorted(self, key):
		'''Returns list of entities sorted (case insensitively) by given key'''
		key = self.schema.key(key, True)
		if not self.has_fetched(key):
			self.fetch(key)

		slist = []
		for e in self.data:
			if isinstance(e[key], basestring):
				slist.append((e[key].lower(), e))
			else:
				slist.append((e[key], e))

		#data = [(str(e[key]).lower(), e) for e in self.data]]
		sort_list = sorted([d for d in slist])
		return [e[1] for e in sort_list]

	def first(self, key=''):
		return key and self.sorted(key)[-1] or self.data[-1]

	def last(self, key=''):
		return key and self.sorted(key)[-1] or self.data[-1]


	# -----------------------------------------------------------------------------------------------
	# -----------------------------------------------------------------------------------------------
	# -----------------------------------------------------------------------------------------------

	# list like methods (adapted from UserList)

	def __contains__(self, item):  # name in e, id in e, entity in e
		# silly billy
		if isinstance(item, basestring):
			return any([e.code==item for e in self.data])
		elif isinstance(item, int):
			return any([e.id==item for e in self.data])
		elif isinstance(item, Entity):
			return any([e is item for e in self.data])
		raise TypeError('Can only do contains comparisions on code, id or entity object')



	#def __repr__(self): return repr(self.data)
	def __lt__(self, other): return self.data <  self.__cast(other)
	def __le__(self, other): return self.data <= self.__cast(other)
	def __eq__(self, other): return self.data == self.__cast(other)
	def __ne__(self, other): return self.data != self.__cast(other)
	def __gt__(self, other): return self.data >  self.__cast(other)
	def __ge__(self, other): return self.data >= self.__cast(other)
	def __cast(self, other):
		if isinstance(other, self.__class__): return other.data
		else: return other
	def __cmp__(self, other):
		return cmp(self.data, self.__cast(other))
	__hash__ = None # Mutable sequence, so not hashable
	def __len__(self): return len(self.data)

	def __setitem__(self, i, item): # hmmm
		self.data[i] = item
	def __delitem__(self, i): del self.data[i]
	def __getslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		return self.__class__(self.data[i:j])
	def __setslice__(self, i, j, other):
		i = max(i, 0); j = max(j, 0)
		if isinstance(other, self.__class__):
			self.data[i:j] = other.data
		elif isinstance(other, type(self.data)):
			self.data[i:j] = other
		else:
			self.data[i:j] = list(other)
	def __delslice__(self, i, j):
		i = max(i, 0); j = max(j, 0)
		del self.data[i:j]
	def __add__(self, other):
		if isinstance(other, self.__class__):
			return self.__class__(self.data + other.data)
		elif isinstance(other, type(self.data)):
			return self.__class__(self.data + other)
		else:
			return self.__class__(self.data + list(other))
	def __radd__(self, other):
		if isinstance(other, self.__class__):
			return self.__class__(other.data + self.data)
		elif isinstance(other, type(self.data)):
			return self.__class__(other + self.data)
		else:
			return self.__class__(list(other) + self.data)
	def __iadd__(self, other):
		if isinstance(other, self.__class__):
			self.data += other.data
		elif isinstance(other, type(self.data)):
			self.data += other
		else:
			self.data += list(other)
		return self

	# makes no sense:
##	def __mul__(self, n):
##		return self.__class__(self.data*n)
##	__rmul__ = __mul__
##	def __imul__(self, n):
##		self.data *= n
##		return self

	def append(self, item): self.data.append(item)
	def insert(self, i, item): self.data.insert(i, item)
	def pop(self, i=-1): return self.data.pop(i)
	def remove(self, item): self.data.remove(item)
	def count(self, item): return self.data.count(item)
	def index(self, item, *args): return self.data.index(item, *args)
	def reverse(self): self.data.reverse()
	def sort(self, *args, **kwds): self.data.sort(*args, **kwds)
	def extend(self, other):
		if isinstance(other, self.__class__):
			self.data.extend(other.data)
		else:
			self.data.extend(other)