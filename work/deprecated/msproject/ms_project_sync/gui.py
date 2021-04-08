# -*- coding: latin1-*-
import time, os, sys

# http://stackoverflow.com/questions/3398852/using-python-remove-html-tags-formatting-from-a-string
import pprint

# ------------------------------------------------------------------------------
# set sys.path
import imp
from qshot.qsix import basestring
from qshot.qsix import map2
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import __version__
from qshot.qgrid2 import constants as qgconst
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo2015 # deprecating checkBoxCombo2015
from qshot.qt.color import namedColors
import qshot.qt.style as qtstyle
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
import qshot.lib.debug as debug
from qshot.entities.task.page.task_columns import TaskStepColumn
import __init__
from qshot.qgrid2.controller import Controller

import qshot.programs.msproject as msproject
import config as appconfig
import sync

import qshot.loggers as _loggers
_LOGNAME = _loggers.getLogName(__file__)

COLUMN_MAPPING = dict((x['qs_key'], x) for x in appconfig.COLUMNS)

STANDARD_ERROR_MESSAGE =  ("No changes found..."
                           "\nor MsProject isn't running..."
                           "\nor MsProject is busy doing something..."
                           "\nor the correct document isn't active in MsProject..."
                           "\nor you have a message box in front of the document in MsProject..."
                           "\nor the dog ate your files..." )


class MsSyncWindow(QtGui.QMainWindow):
	_closed = QtCore.Signal()
	sync_to_project = QtCore.Signal(list, object)
	sync_to_qshot = QtCore.Signal(list, object)
	showMessages = True
	_log = _loggers.getLogger(_LOGNAME+'.MsSyncWindow')

	def __init__(self, parent, standalone=True, lazy=False):
		super(MsSyncWindow, self).__init__(parent)
##		self.appx = self.appx = qshot.core.connect_to_app2(self, APPX, 'MsSyncWindow')
##		import app as ms_app
##		isinstance(self.appx, ms_app.MsSyncApp)
		set_windows_app_id('MsProjectSync')
		self.setWindowIcon(qicons.launcher.gantt2.getQIcon())

		self.DICT = self.__dict__
		self.setWindowTitle(u"%s (%s - Qshot %s with Cheese)" % (__init__._gui_name,
		                                                      __init__.__version__,
		                                                      qshot.__version__))
		self.resize(1200, 900)

	def buildMainGui(self):
		self._guiStuff = {}
		self.centralwidget = widget = QtGui.QWidget(self)
		self._guiStuff['mainLayout'] = lay = QtGui.QVBoxLayout(widget)
		self.setCentralWidget(widget)

		self._add_grid()
		lay.addWidget(self.grid.gridView)

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		self.toolbar = ToolBar(self, self.appx)
		self.toolbar.load.connect(self.filterRows) # PySide OK
		self.toolbar.filterRows.connect(self.filterRows) # PySide OK
		self.toolbar.qsToMsButton.clicked.connect(self.filterRows) # PySide OK
		self.toolbar.msToQsButton.clicked.connect(self.filterRows) # PySide OK
		lay.addWidget(self.toolbar)

		# Sync commands emitted from toolbar buttons
		self.toolbar.signal_command.connect(
			lambda *x: self._sync_command(*x))

		# Sync commands emitted from context menu
		self.grid.signal_command_view.connect(
			lambda *x: self._sync_command(*x))

		if appconfig.HISTORY_TAB or appconfig.TASK_TAB:

			mainArea = QtGui.QSplitter(QtCore.Qt.Horizontal)
			mainArea.addWidget(self.grid.gridView)

			tabsRight = QtGui.QTabWidget()
			tabsRight.setTabPosition(QtGui.QTabWidget.East)

			if appconfig.TASK_TAB:
				from qshot.entities.task.page.task_page import Page
				from qshot.gui.pages.entity_page import EntityPage
				EntityPage.__init__
				import qshot.gui.main_config as main_config
				self.taskPage = Page(self, self.appx,
				                     objectName2018='MsSync/TaskTab',
					                 project = qshot.config.default_projects['NO_PROJECT'])
				self.taskPage.buildPage()
				self.taskPage.gui.hidePane(sideBarX=True, detailsX=False, editPaneX=True, subTabsX=True)

				tabsRight.addTab(self.taskPage.widget, ' Qshot Task ')
				mainArea.addWidget(tabsRight)

				self.grid.signal_gridSelectionChanged.connect(
				    lambda *x: self.updatePanels(*x))
				self.grid.signal_afterGridSelectionChanged.connect(
				    lambda *x: self.updatePanels_afterChanged_badaboom(*x))
				mainArea.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
				lay.addWidget(mainArea)
				mainArea.setSizes([800, 400])

			if appconfig.HISTORY_TAB:
				tabHistoryScroll = QtGui.QScrollArea(self)
				tabHistoryScroll.setWidgetResizable(True) # damnit
				tabHistoryScrollWidget = QtGui.QWidget(tabHistoryScroll)
				tabHistoryScroll.setWidget(tabHistoryScrollWidget)

				tabhlay = QtGui.QVBoxLayout(tabHistoryScrollWidget)
				tabHistoryScrollWidget.setLayout(tabhlay)

				from qshot.apps.history import TaskHistory
				self.taskHistory = TaskHistory(self, APPX=self.appx)
