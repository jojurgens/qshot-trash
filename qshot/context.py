import os
import time
import qshot
from qshot import constants as c
from qshot import Path, sdict
from  qshot.core.exceptions import ArgumentError
import qshot.projectpaths.assetpath2 as ap2
import qshot.sql.schema


class Context(object):
	"""
	C:\qvisten_pipeline\gigapipe\shotgun\tk-core\python\tank\context.py

	A context instance is used to collect a set of key fields describing the
	current Context. We sometimes refer to the context as the current work area.
	Typically this would be the current shot or asset that someone is working on.

	The context captures the current point in both shotgun and the file system and context
	objects are launch a toolkit engine via the :meth:`sgtk.platform.start_engine`
	method. The context points the engine to a particular
	point in shotgun and on disk - it could be something as detailed as a task inside a Shot,
	and something as vague as an empty context.

	The context is split up into several levels of granularity, reflecting the
	fundamental hierarchy of Shotgun itself.

	- The project level defines which shotgun project the context reflects.
	- The entity level defines which entity the context reflects. For example,
	  this may be a Shot or an Asset. Note that in the case of a Shot, the context
	  does not contain any direct information of which sequence the shot is linked to,
	  however the context can still resolve such relationships implicitly if needed -
	  typically via the :meth:`Context.as_context_fields` method.
	- The step level defines the current pipeline step. This is often a reflection of a
	  department or a general step in a workflow or pipeline (e.g. Modeling, Rigging).
	- The task level defines a current Shotgun task.
	- The user level defines the current user.

	The data forms a hierarchy, so implicitly, the task belongs to the entity which in turn
	belongs to the project. The exception to this is the user, which simply reflects the
	currently operating user.
	"""

	_IGNORE = ['agenda']
	def __init__(self, entity, project=None, task=None,
                 version=None, step='', path='', **kwargs):
		# Todo: Need to decide if we *always* resolve entities and use actual db records,
		#       or if storing just the minimal data is enough
		if entity and isinstance(entity, (list, tuple)):
			# assert that argument does represent a single entity -
			# eg ['Project', 'elias', 1001]
			if not all([len(entity)==3,
			            isinstance(entity[0], basestring),
			            isinstance(entity[1], basestring),
			            isinstance(entity[2], (int, long))]):
				raise qshot.ArgumentError("When passed as list, entity must be"
				                          " [entity_type, code, id]")

			self.entity = {
			    c.HASH_TYPE: entity[0],
			    'code': str(entity[1]),
			    'id': entity[2]
			}
		elif entity is None or isinstance(entity, basestring):
			raise TypeError('entity')
		else:
			self.entity = entity
		self.entity_type = self.entity['entity_type']

		if self.entity['entity_type'] in self._IGNORE:
			return

		if self.entity_type=='Project':
			self.project = None
		elif project:
			if isinstance(project, list):
				self.project = {
					c.HASH_TYPE: project[0],
					'code': str(project[1]),
					'id': project[2]}
			elif isinstance(project, basestring):
				raise TypeError('project is string')
			else:
				self.project = project
		else:
			try:
				self.project = self.entity['project']
			except KeyError:
				if ('project' in qshot.sql.schema.SCHEMA[self.entity_type]
				    and self.entity_type!='Config'):
					qshot.RAISE_HELL('project not passed to context')
				self.project = None

		if task and isinstance(task, list):
			self.task = {
			    c.HASH_TYPE: task[0],
			    'code': str(task[1]),
			    'id': task[2],
			    'step': task[3]}
		else:
			self.task = task

		if version and isinstance(version, list):
			self.version = {
			    c.HASH_TYPE: version[0],
			    'code': str(version[1]),
			    'id': version[2]}
		else:
			self.version = version
		del(entity, project, task, version)

		if not path and kwargs.get('filepath'):
			path = kwargs.pop('filepath')
		if path:
			path = os.path.normpath(path).replace('\\','/')

		# 2018-02-07
		for key, item in {'entity': self.entity, 'project': self.project,
		                  'task': self.task, 'version': self.version}.items():
			if item:
				qshot._entity_hash(item)
			if isinstance(item, dict):
				setattr(self, key, sdict(**item))

		# Snapshot hacks
		if self.entity_type=='Project':
			project_root = self.entity.get('path_root')
		elif self.project:
			project_root = self.project.get('path_root')
		else:
			project_root = ''

		if project_root:
			self.project_root = Path(project_root).fslash
			if self.project_root.endswith('/'):
				self.project_root = self.project_root[-1]
			self.dirpath_relative = Path(path).parent.fslash.replace(self.project_root+'/','')
		else:
			# hm, should we raise, lookup db, use cache?
			self.project_root = ''
			self.dirpath_relative = ''

		self.path = path or ''
		self.filepath = self.path
		self._projectpaths = None
		self.paths2 = AssetContextPaths(self.entity)

		if step:
			if self.task and self.task['step'] != step:
				raise ArgumentError('Passed step does not match task step')
			try:
				self.step = step['code']
			except:
				self.step = step or ''
		elif self.task:
			self.step = self.task['step']
		else:
			self.step = None

		#-----------------------------------------------------------------------
		self._ID = {
	        'entity':  [self.entity_type, self.entity['code'],
	                    int(self.entity['id']) if self.entity['id'] else None]}
		if self.project and self.entity_type != 'Project':
			self._ID['project'] = ['Project', self.project['code'], int(self.project['id'])]
		else:
			self._ID['project'] = None

		if self.task:
			self._ID['task'] = ['Task', self.task['code'], int(self.task['id']), self.task['step']]
			self._ID['step'] = self.task['step']
		else:
			self._ID.update({'task':[], 'step':''})

		if self.version:
			self._ID['version'] = ['Version', self.version['code'], int(self.version['id'])],
		else:
			self._ID['version'] = []

	def __getitem__(self, key):
		return self.__dict__[key]

	def __repr__(self):
		text = ("Context(%s,"
		        "\n        %s,") % (self._ID['entity'], self._ID['project'])
		if self._ID['task']:
			text += "\n        task = %s," % self._ID['task']
		if self._ID['version']:
			text += "\n        version = %s," % self._ID['version']
		text += "\n        path = '%s')" % self.path
		return text

	def __eq__(self, other):
		try:
			return all([
				self.entity['id'] == other.entity['id'],
				self.project['id'] == other.project['id'],
				self.step == other.step,
				self.path == other.path])
		except Exception as err:
			return False

	def __ne__(self, other):
		return not self == other

	def shortname(self):
		if self.entity_type in self._IGNORE:
			return
		if self.entity_type=='Assetfile':
			text = 'Gallery %s - (%i)' % (self.entity.path_origin, self.entity.id)
		else:
			#id may be None when this is called with ProjectFile from QLoad
			text = '%s %s/%s' % (self.entity_type, self.entity['code'], self.entity['id'])
		if self.project:
			text += ' (%s)' % self.project['code']
		if self.step:
			text += ' - st:%s' % self.step
		return text

	def text(self):
		text = ('{project[1]}/{entity[1]}'.format(**self._ID))
		if self.step:
			text += ' - step: %s' % self.step
		else:
			text += ' - step: None'
		if self._ID['task']:
			text += ", task:%i" % self._ID['task'][2]
		if self._ID['version']:
			text += ", version:%i" % self._ID['version'][2]
		#text += " - '%s')" % self.path
		return text
