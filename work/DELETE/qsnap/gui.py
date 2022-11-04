import json
import datetime
import qshot35
import qshot35.core
from qshot35 import Path
from qshot35.qt import QtGui,QtCore,Qt
import qload.gui.publishevents_panel as publishevents_panel
from qshot35.config import default_projects

def get_snapshots():
	snapdir = Path(r'N:\kutoppen\asset\set\kutoppen\model\dev\_snapshots')
	snapshots = [f for f in snapdir.walk('*.json', dirs=False)]
	snapdir

	DATA = []
	for snap in snapshots:
		data = json.load(snap)
		path = Path(data.get('filepath', data.get('self.filepath','')))

		thumb = {
			'filmstrip': {},
			'thumbnail': {
			    'date': '2017-09-20 13:06:17',
			    'path': data['screengrab_path'],
			    'sizes': [(320, 180)],
			    'source_dimensions': (783, 440),
			    'source_filesize': 211.73}
			     }
		entry = {
			'thumbnail': thumb,
			'updated_at': data['file_modified'],
			'created_at': data['file_modified'],
			'snapshot_file': data['snapshot_dir'],
			'message': data['message'],
			'created_by_str': u'bobby',
			'link_code': u'bernt',
			'path_base': path,
			'audit': None,
			'code': 39,
			u'created_by_id': None,
			'data': None,
			'entity_type': 'PublishEvent',
			'id': 2295L,
			'link_type': u'Asset',
			'master': False,
			'name': u'',
			u'project_id': 999L,
			'projectname': u'kutoppen',
			'public': False,
			'publish': False,
			'release': False,
			'retired': False,
			'snapshot': True,
			'step': u'rig',
			'tagstr': u'',
			u'updated_by_id': None,
			'updated_by_str': u'frode'}
		DATA.append(entry)
	return DATA

def standalone(parent, config_global):
	# Absolutely godawful function to display a basic grid with snapshots.
	# Qshot pages and QGrid have no sensible api at all, so doing this is
	# absurdly clumsy. Will fix it soon, maybe

	class App(qshot35.core.Application):
		__id__ =  qshot35.__id__[0], qshot35.__id__[1]+'-edekodkep0'
		__name__ =  'edekodkep0'
	app = App()

	if not config_global:
		from qshot35.gui.main_config import GuiConfig
		config_global = GuiConfig(parent, app)

	page = publishevents_panel.Page(parent, app,
	                                #app_id = ('qScripts', 'PublishEventPage'),
	                                project = default_projects['no_project'],
	                                projectname = default_projects['no_project']['code'],
	                                config_global = config_global)
	page.buildPage()
	#page.toolBar.view_buttons.hide()
	#page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	#page.toolBar.view_buttons_menuButton.hide()
	#page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	app.window = page.widget
	app.gui.apply_dark_scheme()
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	#page.pageGrid.view3().show()
	page.widget.show()

	DATA = get_snapshots()
	page.pageGrid.LOADER._afterLoad(DATA)
	qapp.exec_()
