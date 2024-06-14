import sys
import qshot

from .qsettings import GROUP_NAMES, getQSettings, allKeysValues, LOG
from .json_settings import JsonSettings
from .helpers import _remove_stupid_data

def dump_py2_settings(app_name):
	r"""
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0-QshotWindow.json
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0-OLD_CONFIG.json
	C:\Users\jo\_qshot\settings\qshot3-py2\qshot-3.0.json
	"""
	if 0:
		# C:\Users\jo\_qshot\settings\qshot3-py2\Qshot-qshot-3.0.json
		# C:\Users\jo\_qshot\settings\qshot3-py3\Qshot-qshot-3.0.json
		##    ['heltsuper/Shot-page[0]/SubTabs-bottom-geometry', 'heltsuper/Shot-page[0]/SubTabs-bottom-state',
		##     '.../SubTabs-right-geometry', '.../SubTabs-right-state',
		##
		##     "sabeltann2/Shot-page[0]-mainTabIndex": 1,
		##     "sabeltann2/Shot-page[1]-mainTabIndex": 1,
		##     "sabeltann2/Shot-page[2]-mainTabIndex": 1,
		##     ]
         #
		qshot.__id2__ # = 'qshot-3.0'
		qshot.application.QshotApp._app_id_2018 # = ['Qshot', qshot.__id2__]

		# possibly only used for:
		(qshot.gui.pages.entity_page.EntityPage.saveSettings,
		 qshot.gui.pages.entity_page.EntityPage.restoreSettings)

		qshot.__id2__ # apperantly used for various demosm, and Gallery toolbar
		from qshot.entities.assetfile.page.assetfile_toolbar import ToolBar
		ToolBar.save_settings, ToolBar.saved_settings2
		from qload.gui.sidebar.assetlist import demo #

	assert sys.version_info.major==2
	LOG.info('DUMPING %s py2 SETTINGS' % app_name)

	if sys.version_info.major==3:
		raise Exception('Only use this with Python 2')

	for group, name in GROUP_NAMES[app_name]:
		qsettings = getQSettings(group, name)
		data = allKeysValues(qsettings)

		# Delete some suckers that won't be stored as json
		for k, v in data.items():
			if any(k.endswith(x) for x in (
				'SubTabs-bottom-geometry',
				'SubTabs-bottom-state',
				'SubTabs-right-geometry',
				'SubTabs-right-state'
			)):
				data.pop(k)

		if (group, name) == ('qshot-3.0', 'OLD_CONFIG'):
			_remove_stupid_data(data)

		JsonSettings(group, name)._saveJsonSettings(data, called_by='dump_py2_settings')
	LOG.info('DUMP %s py2 SETTINGS DONE' % app_name)
