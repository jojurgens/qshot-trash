#!/usr/bin/python
# -*- coding: utf-8-*-
'''
todo: encoding error, sintel description Charges towards SM and her weapon swings down – SM catches it bluntly with his bare hand.
'''



"""
SELECT sg AS id, `code`, project_type AS "Project Type", technique, `status`, agency FROM project WHERE sg IS NOT NULL ORDER BY CODE
SELECT sg AS id, `code`,   technique, `status`, `client`, agency FROM project WHERE sg IS NOT NULL ORDER BY CODE
SELECT sg AS id, description FROM project WHERE sg IS NOT NULL ORDER BY CODE
SELECT sg AS id, YEAR FROM project WHERE sg IS NOT NULL AND YEAR IS NOT NULL ORDER BY CODE

SELECT sg AS id, path_root AS "Path Root", path_online AS "Path Online", path_movie AS "Path Movie" FROM project  WHERE sg IS NOT NULL   ORDER BY project_type, CODE

SELECT sg AS id, `crew_director` AS director FROM project  WHERE sg IS NOT NULL    AND crew_director IS NOT NULL   AND crew_director  != ''   ORDER BY project_type, CODE
SELECT  sg AS id, `crew_art_director` AS "Art Director" FROM project  WHERE sg IS NOT NULL    AND crew_art_director IS NOT NULL   AND crew_art_director  != ''   ORDER BY project_type, CODE
SELECT  sg AS id, `crew_production_manager` AS "Production Manager" FROM project  WHERE sg IS NOT NULL    AND crew_production_manager IS NOT NULL   AND crew_production_manager  != ''   ORDER BY project_type, CODE


UPDATE project SET path_root = REPLACE(path_root, '\\', '/');
UPDATE project SET path_online = REPLACE(path_online, '\\', '/');
UPDATE project SET path_movie = REPLACE(path_movie, '\\', '/');

WHERE your_field LIKE '%articles/updates/%'

SELECT * FROM project WHERE `name` LIKE '%fara%' OR id=768
SELECT * FROM project WHERE `code` LIKE '%knerten1%'


SELECT `type`, COUNT(`type`) AS count_type FROM Asset WHERE projectname='big_buck_bunny' GROUP BY `type`
SELECT `subtype`, COUNT(`subtype`) AS count_subtype FROM Asset WHERE projectname='big_buck_bunny' GROUP BY `subtype`
"""

SYNC_BUNNY_TASKS = True

import os, sys, time
import datetime as dt
import apps.shotgun.schema
import apps.shotgun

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

NAGGY1 = True
NAGGY2 = False


def decode(value):
	if value is not None:
		if isinstance(value, unicode):
			return value#.decode('latin1')
		return unicode(value, 'latin1')


'''
SELECT sg AS id, id AS "Db Id", `code`, project_id AS "Project id", `code`, `name` AS "Project Name",
	   project_type AS "Type", agency, `client`,  `status`,
	   agency, `client` AS "Client/Product", description, fps, shortname, YEAR, technique,
	   description
	   /*crew_director as director, crew_art_director as "Art Director", crew_production_manager as "Project Manager"*/
	   FROM project  ORDER BY CODE
'''