##				self.taskHistory.setSizePolicy(QtGui.QSizePolicy.Expanding,
##					                           QtGui.QSizePolicy.Expanding)
				self.taskHistory.setEnableLimitDates(False, blockSignals=True)
				tabhlay.addWidget(self.taskHistory)
				tabsRight.addTab(tabHistoryScroll, ' History ')
		else:
			lay.addWidget(self.grid.gridView)

		import qshot.qt.qthelpers as qth
		qth.addWidgetToolTips(self)

	def updatePanels_afterChanged_badaboom(self, *x):
		# Todo: I don think signal_afterGridSelectionChanged is emitted after
		#       CLEARING selection, whereas signal_gridSelectionChanged is
		pass

	def updatePanels(self, caller='', gridSelectionData=None):
		# todo: This needs to be called when the tabs are made visible
		self._log.debug('')
		if gridSelectionData is not None:
			rows = gridSelectionData[qgconst.SL_ROWDATA]
		else:
			rows = self.grid.selectedData()

		if not rows:
			self.taskPage.clear()
			if self.taskHistory:
				self.taskHistory.grid.clear()
			self._log.debug('Cleared panels')
			return

		if self.taskPage.widget.isVisible():
			ids = [row['qshot_task_id'] for row in rows]
			filters = {'conditions': {'conditions': [['id','is',ids]],
				                      'operator':'all'}}
			self.taskPage.loadManager.gigaLoad(filters=filters)
			self._log.debug('Loaded taskPage')

		elif self.taskHistory and self.taskHistory.isVisible():
			#if not rows:
			#	self.taskHistory.grid.clear()
			#else:
			task = rows[0]['qs_task']
			if task:
				self.taskHistory.load(task.link_type, task.id)
			else:
				self.taskHistory.grid.clear()

