#!/usr/bin/python
# -*- coding: utf-8-*-
'''
todo: encoding error, sintel description Charges towards SM and her weapon swings down – SM catches it bluntly with his bare hand.
'''
import os, sys, time
import datetime as dt
import apps.shotgun.schema

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import pprint
import sqlalchemy
import qshot.programs.shotgun_model as qb
import qshot.sql.model as m

from qshot.sql.session import SESSION
import qshot.sql.events
events = qshot.sql.events.NO_EVENTS = True

SESSION._require_code = False
#qshot.sql.events.EVENTLOG_SESSION._shotgun_sync = True

SG_SCHEMA = apps.shotgun.schema.ShotgunSchema()

from qshot.lib.helpers import str_safe, strip_silly
from qshot.lib.qpath import Path
from qscripts_config import cachedir
import qshot.loggers
qshot.loggers.LOGGING = True

def decode(value):
	if value is not None:
		if isinstance(value, unicode):
			return value#.decode('latin1')
		return unicode(value, 'latin1')


class ShotgunSync(object):
	__logname = 'qshot/sql/util/sg_sync.ShotgunSync'
	__info     = qshot.loggers.register_logger(__logname).debug
	__debug    = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).debug

	session = SESSION

	_entity_types = ['Project', 'User', 'Sequence', 'Scene', 'Shot', 'Task']

	_db_entity_classes = {
	    'User': m.User, 'Project': m.Project, 'Asset': m.Asset,
	    'Scene': m.Scene, 'Sequence': m.Sequence, 'Shot': m.Shot,
	    'Task': m.Task
	}
	_sg_entity_classes = {
		 'User': qb.HumanUser, 'Project': qb.Project,  'Asset': qb.Asset,
	     'Sequence': qb.Sequence,  'Scene': qb.Scene, 'Shot': qb.Shot,
	     'Task': qb.Task
	}

	_fields = {
	    'Project': 	['agency', 'client', 'description', 'status', 'due', 'code',
	                 'name', 'fps', 'shortname',  'year', 'technique',
	                 ('start', 'start_date'),
	                 ('sg_type','project_type'),
	                 ('harvest_id', 'timetracker_id'),
	                 'project_id', 'tag_list',
	                 'path_root','path_online','path_movie',
	                 ('director', 'crew_director'),
	                 ('art_director','crew_art_director'),
	                 ('project_manager','crew_production_manager')],

	    'User': 	['firstname', 'lastname', 'name',
	                 'email', 'email_private', 'phone',
	                 'long_gone',  'projects', 'info',
	                 ('working','active'),('status_list', 'shotgun_status'),
	                 ('harvest_id', 'timetracker_id')],

        'Sequence': ['project', 'title', 'description', 'project',
	                 ('status_list', 'status'), 'created_at','updated_at'],

	    'Shot': ['description', 'project',  'comments', 'comments_cleanup',
	             'cut_in', 'cut_out', 'edit_in', 'edit_out', 'time_of_day',
	             'scene', 'sequence', ('status_list', 'status'),
	             'created_at','updated_at'],

	    'Task': ['entity', 'task_assignees', 'step', ('status_list', 'status'),
	             'start_date', 'due_date', 'updated_at', 'content', 'project'],
	}

	def __init__(self, projectname='', seqname=''):
		self.__debug('CLEAR_LOGVIEW!')
		self.__debug("'{projectname}', '{seqname}'".format(**locals()))
		self.projectname = projectname
		self.seqname = seqname

		if projectname and not isinstance(projectname, basestring):
			raise TypeError('projectname must be string')

		if seqname and not isinstance(seqname, basestring):
			raise TypeError('seqname must be string')

		self.db_entities     = dict((k,None) for k in self._entity_types)
		self.db_entitity_ids = dict((k,None) for k in self._entity_types)
		self.sg_entities     = dict((k,None) for k in self._entity_types)

		qb.Project.new_session()


	def SYNC(self, entity_type):
		'''Sync all Shotgun entities of type, belonging to project (if applicable)'''
		self.__debug("SYNC('%s')"%entity_type)
		# TODO: Get retired entities?

