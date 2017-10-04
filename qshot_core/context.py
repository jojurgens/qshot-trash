class Context(object):
	def __init__(self, entity, project=None, task=None, version=None, step='', filepath=''):
		from qshot import Path

		if entity and isinstance(entity, list):
			entity = {'entity_type': entity[0], 'code': entity[1], 'id': entity[2]}
		if project and isinstance(project, list):
			project = {'entity_type': project[0], 'code': project[1], 'id': project[2]}
		if task and isinstance(task, list):
			task = {'entity_type': task[0], 'code': task[1], 'id': task[2]}
		if version and isinstance(version, list):
			version = {'entity_type': version[0], 'code': version[1], 'id': version[2]}
##		if not step and task:
##			step = task['step']

		self.entity_type = entity['entity_type']
		self.entity = entity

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
			self._ID['task'] = ['Task', self.task['code'], int(self.task['id'])],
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
		text = "Context(%s, %s, %s, %s, '%s', '%s')" \
		    % (self._ID['entity'], self._ID['project'],
		       self._ID['task'], self._ID['version'],
		       self.step, self.filepath)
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
		return text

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
		text = "<b>Project</b>: {0}/{1}".format(self.project['code'],
	                                                self.project['id'])
		if self.entity:
			text += "<br><b>Entity</b>: {0} {1}/{2}".format(self.entity_type,
		                                                self.entity['code'],
		                                                self.entity['id'])
		if self.task:
			text += "<br><b>Task</b>: {0}/{1} ({2}/{3})".format(self.task['code'],
		                                                        self.task['id'],
		                                                        self.task['step'],
		                                                        self.task['status'])
		text += "<br><b>Step</b>: %s" % self.step
		if not html:
			text = text.replace('<br>', ' - ')
			for x in ('<b>','</b>'):
				text = text.replace(x, '')
		return text