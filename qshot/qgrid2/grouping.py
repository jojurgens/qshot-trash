"""
The QGrid grouping system is a disgustig mess, but we are leaving it
untouched for a while, until we're 100% certain it's completely stable (it
used to crash a lot up until July 2021). Once we feel it's safe, we'll
refactor this whole thing big time"""

from __future__ import print_function, absolute_import

__all__ = ['Grouping2018']

from warnings import warn
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qtwidgets2 as qtw2
from qshot import loggers
from . import menus as qgrid_menus
from . config import CRASHY
LOG = loggers.getLogger(__name__)


class Grouping2018(object):
	#sig_changeGrouping = QtCore.Signal(object)
	def __init__(self, grid):
		self._grid = grid
		self._savedSettings = grid.savedSettings
		self.autoCollapseGroups = None

		self.groupConf18 = self._validateAndClean(self._savedSettings.grouping2018)

		self._dialog = None
		from . import Controller
		isinstance(grid, Controller)

	def setGrouping2018(self, groupConf18, caller=''):
		LOG.info(str(groupConf18))
		# FIXME: Seems this is getting called more than once during startup
		if groupConf18 == [{'column': u'false', 'groupSort': [], 'rowSort': []}]:
			# some bug with preference saving
			qshot.RAISE_HELL('Saved grouping has wrongness in it')
			return

		if caller not in ('gridView.signal','toolbar.menu.sig_setGrouping',
		                  'setTaskGrouping', '_onDisplayDataBuilt'):
			LOG.warn('_setgroupConf18 - Unknown calller %s' % caller)

		if groupConf18 in (None, False, '', [],{},[{}],'turnOffMotherFucker'):
			raise qshot.exc.ArgumentError('group what?')
			return

		groupConf18 = self._validateAndClean(groupConf18)
		self.groupConf18 = groupConf18
		self._doSetGrouping(groupConf18)
		self._grid.signal_groupingChanged.emit(groupConf18)

		# Don't remember what this is:
		##if not settings.get('task_status_changed_columns'):
		##	if 'task' in self._grid.objectName2018.lower():
		##		for k in ('status_changed','status_changed_by'):
		##			for settingkey in ('columnOrder','columnsHidden'):
		##				if settingkey in settings:
		##					if settings[settingkey] and k in settings[settingkey]:
		##						settings[settingkey].pop(settings[settingkey].index(k))
		##	settings['columnsVisible'].extend(['status_changed','status_changed_by'])

		# Deal with task columns and so on
		##if colName not in self._grid.COLUMNS:
		##	if colName.startswith('task:') and '/' in colName:
		##		if colName.split('/')[0] not in self._grid.COLUMNS:
		##			warn("Trying to group by none existing key: '%s'" % groupConf18[0]['column'])
		##			groupConf18 = None
		##			self.groupConf18 = groupConf18
		##		else:
		##			self.groupConf18 = groupConf18
		##	else:
		##		# Stupid bugfix which should be fixed upstairs:
		##		# Group column does not exist. This usually happens when a column has
		##		# been removed from the columnCOnfig, but it is specified as group column
		##		# in saved settings. Just cancel grouping and move on.
		##		warn("Trying to group by none existing key: '%s'" % groupConf18[0]['column'])
		##		groupConf18 = None
		##		self.groupConf18 = groupConf18
		##else:
		##	self.groupConf18 = groupConf18
		##return self.groupConf18


	#def _validateGroupingConfig(self, grouping):
	#	grouping = 'ShittBall'
	#	if (grouping and isinstance(grouping, basestring)):
	#		# Convert old pref from previous Qshot version
	#		grouping = [{'column': grouping, 'groupSort': [],
	#		             'rowSort': [], 'collapse': False}]
	#	grouping2 = []
	#	return grouping2

	def _validateAndClean(self, groupConf18):
		LOG.nag(str(groupConf18))
		if not groupConf18:
			return []

		if isinstance(groupConf18, dict):
			groupConf18 = [groupConf18]

		if isinstance(groupConf18, basestring):
			groupConf18 = [{'column': groupConf18,
			                'groupSort': [], 'rowSort': [],
			                'collapse': False}]

		confClean1 = []
		if isinstance(groupConf18, (list, tuple)):
			for c in groupConf18:
				if isinstance(c, basestring):
					confClean1.append({'column': c, 'groupSort': [],
				                       'rowSort': [], 'collapse': False})
				elif isinstance(c, dict):
					assert 'column' in c, KeyError(c)
					# temp bug fix 2018-04-02
					if isinstance(c['column'], dict):
						c['column'] = c['column']['column']
					c.setdefault('groupSort', [])
					c.setdefault('rowSort', [])
					c.setdefault('collapse', False)
					assert len(c) == 4
					confClean1.append(c)
				else:
					raise TypeError('groupConf18 must be list of dicts')
		else:
			raise TypeError('groupConf18 must be list of dicts')

		confClean2 = []
		for entry in confClean1:
			if entry['column'] in self._grid.COLUMNS:
				confClean2.append(entry)

		if len(confClean2)>3:
			# We don't support more than 3 levels of grouping yet
			qshot.RAISE_HELL('Too many grouping levels')
			confClean2 = confClean2[:2]
		return confClean2

	def _doSetGrouping(self, groupConf18):
		LOG.debug(str(groupConf18))
		# This belongs on Controller, but keeping it here for a while
		if self._savedSettings.grouping2018 != groupConf18:
			self._savedSettings.grouping2018 = groupConf18
		#self._grid.load(self._grid.sourceData(), emit_layout_changed=False)

		#if groupConf18 is None:
		#	if CRASHY.setGroupingCrash:
		#		self._grid.MODEL._modelSetGrouping(None)
		#		self._grid.gridView.setGroupingOff(secretArgument=2383823)
		#	self._grid.load(self._grid.sourceData(), emit_layout_changed=False)
		#else:
		#	self._grid.MODEL._modelSetGrouping(groupConf18, caller='')
		#	self._grid.gridView._viewSetGrouping(groupConf18)
		#	if self._savedSettings.autoCollapseGroups:
		#		self._grid.gridView.collapseAll()
        #
		# Reload whole fucker - this needs improvmentazation
		self._grid.load(self._grid.sourceData())

	def clearGrouping(self):
		LOG.debug('Clear grouping: %s' % self.groupConf18)
		self.groupConf18 = None
		self._savedSettings.grouping2018 = None
		#self._doSetGrouping(None)
		# Reload whole fucker - this needs improvivazation
		self._grid.load(self._grid.sourceData())
		self._grid.signal_groupingChanged.emit([])

	def setAutoCollapseGroups(self, state=None):
		"""Sets auto collapse, or toggles existing value if `state` is None"""
		# Cheap fix, should be implemented through signals on the controller/view
		LOG.debug('')
		if state is None:
			state = not self.autoCollapseGroups
		self.autoCollapseGroups = state
		if self.autoCollapseGroups:
			self._grid.VIEW.collapseAll()

	def showAdvancedGroupingDialog(self):
		LOG.debug('Show GroupingDialog')
		self._dialog = GroupingDialog(self._grid.gridView,
		                              self._grid.appGrid, self._grid)
		self._dialog.mainWidget.groupingChanged(self.groupConf18)
		self._dialog.setWindowIcon(qicons.view.grouping.QIcon)
		self._dialog.setWindowTitle('Grouping')
		self._dialog.show()