##		if entity_type == 'Task':
##			self.sync_tasks()
##			return

		# get shotgun entities. Result is keyed by Shotgun id
		sg_entities = self._get_shotgun_entities(entity_type) ## [sg.project.code for sg in sg_entities.values()]

		i = 0
		for id_ in sorted(sg_entities.keys()):
			sg_entity = sg_entities[id_]
			if entity_type=='Task' and sg_entity['step']:
				step = sg_entity['step'].get('name', sg_entity['step'].get('code')).lower()

			# Get the matching entity from database.
			# It will be created automatically if it doesnt exist
			db_entity, db_entity_exists = self.get_entity(entity_type, sg_entity)

			step = ''
			if entity_type=='Task' and sg_entity['step']: # self.is_one_to_many, self.is_many_to_many
				step = sg_entity['step'].get('name',
				                    sg_entity['step'].get('code', '')).lower()

			for sg_field, db_field in self._get_fields(entity_type):
##				if sg_field not in ('status_list', 'sg_conform', 'conform'):
##					continue
				# tag_list
				if sg_field=='path_movie' and sg_entity.path_movie:
					db_entity.path_movie = sg_entity.path_movie.replace('"','')
					continue
				if sg_field=='tag_list':
					tag_str = ', '.join(sorted(sg_entity['tag_list']))
					if db_entity.tag_str != tag_str:
						db_entity.tag_str = ', '.join(sg_entity['tag_list'])
					continue
				# Project
				if db_field=='projects' and entity_type=='User':
					self.set_entity_link__many2many__user_projects(sg_entity, db_entity)
				elif db_field=='users' and entity_type=='Project':
					self.set_entity_link__many2many__user_projects(sg_entity, db_entity)

				elif sg_field in ('director', 'art_director','project_manager','project_manager'):
					sg_entity.data.__dict__[sg_field] = ', '.join([usr['name'] for usr in sg_entity[sg_field]])
					self._sync_field('Project', sg_entity, sg_field, db_entity, db_field)

				# Entity.project
				elif db_field=='project': # self.is_one_to_many, self.is_many_to_many
					self.set_entity_link('Project', sg_entity['project'], db_entity)

				# Task.task_assignees
				elif entity_type=='Task' and db_field=='task_assignees': # self.is_one_to_many, self.is_many_to_many
					self.set_entity_link__many2many__task_assignees(sg_entity, db_entity)

				# Task.entity
				elif entity_type=='Task' and sg_field=='entity': # self.is_one_to_many, self.is_many_to_many
					# link to SINGLE shot or whatev
					#self._set_task_entitylink(sg_entity, db_entity)
					if sg_entity['entity']:#sg_entity['entity']['type'] != 'Shot':
						if sg_entity['entity']['type'] == 'Shot':
							shot, x= self.get_entity('Shot', sg_entity['entity'], create_missing=True)
							db_entity.shot = shot
						db_entity.link_type = sg_entity.entity['type']
					else:
						if sg_entity['project']:
							db_entity.link_type = 'Project'
						else:
							db_entity.link_type = ''

				# Task.code
				elif entity_type=='Task' and sg_field=='content': # self.is_one_to_many, self.is_many_to_many
					if step and sg_entity['entity']:
						db_entity.code = '%s_%s' % (sg_entity['entity']['name'], step)
					else:
						db_entity.code = sg_entity['content']


				# Task.step
				elif entity_type=='Task' and sg_field=='step': # self.is_one_to_many, self.is_many_to_many
					#step = sg_entity['step']['code'].lower()
					db_entity.step = step

				# Shot.sequence
				elif db_field=='sequence':
					self.set_entity_link('Sequence', sg_entity['sg_sequence'], db_entity)

				elif db_field=='scene':
					continue

				# all others
				else:
					self._sync_field(entity_type, sg_entity, sg_field, db_entity, db_field)

				# retired
				if sg_entity.get('status_list','')=='omt' and entity_type!='Task':
					db_entity.retired = True


			if i==100:
				self.commit(entity_type)
				i = 0

			i += 1

		self.commit(entity_type)
		return self


	# --------------------------------------------------------------------------

	def query(self, *piss):
		return self.session.query(*piss)


	def _get_shotgun_entities(self, entity_type):
		'''Get all Shotgun entities of given type, belonging to project (if applicable)'''
		#print '_get_shotgun_entities', entity_type
		self.__debug("Get sg %s" % entity_type)

		fields = [f[0] for f in self._get_fields(entity_type)]
		entity_class = self._sg_entity_classes[entity_type]
		sg_entity_type = [entity_type,'HumanUser'][entity_type=='User']

		filters = []
		if entity_type == 'Project':
			filters.append(['name', 'is_not', 'Template Project'])

		if self.projectname and 'project' in SG_SCHEMA[sg_entity_type]:
			filters = [['project.Project.code', 'is', self.projectname]]

		if self.seqname:
			if entity_type=='Task':
				filters.append(['entity.Shot.sg_sequence.Sequence.code', 'is', self.seqname])
				# todo filter tasks by shot
				#filters.append(['sg_sequence.Sequence.code', 'is', self.seqname])
			elif entity_type=='Shot':
				filters.append(['sg_sequence.Sequence.code', 'is', self.seqname])
			elif entity_type=='Project':
				pass
			else:
				raise ValueError('Can only filter by sequence name on shots and tasks')

		# TODO: limit to SHot
		entities = entity_class.find(filters=filters, fields=fields, exclude_omt=False)
		self.sg_entities[entity_type] = dict((e.id,e) for e in entities)

		self.__debug("Get sg %s - %s" % (entity_type, filters))
		self.__debug("Get sg %s - found %i sg %ss" % (entity_type, len(entities), entity_type))
		return self.sg_entities[entity_type]


	def _get_db_entities(self, entity_type):
		'''Get database entities of type ``entity_type`` - possibly filtered by
		project and sequence where applicable'''
		if self.db_entities[entity_type]:
			return self.db_entities[entity_type]

		_message = ("_get_db_entities('%s')" % (entity_type))
		print _message
		self.__debug(_message)

		entity_class = self._db_entity_classes[entity_type]

		filters = []
		# if instance limited to project, append project to filters if applicable
		if self.projectname and hasattr(entity_class, 'projectname'):
			filters.append(getattr(entity_class, 'projectname')==self.projectname)

		# if instance limited to seq, append seq to filters if applicable
		if self.seqname and hasattr(entity_class, 'seqname'):
			filters.append(getattr(entity_class, 'seqname')==self.seqname)

		query = self.query(entity_class)

		if filters:
			query = query.filter(*filters)

		self.__debug('...'+str(query).split('WHERE')[-1])

		entities = query.all()
		#'created_by', 'created_at', 'updated_at', 'updated_by'
		entities = dict((e.sg,e) for e in entities)

		self.db_entities[entity_type] = entities

		self.__debug("...found %i db %ss" % (len(entities), entity_type))
		return entities


	def _get_db_ids(self, entity_type):
		from qshot.sql.helpers import execute
		ids = execute('SELECT id FROM %s'%entity_type, as_dict=False)
		#return [x['id'] for x in ids]
		return [x[0] for x in ids.fetchall()]


	def get_entity(self, entity_type, sg_entity, create_missing=True):
		'''Gets an entity from the database that matches given shotgun id.

		If no entity found, and ``create_missing`` is True, creates it with given
		name and shotgun id.

		This is *not* a general purpose method for finding entities. It should only
		be used to find entities that have been synced with Shotgun.'''
		self.__debug('get_entity (db): '+str(sg_entity))
		exists = True
		entity_class = self._db_entity_classes[entity_type]

		db_entities = self._get_db_entities(entity_type)

		entity = db_entities.get(sg_entity['id'])

		if not entity:
			'''Entity doesnt exist in database, so create it. We only add the
			minimum required data at this point - Shotgun code and id.
			Remaining data will have to be added by running sync on this entity type.'''
			exists = False
			if create_missing:
				if entity_type=='Project':
					code = sg_entity.get('code', str_safe(sg_entity.get('name')))
				elif entity_type=='User':
					code = str_safe(sg_entity['name'])
				elif entity_type=='Task':
					try:
						code = '%s_%s' % (sg_entity['entity']['name'],
							              sg_entity['step']['name'].lower())
					except:
						code = 'CODE_MISSING'

				else:
					# We *must* set the code when creating the entity.
					# If this is a complete Shotgun entity, use the code
					# If it's a link on another entity - ie Shot.sequence >
					# {'entity_type':'Shot', 'name':'s001', id:82} - use the name
					code = sg_entity.get('code',
					                sg_entity.get('name', 'CODE_MISSING'))
				#elif entity_type=='User':
				#	code = sg_entity.get('name')

				self.__debug('get_entity - auto create new entity')
				entity = self.create_entity(entity_type = entity_type,
				                            project = None,
				                            code = code,
				                            sg_id = sg_entity['id'],
				                            db_entitylist = db_entities)
			else:
				raise Exception('missing entity: %s(sg=%i)' % (entity_type, sg_id))
		return entity, exists


	def create_entity(self, entity_type, code, project, sg_id, db_entitylist):
		self.__critical("Create %s(code='%s', sg=%i)" % (entity_type, code, sg_id))
		#print('Create %s(id=%i)' % (entity_type, sg_id))

		entity_class = self._db_entity_classes[entity_type]

		# todo: not include project if User etc
		db_entity = entity_class(code=code,
		                         sg=sg_id,
		                         project=project,
		                         _dont_set_code=False, _dont_set_project=False) # todfo: _FORCE_code

		''' Set sql id to same as Shotgun unless that id is already in use.
		This is only for convenience - we should never assume that sql id and
		Shotgun id are the same'''
		# NO< BUGGY FOR NOW. NEED TO GET AAAALL IDS, NOT JUST
		existing_db_ids = self.db_entitity_ids[entity_type] \
		    or self._get_db_ids(entity_type)
		if sg_id not in existing_db_ids:
			db_entity.id = sg_id

		self.session.add(db_entity)
		db_entitylist[sg_id] = db_entity

		return db_entity


	# --------------------------------------------------------------------------


	def set_entity_link(self, entity_type, linked_sg_entity, db_entity):
		try:
			self.__debug('link {entity_type}: {db_entity} > {linked_sg_entity}'.format(**locals()))
		except:
			self.__debug('')

		if entity_type == 'Project':
			entity_class, db_attr, sg_attr = m.Project, 'project', 'project'
		elif entity_type == 'Sequence':
			entity_class, db_attr, sg_attr = m.Sequence, 'sequence', 'sequence'
		elif entity_type == 'Scene':
			entity_class, db_attr, sg_attr = m.Scene, 'scene', 'scene'

		if linked_sg_entity:
			linked_db_entity, db_entity_exists = \
			    self.get_entity(entity_type, linked_sg_entity, create_missing=True)

			if db_entity[db_attr] != linked_db_entity: # db_entity[db_attr] , linked_db_entity, db_entity[db_attr] == linked_db_entity
				db_entity[db_attr] = linked_db_entity
		else:
			db_entity[db_attr] = None


	def set_entity_link__many2many__user_projects(self, sg_entity, db_entity):
		db_projects = self._get_db_entities('Project')
		sg_user_projects = sorted([p['id'] for p in sg_entity['projects']])
		db_user_projects = sorted([p.sg for p in db_entity.projects])
		if sg_user_projects != db_user_projects:
			projects = [db_projects.get(sg) for sg in sg_user_projects]
			db_entity.projects = [p for p in projects if p]


	def set_entity_link__many2many__task_assignees(self, sg_entity, db_entity):
		sg_usernames = []
		for ass in sg_entity.task_assignees:
			sg_usernames.append(ass['name'].split(' ')[0])
		sg_usernames = ', '.join(sg_usernames)
		if sg_usernames != db_entity.usernames:
			db_entity.usernames = sg_usernames

	def _sync_field(self, entity_type, sg_entity, sg_key, db_entity, db_key):
		db_value = getattr(db_entity, db_key)
		sg_value = getattr(sg_entity, sg_key)

		if (db_value, sg_value) in ((None, None), ('','')):
			return False

		if isinstance(sg_value, (dt.date, dt.datetime)) \
		   or isinstance(db_value, (dt.date, dt.datetime)):
			# hacky: can't compare offset-naive and offset-aware datetimes
			if isinstance(sg_value, (dt.date, dt.datetime)):
				sg_value = sg_value.strftime('%Y-%m-%d %H.%M.%S').replace(' 00.00.00','')
			if db_value:
				db_value = db_value.strftime('%Y-%m-%d %H.%M.%S').replace(' 00.00.00','')

			if sg_value == db_value:
				return False

		elif db_value == sg_value:
			return False

