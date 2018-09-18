import qshot
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.widgets.lineEdit import ClearableLineEdit
from qshot.gui.widgets.projectmenu import ProjectMenuButton2
from qshot.entities.shot.page.shot_toolbar import *
import qshot.qgrid2.menus as qgrid_menus
import qshot.qgrid2.toolbar as qgrid_toolbar
import qshot.icons2 as qicons
from qshot.entities.columnschema.page.__init__ import _SHOW_ALL_PROJECTS_HACK

_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'ColumnSchema'
	filters_changed = QtCore.Signal(dict)
	_searchColumns = ['code', 'name', 'link_type', 'datatype',
	                  'description', 'category', 'projectname']

	__debug = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items(self):
		lay = self.mainLayout

		#self._add_create_button(force=True, label='Add Property')
		self.addColumnButton = qtw.PushButton(self,
		                                      objectName = self.objectName()+'/createButton',
		                                      text = 'Add Column',
		                                      icon = qicons.actions.new.getQIcon(),
		                                      clicked = self.showAddColumnDialog,
		                                      parentLayout = lay)

		self.add_spacer(20,1,False)

		lay.addWidget(QtGui.QLabel('  Project: '))
		self.projectButton = ProjectMenuButton2(self,
		                                        insertFirst=[_SHOW_ALL_PROJECTS_HACK])
		self.projectButton.setProject(_SHOW_ALL_PROJECTS_HACK)
		self.projectButton.changed.connect(self._emitChanged)
		self.mainLayout.addWidget(self.projectButton)

		lay.addWidget(QtGui.QLabel('   Search: '))

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('')
		self.searchLine.setMaximumWidth(220)
		self.searchLine.enterKeyPressed.connect(self._emitChanged)
		lay.addWidget(self.searchLine)

		lay.addWidget(QtGui.QLabel('  '))

		self.searchColumnsCombo = QtGui.QComboBox()
		self.searchColumnsCombo.setToolTip('Select which columns to search in')
		self.searchColumnsCombo.setStatusTip('Select which columns to search in')
		for x in ['All'] + self._searchColumns:
			self.searchColumnsCombo.addItem(x)
		lay.addWidget(self.searchColumnsCombo)
		self.searchColumnsCombo.currentIndexChanged.connect(self._emitChanged)

	def add_last(self):
		pass

	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		from qshot.lib.debug import build_reload_button
		butt = build_reload_button(self)
		self.addWidget(butt)

	def getCondition(self, *x):
		project = self.projectButton.project()
		if project['code']=='All':
			filters = [['project_id', 'is_not', -1]]
		else:
			filters = [['project_id', 'is', project['id']]]
		cond = {
		    'conditions': filters,
		    'operator': 'all',
		    'hello': 1233023
		}

		text = self.searchLine.text()
		if text:
			column = self.searchColumnsCombo.currentText().lower()
			if column == 'all':
				filters = [[x, 'is', text]
				           for x in self._searchColumns]
				cond['conditions'].append({'conditions': filters,
				                           'operator': 'any',
				                           'hello': 3029201})
			else:
				cond['conditions'].append([column, 'contains', text])
		return cond

	def _emitChanged(self, *x):
		cond = self.getCondition()
		self.filters_changed.emit(cond)

	def showAddColumnDialog(self):
		import qshot.gui.create_entities as cr
		project = self.projectButton.project()
		if project['code']=='All':
			from qshot.config import default_projects
			project = default_projects['default']

		self.dialog = cr.DialogWrapper(self, self.app18, 'ColumnSchema',
		                               project=project,
		                               showRestartMessage = False,
		                               entityData={'link_type': 'Shot'})
		self.dialog._window.after_save.connect(lambda *x: self.signal_reload_grid.emit())
		self.dialog.show()