##		for k in 'entity': ['Asset', u'brasi', 6639],
## 'project': ['Project', u'elias', 1001],
## 'step': '',
## 'task': [],
## 'version': []}
##			text += self._ID['project
##
##		text = ("Context({project}, {entity}, {task}, "
##		        "{version}, step='{step}'").format(**self._ID)
##		data = {
##		    'project': ['Project', self.project['code'], self.project['id']),
##		    'entity':  [self.entity_type, self.entity['code'], self.entity['id'])}
##		if self.task:
##			data['task'] = ['Task', self.task['code'], self.task['id'])
##			data['step'] = self.task['step']
##		else:
##			data.update({'task':[], 'step':''})
##		if self.version:
##			data['version'] = ['Version', self.version['code'], self.version['id'])
##		else:
##			data['version'] = []


##		text = "Context(<Project {0}/{1}>".format(self.project['code'],
##		                                            self.project['id'])
##		if self.entity:
##			text += ", <{0} {1}/{2}>".format(self.entity_type,
##			                                 self.entity['code'],
##			                                 self.entity['id'])
##		if self.task:
##			text += ", <Task {0}/{1} ({2}/{3})>".format(self.task['code'],
##			                                            self.task['id'],
##			                                            self.task['step'],
##			                  	                          self.task['status'])
##		text += ')'
##		return text
	def to_entity(self, entity_type):
		from qshot.api import find_one, Entity
		if entity_type == 'all':
			self.to_entity('Project')
			if self.task:
				self.to_entity('Task')
			if self.entity_type=='Asset':
				self.to_entity('Asset')
			elif self.entity_type=='Shot':
				self.to_entity('Shot')
				if self.version:
					self.to_entity('Version')
		else:
			if entity_type == self.entity_type:
				data = self.entity
			else:
				data = getattr(self, entity_type.lower())

			if isinstance(data, Entity):
				return data

			entity = find_one(entity_type, id=data['id'])
			if entity_type == self.entity_type:
				self.entity = entity
			else:
				setattr(self, entity_type.lower(), entity)
			return entity

	@property
	def paths(self):
		if self._projectpaths:
			return self._projectpaths
		if self.entity_type=='Asset':
			import qshot.projectpaths.assetpath_old as asspath
			self._projectpaths = asspath.assetdir(self.project, self.entity,
			                               self.step, db=True)

	def refresh_paths(self):
		self._projectpaths = None
		self.paths

	def info(self, html=False):
		data = {
		    'project': ['Project', self.project['code'], self.project['id']],
		    'entity':  [self.entity_type, self.entity['code'], self.entity['id']]}
		if self.task:
			data['task'] = ['Task', self.task['code'], self.task['id']]
			data['step'] = self.task['step']
		else:
			data.update({'task':[], 'step':''})
		if self.version:
			data['version'] = ['Version', self.version['code'], self.version['id']]
		else:
			data['version'] = []

		#if html:
		text = u"<b>Project</b>: {0}/{1}".format(self.project['code'],
		                                         self.project['id'])
		if self.entity:
			text += u"<br><b>Entity</b>: {0} {1}/{2}".format(self.entity_type,
		                                                self.entity['code'],
		                                                self.entity['id'])
		if self.task:
			text += u"<br><b>Task</b>: {0}/{1} ({2}/{3})".format(self.task['code'],
		                                                        self.task['id'],
		                                                        self.task['step'],
		                                                        self.task['status'])
		text += u"<br><b>Step</b>: %s" % self.step
		if not html:
			text = text.replace('<br>', ' - ')
			for x in ('<b>','</b>'):
				text = text.replace(x, '')
		return text

	# FUCKING PILE OF POO
	"""
		def get_default_paths(self, what='master', steps=None):
		import qshot.apps.published.paths as paths
		paths = paths.get_default_paths([self.entity])
		# Stupid old shit not working
		#self._log.debug('')
		if self.entity_type=='Asset':
			##import qshot.projectpaths.assetpath_old as asspth
			##paths = asspth.get_all(self.project, self.entity,
			##                       flatten=True, qshot_gui_hack=True)
	"""
	def get_default_paths(self, what='master', steps=None):
		#self._log.debug('')
		if self.entity_type=='Asset':
			import qshot.projectpaths.assetpath_old as asspth
			paths = asspth.get_all(self.project, self.entity,
			                       flatten=True, qshot_gui_hack=True)
			if what=='master':
				for f in paths:
					if not hasattr(f, 'is_master'):
						print type(f), f
				paths = [f for f in paths if f['is_master']]
			elif what=='public':
				for f in paths:
					if not hasattr(f, 'is_public'):
						print type(f), f
				paths = [f for f in paths if f['is_public']]

			if steps:
				if isinstance(steps, basestring):
					steps = [steps]
				paths = [f for f in paths if f['step'] in steps]
		else:
			raise NotImplementedError(self.entity_type)
		return paths

	def _debug_info(self):
		self

	#@property
	#def paths2(self):
	#	#if not self._contextpath2018:
	#	#	self._contextpath2018 = AssetContextPaths(self.entity)
	#	#isinstance(self._contextpath2018, AssetContextPaths) # ide helper
	#	#return self._contextpath2018
	#	return AssetContextPaths(self.entity)