##	def refreshPanels(self):
##		if appconfig.HISTORY_TAB and self.taskPage.widget.isVisible():
##			self.taskPage.reloadGridFromPage()

	def _add_grid(self):
		self.grid = Grid(self, self.appx)

	def columns(self):
		"""
		Get the ms columns that will be displayed. Use gui selection or
		default if nothing selected.
		"""
		#self._log.nag('')
		columns = []
		slectedColumns = self.toolbar.selectColumnCombo.checkedData()
		if not slectedColumns:
			slectedColumns = [x for x in appconfig.COLUMNS if x['enabled']]
		for col in slectedColumns:
			if col['code']=='magic':
				columns.extend([x for x in appconfig.COLUMNS if x['config'].get('magic')])
			else:
				columns.append(col['data'])
		return columns


	def getFilters(self):
		project, entity_type = self.toolbar.whatCombo.currentText().split(' ') # not in use
		filters = {
		    'columnNames': [x['code'] for x in self.columns()],
		    'project': project,
		    'entity_type': entity_type,
		    'searchText': self.toolbar.searchText(),
		    'direction': self.toolbar.direction(),
		    'changesOnly': self.toolbar.w_changesOnly.isChecked()}
		return filters

	def filterRows(self):
		self._loadGrid()

	def load(self, *x):
		"""
		Calls app.load in order to fetch all data from Qshot and MSProject,
		then calls grid.load with filters.

		Filtering is done on the data by the grid - we always load all data even
		when filtering is on. Maybe we want to change that in the future.
		"""
		self._log.critical('CLEAR_LOG')

		self._log.info('load')
		what = self.toolbar.whatCombo.currentText()
		project, entity_type = what.split(' ') # not in use
		if not what:
			self.grid.clear()
			return
		columns = self.columns()

		if appconfig.DEBUG:
			# Call MsGuiApp.load, which again calls MsSyncApp.load
			# Todo: Implement searchText filter so that we can exclude rows
			# while reading Project?
			self.data = self.appx.load(entity_type, project, columns, lazy=True)
		else:
			message = ''
			try:
				self.data = self.appx.load(entity_type, project, columns, lazy=True)
			except msproject.ConnectionError as err:
				message = 'Could not connect to Microsoft Project. Are you sure the program is running?'
				return
			except msproject.ActiveDocumentError as err:
				message = ('Could not find any active Project document. Usually, this'
				           ' means that either no document is loaded in Project, or a'
				           ' dialog box is currently open in it.\n\n'
				           'Please make sure that you have loaded am mpp file, and that'
				           ' Project isnt busy doing something else')
			except Exception as err:
				message = STANDARD_ERROR_MESSAGE

			if message:
				debug.show_stacktrace(self, err,  width=500,
				                      message2=message,
				                      raise_exception=False)
				self.clear()
				return

		if not self.data:
			self.grid.clear()
			message = ("No changes found"
			           "\nor the correct document isn't active in MsProject"
			           "\nor all MS tasks are missing Qshot task id"
			           "\nor the dog ate your files...")
			if not self.isVisible():
				self._errorMessage = message
			else:
				QtGui.QMessageBox.information(self.centralwidget, 'Nope, sorry',
				                              message, QtGui.QMessageBox.Ok)
		else:
##			def load(self, data, columnNames, searchText, changesOnly, **swallow):
			self._loadGrid()

	def _loadGrid(self):
		"""
		Loads the grid with current data, without fetching from
		Qshot/MsProject. We probably don't need a separate method for this.
		"""
##		args = dict(columnNames = [x['qs_key'] for x in self.columns()],
##		            searchText = self.toolbar.searchText(),
##		            direction = self.toolbar.direction(),
##		            changesOnly = self.toolbar.w_changesOnly.isChecked())
		filters = self.getFilters()
		self.grid.load(self.data, filters)
		self.grid.VIEW.selectRows(0)

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		#if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
		#	self._loadFilteredRows()
		if event.type() == keyPress and event.key() == Qt.Key_F5:
			self.load()
		super(MsSyncWindow, self).keyPressEvent(event)

	def _sync_command(self, direction, selectedOnly=False):
		if isinstance(selectedOnly, dict):
			selectedOnly = selectedOnly['selectedOnly'] # hack boooooh
		rows = self.grid.selectedData() if selectedOnly else self.grid.sourceData()
##		change_columns = sorted(set([x['qs_key'] for x in rows]))
		changes = [x['_compare'] for x in rows]

		import qshot.qgrid2.data
		assert isinstance(rows[0], qshot.qgrid2.data.RowDataX)
		assert isinstance(changes[0], sync.Compare)

##		syncColumns = [x.data for x in self.toolbar.selectColumnCombo.checkedData()]

		if appconfig.SHOW_QUESTIONS:
			if direction == 'sync_to_project':
				if selectedOnly:
					message = ('This will update the currently open Microsoft Project'
							   ' file with values from Qshot for the selected rows.\n\n')
				else:
					message = ('This will update the currently open Microsoft Project'
							   ' file with values from Qshot for all visible rows.\n\n')
			else:
				if selectedOnly:
					message = ('This will update Qshot with values for the selected'
					           ' rows from the currently open Microsoft Project file.'
					           ' Changes can NOT be undone.\n\n')
				else:
					message = ('This will update Qshot with values from the currently open '
						       'Microsoft Project file. Changes can NOT be undone.\n\n')

##			message += ('The following columns will be updated: %s\n\n'
##			            'Are you sure you want to continue?')

