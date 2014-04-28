from entity_core_shotgun import ShotgunEntity, ShotgunEntityList
import entities_all
from entities_all import *
1
##Seq

"""
##class Shot(ShotgunEntity):
##	pass
##
##class ShotList(ShotgunEntityList):
##	entity_class = Shot
##	type = 'Shot'
##	get_notes = shrd.get_notes

def DataProperty(func):
	return property(**func())


class Project(ShotgunEntity):
	type = 'Project'

	@DataProperty
	def code():
		doc = ("The project's pretty code. This should always be the same as "
		       "``Project.code``, or nothing will work.")
		def fget(self):
			if 'code' not in self.data.__dict__.keys():
				self.fetch('code')
			return self.data.code
		def fset(self, value):
			self.data.setattr('code', value)
			self.code = code
		def fdel(self):
			del(self.data.code)
		return locals()

	@DataProperty
	def name():
		doc = ("The project's pretty name. This should always be the same as "
		       "``Project.code``, or nothing will work.")
		def fget(self):
			if 'name' not in self.data.__dict__.keys(): self.fetch('name')
			return self.data.name
		def fset(self, name): self.data.setattr(value)
		def fdel(self): del(self.data.name)
		return locals()

class Project(entities_all.Project, entities_all._ProjectLinkedMixin):
	type = 'Project'
##	def __init__(self, data=None, **kwargs):
##
##		# when instanced internally, caller passes Shotgun data.
##		# When instanced directly, usually we want to craete a new project indepnedent of Shotgun
##		if not data:
##			if not kwargs:
##				raise Exception('bah')
##
##			kwargs['type'] = kwargs.get('type', self.__class__.__name__)
##
##			if 'name' not in kwargs and 'code' not in kwargs:
##				raise SchemaError('Missing project name')
##
##			if 'id' in kwargs:
##				raise Exception('Cannot pass id when craeting a new project.')
##
##			kwargs['code'] = kwargs.get('code', kwargs.get('name'))
##			kwargs['name'] = kwargs.get('name', kwargs.get('code'))
##
##			data = kwargs
##
##		ShotgunEntity.__init__(self, data=data)
"""
class Project(ShotgunEntity, entities_all._ProjectLinkedMixin):
	type = 'Project'
	#def find_linked(self, entity_type, *args, **kwargs):

	"""
	@classmethod
	def find(class_or_instance, entity_type, filters=None, *args, **kwargs):
		try:
			# if this is an instance, add project to filters so we only get entities linked to project
			class_or_instance.ID
		except:
			return class_or_instance._find(entity_type='Project', filters=filters, *args, **kwargs)

		if filters is None:
			filters = [['project', 'is', self.ID]]
		elif isinstance(filters, list):
			filters.append(['project', 'is', self.ID])
		else:
			raise ValueError('filters must be None or list')

		return super(Project, self).find(
		    entity_type=entity_type, filters=filters, *args, **kwargs)
	"""


	def get_seq(self, *args, **kwargs):
		'''Alias to ``get_sequence``.'''
		return self.get_sequence(*args, **kwargs)

	def get_seqs(self, *args, **kwargs):
		'''Alias to ``get_sequences``.'''
		return self.get_sequences(*args, **kwargs)

	def get_linked_entities(self, entity_type, link_field_this='', link_field_other='project',
	                        filters=None, fields=None, omitted=False, **kwargs):
		'''TODO: Does this belong on Project? Yeah, its the only one with get_[entity] methods, I think
		:param str entity_type:
		   The linked entity type to get. This is kind'a redundant,
		   but keep it for debugging.
		:param str link_field_this:
		   The field on *this* entity that contains links to the entity we want.
		:param str link_field_other:
		   The field on the entity type we want to get that link *back* to this
		   particular entity. For example, to get shots belonging to a project, ask for the shots that link to the project in question (project entities have no shot links themself).

		The rest of the arguments (``filters, fields`` etc) are standard ``find`` arguments.
		Note: This always queries Shotgun (methinks)'''
		filters = filters or []
		if link_field_this and link_field_other:
			raise ValueError("'link_field_this' and 'link_field_other' can't be used simultaneously")

		if link_field_this:
			pass # why? test this. Who uses this?
		else:
			filters.append([link_field_other, 'is', self.ID])

		filters.extend(self._default_project_filters(filters, omitted))

		return self.GET(entity_type, filters, fields, **kwargs)


	def get_linked_entity(self, entity_type, code, fields=None, **kwargs):
		'''Returns a single entity of ``entity_type`` with name ``code``.
		The entity must belong to current project.'''
		#filters = [['code', 'is', code], ['project', 'is', self.ID]]
		#filters.extend(self._default_project_filters)
		return self.GET(entity_type, code, project=self.ID, find_one=True, **kwargs)

	def _default_project_filters(self, filters, omitted):
		'''Called by Project.get_linked_entities'''
		add_filters = []
		if not any([f[0]=='project' for f in filters]):
			add_filters.append(['project','is', self.ID])
		if not omitted and not any ([f[2]=='omt' for f in filters]):
			add_filters.append(['sg_status_list','is_not', 'omt'])
		return add_filters


class ProjectList(ShotgunEntityList):
	entity_class = Project
	type = 'Project'