class GroupingRow(QtGui.QWidget):
	menuChanged = QtCore.Signal(str)
	removeGroup = QtCore.Signal()

	def __init__(self, parent, app, grid):
		super(GroupingRow, self).__init__(parent)
		if app:
			self.app18 = qshot.connect_app2018(self, app)
		else:
			self.app18 = None
		from . controller import Controller
		assert isinstance(grid, Controller)
		self._grid = grid
		self.build()

	def build(self):
		with qtw2.HBoxLayout(self, spacing=1, contentsMargins=(0,0,0,0)) as self.mainLayout:
			self.setLayout(self.mainLayout)
			self.menu = qgrid_menus.GroupingMenu(self, self.app18, self._grid.COLUMNS,
				                            view = self._grid.viewManager.gridView,
			                                columnsOnly = True)
			self.menuButton = qtw2.PushButton(self, fixedSize=(100,25),
				                              menu = self.menu)
			# Sorting buttons
			self.downButton = qtw2.PushButton(self, fixedSize=(20,25),
				                              icon=qicons.arrow.thin_down_8)
			self.upButton = qtw2.PushButton(self, fixedSize=(20,25),
				                            icon=qicons.arrow.thin_up_8)
			self.downButton.hide()
			self.upButton.hide()

			# Clear button
			self.removeButton = qtw2.PushButton(self, fixedSize=(15,25),
			                                    flat=True, icon=qicons.actions.clear_small,
			                                    clicked = lambda: self.removeGroup.emit())
			self.menu.sig_setGrouping.connect(self.menuChanged)
			#    lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))


