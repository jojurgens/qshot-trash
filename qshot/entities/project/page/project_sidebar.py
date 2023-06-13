# -*- coding: utf-8 -*-


import os, sys
import datetime as dt
# ------------------------------------------------------------------------------
# set sys.path
import imp


x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot.qsix import range2
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot
import qshot.constants as c
from qshot import loggers
import qshot.config.projects as projectconf
import qshot.icons2 as qicons
import qshot.sql.helpers as sqh
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot import loggers

GRID = False


import qshot.icons2 as _qicons
_FOLDER_ICONS = _qicons._ROOT+'/fileicons/folders/'

LOCATION = [
    ('N', _FOLDER_ICONS + 'folder_open.png'),
    ('P', _FOLDER_ICONS + 'folder_open.png'),
    ('Q', _FOLDER_ICONS + 'folder_open.png'),
    ('K', _FOLDER_ICONS + 'folder_open.png'),
    #('Projects with Movies', _FOLDER_ICONS + 'folder_mov.png'),
    #('Root Path Unknown', _FOLDER_ICONS + 'folder_missing.png'),
    #('Online Path Unknown', _FOLDER_ICONS + 'folder_missing.png'),
    #('Movie Path Unknown', _FOLDER_ICONS + 'folder_missing.png'),
    #('Root Path Changed', _FOLDER_ICONS + 'folder_missing.png'),
    #('Offline Path Changed', _FOLDER_ICONS + 'folder_missing.png'),
    #('Online Path Changed', _FOLDER_ICONS + 'folder_missing.png'),
    #('Movie Path Changed', _FOLDER_ICONS + 'folder_mov.png'),
]

class _SideBarGui_hack(sidebar.SideBarGui):
	def _addItems2018(self):
		DADDY = self.DADDY
		ADD = self.accordion_widget.addItem
		confs = lambda data: [(x['code'], x['icon']) for x in data]
		PREFS = DADDY.sideBarPrefs
		boxes = [
			('status',       'Status',    130, 200, confs(projectconf.project_statuses())),
			('project_type', 'Type',      210, 120, confs(projectconf.project_types())),
			('technique',    'Technique', 120, 150, confs(projectconf.techniques())),
			('year',         'Year',      100, 120, [(x, '') for x in projectconf.years()]),
			('location',     'Location',  140, 150, LOCATION)
		]
		cls = sidebar_box2.ListFilterBox
		for code, label, height, maxHeight, values, in boxes:
			box = cls(self, what=code,
			          boxObjectName = DADDY._WIDGETNAMEX+'/bx/'+code,
			          values = values,
			          height = height,
			          setHeightFromItemCount = True,
			          maximumHeight = maxHeight,
			          appPrefsPassToBox=PREFS.get('boxes', {}).get(code, {}))
			collapse = PREFS.get(c.sidebar_boxCollapsed, {}).get(code)
			accordion = ADD(code, label, box, collapse)
			DADDY.boxes[code] = box
			DADDY.accordions[code] = accordion

			accordion.clear_selection.connect(box.listWidget.clearSelection)
			box.signal_box_changed_2015.connect(DADDY._emit_filters_changed)


class SideBar(sidebar.SideBar):
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(Project)')
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar')
	_guiClass = _SideBarGui_hack

	def __init__(self, *args , **kwargs):
		super(SideBar, self).__init__(*args , **kwargs)

	def _boxConfig2018(self):
		return {}

	def _afterSideBarBuild(self):
		from qshot.config.projects import project_departments
		#project_departments()

		departments = [
			{u'label': u'Drift', u'value': 1},
			{u'label': u'Drama', u'value': 2},
			{u'label': u'XTND', u'value': 3},
			{u'label': u'Games', u'value': 4}]


		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(15, 10, 25, 10)
		self.mainLayout.insertLayout(0, lay)

		label = QtGui.QLabel('Department')
		label.setMaximumWidth(80)
		lay.addWidget(label)

		self.departmentCombo = QtGui.QComboBox()
		lay.addWidget(self.departmentCombo)
		self.departmentCombo.addItem('')
		for dept in departments:
			self.departmentCombo.addItem(dept['label'], dept['value'])
		self.departmentCombo.currentIndexChanged.connect(
			lambda *x: self._emit_filters_changed()
		)

	def getSidebarFilters(self, caller='?'):
		self._log.nag('')
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		if self.departmentCombo.currentIndex() > 0:
			department = self.departmentCombo.itemData(self.departmentCombo.currentIndex())
			filters['department'] = department
		for name, box in self.boxes.items():
			selected = [x.text() for x in box.listWidget.selectedItems()]
			if selected:
				filters[name] = selected
		return filters


if __name__ == '__main__':
	import qshot.gui.main_config

	from qshot.core import Application
	appSb2019 = Application(id_2018=[qshot.__id2__,'Demo/ProjectSideBar'])

	config_page={'projectname': 'test',
                 'name':'sidebarDemo',
                 'config_global': qshot.gui.main_config.GuiConfig(None, appSb2019),
                 'page_type':'sidebarDemo',}
	sidebar._demo(SideBar, config_page)