# TODO: IMPLEMENT OMITTED EVEYWHERE!!!
class Sequence(ShotgunEntity):
	type = 'Sequence'
	def get_entity(self, entity_type, code=None, omitted=False, **kwargs):
		'''Returns a single entity of ``entity_type`` with name ``code``. The
		requested entity must be linked to this sequence.'''
		filters = [['code', 'is', code], ['sg_sequence', 'is', self.ID]]
		if omitted:
			filters.append(self.__omit__)

		return self.GET(entity_type, filters, find_one=True, **kwargs)

	def get_entities(self, entity_type, filters=None, fields=None, omitted=False, **kwargs):
		'''Returns a single entity of ``entity_type`` with name ``code``.
		The entity must belong to current project.'''
		# TODO TODO TODO move to ShotgunEntity (or is it already there?)
		filters = filters or []
		filters.append(['sg_sequence', 'is', self.ID])
		if omitted:
			filters.append(self.__omit__)
		return self.GET(entity_type, filters, fields, **kwargs)

	def get_shots(self, filters=None, fields=None, omitted=False, **kwargs):
		'''Returns all or filtered ``ShotList`` of shots belonging to this sequence.'''
		return self.get_entities('Shot', filters, fields, omitted, **kwargs)


Seq = Sequence

class SequenceList(ShotgunEntityList):
	entity_class = Sequence
	type = 'Sequence'
SeqList = SequenceList

class Shot(entities_all.Shot):

	@property
	def seqname(self):
		if not hasattr(self.data, 'sg_sequence'):
			self.fetch('sg_sequence')
		return self.data.sg_sequence['name']

##	def __getattr__(self, key):
##		if key in ('edit_in', 'sg_edit_in'): # todo: mapping
##			return self.__getattr__('sg_edit_in_framenum')
##		if key in ('edit_out', 'sg_edit_out'):
##			return self.__getattr__('sg_edit_out_framenum')
##		return super(self.__class__, self).__getattr__(key)



class ShotList(entities_all.ShotList):
	def shotnames(self):
		return self.named.keys()

class Version(entities_all.Version):
	def get_shot(self, fields=None, **kwargs):
		'''Returns ``ShotList`` of shots linked to this project.'''
		link = self.entity
		if link and link['type']=='Shot':
			return self.GET('Shot', link['name'], project=self.project, fields = fields, find_one=True, **kwargs)

# ------------------------------------------------------------------------------

entities_all.CLASSES['entity'].update({
		'Project': Project,
		'Sequence': Sequence,
		'Shot': Shot,
		'Version': Version
})
entities_all.CLASSES['entity_list'].update({
		'Project': ProjectList,
		'Sequence': SequenceList,
		'Shot': ShotList
})

# ------------------------------------------------------------------------------
def __steps():
	pass

from apps.shotgun.steps import Steps, Step


def _steps_getvar(cls):
	if not cls.__steps__:
		cls.__steps__ = Steps()
	return cls.__steps__[cls.type]
_steps_getvar=classmethod(_steps_getvar)

class _ClassProperty(property):
	def __get__(self, cls, owner):
		return self.fget.__get__(None, owner)()

_steps_classproperty = _ClassProperty(_steps_getvar,None)

#add step function to entities that have tasks
for cls in (Asset, AssetList, Sequence, SeqList, Scene, SceneList, Shot, ShotList,
            Performer, PerformerList):
	cls.steps = _steps_classproperty

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
def __misc():
	pass

def get_projects(active_only=True, **kwargs):
	if active_only:
		return Project.find([['sg_status', 'is', 'Active'],
		                       ['sg_status', 'is', 'Python Testing']],
		                      filter_operator='any')
	else:
		return Project.find()

#@timer
def find_tasks(field, value, relation='is', main_fields=True, fields=None):
	if relation not in ["contains", "not_contains", "is", "is_not", "starts_with", "ends_with"]:
		raise Exception('["contains", "not_contains", "is", "is_not", "starts_with", "ends_with"]')
	if field.lower()=='title':
		field = 'content'
	elif base._schema()['Task'][field].data_type=='entity':
		if isinstance(value, dict):
			pass
		elif isinstance(value, int):
			value = {'type': 'Shot', 'id': value}
		elif isinstance(value, ShotgunEntity):
			value = value.ID
		elif isinstance(value, basestring):
			raise TypeError(field+': ' +value)
	if main_fields:
		fields = fields or []
		fields.extend(['content', 'step', 'task_assignees', 'start_date', 'due_date', 'sg_status_list'])
	else:
		fields = fields or []
	fields.append(field)
	result = base._shotgun.find('Task', [[field, relation, value]], fields)
	tasklist = TaskList(map(Task, result))
	tasklist.__dict__['sg_query'] = (filters, result)


def find(entity_type, filters, **kwargs):
	entity_type = _resolve_entity_type(entity_type)
	for cls in (Project, Seq, Shot, Asset):
		if cls.__name__ == entity_type:
			return cls.GET(entity_type, filters, **kwargs)
	raise ArgumentError('Cannot find corresponding class for entity type', entity_type)

def get_entity_class(entity_type, entitylist):
	if entitylist:
		classes = entities_all.CLASSES['entity_list']
	else:
		classes = entities_all.CLASSES['entity']

	if entity_type not in classes:
		raise NameError("No class exists for entity type '%s'" % entity_type)
	return classes[entity_type]


def _resolve_entity_type(entity_type):
	# user may pass entity type as string, class or instance
	if isinstance(entity_type, basestring):
		return entity_type
	else:
		entity_type = entity_type.__name__
		if entity_type == 'type':
			entity_type = entity_type.__class__.__name__
		return entity_type

	raise TypeError('entity_type')