class AssetContextPaths(object):
	def __init__(self, entity):
		self.entity = entity

	def assetdir(self):
		return ap2.ap2_assetdir_from_entity(self.entity)

	def stepdir(self, step):
		return ap2.ap2_assetdir_from_entity(self.entity, step)

	def default_folders(self, step):
		stepdir = self.stepdir(step)
		return ap2.ap2_default_folders(stepdir, step, self.entity.code, safe=True)

	def default_files(self, step):
		stepdir = self.stepdir(step)
		return ap2.ap2_default_files2(self.entity, step)

	def main_pubfile(self, step):
		return self.default_files(step)['publish'][0]

	def main_workfile(self, step):
		return self.default_files(step)['dev'][0]


def _handle_error(message, error_level='strict'):
	if error_level=='interactive':
		raw_input(message+'\n')
	elif error_level=='warn':
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise ResolveError(message)

def _extract_from_path(path, errors='strict', entity=True, step=True, tasks=False, caller=''):
	tm = time.time()
	import qshot.projectpaths.resolve_path2 as resolve
	from qshot.api import _fnd, find_one

	project = resolve.project(path)

	if resolve.is_asset(path):
		entity_type = 'Asset'
		entity = resolve._resolve_asset(path)
	elif resolve.is_shot(path):
		entity_type = 'Shot'
		entity = resolve._resolve_shot(path)
	elif resolve.is_sequence(path):
		entity_type = 'Sequence'
		entity = resolve._resolve_sequence(path)
	else:
		# todo: what about versions, tasks, etc?
		if tasks:
			return None, None, None
		else:
			return None, None if step else None

	try:
		entity = find_one(entity_type, projectname=project, code=entity, map_entity=True)
	except qshot.exc.FindOneError:
		raise qshot.exc.FindOneError("Found no asset named '%s' in project %s"
		                             % (entity_type.lower(), entity, project))

	#if not entity:
	#	raise ArithmeticError('Could not resolve entity from path %s' % path)

	if entity_type == 'Asset':
		if step or tasks:
			step2 = resolve.asset_step(path, project, errors='warn')
		else:
			step2 = ''

		if step2 and tasks:
			tasks2  = _fnd('Task', asset_id=entity['id'], step=step2, map_entity=True)
		else:
			tasks2 = None
	else:
		step2, tasks2 = None, None

	if tasks:
		##print 'RESOLVED',caller, round(time.time()-tm, 3), step, entity, tasks
		return entity, step2, tasks2
	elif step:
		##print 'RESOLVED',caller, round(time.time()-tm, 3), step, entity
		return entity, step2

	##print 'RESOLVED',caller, round(time.time()-tm, 3), entity
	return entity