class Entities(object):
	__logname = 'qshot.sql.util.sg_sync.Entities'
	__info     = qshot.loggers.register_logger(__logname).info
	__debug    = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).critical

	session = SESSION

	_entity_types = ['Project', 'User', 'Asset',
	                 'Sequence', 'Scene', 'Shot',
	                 'Task']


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

	_db_entity_ids = dict((e,None) for e in _entity_types)
	#del(e)


	_fields = {
	    'Project':[
	        'db_id',
	        'name',
	        'code',
	        #'status',
	        'project_id',
	        ('sg_type','project_type'),
	        'agency', 'client', 'description', 'status',
	        'fps', 'shortname',  'year', 'technique',
	        ('harvest_id', 'timetracker_id'),
	         'due',
	        #('harvest_active', 'timetracker_active'),
	        'created_by', 'created_at', 'updated_at', 'users',
##	        'created_by', 'created_at',
##	        ('start', 'start_date'),
##	        ('harvest_id', 'timetracker_id'),
	         'tag_list',
	        #'path_root','path_online','path_movie',
	        ('director', 'crew_director'),
	        ('art_director','crew_art_director'),
	        ('project_manager','crew_production_manager')
	        ],

	    'User': ['firstname', 'lastname', 'name', 'shortname',
	             'email', 'email_private', 'phone',
	             'long_gone',  'projects', 'info',
	             ('working','active'),('status_list', 'shotgun_status'),
	             ('harvest_id', 'timetracker_id'),
	             'created_by', 'created_at', 'updated_at'],

        'Asset': ['project',
	              'code',
	              'description',
	              'tag_list',
	              'sequences',
	              'scenes',
	              'shots',
	              ('asset_type', 'type'),
	              'parents',
	              ('subcategory', 'subtype'),
	              'technique',
	              #'path_root','path_ref',#'path_thumbnail','path_thumbnail_source',
	              ('status_list', 'status'),
	              'created_by', 'created_at', 'updated_at',],

        'Sequence': ['project', 'title', 'description', 'project',
	                 ('status_list', 'status'),
	                 'created_by', 'created_at', 'updated_at',],

	    'Shot': ['description', 'project',  'comments', 'comments_cleanup',
	             'cut_in', 'cut_out', 'edit_in', 'edit_out', 'time_of_day',
	             'scene', 'sequence', ('status_list', 'status'),
	             'created_by', 'created_at','updated_at'],

	    'Task': ['entity', 'step',
	             #('task_assignees','users'),
	             #('status_list', 'status'),
	             'start_date', 'due_date',
	             #'content', 'project',
	             'created_by', 'created_at','updated_at'
	             ],
	}

	def __init__(self):
		self.db_entities_by_sg   = dict((k,None) for k in self._entity_types)
		self.db_entities_by_id   = dict((k,None) for k in self._entity_types)
		self.db_entities_by_code = dict((k,None) for k in self._entity_types)
		self.db_entitity_ids = dict((k,None) for k in self._entity_types)
		self.sg_entities     = dict((k,None) for k in self._entity_types)


	def query(self, entity_class):
		query = self.session.query(entity_class)

		# most related fields are loaded with lazy='select'
		# we need to eager load them when syncing
		# todo: introspection to find all relations
		if entity_class.__tablename__=='Project':
			query = query.options(sqlalchemy.orm.subqueryload('users'))
		elif entity_class.__tablename__=='User':
			query = query.options(sqlalchemy.orm.subqueryload('projects'))

		return query


	def _get_fields(self, entity_type):
		fields = []
		for field in self._fields[entity_type]:
			if isinstance(field, (list, tuple)):
				sg_field, db_field = field
			else:
				sg_field, db_field = field, field

			fields.append((sg_field, db_field))
		return fields


	def get_from_shotgun(self, entity_type, projectname='', seqname='', task_entity_type=''):
		'''Get all Shotgun entities of given type, belonging to project (if applicable)'''
		self.__debug(entity_type)

		fields = [f[0] for f in self._get_fields(entity_type)]
		entity_class = self._sg_entity_classes[entity_type]
		sg_entity_type = [entity_type,'HumanUser'][entity_type=='User']

		filters = []
		#if entity_type == 'Project':
		#	filters.append(['name', 'is_not', 'Template Project'])

		if projectname and 'project' in SG_SCHEMA[sg_entity_type]:
			filters = [['project.Project.code', 'is', projectname]]

		if seqname:
			if entity_type=='Task':
				filters.append(['entity.Shot.sg_sequence.Sequence.code', 'is', self.seqname])
				# todo filter tasks by shot
				#filters.append(['sg_sequence.Sequence.code', 'is', self.seqname])
			elif entity_type=='Shot':
				filters.append(['sg_sequence.Sequence.code', 'is', seqname])
			elif entity_type=='Project':
				pass
			else:
				raise ValueError('Can only filter by sequence name on shots and tasks')

		if task_entity_type:
			filters.append(['entity', 'type_is', task_entity_type])

		# TODO: limit to SHot
		entities = entity_class.find(filters=filters, fields=fields, exclude_omt=False)
		self.sg_entities[entity_type] = dict((e.id,e) for e in entities)

		self.__debug("Get sg %s - %s" % (entity_type, filters))
		self.__info("Get sg %s - found %i sg %ss" % (entity_type, len(entities), entity_type))
		return self.sg_entities[entity_type]


	def get_from_qshot(self, entity_type, return_what='sg'):#, projectname='', seqname=''):
		'''Get database entities of type ``entity_type`` - possibly filtered by
		project and sequence where applicable'''
		if entity_type=='HumanUser':
			entity_type = 'User'
		def return_thing():
			if return_what=='sg':
				return self.db_entities_by_sg[entity_type]
			else:
				return self.db_entities_by_id[entity_type]

		if self.db_entities_by_sg[entity_type]:
			return return_thing()

		_message = ("get_from_qshot('%s')" % (entity_type))
		self.__debug(_message)

		entity_class = self._db_entity_classes[entity_type]

		filters = []