##			if direction == 'sync_to_project':
##				syncable_columns = [x[1] for x in appconfig.SYNCCOLUMNS
##								    if x[0] in ('both','to_ms')]
##			else:
##				syncable_columns = [x[1] for x in appconfig.SYNCCOLUMNS
##								    if x[0] in ('both','to_qs')]
##
##			syncable_columns_in_changelist = [x for x in syncable_columns if x in change_columns]
##			if direction=='sync_to_project':
##				syncable_columns_in_changelist = \
##				    appconfig.map_column_names('sync_to_project', syncable_columns_in_changelist)
##
##			if not syncable_columns_in_changelist:
##				direction = 'Qshot to Project' if direction == 'sync_to_project' else 'Project to Qshot'
##				syncable_column_names = appconfig.map_column_names('sync_to_project', syncable_columns)
##				message = ('No syncable columns selected.\nFor syncing from {0}, these are: {1}'\
##						   .format(direction, ', '.join(syncable_column_names)))
##				self.appx.gui.show_warning(message, title='Nothing to do here')
##				return

		if appconfig.SHOW_QUESTIONS:
##			message = message % ', '.join(syncable_columns_in_changelist)

			reply = QtGui.QMessageBox.question(self, 'You sure about this?', message,
						                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
						                       QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		if direction == 'sync_to_project':
			self.sync_to_project.emit(changes, self._syncCallback)
		else:
			self.sync_to_qshot.emit(changes, self._syncCallback)

	def _syncCallback(self, result, direction=''):
		import qshot.qt.window as qtwin
		result = result.copy()
		message = result.pop('message')
		result_text = u'\n'.join(result.pop('change_entries',[]))
		try:
			result_text += u'\n\n' + pprint.pformat(result)
		except UnicodeEncodeError:
			result_text += '\n\n**Result text left out due to text encoding errors. Nothing to worry about**'

		win = qtwin.MessageDialog(self,
				                  title = 'Qshot Rulez',
				                  message = message,
				                  height = 200,
				                  width = 600,
				                  text = result_text,
				                  showOk = True,
				                  showCancel = False,
				                  offerRestart = False,
				                  showDetails = True)
		win.show()
		win.resize(700, 400)
		if direction=='ms2qs':
			self.updatePanels(gridSelectionData=None)
		else:
			self.appx.reload()

	def show(self):
		super(MsSyncWindow, self).show()
		self.raise_()



class Grid(Controller):
	_log = _loggers.getLogger(_LOGNAME+'.Grid')

	def __init__(self, parent, appx):
		#self.parent = parent

		columns = []
		column_widths = {' ': 0,
				         'attribute': 76,
				         'id': 63,
				         'ms_key': 104,
				         'ms_task_name': 142,
				         'ms_value_display': 113,
				         'ms_value_old_display': 141,
				         'qs_key': 75,
				         'messages': 153,
				         'qs_value_display': 73,
				         'qshot_task_name': 163,
				         'step': 58}

		for code, name, typ, editable, hidden, config in [
			('id',                   '',             'int',  False, True, {}),
			('attribute',            '',             'str',  False, True, {}),
			('int1',                 'Unique ID',    'int',  False, True, {}),
			('step',                 '',             'str',  False, False, {}),
			('qshot_task_id',        'Qs Task id',   'int',  False, True, {}),
			('qshot_task_name',      'Qs Task Name', 'str',  False, False, {}),
			('qs_key',               'Qs Column',    'str',  False, True, {}),

			('columns',             '',              'str',  False, False, {'dataSetter': self._dataSetter_columnNames,
		                                                                    'wordwrap': True, 'html': True,
		                                                                    'width': 100}),
			('values',              '',              'str',  False, False, {'dataSetter': self._dataSetter_value,
		                                                                    'wordwrap': True, 'html': True,
		                                                                    'width': 200}),

			('ms_task_name',         'Ms Task Name', 'str',  False, True, {}),
			('ms_key',               '',             'str',  False, True, {}),

			('qs_value_display',     'Qs Value',     'str',  False, True, {}),
			('ms_value_display',     'Ms Value',     'str',  False, True, {}),
			('datatype',             '',             'str',  False, True, {}),
			('change',               '',             'bool', False, False, {}),
			('same',                 '',             'bool', False, False, {}),
			('both_sides_none',      'Both None',    'bool', False, False, {}),
			('messages',             'Messages',     'str',  False, False, {})
			]:
##			if code=='step':
##				columns.append(TaskStepColumn(editable=False))
##				continue
			if not name:
				name = '' + ' '.join([x.capitalize() for x in code.split('_')])
			columns.append({
				'code': code,
				'nicename': name,
				'name': name,
				'datatype': typ,
				'hidden': hidden,
				'editable': editable,
				'width': column_widths.get(code, 50)
			})
			columns[-1].update(config)

			if code.startswith('qs'):
				columns[-1]['textColor'] = namedColors.sky_blue_light
			elif code == 'ms_value_old':
				columns[-1]['textColor'] = namedColors.lawn_green
			elif code.lower().startswith('ms'):
				columns[-1]['textColor'] = namedColors.viridian_light
			elif code == 'messages':
				columns[-1]['textColor'] = namedColors.slate_grey

		super(Grid, self).__init__(parent,
		                           classes = {
		                               'GridContextMenuX': ViewContextMenu,},
		                           lazy = False,
		                           objectName2018 = 'MsSync/grid-msy',
		                           APPX = appx,
		                           columnConfig = columns,
		                           rowHeight = 35)


	def _dataSetter_columnNames(self, item, rowObject, colConfig, rowData):
		blue = map2(int, [x * 255 for x in namedColors.sky_blue_light])
		green = map2(int, [x * 255 for x in namedColors.lawn_green])
		return {
	        ##w'value':
	        ##w'sort':
	        'display': ('<span style="color:rgb({0},{1},{2})">{x}</span><br>'.format(x=rowData['qs_key'], *blue) + \
		                '<span style="color:rgb({0},{1},{2})">{x}</span><br>'.format(x=rowData['ms_key'], *green))
		}

	def _dataSetter_value(self, item, rowObject, colConfig, rowData):
		blue = map2(int, [x * 255 for x in namedColors.sky_blue_light])
		green = map2(int, [x * 255 for x in namedColors.lawn_green])
		msv = rowData['ms_value_display']
		qsv = rowData['qs_value_display']
		if '(' in msv:
			msv = '{0}<span style="color:grey"> ({1}</span>'.format(*msv.split(' ('))

		if 'RESOLVE ERROR' in qsv:
			qsv = '<font color=red>%s</font>' % qsv
		elif '(' in qsv:
			qsv = '{0}<span style="color:grey"> ({1}</span>'.format(*qsv.split(' ('))
		return {
	        'value': 'tiss',
	        'sort': 'kuk',
		    'display': (u'<span style="color:rgb({0},{1},{2})">{x}</span><br>'.format(x=qsv, *blue) +\
		                u'<span style="color:rgb({0},{1},{2})">{x}</span><br>'.format(x=msv, *green))

		}

	def load(self, data, filters):
		self._log.debug('Update view with %i rows' % len(data))
		filteredRows = []
		for row in data:
			isinstance(row, sync.Compare)
			if filters['changesOnly'] and row.same:
				continue
			colConfig = COLUMN_MAPPING[row.qs_key]
			if (filters['direction']=='to_ms'
			    and colConfig['direction'] not in ('to_ms', 'both')):
				pass
			elif (filters['direction']=='to_qs'
			      and colConfig['direction'] not in ('to_qs', 'both')):
				pass
			else:
				filteredRows.append(row)

		displayData = self.displayData(filteredRows)
		Controller.load(self, displayData)#, **kwargs) # super

	def __load_OLD(self, data, columnNames, searchText, changesOnly, direction, **swallow):
		self._log.debug('load %i entries' % len(data))
		assert all([isinstance(x, basestring) for x in columnNames])
		self.data = data
		filtered = []
		for row in self.data:
			if changesOnly and not row.change and not row.error:
				continue
			if row['qs_key'] not in columnNames:
				continue
			allowed_direction = COLUMN_MAPPING[row['qs_key']]['direction']
			if direction=='to_ms' and allowed_direction not in ('to_ms','both'):
				continue
			if direction=='to_qs' and allowed_direction not in ('to_qs','both'):
				continue

			if searchText:
				from qshot.api.shot import shot_searchstring
				text = expand_shotname(text.replace('*','%'))
				text = text.replace('%','*')
				if not any([fnmatch.fnmatch(str(row[x]), '*'+text.lower()+'*') \
							for x in ('qshot_task_name','ms_value','qs_value')]):
					continue

			filtered.append(row)
		self._log.debug(('Filtered out %i of %i rows - %i remaining'
		                 % (len(data)-len(filtered), len(data), len(filtered))))
		self._displayData = self.displayData(filtered)
		self.load(self._displayData)

	def displayData(self, data):
		"""Copy the relevant data into list of new dicts that will be used for display in the grid"""
		displayData = []
		for i, compare in enumerate(data):
			ms_display = compare.resolved_ms.res_display_ms if compare.resolved_ms else ''
			qs_display = compare.resolved_qs.res_display_qs if compare.resolved_qs else ''
			entry = {'id':               i,
			         'attribute':        '',
			         'hello':            '02i020209',
			         'ms_value_display': ms_display,
			         'qs_value_display': qs_display,
			         'step':             compare.step,
			         #'int1':             compare.int1,
			         'qshot_task_id':    compare.qshot_task_id,
			         'qshot_task_name':  compare.qshot_task_name,
			         'qs_key':           compare.qs_key,
			         'ms_task_name':     compare.ms_task_name,
			         'ms_key':           compare.ms_key,
			         'change':           compare.change,
			         'same':             compare.same,
			         'both_sides_none':  compare.both_sides_none,
			         'messages':         compare.messages,
			         'qs_task':          compare.qs_task,
			         'entity_type':      'MsSync',
			         '_compare':         compare,
			         'datatype':         COLUMN_MAPPING[compare.qs_key]['datatype']
			         }
			displayData.append(entry)
		return displayData

_greenButton = """
    QPushButton {
        padding: 7px;
        font-weight: bold;
        background: #398c39;
        color: #FFF;
        border: solid 1px #20538D;
        border-radius: 4px;
    }
    QPushButton::hover {
        background: orange;
        color: black;
    }
    QPushButton::checked {
        background: #4479BA;
        color: white;
    }"""

class ToolBar(QtGui.QWidget):
	load = QtCore.Signal()
	filterRows = QtCore.Signal()
	signal_command = QtCore.Signal(str, object)

	def __init__(self, parent, app):
		super(ToolBar, self).__init__(parent)
		self._parent = parent
		self.app18 = qshot.connect_app2018(self, app)
		self._guiStuff = {}
		self.build()

	def build(self):
		layout = QtGui.QHBoxLayout(self)
		self.mainLayout = layout

		items = ['kutoppen Asset', 'elias Asset', '', 'knutsen Shot',
                 'knutsen Asset', 'aukrust_maaneferd Asset', 'aukrust_maaneferd Shot']

		self.reloadButton = qtw2.PushButton(self, 'Compare',
		                                    icon = qicons.actions.sync.QIcon,
		                                    flat = True,
		                                    tip = _TIPS.reload,
		                                    parentLayout = layout,
		                                    styleSheet = qtstyle.STYLESHEET.greyButtonStyle(size='medium'),
		                                    clicked = self.load)

		self.whatCombo =  \
		    qtw2.Combo(self, items=items,
		               objectName='sdkjskdjskjd',
		               parentLayout=layout,
		               visible=False,
		               tip=_TIPS.setWhatCombo,
		               currentIndexChanged = self.load)

		layout.addWidget(QtGui.QLabel('    Show: '))
		self.selectColumnCombo = checkBoxCombo2015.setup(self, None) # deprecating checkBoxCombo2015
		self.selectColumnCombo.setMinimumWidth(220)
		self.selectColumnCombo.checkStateChanged.connect(self.load)
		layout.addWidget(self.selectColumnCombo)
		setTip(self.selectColumnCombo, _TIPS.selectColumnCombo)

		checkBoxData = []
		columns = appconfig.COLUMNS[:]
		columns.insert(0, {'code': 'magic',
		                   'config': {},
		                   'datatype': 'floatstr',
		                   'direction': 'to_ms',
		                   'enabled': True,
		                   'ms_key': 'magic',
		                   'name': 'Magic Columns',
		                   'qs_key': 'magic',
		                   'shorttext': 'bid'})
		for x in columns:
			if x['config'].get('gui') is not False and not x['config'].get('magic'):
				# This bastard has been deprecated. Fix later, if ever
				bobby = checkBoxCombo2015.Billy(x) # deprecating checkBoxCombo2015
				bobby.defaultChecked = x['enabled']
				checkBoxData.append(bobby)
		self.selectColumnCombo.addItems(checkBoxData)

		self.w_changesOnly = QtGui.QCheckBox('Changes Only', self)
		self.w_changesOnly.clicked.connect(self.filterRows) # PySide OK
		self.w_changesOnly.setChecked(True)
		layout.addWidget(self.w_changesOnly)

		if appconfig.APP_PREFS:
			self.prefButton = QtGui.QPushButton('Options')
			menu = AppSettingsMenu(self, self.app18)
			self.prefButton.setMenu(menu)
			layout.addWidget(self.prefButton)

##		layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
##				                         QtGui.QSizePolicy.Minimum))

		self._debugButtons = {'log': debug.build_debug_button('log', self, layout)}
		if qshot.DEV:
			self._debugButtons.update({
			    'wing':   debug.build_debug_button('wing', self, layout),
			    'reload': debug.build_debug_button('reload', self, layout),
			    })


		layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                         QtGui.QSizePolicy.Minimum))

		self._directionButtons(layout)

		self.qsToMsButton = \
		    qtw2.PushButton(self, ' Update Ms Project',
		                    parentLayout = layout,
		                    tip = _TIPS.sync_to_ms,
		                    fixedWidth = 150,
		                    fixedHeight = 35,
		                    styleSheet = _greenButton,
		                    icon = qicons.logos.MicrosoftProject.QIcon,
		                    clicked = lambda: self.signal_command.emit('sync_to_project',
		                                                               {'selectedOnly':False}))

		self.msToQsButton = \
		    qtw2.PushButton(' Update Qshot', self,
		                    parentLayout = layout,
		                    tip = _TIPS.sync_to_qs,
		                    fixedWidth = 150,
		                    fixedHeight = 35,
		                    styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
		                    icon = qicons.launcher.film_clapper_black.QIcon,
		                    clicked = lambda: self.signal_command.emit('sync_to_qshot',
		                                                               {'selectedOnly':False}))

		if qshot.database_config.test_db:
			label = QtGui.QLabel('  Using test database')
			label.setStyleSheet('color: orange')
			layout.addWidget(label)

		self.setDirection(blockSignals=True)

	def _directionButtons(self, layout):
			layout.addWidget(QtGui.QLabel('Direction'))
			self.directionRadio1 = QtGui.QRadioButton('To MsProject')
			self.directionRadio1.setChecked(True)
			self.directionRadio2 = QtGui.QRadioButton('To Qshot')

			self.directionRadio1.clicked.connect(lambda: self.setDirection(blockSignals=False)) # PySide OK
			self.directionRadio2.clicked.connect(lambda: self.setDirection(blockSignals=False)) # PySide OK
			layout.addWidget(self.directionRadio1)
			layout.addWidget(self.directionRadio2)

	def direction(self):
		if self.directionRadio1.isChecked():
			return 'to_ms'
		else:
			return 'to_qs'

	def setDirection(self, blockSignals=False):
		direction = self.direction()
		self.qsToMsButton.setVisible(False)
		self.msToQsButton.setVisible(False)
		self.qsToMsButton.setVisible(direction=='to_ms')
		self.msToQsButton.setVisible(direction=='to_qs')
		if not blockSignals:
			self.filterRows.emit()

	def searchText(self):
		if hasattr(self, 'f_text'):
			return self.f_text.text()
		return ''