def _api_find_one(entity_type, **kwargs):
	import qshot.api
	return qshot.api.find_one(entity_type, **kwargs)

def _resolve_task_version(self, task, version):
	if task and isinstance(task, list):
		self.task = {'entity_type': task[0], 'code': task[1], 'id': task[2], 'step': task[3]}
	elif isinstance(task, (int,long)):
		self.task = _api_find_one('Task',id=task)
	elif isinstance(task, basestring):
		raise ArgumentError('Task cannot be passed as string')

	if version and isinstance(version, list):
		self.version = {'entity_type': version[0], 'code': version[1], 'id': version[2]}
	elif isinstance(version, (int,long)):
		self.version = _api_find_one('Version',id=version)
	elif isinstance(version, basestring):
		raise ArgumentError('Version cannot be passed as string')

def resolve_entity(first, second):
	entity, project = None, None
	if isinstance(first, (int,long)):
		raise ArgumentError('Must specify entity type when passing id')

	elif isinstance(first, basestring) and isinstance(second, (int,long)):
		entity = _api_find_one(first, id=second)
		project = entity['project']

	elif isinstance(first, basestring) and isinstance(second, basestring):
		raise ArgumentError('first and second args cant be string')
		#import qshot.api
		#entity = qshot.api.find_one(first, code=second)
		#project = entity['project']

	elif isinstance(first, list):
		#if len(first)==2:
		if isinstance(first[0], basestring) and isinstance(first[-1], (int, long)):
			entity = _api_find_one(first[0], id=first[-1])
			project = entity['project']
		else:
			raise ArgumentError('Cannot resolve entity')

	elif isinstance(first, dict):
		if 'id' in first:
			entity = _api_find_one(first.get('entity_type', first.get('type')),
			                       id=first['id'])
		else:
			entity = _api_find_one(first.get('entity_type', first.get('type')),
			                       projectname = first.get('projectname', first.get('project')),
			                       code = first['code'])
		project = entity.project
	else:
		entity = first
		if project:
			project = second
		else:
			project = entity.project

	if not entity:
		raise qshot.exc.ArgumentError('Could not resolve entity')
	if not project:
		raise qshot.exc.ArgumentError('Could not resolve project')

	return entity, project

