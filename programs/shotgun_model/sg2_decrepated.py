class EntityCore:

	GET


##		# We always return EntityList, unless called by find_one or called
##		# with id or code as *only* filtering keys.
##		return_single_entity = False
##		if isinstance(filters, (int, basestring)) or find_one:
##			return_single_entity = False

##		# If given a SINGLE string argument, we assume that the user has passed
##		# the name of the entity. This is kinda dirty, but user friendly and so on
##		# Note that shots and seqquences are even more lax. handled somewhere else
##		if  isinstance(entity_type, basestring) and filters  is None:
##			filters = entity_type
##			entity_type = cls.__name__

	def sync(self):
		# Maybe user has instanced an entity, and *then* wants to fetch it from Shotgun
		if not self.is_shotgun_entity:
			raise Exception('Cannot fetch an entity that has not been submitted to Shotgun yet')
		elif self.id:
			filters = [['id', 'is', self._code]]
		elif self._code:
			filters = [['code', 'is', self._code]]
		else:
			raise Exception('Insufficient filter values')

		#if hasattr(self, 'NEW'):
		sg_fetch = base._shotgun.find_one(
	              entity_type = self.__class__.__name__,
	              filters = filters) # todo: fields that have been set

		if not sg_fetch:
			raise ShotgunMissingEntity('Could not find entity in Shotgun')

		self.__dict__['id'] = sg_fetch['id']
		self.ID['id'] = sg_fetch['id']
		self.data.update(sg_fetch)

		return sg_fetch # same as data, should return modded result?


	def project_find(self, typ, filters=None, columns=None, all=False):
		'''Perform Shotgun query for any entity that is linked to this project.'''