# fix later
##		# if instance limited to project, append project to filters if applicable
##		if projectname and hasattr(entity_class, 'projectname'):
##			filters.append(getattr(entity_class, 'projectname')==projectname)
##
##		# if instance limited to seq, append seq to filters if applicable
##		if seqname and hasattr(entity_class, 'seqname'):
##			filters.append(getattr(entity_class, 'seqname')==seqname)

		query = self.query(entity_class)

		if filters:
			query = query.filter(entity_type, *filters)

		self.__debug('...'+str(query).split('WHERE')[-1])

		entities = query.all()

		self.db_entities_by_sg[entity_type]   = dict((e.sg,e) for e in entities)
		self.db_entities_by_id[entity_type]   = dict((e.id,e) for e in entities)
		self.db_entities_by_code[entity_type] = dict((e.code,e) for e in entities)

		self.__info("...found %i db %ss" % (len(entities), entity_type))

		return return_thing()


##	def get_db_ids(self, entity_type):
##		if not self._db_entity_ids[entity_type]:
##			from qshot.sql.helpers import execute
##			ids = execute('SELECT id FROM %s ORDER BY id'%entity_type, as_dict=False)
##			#return [x['id'] for x in ids]
##			self._db_entity_ids[entity_type] = [x[0] for x in ids.fetchall()]
##		return self._db_entity_ids[entity_type]


	def get_entity(self, entity_type, sg_entity, create_missing=True):
		'''Gets an entity from the database that matches given shotgun id.'''
##		self.__debug('get_entity (db): '+str(sg_entity)) # unicode error!
##		except
##		self.__debug('get_entity (db): '+str(sg_entity))

		entity_class = self._db_entity_classes[entity_type]

		db_entities_by_sg = self.get_from_qshot(entity_type, 'sg')
		db_entities_by_id = self.get_from_qshot(entity_type, 'id')

		entity = None
		try:
			# We *may* store the database id on the shotgun entity, so that we
			# can merge on that instead of Shotgun id/sg
			# But it will not work on linked entities, since the Shotgun linked
			# entity dict only gives us the sg id.
			# Probably decrepate this
			if sg_entity.data.get('sg_db_id'):
				entity = db_entities_by_id.get(int(sg_entity['sg_db_id']))# temp hack: int
			else:
				entity = db_entities_by_sg.get(sg_entity['id'])
		except:
			entity = db_entities_by_sg.get(sg_entity['id'])

		return entity



class ShotgunSync(object):
	__logname = 'qshot.sql.util.sg_sync.ShotgunSync'
	__debug    = qshot.loggers.register_logger(__logname).debug
	__info    = qshot.loggers.register_logger(__logname).info
	__critical = qshot.loggers.register_logger(__logname).critical

	session = SESSION

	def __init__(self, projectname='', seqname='', entities=None):
		self.__debug('CLEAR_LOGVIEW!')
		self.__debug("'{projectname}', '{seqname}'".format(**locals()))
		self.projectname = projectname
		self.seqname = seqname

		if projectname and not isinstance(projectname, basestring):
			raise TypeError('projectname must be string')

		if seqname and not isinstance(seqname, basestring):
			raise TypeError('seqname must be string')

		self.entities = entities or Entities()
		self.sync_tasks = None

		qb.Project.new_session()


	def SYNC(self, entity_type, task_entity_type='', **private):
		'''Sync all Shotgun entities of type, belonging to project (if applicable)'''
		self.__debug("SYNC('%s')"%entity_type)
		if entity_type=='Task' and not private.get('_syncing_tasks'):
			if not self.sync_tasks:
				self.sync_tasks = SyncTasks(task_entity_type,
				                            self.projectname,
				                            self.seqname,
				                            self.entities)
			self.sync_tasks.SYNC('Task', _syncing_tasks=True)
			return

		# get shotgun entities. Result is keyed by Shotgun id
		sg_entities = self.get_from_shotgun(entity_type,
		                                    self.projectname, self.seqname) ## [sg.project.code for sg in sg_entities.values()]

		i = 0
		for id_ in sorted(sg_entities.keys()):
			self._sync_entity(entity_type, sg_entities[id_])

			if i==500:
				self.commit(entity_type)
				i = 0

			i += 1

		self.commit(entity_type)
		return self


	def get_from_shotgun(self, entity_type, projectname, seqname):
		return self.entities.get_from_shotgun(entity_type, projectname, seqname)


	def _sync_entity(self, entity_type, sg_entity):
		self.__debug(u'SYNC %s'%sg_entity)