def get_context(first, second=None):
	entity, project = resolve_entity(first, second)
	return Context(entity, project)

def entity_from_path(path, errors='strict', caller=''):
	return _extract_from_path(path, errors, step=False, tasks=False, caller=caller)

def context_from_path(path, caller='', errors='strict'):
	entity, step, tasks = _extract_from_path(path=path, errors=errors,
	                                         tasks=True, caller=caller)

	if not entity:
		return None

	if not tasks:
		tasks = [None]

	context = Context(entity, project=entity['project'],
	                  task=tasks[0], version=None, step=step,
	                  path=path)
	return context

def _test():

	project_context = Context(['Project', 'elias', 1001])

	context = Context(['Asset', u'storeblink', 6632],
	                  ['Project', u'elias', 1001],
	                  step='look',
	                  path='N:/elias/asset/char/storeblink/look/dev/big_blinky_look.ma')
	context2 = eval(("Context(['Asset', 'storeblink', 6632], ['Project', 'elias', 1001],"
	                 "[], [], 'look', 'N:/elias/asset/char/storeblink/look/dev/big_blinky_look.ma')"))
	context3 = eval(str(context))
	assert context.__repr__() == context2.__repr__()
	context3

	context.to_entity('Asset')
	context.to_entity('all')
	paths = context.paths

	get_context(['Asset', u'storeblink', 6632],
	            ['Project', u'elias', 1001])


	context1 = get_context(['Asset', u'storeblink', 6632],
	                       ['Project', u'elias', 1001])
	context2 = get_context({'entity_type': 'Asset',
	                        'code': 'storeblink',
	                        'id': 6632})
	context3 = get_context('Asset', 6632)
	context4 = get_context(['Asset', 6632])
	context5 = get_context({'type': 'Asset',
	                        'projectname': 'elias',
	                        'code': 'storeblink'})


	for c in (context,context2,context3,context4,context5):
		assert c.entity['id'] == 6632
		assert c.project['id'] == 1001
		assert c.entity_type == 'Asset'

	path_context1 = context_from_path(r'N:\sabeltann\footage\q005.0\anim\q005.0_anim.ma')
	assert path_context1 == Context(['Sequence', u'q005.0', 3226],
	                                ['Project', u'sabeltann', 1003],
	                                path = 'N:/sabeltann/footage/q005.0/anim/q005.0_anim.ma')

	path_context2 = context_from_path(r'N:\sabeltann\asset\char\baltazar\rig\baltazar_layout_rig.mb')
	assert path_context2 == Context(['Asset', u'baltazar', 8204],
	                                ['Project', u'sabeltann', 1003],
	                                task = ['Task', u'baltazar_rig', 106870, u'rig'],
	                                path = 'N:/sabeltann/asset/char/baltazar/rig/baltazar_layout_rig.mb')

	path_context3 = context_from_path(r'N:\sabeltann\footage\q005.0\anim\q005.0_anim.ma')
	assert path_context3 == Context(['Sequence', u'q005.0', 3226],
	                                ['Project', u'sabeltann', 1003],
	                                path = 'N:/sabeltann/footage/q005.0/anim/q005.0_anim.ma')
	context_from_path

if __name__=='__main__':
	_test()