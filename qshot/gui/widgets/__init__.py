from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot._config as CONFIG

class EntityMenu(QtGui.QMenu):
	signal_entitymenu_changed = QtCore.pyqtSignal(object)

##	def __init__(self, parent):
##		super(EntityMenu, self).__init__(parent)
##		self.setStyleSheet('''QMenu::icon:checked { /* appearance of a 'checked' icon */
##     background: gray;
##     border: 1px inset gray;
##     position: absolute;
##     top: 1px;
##     right: 1px;
##     bottom: 1px;
##     left: 1px;
##	 font-size:32px;
## }''')

	def add_items(self, data, display_key, first_empty, checked=None):
		#self.removeAction

		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.blockSignals(True)
		if first_empty:
			action = qth.makeAction(self, '',
			                        lambda *x: self._on_changed(None))
			action.ENTITY = None

		for entity in data:
			icon = (None, qicons.Icon(entity['icon']).getQIcon())['icon' in entity]
			action = qth.makeAction(self, entity[display_key],
			                        lambda x, e=entity: self._on_changed(e),
			                        icon,
			                        checkable=True)
			action.ENTITY = entity
		self.blockSignals(False)
		self._refresh_check_state(checked)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2882')

	def _refresh_check_state(self, entity):
		if not entity:
			for ac in self.actions():
				ac.setChecked(False)
			return

		for ac in self.actions():
			if not hasattr(ac, 'ENTITY'):
				print 'EntityMenu error: Action has no entity attribute'
				return
			if ac.ENTITY is None:
				continue
##				raise Exception('NOT IMPLEMENTED')
##				if ac.ENTITY is None:
##					ac.setChecked(True)
##				else:
##					ac.setChecked(False)
##				continue
			else:
				ac.setChecked(ac.ENTITY['id'] == entity['id'])


	def _on_changed(self, entity):
		self._refresh_check_state(entity)
		self.signal_entitymenu_changed.emit(entity)



class __ProjectCombo(QtGui.QComboBox):

	projectChanged = QtCore.pyqtSignal(QtCore.QString)

	__logname = 'qgui.widgets.ProjectCombo'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent):
		super(ProjectCombo, self).__init__(parent)
		self.__debug('')
		self.currentIndexChanged.connect(self.onChangeValue)


	def set_project_names(self, projectnames, default_project=''):
		self.projectnames = projectnames[:]
		if self.projectnames[0]:
			self.projectnames = [''] + self.projectnames

		self.setToolTip('Select Project')
		self.setStatusTip('Select Project')

		for prj in [''] + self.projectnames:
			self.addItem(prj)

		if default_project:
			self.setValue(default_project, blockSignals=True)


	def setValue(self, projectname, blockSignals=False):
		self.__debug('')
		self.blockSignals(blockSignals)

		qth.setValue(self, projectname)

##		for i, prj in enumerate(self.projectnames):
##			if prj == projectname:
##				self.setCurrentIndex(i)
##				self.blockSignals(False)
##				return

		#self.setCurrentIndex(0)
		self.blockSignals(False)


	def onChangeValue(self, x):
		project = self.currentText()
		self.__signal('emit projectChanged(%s)' % project)
		self.projectChanged.emit(project)