##		if entity_type=='Task' and sg_entity['step']:
##			step = sg_entity['step'].get('name', sg_entity['step'].get('code')).lower()

		# Get the matching entity from database.
		create_new = False
		db_entity = self.entities.get_entity(entity_type, sg_entity)
		if not db_entity:
			# Entity doesn't exist in database, so create it.
			db_entity = self.create_entity(entity_type, sg_entity)
			create_new = True

		fields = self.entities._get_fields(entity_type)
		if not create_new and SYNC_BUNNY_TASKS and entity_type=='Task':
			self._sync_field(sg_entity, 'start_date', db_entity, 'start_date', entity_type)#, step)
			self._sync_field(sg_entity, 'due_date',   db_entity, 'due_date', entity_type)#, step)
			return

		for sg_field, db_field in fields:
			self._sync_field(sg_entity, sg_field, db_entity, db_field, entity_type)#, step)

		# project temp hacky
		self._set_value(entity_type, sg_entity, 'id', db_entity, 'sg')

		# retired
		if sg_entity.get('status_list','')=='omt' and entity_type!='Task':
			db_entity.retired = True



	def _sync_field(self, sg_entity, sg_field, db_entity, db_field, entity_type):#, step):
		# tag_list
##		if sg_field in ('path_movie', 'path_root', 'path_thumbnail'):# and sg_entity.path_movie:
##			raise Exception('not syncing '+sg_field)
##			#db_entity.path_movie = sg_entity.path_movie.replace('"','')
##			#return
		if sg_field=='tag_list':
			tag_str = ', '.join(sorted(sg_entity['tag_list']))
			if db_entity.tag_str != tag_str:
				db_entity.tag_str = ', '.join(sg_entity['tag_list'])
			#return

		elif db_field=='parents':
			if sg_entity['parents']:
				db_entity.parents = [ass['name'] for ass in sg_entity['parents']][0]
			else:
				db_entity.parents = None


		# Project
		elif db_field=='projects' and entity_type=='User': # todo: m2m schema
			self.set_entity_link__many2many(sg_entity, db_entity,
			                                'Project', 'projects', 'projects')

		elif db_field=='users' and entity_type=='Project': # todo: m2m schema
			self.set_entity_link__many2many(sg_entity, db_entity,
			                                'User', 'users', 'users')

		elif sg_field in ('director', 'art_director','project_manager','project_manager'):
			if sg_entity[sg_field]:
				sg_entity.data.__dict__[sg_field] = ', '.join([usr['name'] for usr in sg_entity[sg_field]])
			else:
				sg_entity.data.__dict__[sg_field] = None
			self._set_value('Project', sg_entity, sg_field, db_entity, db_field)

		# Entity.project
		elif db_field=='project': # todo: o2m schema
			self.set_entity_link('Project', sg_entity['project'], db_entity)

		# Shot.sequence
		elif db_field=='sequence':
			self.set_entity_link('Sequence', sg_entity['sg_sequence'], db_entity)

		elif db_field=='scene':
			return

		# all others
		elif isinstance(sg_entity[sg_field], list):
			#sg_entity, db_entity, link_to_type, link_attr_sg, link_attr_db)
			self.set_entity_link__many2many(sg_entity, db_entity, '', sg_field, db_field)
		else:
			self._set_value(entity_type, sg_entity, sg_field, db_entity, db_field)



	# --------------------------------------------------------------------------

	def query(self, *piss):
		return self.session.query(*piss)


	def create_entity(self, entity_type, sg_entity):#code, project, sg_id, db_entitylist):
		self.__critical("Create %s" % entity_type)

		'''Only add the minimum required data at this point - Shotgun code and id.
		Remaining data will have to be added by running sync on this entity
		type.'''
		#if create_missing:
		if entity_type=='Project':
			if sg_entity.get('code'):
				code = str_safe(sg_entity['code'])
			else:
				code = str_safe(sg_entity['name'])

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
##			#elif entity_type=='User':
##			#	code = sg_entity.get('name')
##
##			self.__debug('get_entity - auto create new entity')
##			entity = self.create_entity(entity_type = entity_type,
##		                                project = None,
##		                                code = code,
##		                                sg_id = sg_entity['id'],
##		                                db_entitylist = db_entities)
##		else:
##			raise Exception('missing entity: %s(sg=%i)' % (entity_type, sg_id))
####

		entity_class = self.entities._db_entity_classes[entity_type]