class GroupingControl(QtGui.QWidget):
	def __init__(self, parent, app, grid, showDebugButtons=False):
		super(GroupingControl, self).__init__(parent)
		#tGui.setObjectName2018(objectName2018)
		if app:
			self.app18 = qshot.connect_app2018(self, app)
		else:
			self.app18 = None
		isinstance(self.app18, qshot.core.Application)
		from . import controller
		self._grid = grid
		isinstance(self._grid, controller.Controller)
		grid.signal_groupingChanged.connect(self.groupingChanged) # lazy bastard
		self.rowWidgets = []
		self.build(showDebugButtons)

	def build(self, showDebugButtons=False):
		with qtw2.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)

			for i in range(3):
				row = GroupingRow(self, self.app18, self._grid)
				row.setFixedHeight(30)
				self.mainLayout.addWidget(row) #
				self.rowWidgets.append(row)

				row.menuChanged.connect(
				    lambda colname, level=i: self.setGrouping(level, colname))
				row.removeGroup.connect(
				    lambda level=i: self.removeGroup(level))

			self.clearButton = qtw2.PushButton(self, 'Clear Grouping',
			                                   clicked = self.clearGrouping,
			                                   parentLayout=self.mainLayout)

			if showDebugButtons:
				from qshot.lib.debug import build_reload_button, build_wing_button
				with qtw2.HBoxLayout() as self.buttonLayout:
					self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
						                                       QtGui.QSizePolicy.Fixed))
					self.setMaximumWidth(190)

					qtw2.PushButton(self, flat = True,
						            fixedSize = (18, 18),
						            icon = qicons.actions.duplicate_window.getQIcon(),
						            clicked = self._startNew)

					if self.app18:
						qtw2.PushButton(self, fixedSize=(20,29), flat = True,
										icon = qicons.actions.save_grey,
										clicked = self.app18.preferences2018.save_preferences)
					qtw2.PushButton(self, fixedSize=(20,29), flat = True,
						            icon = qicons.actions.undo_grey_16,
						            #clicked = self._grid.__restoreDefaults)
					                )
					build_reload_button(self, self.buttonLayout)
					build_wing_button(self, self.buttonLayout)

		self.mainLayout.addItem(
	        QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
	                          QtGui.QSizePolicy.Expanding))

	def setGrouping(self, level, colname):
		LOG.debug('level/colname: %s/%s' % (level, colname))
		self._grid._setMultiGrouping(level, colname)

	def removeGroup(self, level):
		LOG.debug('level: %s' % level)
		# very hacky
		conf = self._grid.grouping2018.groupConf18
		conf.pop(level)
		self._grid.setGroupingNEW(conf)

	def clearGrouping(self):
		LOG.debug('')
		self._grid.grouping2018.clearGrouping()

	def groupingChanged(self, groupConf18):
		LOG.debug(str(groupConf18))
		groupConf18 = groupConf18 or []
		for i, row in enumerate(self.rowWidgets):
			row.menuButton.setEnabled(i <= len(groupConf18))
			row.menuButton.setText('')
			row.downButton.setDisabled(True)
			row.upButton.setDisabled(True)
			row.removeButton.setDisabled(True)
		for i, entry in enumerate(groupConf18):
			row = self.rowWidgets[i]
			#row.menuButton.setDisabled(i+1 > len(groupConf18))
			row.menuButton.setText(entry['column'])
			row.downButton.setDisabled(False)
			row.upButton.setDisabled(False)
			row.removeButton.setDisabled(False)
		if not groupConf18:
			self.rowWidgets[0].menuButton.setEnabled(True)

	def _startNew(self):
		import subprocess
		command = r'%s %s\qgrid\demos\demo_grouping.pyw' % (qshot._PYTHONW, qshot.ROOT)
		print(command)
		subprocess.Popen(command)

class GroupingDialog(QtGui.QDialog):
	def __init__(self, parent, app, grid, showDebugButtons=False):
		super(GroupingDialog, self).__init__(parent)
		self.mainWidget = GroupingControl(self, app, grid.CONTROLLER, showDebugButtons)
		self.setLayout(self.mainWidget.mainLayout)
