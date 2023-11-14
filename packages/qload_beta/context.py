import qshot
from qshot import NULL
from qshot import api

if qshot.TYPE_CHECKING:
	from .load import AssetVariation, AssetMissingVariation
	from qshot.api import entitylist as ents

class Context(object):
	def __init__(self,
				 entities          = None, # type: List[ents.AssetEntity | dict] | ents.AssetList
				 current_entities  = None, # type: List[ents.AssetEntity | dict] | ents.AssetList
				 project           = None, # type: api.ProjectCache | api.ProjectCache2 | api.entitylist.ProjectEntity| dict
				 tasks             = None, # type: List[ents.TaskEntity | dict] | ents.TaskList
				 current_tasks     = None, # type: ents.TaskEntity | dict
				 variations        = None,
				 current_variations= None,
				 versions          = None,
				 current_version   = None,
				 steps             = None,
				 paths             = None,
				 **swallow):
		if any([
			tasks, current_tasks, variations, current_variations,
			versions, current_version, steps, paths
			]):
			qshot._BREAKPOINT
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
			   entities          = NULL, # type: List[ents.AssetEntity | dict] | ents.AssetList               | NULL  | None
			   current_entities  = NULL, # type: List[ents.AssetEntity | dict] | ents.AssetList               | NULL  | None
			   project           = NULL, # type: api.ProjectCache  | api.ProjectCache2 | api.entitylist.ProjectEntity| dict   | NULL  | None
			   tasks             = NULL, # type: List[ents.TaskEntity | dict]  | ents.TaskList                | NULL  | None
			   current_tasks     = NULL, # type: ents.TaskEntity               | dict                                 | NULL  | None
			   variations        = NULL,
			   current_variations= NULL, # type: list[AssetVariation | AssetMissingVariation] | NULL  | None
			   versions          = NULL,
			   current_version   = NULL,
			   steps             = NULL,
			   paths             = NULL,):
		if any([
			tasks, current_tasks, variations,
			versions, current_version, steps, paths
			]):
			qshot._BREAKPOINT
		loc = locals().copy()
		data = {}
		for k, v in loc.items():
			if k!='self' and v is not NULL:
				data[k] = v
		self.__dict__.update(data)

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

