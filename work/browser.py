from qshot.api import find, cache
import qshot.sql.model as m
from qshot.sql.schema import SCHEMA

schemas = {'m2o_shot_project':  [SCHEMA['Shot']['project'],
                                 SCHEMA['Project']['shots']],
           'o2m_shot_versions': [SCHEMA['Shot']['versions'],
                                 SCHEMA['Version']['shot']],
           'm2m_shot_assets':   [SCHEMA['Shot']['assets'],
                                 SCHEMA['Asset']['shots']],
           'o2o_shot_audio':    [SCHEMA['Shot']['audio_file'],
                                 SCHEMA['Audiofile']['shot']]}


@property
def _fetch_assets_o2m(self):
	return AssetList(self.entity._fetch_one_to_many('Asset'))
@property
def _fetch_sequences_o2m(self):
	return SequenceList(self.entity._fetch_one_to_many('Sequence'))
@property
def _fetch_shots_o2m(self):
	return SequenceList(self.entity._fetch_one_to_many('Shot'))


@property
def _fetch_assets_m2m(self):
	return AssetList(self.entity._fetch_many_to_many('Asset'))
@property
def _fetch_sequences_m2m(self):
	return SequenceList(self.entity._fetch_many_to_many('Sequence'))
@property
def _fetch_shots_m2m(self):
	return ShotList(self.entity._fetch_many_to_many('Shot'))


class BrowserItem(object):
	def __init__(self, entity):
		self.entity_type = entity
		#self._entity_obj = entity
		self.entity = entity

class ProjectItem(BrowserItem):
	_one_to_many = 12
	assets = _fetch_assets_o2m
	sequences = _fetch_sequences_o2m
	shots = _fetch_shots_o2m

class AssetItem(BrowserItem):
	sequences = _fetch_sequences_m2m
	shots = _fetch_shots_m2m

class SequenceItem(BrowserItem):
	assets = _fetch_assets_m2m
	shots = _fetch_shots_m2m

class ShotItem(BrowserItem):
	sequences = _fetch_sequences_m2m
	shots = _fetch_shots_m2m


BROWSER_ENTITY_TYPES = {'Project': ProjectItem,
                        'Asset': AssetItem,
                        'Sequence': SequenceItem,
                        'Shot': ShotItem}


class BrowserList(object):
	def __init__(self, entitylist):
		if not entitylist:
			return
		self.entity_type = entitylist[0].entity_type
		self.entities = map(BROWSER_ENTITY_TYPES[self.entity_type], entitylist)
		self._entitylist_obj = entitylist
		self._entitylist_by_id = dict((x.entity.id,x) for x in self.entities)
		self._entitylist_by_code = dict((x.entity.code, x) for x in self.entities)

	def get(self, key):
		if isinstance(key, (int,long)):
			return self._entitylist_by_id[key]
		else:
			return self._entitylist_by_code[key]

	def relations(self):
		table = m.TABLES[self.entity_type]
		schema = SCHEMA[self.entity_type]
		relations


class ProjectList(BrowserList):
	pass

class AssetList(BrowserList):
	pass

class SequenceList(BrowserList):
	pass

class ShotList(BrowserList):
	pass



class Browser(object):
	def __init__(self):
		self._cache = {}

	@property
	def projects(self):
		if 'Project' not in self._cache:
			#projects = cache.ProjectCache.get_active_projects()
			projects = find('Project', status='active')
			self._cache['Project'] = ProjectList(projects)
		return self._cache['Project']



if __name__=='__main__':
	brows = Browser()
	projects = brows.projects
	solan3 = projects.get('solan3')
	prj_assets = solan3.assets
	prj_seqs = solan3.sequences
	prj_shots = solan3.sequences

	prj_assets_ludvig = prj_assets.get('Ludvig')
	prj_assets_ludvig_shots = prj_assets_ludvig.shots
	prj_shots


	project_relations = projects.relations()
	asset_relations = prj_assets.relations()
	sequence_relations = prj_seqs.relations()
	shot_relations = prj_shots.relations()
	shot_relations