class _TIPS:
	sync_to_ms   = ("Sync all visible rows <i>from</i> Qshot <i>to</i> Ms Project.\n"
		            "To only sync specific rows, right click them.")
	sync_to_qs   = ("Sync all visible rows <i>from</i> Ms Project <i>to</i> Qshot.\n"
		            "To only sync specific rows, right click them.")
	setWhatCombo = 'This is completely useless. Syncing currently only works with Kutoppen'
	reload       = 'Load data from MsProject and Qshot and find differences'
	selectColumnCombo  = 'Limit which columns are shown. Only selected columns will be synced'


import re
_STRIP_HTML = p = re.compile(r'<.*?>')
def setTip(widget, text):
	widget.setToolTip(text)
	text = _STRIP_HTML.sub('', text)
	widget.setStatusTip(text)



import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	def add_items_first(self):
		self.makeAction('Sync to Project (selected)',# % conf.nicename,
				        lambda *x: self.signal_command.emit('sync_to_project', {'selectedOnly':True}),
				        icon = qicons.logos.MicrosoftProject.QIcon)
		self.makeAction('Sync to Project (all)',# % conf.nicename,
				        lambda *x: self.signal_command.emit('sync_to_project', {'selectedOnly':False}),
				        icon = qicons.logos.MicrosoftProject.QIcon)
		self.addSeparator()
		self.makeAction('Sync to Qshot (selected)',# % conf.nicename,
				        lambda *x: self.signal_command.emit('sync_to_qshot', {'selectedOnly':True}),
				        icon = qicons.film.clapper_blue.QIcon)
		self.makeAction('Sync to Qshot (all)',# % conf.nicename,
				        lambda *x: self.signal_command.emit('sync_to_qshot', {'selectedOnly':False}),
				        icon = qicons.film.clapper_blue.QIcon)

	def add_items_last(self):
		pass