##		if entity_type not in ('Project', 'User')\
##		   and sg_entity['project']:
##			# just assume that project exists for now
##			# todo: create missing project laididai, AND TEST IT
##			project = self.entities.get_entity('Project', sg_entity['project'])


		# todo: not include project if User etc
		db_entity = entity_class(code=code,
		                         sg=sg_entity['id'],
		                         # project=project,
		                         _dont_set_code=False, _dont_set_project=True) # todfo: _FORCE_code

##		''' Set sql id to same as Shotgun unless that id is already in use.
##		This is only for convenience - we should never assume that sql id and
##		Shotgun id are the same'''
##		existing_db_ids = self.entities.get_db_ids(entity_type)
##		#self.entities.db_entitity_ids[entity_type] \
##		#    or self.entities.get_db_ids(entity_type)
##		if sg_entity['id'] not in existing_db_ids:
##			db_entity.id = sg_entity['id']

		self.session.add(db_entity)
		if sg_entity['id'] in self.entities.db_entities_by_sg[entity_type]:
			raise Exception('Wasnt supposed to there, thats for sure')
		self.entities.db_entities_by_sg[entity_type][sg_entity['id']] = db_entity

		return db_entity


	# --------------------------------------------------------------------------


	def set_entity_link(self, entity_type, sg_linked_entity_dict, db_entity):

		if entity_type == 'Project':
			entity_class, db_attr, sg_attr = m.Project, 'project', 'project'
		elif entity_type == 'Sequence':
			entity_class, db_attr, sg_attr = m.Sequence, 'sequence', 'sequence'
		elif entity_type == 'Scene':
			entity_class, db_attr, sg_attr = m.Scene, 'scene', 'scene'

		if sg_linked_entity_dict:
			linked_db_entity = self.entities.get_entity(entity_type, sg_linked_entity_dict)
			if not linked_db_entity:
				self.__info(u'no db entity matching sg entity %s' % sg_linked_entity_dict)
				self.create_entity(entity_type, sg_linked_entity_dict)

			if db_entity[db_attr] != linked_db_entity:
				# db_entity[db_attr] , linked_db_entity, db_entity[db_attr] == linked_db_entity
				try:
					self.__debug(u'link {entity_type}: {db_entity} > {sg_linked_entity_dict}'.format(**locals()))
				except:
					self.__debug('')
				db_entity[db_attr] = linked_db_entity
		elif db_entity[db_attr] is not None:
			try:
				self.__debug(u'link {entity_type}: {db_entity} > None'.format(**locals()))
			except:
				self.__debug('')
			db_entity[db_attr] = None


	def set_entity_link__many2many(self, sg_entity, db_entity, link_to_type, link_attr_sg, link_attr_db):
		if not sg_entity[link_attr_sg]: # eg HumanUser.projects
			return

		if not link_to_type: # eg Projects
			link_to_type = sg_entity[link_attr_sg][0]['type']