##		if isinstance(sg_value, unicode):
##			try:
##				sg_value = sg_value.decode('utf8')
##			except:
##				sgv = []
##				for x in sg_value:
##					try:
##						sgv.append(x.decode('utf8'))
##					except:
##						sgv.append('UNICODE_ERROR')
##				sg_value = ''.join(sgv)

		setattr(db_entity, db_key, sg_value)
		return True

	# --------------------------------------------------------------------------



	def _get_fields(self, entity_type):
		fields = []
		for field in self._fields[entity_type]:
			if isinstance(field, (list, tuple)):
				sg_field, db_field = field
			else:
				sg_field, db_field = field, field

			fields.append((sg_field, db_field))
		return fields


	def commit(self, what=''):
		dirty = self.session.dirty
		new = self.session.new

		print '%i DIRTY, %i NEW' % (len(dirty), len(new))

		self.session.commit()

		try:
			updated = dict((e[0].id, e[0]) for e in events['update'].values())
			return updated.values()
		except Exception as err:
			print err
			return True



def set_shotlength():
	sg_shots = qb.Shot.find(project='pelle2', fields=['cut_in','cut_out','cut_duration'])
	S = m.Shot
	self.db_entities['Shot'] = SESSION.query(S)\
	    .filter(S.projectname=='pelle2')
	self.db_entities['Shot'] = self.db_entities['Shot'].all()
	for s in self.db_entities['Shot']:
		sg_shot = sg_shots.find(s.sg)
		s.cut_in = sg_shot.cut_in
		s.cut_out = sg_shot.cut_out
		s.cut_duration = sg_shot.cut_duration
		if s.cut_duration != (s.cut_out - s.cut_in + 1):
			print s
		#s.cut_duration = s.cut_out - s.cut_in + 1
		#assert s.cut_duration == sg_shots.find(s.sg).cut_duration# = s.cut_duration
	SESSION.commit()
	sg_shots.commit()


def sync_users():
	return ShotgunSync().sync_users()

def sync_projects():
	return ShotgunSync().sync_projects()

if __name__=='__main__':
	#users = [u.extract() for u in m.User.find()]
	#projects = [u.extract() for u in m.Project.find()]

	sync = ShotgunSync()#'atkins_advantage')#, seqname='q002.0'
	sync.SYNC('Project')
	sync.SYNC('User')
##	sync.SYNC('Sequence')
	#sync.SYNC('Shot')
	#sync.SYNC('Task')