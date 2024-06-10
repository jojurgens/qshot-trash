from random import randint
import qshot


class AssetVariant(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(AssetVariant, self).__init__(*args, **kwargs)
		self.is_public = None
		self.is_master = None
		self.is_file = True
		self.is_dir = False
		self.exists = kwargs.get('exists')
		if self.id is None:
			self.id = randint(-9999999999, -1000000000)

	def __repr__(self):
		return '<%s %s>' % (self.__class__.__name__, self.name)


class AssetMissingVariant(AssetVariant):
	def __init__(self, *args, **kwargs):
		super(AssetVariant, self).__init__(*args, **kwargs)


class ProjectData(qshot.sdict):
	"""Minimal representation of a project entity, with only the data that QLoad can't live without"""
	def __init__(self, project):
		self.entity_type = project
		self.id = project['id']
		self.code = project['code']
		self.path_root = project['path_root']
		self.path_template = project['path_template']

	def __repr__(self):
		return '<ProjectData %s/%s (%s)' % (self.code, self.id)


class AssetData(qshot.sdict):
	"""Minimal representation of an asset entity, with only the data that QLoad can't live without"""
	def __init__(self, asset):
		self.code = asset['code']
		self.entity_type = 'Asset'
		self.id = asset['id']
		self.type = asset['type']
		self.project = ProjectData(asset['project'])

	def __repr__(self):
		return '<AssetData %s/%s/%i>' % (self.project.code, self.code, self.id)