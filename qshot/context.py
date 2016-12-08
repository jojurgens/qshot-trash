import time
from qshot import Path

class Context(object):
	def __init__(self, entity, project=None, task=None, 
	             version=None, step='', filepath=''):
		if entity and isinstance(entity, list):
			entity = {'entity_type': entity[0], 'code': entity[1], 'id': entity[2]}
		if project and isinstance(project, list):
			project = {'entity_type': project[0], 'code': project[1], 'id': project[2]}
		if task and isinstance(task, list):
			task = {'entity_type': task[0], 'code': task[1], 'id': task[2], 'step': task[3]}
		if version and isinstance(version, list):
			version = {'entity_type': version[0], 'code': version[1], 'id': version[2]}
##		if not step and task:
##			step = task['step']

		self.entity_type = entity['entity_type']
		self.entity = entity
		self._paths = None

		if project:
			self.project = project
		else:
			self.project = entity['project']

		if 'path_root' in self.project:
			self.project_root = Path(self.project['path_root']).fslash
		else:
			# hm, should we raise, lookup db, use cache?
			self.project_root = None

		self.task = task
		if step:
			try:
				self.step = step['code']
			except:
				self.step = step or ''
		elif task:
			self.step = task['step']
		else:
			self.step = None

		self.version = version
		self.filepath = filepath or ''

		#-----------------------------------------------------------------------
		self._ID = {
		    'project': ['Project', self.project['code'], int(self.project['id'])],
		    'entity':  [self.entity_type, self.entity['code'],
		                int(self.entity['id']) if self.entity['id'] else None]}
		if self.task:
			self._ID['task'] = ['Task', self.task['code'], int(self.task['id']), self.task['step']]
			self._ID['step'] = self.task['step']
		else:
			self._ID.update({'task':[], 'step':''})
		if self.version:
			self._ID['version'] = ['Version', self.version['code'], int(self.version['id'])],
		else:
			self._ID['version'] = []

		#print self.__repr__()

	def __getitem__(self, key):
		return self.__dict__[key]

	def __repr__(self):
		text = ("Context(%s,"
		        "\n        %s,") % (self._ID['entity'], self._ID['project'])
		if self._ID['task']:
			text += "\n        task = %s," % self._ID['task']
		if self._ID['version']:
			text += "\n        version = %s," % self._ID['version']
		text += "\n        path = '%s')" % self.filepath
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
		if self._paths:
			return self._paths
		if self.entity_type=='Asset':
			import qshot.projectpaths.assetpath as asspath
			self._paths = asspath.assetdir(self.project, self.entity, 
			                               self.step, db=True)
	
	def refresh_paths(self):
		self._paths = None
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


	def get_default_paths(self, what='master', steps=None):
		#self._log.debug('')
		if self.entity_type=='Asset':
			import qshot.projectpaths.assetpath as asspth
			paths = asspth.get_all(self.project, self.entity,
			                       flatten=True, qshot_gui_hack=True)
			if what=='master':
				paths = [f for f in paths if f['master']]
			elif what=='public':
				paths = [f for f in paths if f['category'].lower()=='public']

			if steps:
				if isinstance(steps, basestring):
					steps = [steps]
				paths = [f for f in paths if f['step'] in steps]
		else:
			raise NotImplementedError(self.entity_type)
		return paths


def _handle_error(level, message):
	if level=='strict':
		raise ResolveError(message)
	elif level in ('warn','warning'):
		warnings.warn(message)


def _extract_from_path(path, errors='strict', entity=True, step=True, tasks=False, caller=''):
	tm = time.time()
	import qshot.projectpaths.resolve_path2 as resolve
	from qshot.api import find, find_one

	if not resolve.is_asset(path):
		#_handle_error(errors, 'this aint no asset, man')
		if tasks:
			return None, None, None
		else:
			return None, None if step else None

	asset = resolve.asset(path)
	project = resolve.project(path)

	entity = find_one('Asset', projectname=project, code=asset)

	if step or tasks:
		step2 = resolve.asset_step(path, project, errors='warn')

	if step2 and tasks:
		tasks2  = find('Task', asset_id=entity.id, step=step2)

	if tasks:
		##print 'RESOLVED',caller, round(time.time()-tm, 3), step, entity, tasks
		return entity, step2, tasks2
	elif step:
		##print 'RESOLVED',caller, round(time.time()-tm, 3), step, entity
		return entity, step2

	##print 'RESOLVED',caller, round(time.time()-tm, 3), entity
	return entity


def entity_from_path(path, errors='strict', caller=''):
	return _extract_from_path(path, errors, step=False, tasks=False, caller=caller)


def context_from_path(path, caller='', errors='strict'):
	entity, step, tasks = _extract_from_path(path, errors,
	                                         tasks=True, caller=caller)
	if not tasks:
		tasks = [None]
	context = Context(entity, project=entity.project,
	                  task=tasks[0], version=None, step=step,
	                  filepath=path)
	return context



if __name__=='__main__':
	context = Context(['Asset', u'storeblink', 6632],
	                  ['Project', u'elias', 1001],
	                  step='look', 
	                  path='N:/elias/asset/char/storeblink/look/dev/big_blinky_look.ma')
	context2 = eval("Context( ['Asset', u'storeblink', 6632], ['Project', u'elias', 1001], [], [], 'look', 'N:/elias/asset/char/storeblink/look/dev/big_blinky_look.ma')")
	context3 = eval(str(context))
	assert context.__repr__() == context2.__repr__()		
	context3

	context.to_entity('Asset')
	context.to_entity('all')
	paths = context.paths
	coerce