##		if 'project' not in self.schema[typ].keys():
##			raise SchemaError("Entity type '%s' does not link to projects" % typ)
		filters = filters or []
		filters.extend([
		    ['project','is', self.ID],
		    ['sg_status_list','is_not', 'omt']])

		columns = all and self.schema[typ].keys() or (columns or ['code'])

		if 'code' not in columns and 'code' in base._schema[typ].keys():
			columns.append('code')

		#columns

		shitfucker = '_'+typ.lower()
		if not typ in self.linked_entities: # todo: purge  ---- this is where it gets hard
			# get all right away - filthy shit if we're filtering and only need a few
			# gotta merge initial filtered rsult with full, haha
			result = self.sg.find(typ, [], columns)

			if typ=='Sequence':
				self.linked_entities[typ] = SeqList(result)
			elif typ=='Shot':
				self.linked_entities[typ] = ShotList(result)
			elif typ=='Asset':
				self.linked_entities[typ] = AssetList(result)
			else:
				self.linked_entities[typ] = EntityList(result)

		if filters:
			# NOW get the filtered result
			sg_result = self.sg.find(typ, [], columns)
			FILTERED_RESULT = []
			cached_entities

			# get the corresponding cached entities, if any
			# For example, if we have a cached list of all sequences, and we
			# perform a filtered Shotgun query for certain sequences, return will
			# be those cached entities (with the newly fetched Shotgun data applied),
			# rather than the original Shotgun response
			for sg_ent in sg_result:
				cached_entity = self.linked_entities[typ].get(sg_ent['id'])
				if not cached_entity:
					# We do have cached entities, but this one wasnt found among them Most
					# likely, it is a new one, or it has not been included in previous
					# search results. Instance the Entity object now
					if typ=='Sequence':
						cached_entity = self.linked_entities[typ][sg_ent['id']] = Seq(sg_ent)
					elif typ=='Shot':
						cached_entity = self.linked_entities[typ][sg_ent['id']] = Shot(sg_ent)
					elif typ=='Asset':
						cached_entity = self.linked_entities[typ][sg_ent['id']] = Asset(sg_ent)
					else:
						cached_entity = self.linked_entities[typ][sg_ent['id']] = Entity(sg_ent)

					FILTERED_RESULT.append(cached_entity)

				if typ=='Sequence':
					return SeqList(FILTERED_RESULT)
				elif typ=='Shot':
					return ShotList(FILTERED_RESULT)
				elif typ=='Asset':
					return AssetList(FILTERED_RESULT)
				else:
					return EntityList(FILTERED_RESULT)

		return self.linked_entities[typ]

		if isinstance(filters, list):
			# guess this is a standard Shotgun filter
			if len(filters)==1 and len(filters[0])==3 and not force_fetch:
				key, operator, value = filters[0]

				if fields:
					# User has specified what columns to return, which may not
					# be present in the persisted entity. To be on the safe side,
					# we always perform a full query when that's the case.
					# Todo: have returner handle that
					pass

				elif key=='id' and operator=='is' and value in persisted:
					# user only passed single filter. If it's the id or name, we
					# won't bother performing any Shotgun query if the entity is persisted.
					# just set the filters to be the name or id.
					return cls._do_return_entity(persisted[value], fields)

				# user may also be passing the entity name. Look up in persisted
				# entities to see if we find a match, saving us a trip to Shotgun
				if key in ('code','name') self.has_unique_code(:#'code' in self.schema and key in ('code','name') and self.code_is_unique:
					prstd_by_name = dict([(e['code'], e) for e in persisted])
					if value in prstd_by_name:
						return cls._do_return_entity(prstd_by_name[value], fields)
				del(key, operator, value, e, prstd_by_name)

##		# If user has instanced an entity, and *then* whats to fetch it from Shotgun
##		if entity_type is None:
##			entity_type = cls.__class__.__name__
##			sg_fetch = base._shotgun.find_one(
##			    entity_type = cls.__class__.__name__,
##			    filters = [['id', 'is', cls.id]]) # todo: fileds that have been set
##			self.id = sg_fetch['id']
##			self.ID['id'] = sg_fetch['id']
##			self.data.update(sg_fetch)
##			return self

class Project

	#@classmethod
	#def find(self, filters=None, *kwargs):

	def __init__(self, name='', id=None, data=None):

		self.__dict__.update({
		    'sg': base._shotgun,
		    'schema': base._schema})
		#found_it = False

		if data:
			self.__dict__.update({'data': data})
##				found_it = True
##			elif isinstance(data, sg_data.Data): # will this ever happen?
##				self.__dict__.update({'data': data})
##				raise TypeError('Should we support this')
##			else:
##				raise TypeError('data. expected dict')
##		elif self.__entities____['Project']:
##			for project in self.__entities____['Project'].values():
##				if (name and (project.get('name',666) == name or project.get('code',666) == name))\
##				or (id and project['id'] == id):
##					self.__dict__.update(project.__dict__)
##					found_it = True
##					for k, v in self.__dict__.items():
##						if k not in project.__dict__:
##							del(self.__dict__[k])

		elif name:
			data = self.sg.find_one('Project', [['name','is',name]], _PROJECT_KEYS)
		elif id:
			data = self.sg.find_one('Project', [['id','is',name]], _PROJECT_KEYS)

		super(Project, self).__init__(data=data)




def find_project(filter, force_fetch=False):
	existing_projects = Entity.__session__.get('Project')
	if not existing_projects or force_fetch:
		existing_projects = {}
	project_object = None
	project_query = None
	session_project = None
	sg_find = base._shotgun.find


	if (isinstance(filter, (dict, Entity)) and 'id' in filter) or isinstance(filter, int):
		# filter is int (id) entity dict or object
		id = isinstance(filter, int) and filter or filter['id']
		if existing_projects.get(id):
			# return session projevct
			project_object = existing_projects[id]
		else:
			# shotgun query filter
			filter = {'type': 'Project', 'id': id}
##	elif isinstance(filter, (dict, Entity)) and 'id' in filter:
##		# filter is entity dict or object
##		if existing_projects.get(filter['id']):
##			# return session projevct
##			project_object = existing_projects[filter['id']]
##		else:
##			# shotgun query filter
##			filter = {'type': 'Project', 'id': filter['id']}
	elif isinstance(filter, basestring):
		# filter is project name. Query Shotgun for projects with that name.
		keys = ('code', 'name', 'sg_shortname')
		project_name = filter
		if existing_projects:# and not force_fetch:
			#conditions = [[key, 'is', project] for key in ('code', 'name', 'sg_shortname')]
			session_project = []
			#for k in keys:
			#	if k in prj
			session_project = [prj for prj in existing_projects.values()\
			                      if any([k in prj.data and prj[k]==project_name for k in keys])]

		if session_project:
			# found the requested project among the already loaded ones
			if len(session_project)>1:
				raise base.ShotgunFindFail('Too many projects named found')
			project_object = session_project[0]

		else:
			# Project not loaded previously, or no match found, so go ask ShotGun
			find_project_by_name_filter = [[key, 'is', project_name] for key in keys]
			project_query = base._shotgun.find('Project', find_project_by_name_filter,
			                                  _PROJECT_KEYS, filter_operator='any')

			if not project_query:
				raise base.ShotgunFindFail('No project named %s found')
			if len(project_query)>1:
				raise base.ShotgunFindFail('Too many projects named found')

	else:
		raise ValueError('Couldnt figure out what to do with project argument')

	if project_query:
		return Project(data=project_query[0])
	elif project_object:
		return project_object# = Project(data=project_object)
	else:
		raise Exception('whatever')