# fix multi entity check, including for User/HumanUser
##		if len(sg_entity[link_attr_sg])>1 \
##		   and not all([ent['type'] == link_to_type for ent in sg_entity[link_attr_sg][:]]):
##			raise TypeError('linked to multiple entitity types')

		# current links on db entry
		db_linked = self.entities.get_from_qshot(link_to_type)

		# ids of linked sg entities
		sg_linked_entities_ids = sorted([s['id'] for s in sg_entity[link_attr_sg]]) # ie Asset.shots

		# ids of linked db entities
		if link_attr_db=='task_assignees':
			link_attr_db = 'users'
		db_linked_entities_sg_ids = sorted([d.sg for d in getattr(db_entity, link_attr_db)])

		if sg_linked_entities_ids == db_linked_entities_sg_ids:
			# dont do nothing if sg list of linked entities is same as in db
			if NAGGY2: self.__debug('    abort m2m %s.%s > %s.%s - same value' \
			                       % (sg_entity, link_attr_sg, link_to_type, link_attr_db))
			return
		else:
			#del(sg_linked_entities_ids, db_linked_entities_sg_ids)
			db_entities = []
			for sg_linked_entity_dict in sg_entity[link_attr_sg]:
				ent = db_linked.get(sg_linked_entity_dict['id'])
				if not ent:
					# No corresponding linked entity found in database - it probably has not
					# been synced over yet. Create it with minimal data based on the SHotgun
					# linik dict create if not exists
					if NAGGY1: self.__info('no db entity matching sg entity %s' \
					                      % sg_linked_entity_dict)
					ent = self.create_entity(link_to_type, sg_linked_entity_dict)
				db_entities.append(ent)

			if NAGGY1:
				try:
					self.__debug('  set m2m: %s.%s = %s' \
			            % (db_entity.__repr__(), link_attr_db, repr_db_entities))
				except:
					self.__debug('  set m2m: %s.%s = %s' \
			            % (db_entity.__repr__(), link_attr_db, '(unicode error)'))

			setattr(db_entity, link_attr_db, db_entities)


	def _set_value(self, entity_type, sg_entity, sg_key, db_entity, db_key):
		if sg_key=='db_id':
			#assert sg_entity[sg_entity]
			return

		if sg_key=='created_by' and sg_entity.created_by:
			#value = u'Shotgun/%s' % unicode_hackshit(sg_entity.created_by['name'])
			value = u'Shotgun/%s' % sg_entity.created_by['name']

			if db_entity.created_by_str != value:
				if NAGGY1: self.__debug('  set %s.%s > %s.%s = %s' \
					             % (sg_entity, sg_key, db_entity, 'created_by_str', value))
				db_entity.created_by_str = value
			return

		db_value = getattr(db_entity, db_key)
		sg_value = getattr(sg_entity, sg_key)

		if entity_type=='Project' and db_key=='year' and sg_value:
			sg_value = int(sg_value)

		if sg_key=='code' and db_value and not sg_value:
			print sg_entity.ID, ('The code field has been set on the database entity, but not the Shotgun entity')
			return False

		if sg_key=='code':
			if not sg_value:
				raise ValueError('code not set')
			sg_value = str_safe(sg_value)

		if (db_value, sg_value) in ((None, None), ('','')):
			if NAGGY2: self.__debug('    abort %s.%s > %s.%s - no value' \
			                       % (sg_entity, sg_key, db_entity, db_key))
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
			if NAGGY2: self.__debug('    abort %s.%s > %s.%s - same value' \
			                       % (sg_entity, sg_key, db_entity, db_key))
			return False

		if NAGGY1 and db_key!='updated_at':
			self.__info('    set %s = %s (was %s)' \
			            % (db_key, sg_value, db_entity[db_key]))
		setattr(db_entity, db_key, sg_value)
		return True

	# --------------------------------------------------------------------------


	def commit(self, what=''):
		raw_input('go baby?')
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


class SyncTasks(ShotgunSync):
	__logname = 'qshot.sql.util.sg_sync.SyncTasks'
	__debug    = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).critical

	def __init__(self, task_entity_type='', *args, **kwargs):
		self.task_entity_type = task_entity_type
		super(SyncTasks, self).__init__(*args, **kwargs)
		#self.entities.get_from_qshot('Task', task_entity_type=task_entity_type)


	def get_from_shotgun(self, entity_type, projectname, seqname):
		return self.entities.get_from_shotgun(
		    entity_type, projectname, seqname, task_entity_type=self.task_entity_type)


	def _set_value_directly(self, db_entity, db_key, value):
		if getattr(db_entity, db_key) == value:
			if NAGGY2:self.__debug('    abort %s.%s - same value' \
			                      % (db_entity, db_key))
		else:
			if NAGGY1:self.__debug('  set %s.%s = %s' \
			                      % (db_entity, db_key, unicode_hackshit(value)))
			setattr(db_entity, db_key, value)


	def _sync_field(self, sg_entity, sg_field, db_entity, db_field, entity_type):
		# translate Shotgun step name to whatever we're using
		# todo: Step config or db table or something
		if sg_field=='task_assignees': # self.is_one_to_many, self.is_many_to_many
			self.set_entity_link__many2many__task_assignees(sg_entity, db_entity)
		step = ''
		if sg_entity['step']:
			step = sg_entity['step'].get('name', sg_entity['step'].get('code', '')).lower()