class AppSettingsMenu(QtGui.QMenu):
	_what = 'MsSync'
	settingChanged = QtCore.Signal(dict)

	def __init__(self, parent, app):
		super(AppSettingsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self.app18 = qshot.connect_app2018(self, app)
		self._actions = {}
		self._actionGroups = {}
		self.build()
		if hasattr(self, 'setValue'):
			qshot.RAISE_HELL('setValue method')

	def build(self):
		settings = self.app18.preferences2018
		for entry in self.app18._preference_defaults['_meta']:
			name = entry.get('name', entry['code'].replace('_', ' ').capitalize())
			self.createAction(name, entry['code'])

	def setSettingsValue(self, what, value, blockSignals=False):
		#_LOG.debug("Set %s='%s'" % (what, value))
		settings = self.app18.preferences2018
		settings[what] = value
		if not blockSignals:
			self.updateSettingsMenu()
		self.settingChanged.emit({what: value})

	def showEvent(self, event):
		self.updateSettingsMenu()

	def createAction(self, label, key, callback=None, actionGroup=None,
	                 enabled=True, checkable=True, checked=None,
	                 tooltip='', parent=None):
		parent = parent or self
		assert isinstance(label, basestring)
		assert isinstance(key, str)
		assert actionGroup is None or isinstance(actionGroup, QtGui.QActionGroup)
		assert isinstance(checkable, bool)
		if callback is None:
			callback = lambda x: self.setSettingsValue(key, x)
		else:
			assert(callable(callback))
			assert not isinstance(callback, QtGui.QActionGroup)
		action = qth.makeAction(parent, label, callback,
		                        checkable=checkable, checked=checked,
		                        tooltip=tooltip)
		self._actions[key] = action
		if actionGroup:
			actionGroup.addAction(action)
		#parent.addAction(action)
		action.setEnabled(enabled)
		return action

	def updateSettingsMenu(self):
		settings = self.app18.preferences2018
		for key, action in self._actions.items():
			value = settings.get(key, 2)
			action.setChecked(value)



def launch(show_splashscreen=True):
	# ------------------------------------------------------------------------------
	if __name__=='__main__':
		import os, sys, imp; x = os.path.dirname(__file__)
		while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
		imp.load_module('startup', *imp.find_module('startup', [x])).startup()
		del(x,imp)
	# ------------------------------------------------------------------------------

	from _qshot_bootstrap import _show_splashscreen, _init_qt
	import qshot
	import config as appconfig

	if show_splashscreen:
		qapp, _splashscreen  = _show_splashscreen('schedule.jpg')
	else:
		_splashscreen = None
		qapp = _init_qt()

	import app
	gui = app.show_gui(_splashscreen)
	return app