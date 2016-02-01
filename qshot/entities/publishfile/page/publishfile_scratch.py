from qshot.sql.model import Asset, ProjectFile



def load(parent_entity, load_all=False, loadWhat='latest_workFiles'):
	from qshot.sql.model import Asset, ProjectFile
	def get_latest_files(files):
		filedict = {}
		for f in files:
			filedict.setdefault(f['name'], [])
			filedict[f['name']].append(f)
		files = [x[-1] for x in filedict.values()]
		return files

	asset = Asset.find(Asset.id==parent_entity['id'])[0]

	all_files = [x.__dict__ for x in asset.project_files]
	all_files = sorted(all_files, key=lambda x: x['name'])
	[x.__setitem__('entity_type', 'ProjectFile') for x in all_files]

	files_by_category = {}
	for f in all_files:
		files_by_category.setdefault(f['category'], [])
		files_by_category[f['category']].append(f)

	if loadWhat in  'all_workFiles':
		files = [f for f in files_by_category['workfile']]
	elif loadWhat == 'latest_workFiles':
		files = get_latest_files(files_by_category['workfile'])
	return files