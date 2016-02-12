import qshot
from qshot.sql.model import Asset, ProjectFile
import qshot.icons2 as qicons
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc



def load(parent_entity, loadWhat='latest_workFiles'):
	import qshot.api as api
	from qshot.sql.model import ProjectFile as Prf
	if isinstance(parent_entity, basestring):
		return [] # should return files for all assets of type
	if not parent_entity:
		return []

	query = Prf.query()\
	    .filter(Prf.assets.any(id=parent_entity['id']))

	if 'workfiles' in loadWhat:
		query = query.filter(Prf.category=='workfile')
	elif loadWhat=='public':
		query = query.filter(Prf.category=='public')

	#api.print_query(query)
	all_files = api.ConnectionWrapper().execute(query)
	if not all_files:
		return []

	def get_latest_files(files):
		filedict = {}
		for f in files:
			key = f['name'].split('-v')[0]
			filedict.setdefault(key, [])
			filedict[key].append(f)
		ffiles = [x[-1] for x in filedict.values()]
		return ffiles

	[x.__setitem__('entity_type', 'ProjectFile') for x in all_files]

	files_by_category = {}
	for f in all_files:
		files_by_category.setdefault(f['category'], [])
		files_by_category[f['category']].append(f)

	if loadWhat ==  'all_workFiles':
		files = [f for f in files_by_category['workfile']]
	elif loadWhat == 'latest_workfiles':
		files = get_latest_files(files_by_category['workfile'])
	else:
		files = all_files
	return files



def summaryCell_setCelldata(self):
	data = self._rowSourceData.copy()
	if 'step' in data:
		data['step_icon'] = ""#qicons.getStepIcon(data['step'], html=False)
	else:
		data['step_icon'] = ''
	data['icon_ip'] = qicons.getStatusIcon('ip')

	data['file_icon']= '<img src=":/filetypes/document">'
	for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
		if isinstance(ext, str):
			if data['code'].lower().endswith(ext):
				data['file_icon']= '<img src=":/filetypes/%s">' % ext
		elif data['code'].lower().endswith(ext[0]):
			data['file_icon']= '<img src=":/filetypes/%s">' % ext[1]

	try:
		if data.get('version'):
			data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
		else:
			data['version'] = ''

		text = '{step_icon} <font color=lightblue><b>{name}</b></font> {version} - {icon_ip}'.format(**data)

		text += ('<br><b>Raymond</b>, 2016-02-01 17:46:28 (2 days ago)<br>'
		         '<img src=":/icons/transparent" width=1000 height=5>'
		         '{file_icon} <font color=#B4B4B4>{code}</font><br>').format(**data)
		self.value = self.value_display = text
	except Exception as err:
		self.value = self.value_display = repr(err)
	return self.value_display



def __onFileListDoubleClick(self, view, index):
	from qshot import Path
	item = index.internalPointer()
	data = item.sourceData()
	filepath = Path('S:/pipeline/test_projects/qshot_test_project/'+data['code'])
	if qshot.EXECUTABLE == 'maya':
		import qshot.programs.maya.scene as scene
		scene.openFile(filepath)
	else:
		filepath.selectfile()