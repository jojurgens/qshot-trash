# -*- coding: latin1-*-
import time, os, sys

# http://stackoverflow.com/questions/3398852/using-python-remove-html-tags-formatting-from-a-string
import pprint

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

import qshot
from qshot import __version__
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.icons2 as qicons
import qshot.lib.spyder.icon_manager as ima
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo2015
import qshot.configg.gui as guiconfig
import qshot.config2.color as colorconf
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug as debug
from qshot.entities.task.page.task_columns import TaskStepColumn3
import __init__

if qshot.QGRID1:
	from qshot.qgrid.controller import Controller
else:
	from qshot.qgrid2.controller import Controller

import qshot.programs.msproject as msproject
import config as appconfig

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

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
	_log = _loggers.register_logger(_LOGNAME+'.MsSyncWindow')

	def __init__(self, parent, standalone=True, lazy=False):
		super(MsSyncWindow, self).__init__(parent)
##		self.appx = self.appx = qshot.core.connect_to_app2(self, APPX, 'MsSyncWindow')
##		import app as ms_app
##		isinstance(self.appx, ms_app.MsSyncApp)
		set_windows_app_id('MsProjectSync')
		self.setWindowIcon(qicons.launcher.gantt2.getQIcon())

		self.DICT = self.__dict__
		self.setWindowTitle("%s %s - Qshot %s with Cheese" % (__init__._gui_name,
		                                         __init__.__version__,
		                                         qshot.__detailed_version__))
		self.resize(1200, 900)

	def build(self):
		self._guiStuff = {}
		self.centralwidget = widget = QtGui.QWidget(self)
		self._guiStuff['mainLayout'] = lay = QtGui.QVBoxLayout(widget)
		self.setCentralWidget(widget)

		self._add_grid()
		lay.addWidget(self.grid.gridView)

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		self.toolbar = ToolBar(self)
		self.toolbar.load.connect(lambda: self.load())
		self.toolbar.filterRows.connect(lambda: self.filterRows())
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
				from qshot.gui.pages.entity_page import EntityPage2
				EntityPage2.__init__
				import qshot.gui.main_config as main_config
				self.taskPage = Page(self, self.appx,
					                 project = qshot.config.default_projects['NO_PROJECT'])
				self.taskPage.build()
				self.taskPage.gui.hidePane(sideBarX=True, detailsX=False, editPaneX=True, subTabsX=True)

				tabsRight.addTab(self.taskPage.widget, ' Qshot Task ')
				mainArea.addWidget(tabsRight)

				self.grid.signal_gridSelectionChanged.connect(
				    lambda *x: self.updatePanels(*x))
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

	def updatePanels(self, gridSelectionData=None):
		# todo: This needs to be called when the tabs are made visible
		self._log.debug('')
		if gridSelectionData is not None:
			rows = gridSelectionData['selectedRowsData']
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
			self.taskPage.megaLoadFromPage(filters=filters, load_secret='ajasdjakj')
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

	def refreshPanels(self):
		if appconfig.HISTORY_TAB and self.taskPage.widget.isVisible():
			self.taskPage.reloadGridFromPage()

	def _add_grid(self):
		self.grid = Grid(self, self.appx)

	def columns(self):
		"""
		Get the ms columns that will be displayed. Use gui selection or
		default if nothing selected.
		"""
		#self._log.nag('')
		columns = [x.data for x in self.toolbar.selectColumnCombo.checkedData()]
		if not columns:
			columns = [x for x in appconfig.COLUMNS if x['enabled']]
		return columns


	def getFilters(self):
		project, entity_type = self.toolbar.whatCombo.currentText().split(' ') # not in use
		filters = {
		    'columns': [x['code'] for x in self.columns()],
		    'project': project,
		    'entity_type': entity_type,
		    'searchText': self.toolbar.f_text.text(),
		    'changesOnly': self.toolbar.w_changesOnly.isChecked()}
		return filters

	def filterRows(self):
		filters = self.getFilters()
		columnNames = [x['qs_key'] for x in self.columns()]
		self.grid.load(self.data, columnNames, **filters)

	def load(self, *x):
		self._log.critical('CLEAR_LOG')

		self._log.info('load')
		what = self.toolbar.whatCombo.currentText()
		project, entity_type = what.split(' ') # not in use

		if not what:
			self.grid.clear()
			return

		if qshot.USERNAME=='jo':
			# Call MsGuiApp.load, which again calls MsSyncApp.load
			# Todo: Implement searchText filter so that we can exclude rows
			# while reading Project?
			self.data = self.appx.load(entity_type, project, self.columns(), lazy=True)
		else:
			msg = ''
			try:
				self.data = self.appx.load(entity_type, project, lazy=True)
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
			# def load(self, data, columnNames, searchText, changesOnly, **swallow):
			self.grid.load(self.data,
			               columnNames = [x['qs_key'] for x in self.columns()],
			               searchText = self.toolbar.searchText(),
			               changesOnly = self.toolbar.w_changesOnly.isChecked())

	def keyPressEvent(self, event):
		keyPress = QtCore.QEvent.KeyPress
		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
			self._loadFilteredRows()
		super(MsSyncWindow, self).keyPressEvent(event)

	def _sync_command(self, direction, selectedOnly=False):
		if isinstance(selectedOnly, dict):
			selectedOnly = selectedOnly['selectedOnly'] # hack boooooh
		if selectedOnly:
			changes = self.grid.selectedData()
		else:
			changes = self.grid.selectedData()
		change_columns = sorted(set([x['qs_key'] for x in changes]))

		syncColumns = [x.data for x in self.toolbar.selectColumnCombo.checkedData()]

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
	_log = _loggers.register_logger(_LOGNAME+'.Grid')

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

		for code, name, typ, editable, hidden in [
			('id',                   '',             'int',  False, True),
			('attribute',            '',             'str',  False, True),
			('int1',                 'Unique ID',    'int',  False, True),
			('step',                 '',             'str',  False, False),
			('qshot_task_id',        '',             'int',  False, False),
			('qshot_task_name',      '',             'str',  False, False),
			('qs_key',               '',             'str',  False, False),

			('ms_task_name',         '',             'str',  False, False),
			('ms_key',               '',             'str',  False, False),

			('qs_value_display',     'Qs Value',     'str',  False, False),
			('ms_value_display',     'Ms Value',     'str',  False, False),
			('datatype',             '',             'str',  False, True),
			('change',               '',             'bool', False, False),
			('same',                 '',             'bool', False, False),
			('both_sides_none',      'Both None',    'bool', False, False),
			('messages',             'Messages',     'str',  False, False),
			]:
##			if code=='step':
##				columns.append(TaskStepColumn3(editable=False))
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
			from qshot.qt.color import namedColors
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
		                           name = 'MsSync',
		                           APPX = appx,
		                           columnConfig = columns)

	def load(self, data, columnNames, searchText, changesOnly, **swallow):
		self._log.debug('load %i entries' % len(data))
		assert all([isinstance(x, basestring) for x in columnNames])
		self.data = data
		filtered = []
		for row in self.data:
			if changesOnly and not row.change and not row.error:
				continue
			if row['qs_key'] not in columnNames:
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
		self.updateView(self._displayData)

	def displayData(self, data):
		"""Copy the relevant data into list of new dicts that will be used for display in the grid"""
		displayData = []
		for i, compare in enumerate(data):
			ms_display = compare.resolved_ms.res_display_ms if compare.resolved_ms else ''
			qs_display = compare.resolved_qs.res_display_qs if compare.resolved_qs else ''
			entry = {'id':               i,
			         'attribute':        '',
			         'ms_value_display': ms_display,
			         'qs_value_display': qs_display,
			         'step':             compare.step,
			         'int1':             compare.int1,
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

	def updateView(self, data=None, **kwargs):
		self._log.debug('Update view with %i rows' % len(data))
		Controller.updateView(self, data, **kwargs) # super


import qshot.qt.qtwidgets2 as qtw2
_greenButton = """
    QPushButton {
        padding: 7px;
        font-weight: bold;
        background: #468f46;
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

	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		self._parent = parent
		self._guiStuff = {}
		self.build()

	def build(self):
		layout = QtGui.QHBoxLayout(self)
		self._guiStuff['mainLayout'] = layout

		items = ['kutoppen Asset', 'elias Asset', '', 'knutsen Shot',
                 'knutsen Asset', 'aukrust_maaneferd Asset', 'aukrust_maaneferd Shot']

		with qtw2.Combo(self, items=items,
		                objectName='sdkjskdjskjd',
		                parentLayout=layout,
		                visible=False,
		                tip=_TIPS.setWhatCombo,
		                signals = [['currentIndexChanged', self.load]]) as self.whatCombo:
			self
##		self.whatCombo = QtGui.QComboBox(self)
##		self.whatCombo.addItem('kutoppen Asset')
##		self.whatCombo.addItem('elias Asset')
##		self.whatCombo.addItem('')
##		self.whatCombo.addItem('knutsen Shot')
##		self.whatCombo.addItem('knutsen Asset')
##		self.whatCombo.addItem('aukrust_maaneferd Asset')
##		self.whatCombo.addItem('aukrust_maaneferd Shot')
##		setTip(self.whatCombo, _TIPS.setWhatCombo)
##		#self.whatCombo.hide()

##		layout.addWidget(self.whatCombo)
##		self.whatCombo.currentIndexChanged.connect(self.load)

		with qtw2.PushButton(self, '',
		                     icon = ima.icon('reload'),
		                     flat = True,
		                     tip = _TIPS.reload,
		                     parentLayout = layout,
		                     signals = ['clicked', self.load]) as self.reloadButton:
			self
##		self.reloadButton = qtw.PushButton(self,
##				                           icon = ima.icon('reload'),
##				                           flat = True,
##				                           clicked = self.load,
##				                           fixedSize = None)
##		setTip(self.reloadButton, _TIPS.reload)
##		layout.addWidget(self.reloadButton)

		layout.addWidget(QtGui.QLabel('    Show: '))
		self.selectColumnCombo = checkBoxCombo2015.setup(self, None)
		self.selectColumnCombo.setMinimumWidth(220)
		self.selectColumnCombo.checkStateChanged.connect(self.load)
		layout.addWidget(self.selectColumnCombo)
		setTip(self.selectColumnCombo, _TIPS.selectColumnCombo)

		checkBoxData = []
		for x in appconfig.COLUMNS:
			#x = x.copy()
			#x['checked'] = x.pop('enabled')
			bobby = checkBoxCombo2015.Bobby(x)
			bobby.defaultChecked = x['enabled']
			checkBoxData.append(bobby)
		# what the hell is this
		## self._filterCombo_setData_afterShow = checkBoxData
		self.selectColumnCombo.addItems(checkBoxData)

##		layout.addItem(QtGui.QSpacerItem(10, 1, QtGui.QSizePolicy.Fixed,
##				                         QtGui.QSizePolicy.Minimum))

##		self.f_text = QtGui.QLineEdit()
##		self.f_text.setFixedWidth(150)
##		self.f_text.setPlaceholderText('Filter Visible Rows')
##		self.f_text.setEnabled(False)
##		layout.addWidget(self.f_text)
##
##		self.b_search = QtGui.QPushButton('Filter')
##		self.b_search.setFixedWidth(50)
##		self.b_search.setToolTip('Search task name/values')
##		self.b_search.clicked.connect(self.filterRows)
##		self.b_search.setEnabled(False)
##		layout.addWidget(self.b_search)
##		self.b_search.hide()
##		self.f_text.hide()

		self.w_changesOnly = QtGui.QCheckBox('Changes Only', self)
		self.w_changesOnly.clicked.connect(self.filterRows)
		self.w_changesOnly.setChecked(True)
		layout.addWidget(self.w_changesOnly)

		self._guiStuff['button_qs_to_ms'] = \
		    qtw2.PushButton(self, ' Update Ms Project',
		                    parentLayout = layout,
		                    tip = _TIPS.sync_to_ms,
		                    fixedWidth = 150,
		                    fixedHeight = 40,
		                    styleSheet = _greenButton,
		                    icon = qicons.logos.MicrosoftProject.QIcon,
		                    clicked = lambda: self.signal_command.emit('sync_to_project',
		                                                               {'selectedOnly':False}))

		self._guiStuff['button_ms_to_qs'] = \
		    qtw2.PushButton(' Update Qshot', self,
		                    parentLayout = layout,
		                    tip = _TIPS.sync_to_qs,
		                    fixedWidth = 150,
		                    fixedHeight = 40,
		                    styleSheet = colorconf.BUTTON_CSS['blue'],
		                    icon = qicons.launcher.film_clapper_black.QIcon,
		                    clicked = lambda: self.signal_command.emit('sync_to_qshot',
		                                                               {'selectedOnly':False}))

##		butt1 = QtGui.QPushButton(' Update Ms Project')
##		setTip(butt1, _TIPS.sync_to_ms)
##		butt1.setFixedWidth(150)
##		butt1.setMinimumHeight(40)
##		butt1.setStyleSheet(_greenButton)
##		butt1.setIcon(qicons.logos.MicrosoftProject.QIcon)
##		butt1.clicked.connect(lambda: self.signal_command.emit('sync_to_project',
##				                                               {'selectedOnly':False}))
##		self._guiStuff['button_qs_to_ms'] = butt1


##		butt2 = QtGui.QPushButton(' Update Qshot')
##		setTip(butt2, _TIPS.sync_to_qs)
##		butt2.setFixedWidth(150)
##		butt2.setMinimumHeight(40)
##		butt2.setStyleSheet(colorconf.BUTTON_CSS['blue'])
##		butt2.setIcon(qicons.launcher.film_clapper_black.QIcon)
##		butt2.clicked.connect(lambda: self.signal_command.emit('sync_to_qshot',
##				                                               {'selectedOnly':False}))
##		#butt2.setEnabled(False)
##		self._guiStuff['button_ms_to_qs'] = butt2

		#self._guiStuff['buttonLayout'] = layout = QtGui.QHBoxLayout()
		layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                         QtGui.QSizePolicy.Minimum))

		self._debugButtons = {'log': debug.build_debug_button('log', self, layout)}
		if qshot.DEV:
			self._debugButtons.update({
			    'wing':   debug.build_debug_button('wing', self, layout),
			    'reload': debug.build_debug_button('reload', self, layout),
			    })


		layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                         QtGui.QSizePolicy.Minimum))
		self._directionButtons(layout)

##		layout.addWidget(butt1)
##		layout.addWidget(butt2)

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

			self.directionRadio1.clicked.connect(self.setDirection)
			self.directionRadio2.clicked.connect(self.setDirection)
			layout.addWidget(self.directionRadio1)
			layout.addWidget(self.directionRadio2)

	def direction(self):
		if self.directionRadio1.isChecked():
			return 'ms'
		else:
			return 'qs'

	def setDirection(self, blockSignals=False):
		direction = self.direction()
		self._guiStuff['button_qs_to_ms'].setVisible(direction=='ms')
		self._guiStuff['button_ms_to_qs'].setVisible(direction=='qs')
		if not blockSignals:
			self.load.emit()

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
	reload       = 'Reload data from MsProject'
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