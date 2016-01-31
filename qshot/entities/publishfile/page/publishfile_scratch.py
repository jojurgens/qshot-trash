from qshot.sql.model import Asset, ProjectFile

def load(parent_entity, load_all=False):
	from qshot.sql.model import Asset, ProjectFile
	# qucikfix with SqlAlchemy
	#pfiles =  ProjectFile.find(
	#    ProjectFile.assets.any(Asset.id==parentEntity['id']),
	#    ProjectFile.assets.any(Asset.type=='kuk')
	#)
	# cheap hack 2016-01-31
	asset = Asset.find(Asset.id==parent_entity['id'])[0]
	files = [x.__dict__
             for x in asset.project_files if x.category=='workfile']
	files = [x.__dict__
             for x in asset.project_files]
	[x.__setitem__('entity_type', 'ProjectFile') for x in files]
	return files