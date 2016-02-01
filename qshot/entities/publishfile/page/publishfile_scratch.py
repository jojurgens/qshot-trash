from qshot.sql.model import Asset, ProjectFile
import qshot.icons2 as qicons
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc



##def load(parent_entity, load_all=False, loadWhat='latest_workFiles'):
##	from qshot.sql.model import Asset, ProjectFile
##	def get_latest_files(files):
##		filedict = {}
##		for f in files:
##			key = f['name'].split('-v')[0]
##			filedict.setdefault(key, [])
##			filedict[key].append(f)
##		ffiles = [x[-1] for x in filedict.values()]
##		return ffiles
##
##	asset = Asset.find(Asset.id==parent_entity['id'])[0]
##
##	all_files = [x.__dict__ for x in asset.project_files]
##	all_files = sorted(all_files, key=lambda x: x['name'])
##	[x.__setitem__('entity_type', 'ProjectFile') for x in all_files]
##
##	files_by_category = {}
##	for f in all_files:
##		files_by_category.setdefault(f['category'], [])
##		files_by_category[f['category']].append(f)
##
##	if loadWhat ==  'all_workFiles':
##		files = [f for f in files_by_category['workfile']]
##	elif loadWhat == 'latest_workFiles':
##		files = get_latest_files(files_by_category['workfile'])
##	return files


def summaryCell_setCelldata(self):
	data = self._rowSourceData.copy()
	if 'step' in data:
		data['step_icon'] = qicons.getStepIcon(data['step'], html=False)
	else:
		data['step_icon'] = ''

	try:
		if data.get('version'):
			text = '{step_icon} <font color=lightblue><b>{name}</b></font> <font color=grey>(v{version:>03d})</font> - {step}'.format(**data)
		else:
			text = '{step_icon} <font color=lightblue><b>{name}</b></font>  - {step}'.format(**data)
		text += '<br>{code}<br><b>Raymond</b>, 2016-02-01 17:46:28 (2 days ago)'.format(**data)
		self.value = self.value_display = text
	except Exception as err:
		self.value = self.value_display = repr(err)
	return self.value_display