##		else:
##			pass

		if sg_field=='step':
			self._set_value_directly(db_entity, 'step', step)

		elif sg_field=='content': # self.is_one_to_many, self.is_many_to_many
			# Shotgun tasks don't have a code field, whereas qShot does.
			# By default, this is {entity.code}_{step}
			# todo: check existing content string on Shotgun task; don't replace if custom naming
			code = sg_entity['content']
			if code==step:
				# qvisten specific - dont set {entity.name}_{step} on Project
				if entity_type != 'Project':
					if not sg_entity['entity']:
						code += ' - ORPHAN'
					else:
						code = '%s_%s' % (sg_entity['entity']['name'], step)
			self._set_value_directly(db_entity, 'code', code)


		elif sg_field=='task_assignees': # self.is_one_to_many, self.is_many_to_many
			self.set_entity_link__many2many__task_assignees(sg_entity, db_entity)

		elif sg_field=='entity': # self.is_one_to_many, self.is_many_to_many
			if self._linked_entity_is_supported(sg_entity):
				self._sync__set_task_entity_link(sg_entity, db_entity)

		else:
			super(SyncTasks, self)._sync_field(sg_entity, sg_field, db_entity,
			                                   db_field, entity_type)


	def set_entity_link__many2many__task_assignees(self, sg_entity, db_entity):
		sg_usernames = []
		for ass in sg_entity.task_assignees:
			sg_usernames.append(ass['name'].split(' ')[0])
		sg_usernames = ', '.join(sg_usernames)
		if sg_usernames != db_entity.usernames:
			db_entity.usernames = sg_usernames
		self.set_entity_link__many2many(sg_entity, db_entity, 'User', 'task_assignees', 'task_assignees')


	def _sync__set_task_entity_link(self, sg_entity, db_entity):
		if sg_entity['entity']:#sg_entity['entity']['type'] != 'Shot':
			# the type of entity that this task is linked to - eg Shot, Asset
			task_entity_type = sg_entity['entity']['type']

			# 'link_attr_name' is the corresponding one to many link field,
			# for example 'Task.shot', 'Task.asset', 'Task.sequence'
			# This is the same as 'Task.entity' in Shotgun, and is accessible through
			# the 'Task.entity' property method on the database Task class
			link_attr_name = task_entity_type.lower()
			if not hasattr(db_entity, link_attr_name):
				print 'NOT SUPPORTED: '+link_attr_name# AttributeError('Task.'+link_attr_name)

			# find linked entity in database
			linked_db_entity = self.entities.get_entity(task_entity_type, sg_entity['entity'])

			if linked_db_entity is None:
				# doesnt exist; create it
				linked_db_entity = self.create_entity(task_entity_type, sg_entity['entity'])
				#db_link_field = linked_db_entity
				db_entity.link_type = task_entity_type
				setattr(db_entity, link_attr_name, linked_db_entity)
			else:
				db_entity.link_type = linked_db_entity.__tablename__
			#db_entity.link_type = None
			setattr(db_entity, link_attr_name, linked_db_entity)

##		# todo: set other link fields to empty in case we've change dthe etity type
##		# that the task is linked to
##		for task_link_field in ('Asset', 'Sequence', 'Scene', 'Shot',


	def _linked_entity_is_supported(self, sg_entity):
		return sg_entity['entity'] \
	       and sg_entity['entity']['type'] in ('Project', 'Asset', 'Sequence', 'Scene', 'Shot')


def unicode_hackshit(value):
	try:
		value = str(value)
	except:
		valuex = []
		for x in value:
			try:
				valuex.append(str(x))
			except:
				valuex.append('[UNICODE]')
				print 'unicode error', ''.join(value)
		value = ''.join(valuex)
	return value


def set_shotlength():
	sg_shots = qb.Shot.find(project='pelle2', fields=['cut_in','cut_out','cut_duration'])
	S = m.Shot
	self.db_entities_by_sg['Shot'] = SESSION.query(S)\
	    .filter(S.projectname=='pelle2')
	self.db_entities_by_sg['Shot'] = self.db_entities_by_sg['Shot'].all()
	for s in self.db_entities_by_sg['Shot']:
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


def diff_entities(entity_type, fields=None):
	entities = Entities()
	fields = entities._fields.get(entity_type)

	sg_projects = entities.get_from_shotgun(entity_type)
	db_projects = entities.get_from_qshot(entity_type)

	MISMATCH = []

	print 'id\tKEY'
	for sg_id, db_entity in db_projects.items():
		sg_entity = sg_projects.get(sg_id)
		if not sg_entity:
			try:
				print 'DB ONLY', db_entity
				continue
			except:
				print 'DB ONLY', '<%s, %s, %s>' \
			       % (entity_type, unicode_hackshit(db_entity.code), int(db_entity.id))
		if hasattr(sg_entity, 'db_id'):
			if db_entity.id != sg_entity['db_id']:
				print 'MISSS', db_entity.__repr__(), db_entity.id, sg_entity['db_id']

		for k in fields:
			if entity_type=='Project' and k=='description' and db_entity.id==770:
				continue
