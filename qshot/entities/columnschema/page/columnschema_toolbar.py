import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
from qshot.gui.widgets.projectmenu import ProjectMenuButton2
import qshot.qgrid.menus as qgrid_menus
import qshot.icons2 as qicons
from qshot.entities.columnschema.page.__init__ import _SHOW_ALL_PROJECTS_HACK
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qsix import unicode


class ToolBar(ToolBar):
	page_type = 'ColumnSchema'
	filters_changed = QtCore.Signal(dict)
	_searchColumns = ['code', 'name', 'link_type', 'datatype',
	                  'description', 'category', 'projectname',
					  'list_values']

	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		lay = self.mainLayout

		#self._add_create_button(force=True, label='Add Property')
		self.addColumnButton = qtw.PushButton(self,
		                                      objectName = self.objectName()+'/createButton',
		                                      text = 'Add Column',
		                                      icon = qicons.actions.new.getQIcon(),
		                                      clicked = lambda *x: self.showAddColumnDialog(),
		                                      parentLayout = lay)

		self.add_spacer(20,1,False)
		lay.addWidget(QtGui.QLabel('       Search:   '))

		self.searchColumnsCombo = qtw.Combo(self,
											tip = 'Select which columns to search in',
											items = ['All columns'] + self._searchColumns,
											parentLayout = lay,
											currentIndexChanged = self._emitChanged)
		self.add_spacer(20,1,False)

		self.searchLine = FunkyLineEdit(self,
										delay = 0.1,
										placeholderText = 'Search text',
										maximumWidth = 220,
										funkyTextEditDone = self._emitChanged,
										parentLayout = lay)

		lay.addWidget(QtGui.QLabel('  Project: '))
		self.projectButton = ProjectMenuButton2(self,
		                                        insertFirst=[_SHOW_ALL_PROJECTS_HACK])
		self.projectButton.setProject(_SHOW_ALL_PROJECTS_HACK)
		self.projectButton.changed.connect(self._emitChanged)
		self.mainLayout.addWidget(self.projectButton)

		lay.addWidget(QtGui.QLabel('  Link Type: '))
		self.linkType = qtw.Combo(self,
								  items = [''] + qshot.sql.model._HAS_CUSTOM_COLUMNS,
								  currentIndexChanged = self._emitChanged,
								  parentLayout = self.mainLayout)


		lay.addWidget(QtGui.QLabel('  '))

	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		from qshot.lib.qdebug.widgets import makeReloadButton
		makeReloadButton(self, self)

	def getCondition(self, *x):
		project = self.projectButton.project()
		linkType = self.linkType.currentText()
		filters = []
		if linkType:
			filters.append(['link_type', 'is', linkType])

		if linkType != 'Project' and project['code']!='All':
			filters.append(['project_id', 'is', project['id']])

		cond = {
		    'conditions': filters,
		    'operator': 'all',
		    'hello': 1233023
		}
		text = self.searchLine.text()
		if text:
			column = self.searchColumnsCombo.currentText()
			if column == 'All columns':
				filters = [[x, 'contains', text] for x in self._searchColumns]
				cond['conditions'].append({'conditions': filters,
				                           'operator': 'any',
				                           'hello': 3029201})
			else:
				cond['conditions'].append([column, 'contains', text])
		return cond

	def _emitChanged(self, *x):
		cond = self.getCondition()
		self._log.debug(unicode(cond))
		self.filters_changed.emit(cond)

	def showAddColumnDialog(self):
		import qshot.gui.create_entities as cr
		project = self.projectButton.project()
		if project['code']=='All':
			from qshot.config import default_projects
			project = default_projects['default']

		self.dialog = cr.DialogWrapper(self, self.app18, 'ColumnSchema',
		                               project=project,
		                               entityData={'link_type': 'Shot'})
		self.dialog._window.after_save.connect(lambda *x: self.signal_reload_grid.emit())
		self.dialog.show()