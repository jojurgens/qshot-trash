from qshot import NULL

class Context(object):
	def __init__(self,
				 entities          = None,
				 current_entities  = None,
				 project           = None,
				 tasks             = None,
				 current_tasks     = None,
				 variations        = None,
				 current_variations= None,
				 versions          = None,
				 current_version   = None,
				 steps             = None,
				 paths             = None,
				 **swallow):
		self.entities          = entities
		self.current_entities  = current_entities
		self.project           = project
		self.tasks             = tasks
		self.current_tasks     = current_tasks
		self.variations        = variations
		self.current_variations= current_variations
		self.versions          = versions
		self.current_version   = current_version
		self.steps             = steps
		self.paths             = paths
		#self.filepath          = '<filepath>'
		self._compatibility_hackballz()

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setattr__(self, key, value):
		self.__dict__[key] = value

	def update(self,
			   entities          = NULL,
			   current_entities  = NULL,
			   project           = NULL,
			   tasks             = NULL,
			   current_tasks     = NULL,
			   variations        = NULL,
			   current_variations= NULL,
			   versions          = NULL,
			   current_version   = NULL,
			   steps             = NULL,
			   paths             = NULL,):
		loc = locals().copy()
		data = {}
		for k, v in loc.items():
			if k!='self' and v is not NULL:
				data[k] = v
		self.__dict__.update(data)
		##print('update context: %s' % data.keys())

		self._compatibility_hackballz()

	def _compatibility_hackballz(self):
		if self.current_entities:
			self.first_entity = self.current_entities[0]
		else:
			self.first_entity = None
		if self.steps:
			self.first_step = self.steps[0]
		else:
			self.first_step = None

	_context_update = lambda slf, **xx: slf.update(**xx)


	def info(self, html=False):
		return str(self)
	_context_info = lambda slf, **xx: slf.info(**xx)

	def filepath(self, dev=True):
		if dev:
			return self.current_variations[0].dev_path
		else:
			return self.current_variations[0].pub_path