##			elif k=='description':
##				if db_entity.descrription.replace('\\\\','\\')==

			if isinstance(k, basestring):
				sg_key = db_key = k
			else:
				sg_key, db_key = k

			if sg_key not in sg_entity.data.keys():
				sg_key = 'sg_'+sg_key
			if sg_key not in sg_entity.data.keys():
				raise AttributeError(sg_key)

			if sg_key in ('sg_db_id', 'users', 'tag_list', 'sg_year',
			              'created_by', 'created_at', 'updated_at'):#,
				#'sg_director', 'sg_art_director', 'sg_project_manager'):
				continue
			if entity_type=='Project':
				_check_crew(sg_entity, db_entity, 'director', 'crew_director')
				_check_crew(sg_entity, db_entity, 'art_director', 'crew_art_director')
				_check_crew(sg_entity, db_entity, 'project_manager', 'crew_production_manager')
			continue

			if sg_key=='tag_list':
				continue

			if not equal(sg_entity[sg_key], db_entity[db_key]):
				MISMATCH.append([(sg_entity, sg_key, sg_entity[sg_key]),
				                 (db_entity, db_key, db_entity[db_key])])
				try:
					sg_value = sg_entity[sg_key]
					if sg_value is None:
						sg_value = ''
					db_value = db_entity[db_key]
					if db_value is None:
						db_value = ''
					if isinstance(sg_value, (int,float)):
						sg_value = str(sg_value)
						db_value = str(db_value)
					#prinxt u'%s\t%s' % (db_entity.sg, db_value)
					print unicode(db_entity).ljust(50), db_key.ljust(12), u'sg: {0} / db:{1}'\
					      .format(unicode(sg_value).ljust(50), db_value)
				except UnicodeEncodeError:
					pass
					print 'UNICODE FAIL', db_entity, db_key, (sg_entity[sg_key], db_entity[db_key])
				except:
					print 'FUCKING ERROR', sg_entity, db_entity

	sg_projects

def _check_crew(sg_entity, db_entity, sg_key, db_key):
	if db_key in ('crew_director', 'crew_art_director', 'crew_production_manager'):
		if sg_entity[sg_key]or db_entity[db_key]:
			sg_names = ', '.join([x['name'] for x in sg_entity[sg_key]])
			if sg_names!=db_entity[db_key]:
				print '\nMISMATCH',db_key
				print 'sg:', sg_entity[sg_key]
				print 'db:', db_entity[db_key]
				print

def equal(sg_value, db_value):
	print sg_value, db_value

	if not sg_value and not db_value:
		return True
	elif not sg_value or not db_value:
		return False
	if isinstance(sg_value, dict):
		return sg_value['id'] == db_value.sg

	if isinstance(sg_value, (dt.date, dt.datetime)) \
       or isinstance(db_value, (dt.date, dt.datetime)):
		# hacky: can't compare offset-naive and offset-aware datetimes
		if isinstance(sg_value, (dt.date, dt.datetime)):
			sg_value = sg_value.strftime('%Y-%m-%d %H.%M.%S').replace(' 00.00.00','')
		if db_value:
			db_value = db_value.strftime('%Y-%m-%d %H.%M.%S').replace(' 00.00.00','')

		return sg_value == db_value

	elif isinstance(sg_value, list) and isinstance(db_value, list):
		sg_ids = [e['id'] for e in sg_value]
		db_sgs = [e.sg for e in db_value]
		return sorted(sg_ids) == sorted(db_sgs)

	elif isinstance(sg_value, dict) and isinstance(db_value, list):
		sg_ids = [e['id'] for e in sg_value]
		db_sgs = [e.sg for e in db_value]
		return sorted(sg_ids) == sorted(db_sgs)

	elif sg_value==[] and db_value is None:
		return True

	else:
		return sg_value == db_value


if __name__=='__main__':
	diff_entities('Project')
	#diff_entities('User')
	#diff_entities('Asset')
	#users = [u.extract() for u in m.User.find()]
	#assets = [u.extract() for u in m.Asset.find(m.Asset.projectname=='big_buck_bunny')]

	sync = ShotgunSync()#'big_buck_bunny')#, seqname='q002.0'
	sync.SYNC('Project')
##	sync = ShotgunSync('knutsen_animatic')#'big_buck_bunny')#, seqname='q002.0'
	sync.SYNC('Asset')

	sync.SYNC('User')
##	sync.SYNC('Shot')
	#sync.SYNC('Task')
	#sync.SYNC('User') # updated_at FIX
	#sync.SYNC('Sequence')
##	sync.SYNC('Shot')
	sync.SYNC('Asset')
	#sync.SYNC('Task')#, task_entity_type='Shot')
	sync

	#sync.SYNC('Task')



'''
Create failed for entity type [Asset]: PG::Error: ERROR: current transaction is aborted, commands ignored until end of transaction block : SELECT * FROM projects WHERE (projects."uuid" = '19448910-e438-11e0-aeff-00259000559e') LIMIT 1
'''