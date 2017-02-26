from __future__ import division
import time, sys

# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------


import qshot
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id

if __name__=='__main__':
	qapp = QtGui.QApplication([])

GROUPING = True
SHOW_TEXT = False
QSHOT_3 = qshot.__version__.startswith('3')

import qshot
from qshot import Path
import qshot.icons2 as qicons2
import qshot.qt.qtwidgets as qwidgets
from qshot.lib.edl.timecode import time_pretty
from qshot.qt.window import MainWindow
import qshot.entities.task.page.task_columns as task_columns
import qshot.lib.debug as debug
import qshot.apps.taskstatus.shot_status as shot_status
from qshot.apps.taskstatus.shot_status import _ListOfThings, _DictOfThings
import qshot.apps.taskstatus.config as tsconfig

if QSHOT_3:
	from qshot.qgrid2.controller import Controller
else:
	from qshot.qgrid.controller import Controller


class StatusGrid(Controller):

	def __init__(self, parent, data, entity_type, project_name, app_id):
		self._entity_type = entity_type
		self._projectname = project_name
		self._collapsedGroups = []
		self._expandedGroups = []

		Controller.__init__(
			self, parent,
			name = 'TaskStatus2',
			app_id = app_id,
			columnConfig = self.columns()
		)

	def columns(self):
		if self._entity_type=='Shot':
			columns = [
				##{'name':' ', 'datatype': 'str',   'width':20, 'groupHack': True},
				{'nicename': 'Sort Column', 'code':'code', 'datatype': 'str', 'hidden': True},
				task_columns.TaskStepColumn3(editable=False,  nicename='Step'),
				task_columns.TaskStatusColumn(editable=False, nicename='Status'),
				##{'name': 'Step',   'datatype': 'str', 'width': 120},
				{'nicename': 'Percent\nframes',             'code': 'percent_frames', 'datatype': 'int',  'delegate': 'ProgressBar'},
				{'nicename': 'Done last\nWeek',    'code': 'change_week',    'datatype': 'int',  'delegate': 'ProgressBar'},
				{'nicename': 'Week\n8',                     'code': 'week_8',         'datatype': 'str',  'align': 'right'},
			    {'nicename': 'Week\n7',                     'code': 'week_7',         'datatype': 'str',  'align': 'right'},
			    {'nicename': 'Percent Shots',               'code': 'percent_shots',  'datatype': 'str',  'delegate': 'ProgressBar', 'hidden': True},

				##{'name': 'Bid Days\nBETA',              'code': 'bid_days',       'datatype': 'float'},
				##{'name': 'Days Adjust\nBETA',           'code': 'days_adjust',    'datatype': 'float'},
				##{'name': 'Worked\nBETA',                'code': 'worked',         'datatype': 'float'},
				##{'name': 'Too Much\nBETA',              'code': 'too_much',       'datatype': 'float'},

				{'nicename': 'Shots',                       'code': 'entities',       'datatype': 'int'},
				{'nicename': 'Frames',                                                'datatype': 'int'},
				{'nicename': 'Duration',                                              'datatype': 'str',  'align': 'right'},
				{'nicename': 'Shot Ids',                    'code': 'entity_ids',     'datatype': 'str',  'hidden': True},
				{'nicename': 'Sequences',                                             'datatype': 'str'},
				{'nicename': 'entity_type',                                           'datatype': 'str',  'hidden': True, 'private': True},
				{'nicename': 'id',                                                    'datatype': 'str',  'hidden': True, 'private': True},
				##{'name': 'Sequences','datatype': 'str', 'width': 80}
			]
		else:
			raise NotImplementedError('Asset')
		columnWidths = {'Duration': 59,
		                'Frames': 46,
		                'Sequences': 257,
		                'change_week': 79,
		                'code': 0,
		                'entities': 40,
		                'entity_ids': 0,
		                'entity_type': 0,
		                'id': 0,
		                'percent_frames': 75,
		                'percent_shots': 0,
		                'status': 90,
		                'step': 70,
		                'week_7': 37,
		                'week_8': 36}

		for c in columns:
			if 'code' not in c:
				c['code'] = c['nicename'].replace('\n','')

		return columns

	def load(self, *args, **kwargs):
		if not kwargs.pop('initialLoad', None):
			self.collapsedGroups()
		super(StatusGrid, self).load(*args, **kwargs)
		self.setDefaultGrouping()

	def collapsedGroups(self):
		self._collapsedGroups = []
		self._expandedGroups = []
		indexes = self.MODEL.persistentIndexList()
		for index in self.MODEL.persistentIndexList():
			item = index.internalPointer()
			if item.isGroupingRow:
				text = self.getGroupText(index)

				if self.VIEW.isExpanded(index):
					self._expandedGroups.append(text)
				else:
					self._collapsedGroups.append(text)
		self._expandedGroups = sorted(set(self._expandedGroups))
		self._collapsedGroups = sorted(set(self._collapsedGroups))
		print '_expandedGroups', self._expandedGroups
		print '_collapsedGroups', self._collapsedGroups
		return self._collapsedGroups

	def setDefaultGrouping(self):
		if not self._collapsedGroups:
			self._collapsedGroups = [x for x in self.groups() if x not in ['light','render']]
		self.setGroupingNEW('step', caller='StatusWidget')
		for index in self.VIEW.getIndexes():
			item = index.internalPointer()
			if item.isGroupingRow:
				text = self.getGroupText(index)
				if text in self._collapsedGroups:
					print 'COLLAPSE', text
					self.VIEW.collapse(index)
##			if QSHOT_3:
##				text =
##				if self._collapsedGroups:
##				if '-light' not in item.groupKey and '-render' not in item.groupKey:
##					self.VIEW.collapse(index)
##			else:
##				text = index.internalPointer().itemData[0]['value'].lower()
##				if 'light' not in text and 'render' not in text:
##					self.VIEW.collapse(index)

	def groups(self):
		groups = []
		for index in self.VIEW.getIndexes():
			item = index.internalPointer()
			if item.isGroupingRow:
				groups.append(self.getGroupText(index))
		return groups


	def getGroupText(self, index):
		item = index.internalPointer()
		if not item.isGroupingRow:
			return ''
		if QSHOT_3:
			return item.groupKey
		else:
			text = item.itemData[0]['value'].lower()
			return text.split('>')[1].split('<')[0]


class ToolBar(QtGui.QWidget):
	requestReload = QtCore.Signal()

	class Bobby(object):
		def __init__(self, entity_type, name):
			self.name = name
			self.code = name
			self.icon = [qicons2.shotgun.Asset, qicons2.shotgun.Shot][entity_type=='Shot']
			self.checkable = False

		def __getitem__(self, key):
			return self.__dict__[key]

	def __init__(self, parent, entity_type, projectname):
		super(ToolBar, self).__init__(parent)
		self._entity_type = entity_type
		self._projectname = projectname

		self.toolBarLayout = QtGui.QHBoxLayout()
		self.setLayout(self.toolBarLayout)

		self._buildSnapShotCombo()
		self.toolBarLayout.addLayout(self.snapShotLayout)

		if 1:
			wingButton = debug.build_wing_button(self)
			reloadButton = debug.build_reload_button(self)
			self.toolBarLayout.addWidget(wingButton)
			self.toolBarLayout.addWidget(reloadButton)

		_addSpacer(self.toolBarLayout)
		if entity_type == 'Asset':
			fc_layout = self._build_ignore_combo(True)
			self.toolBarLayout.addLayout(fc_layout)

		fc_layout = self._build_ignore_combo()
		self.toolBarLayout.addLayout(fc_layout)

		reloadGridButton = qwidgets.FlatHoverButt2(self, icon=qicons2.actions.reload.QIcon,
				                                   fixedSize=(20,20),
				                                   clicked=self.requestReload)
		self.toolBarLayout.addWidget(reloadGridButton)


	def _buildSnapShotCombo(self):
		self.snapShotLayout = QtGui.QHBoxLayout(self)
		self.snapShotLabel = QtGui.QLabel("SnapShot:", self)
		self.snapshotCombo = QtGui.QComboBox(self)
		self.snapshotCombo.addItem('')
		weeks = sorted(tsconfig.DATABASE_SNAPSHOTS.keys())
		weeks.reverse()
		for week in weeks:
			self.snapshotCombo.addItem('Week %i - %s' %
			                           (week, tsconfig.DATABASE_SNAPSHOTS[week]))
		self.snapShotLayout.addWidget(self.snapShotLabel)
		self.snapShotLayout.addWidget(self.snapshotCombo)
		self.snapshotCombo.currentIndexChanged.connect(self.setSnapShot)
		return self.snapShotLayout


	def setSnapShot(self, name):
		if isinstance(name, int):
			name = self.snapshotCombo.currentText()
		if name=='':
			self.parent().refresh(snapshot=None)
		else:
			name = name.split(' ')[-1]
			self.parent().refresh(snapshot=name)


	def _build_ignore_combo(self, ignore_asset_types=False):
		import qshot.gui.widgets.statusCombo as combo

		fc_layout = QtGui.QHBoxLayout(self)
		if ignore_asset_types:
			label = QtGui.QLabel("Ignore Types:")
		else:
			if self._entity_type == 'Shot':
				label = QtGui.QLabel("Ignore Seqs:", self)
			else:
				label = QtGui.QLabel("Ignore %ss:"%self._entity_type, self)
		##self.ignore_label.setToolTip(tip)
		fc_layout.addWidget(label)

		ENTITY_TYPE = self._entity_type

		##if self._entity_type == 'Asset':
		entities = shot_status._combo__get_entities(self._entity_type, self._projectname,
				                            ignore_asset_types)
		##	entities = [Bobby(q['code']) for q in entities]
		##else:
		##	entities = shot_status._combo__get_entities(self._projectname, ignore_asset_types)
		if self._entity_type == 'Asset' and ignore_asset_types:
			entities2 = [self.Bobby(self._entity_type, q['type']) for q in entities]
		else:
			entities2 = [self.Bobby(self._entity_type, q['code']) for q in entities]

		combo = combo.IconCheckBoxCombo(self, entities2)

		ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
		if ignore:
			combo.setValues3(ignore, blockSignals=True, setCheckState=True)

		if ignore_asset_types:
			self.ignore_types_combo = combo
		else:
			self.ignore_combo = combo

		combo.view().setMinimumWidth([150,100][self._entity_type=='Shot'])
		fc_layout.addWidget(combo)

		combo.finishedEditing.connect(lambda *x: self.requestReload.emit())
		return fc_layout



class StatusWidget(QtGui.QWidget):
	afterSelectionChanged = QtCore.Signal(str, str, dict) # @2qr2-1

	def __init__(self, parent, entity_type, projectname):
		super(StatusWidget, self).__init__(parent)
		set_windows_app_id('TaskStatus')
		self.setWindowTitle('Task Status')
		self.setWindowIcon(qicons2.view.bar_chart_grey.QIcon)
		self.DICT = self.__dict__

		self._entity_type = entity_type
		self._projectname = projectname
		self._built = False
		self._cachedData = None
		self._reader = Reader(entity_type, projectname)

		self.DICT = self.__dict__

	def showEvent(self, event):
		super(StatusWidget, self).showEvent(event)
		if not self._built:
			self.build()


	def build(self):
		self.parent().setCursor(Qt.BusyCursor)
		ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
		##self.setWindowTitle('Task Status - %s %ss' % (self._projectname.capitalize(), self._entity_type))
		#self.data = self.getData()
		self.setupUi()
		self._built = True
		self.parent().setCursor(Qt.ArrowCursor)


	def getData(self, snapshot='', forceRefresh=False):
		if hasattr(self, '_toolBar'):
			ignore =self._toolBar.ignore_combo.getCheckedData()
		else:
			ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)

		self._sourceData, self._flatData = \
		    self._reader.get_data(snapshot, flatten=True,
		                          forceRefresh=forceRefresh, ignore=ignore)
		self._displayData = self._reader.get_display_data(self._flatData)


	def setupUi(self, *x):
		##self.mainLayout = QtGui.QVBoxLayout(self)
		##self.centralwidget = QtGui.QWidget(self)
		##self.mainLayout
		self.verticalLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self._toolBar = ToolBar(self, self._entity_type, self._projectname)
		self._toolBar.requestReload.connect(lambda: self.refresh(forceRefresh=True))

		self.gridParent = QtGui.QVBoxLayout()
		#self.setCentralWidget(self.centralwidget)

		self._buildGrid()

		label_hbox = QtGui.QHBoxLayout()
		if self._entity_type=='Shot':
			fc_layout = self._build_assume_length(x)
			label_hbox.addLayout(fc_layout)

		self.label_shots = qwidgets.Label(self, objectName='label_shots',
				                          minimumWidth=60,
				                          styleSheet = 'color:lightBlue',
				                          parentLayout = label_hbox,
				                          tooltip='label_shots')
		self.label_shots.setAlignment(QtCore.Qt.AlignRight)

		self.label_frames = qwidgets.Label(self, objectName='label_frames',
				                           parentLayout = label_hbox,
				                           styleSheet = 'color:red',
				                           tooltip='label_frames')
		_addSpacer(label_hbox)


		self.label_totalCount = qwidgets.Label(self, objectName='label_totalCount',
				                               parentLayout = label_hbox,
				                               styleSheet = 'color:yellow',
				                               tooltip='label_totalCount')
		self._update_total_count()

		if SHOW_TEXT:
			button = QtGui.QPushButton('Show Text')
			label_hbox.addWidget(button)
			button.clicked[bool].connect(self.show_text)

		self.verticalLayout.addWidget(self._toolBar)
		self.verticalLayout.addWidget(self.grid.views.gridView)
		self.verticalLayout.addWidget(self.grid.views.boxView)
		self.verticalLayout.addLayout(label_hbox)
		##self.verticalLayout.setContentsMargins(0,0,10,121)
		##self.resize(600, 600)

		self.initSlots()

	def _buildGrid(self):
		self.getData()
		self.grid = StatusGrid(self, self._displayData,
		                       self._entity_type, self._projectname,
				               ('StatusWidget', '%s/%s' % (self._entity_type, self._projectname)))
		self.grid.load(self._displayData, initialLoad=True)


	def _build_assume_length(self, x):
		tip = ('Assume project to be of given length when '
			   'calculating how many percent of work are done. '
			   'Use this when not all shots exist in Qshot yet.')
		fc_layout = QtGui.QHBoxLayout(self)
		self.assume_length_checkBox = QtGui.QCheckBox("Assume length:")
		self.assume_length_checkBox.setToolTip(tip)
		fc_layout.addWidget(self.assume_length_checkBox)

		self.assume_length_spinBox = \
			qwidgets.SpinBox(self, value=75, suffix=' min',
				             maximumWidth=100, disabled=True,
				             toolTip = tip,
				             parentLayout = fc_layout,
				             onChanged = self.refresh)
		self.assume_length_checkBox.clicked[bool].connect(
			lambda x: self.assume_length_spinBox.setEnabled(x))
		self.assume_length_checkBox.clicked[bool].connect(self.refresh)
		self.assume_length_checkBox.setDisabled(True)
		self.assume_length_spinBox.setDisabled(True)
		return fc_layout


	def refresh(self, snapshot='', assume_length=None, forceRefresh=False,):
		self.setCursor(Qt.BusyCursor)

		if self._entity_type=='Shot':
			self.getData(snapshot=snapshot, forceRefresh=forceRefresh)
		else:
			raise NotImplementedError('Asset')
			##ignore_types = [item.code for item in self._toolBar.ignore_types_combo.getCheckedData()]
			##self.data = shot_status.shotcount(self._entity_type, self._projectname,
			##			              ignore=ignore, ignore_types=ignore_types)
		tm = time.time()

		self._update_total_count()
		self.grid.load(self._displayData)

		print 'grid refresh', round(time.time()-tm, 3)
		self.setCursor(Qt.ArrowCursor)


	def _update_total_count(self):
		data = self._sourceData
		if data['total_frames'] not in (None, ''):
			duration = time_pretty(data['total_frames'])
		else:
			duration = '(unknown)'
		data['duration'] = duration

		if self._entity_type=='Shot':
			self.label_totalCount.setText(
				'Total: %(total_entity_count)s shots/%(total_frames)s frames (%(duration)s)'\
				% data)
		else:
			self.label_totalCount.setText(
				'Total: %(total_shotfuckers)s assets' % data)


	if SHOW_TEXT:
		def show_text(self):
			from qshot.qt.window import Dialog
			text = APP.shotcount(self._entity_type, self._projectname)['text']

			win = Dialog(self, title='Updates', text='\n'.join(text),
						 buttons=False,
						 width=500, height=650, font='courier',
						 horizontalLayout=False)
			win.show()
			return win


	def initSlots(self):
		self.grid.VIEW.signal_selectionChanged_DATA.connect(self.selectionChanged)
		self.grid.VIEW.signal_afterSelectionChanged_DATA.connect(self._afterSelectionChanged)


	def selectionChanged(self, view, rows):
		shots, frames, percent = 0,0,0
		for sourcedata in [r.sourcedata for r in rows]:
			if not r.treeItemx.isGroupingRow:
				shots   += sourcedata['entities']
				if self._entity_type=='Shot':
					frames  += sourcedata['Frames']
				#percent += int(sourcedata['Percent'][:-2])

		same_step = all([x.sourcedata['step'] == rows[0].sourcedata['step'] \
				         for x in rows])

		if same_step:
			if self._entity_type=='Shot':
				shots_str = ('%s shots' % str(shots)).rjust(12)
				frames_str = ('%s frames' % str(frames)).rjust(20)
				duration = time_pretty(frames)
				self.label_shots.setText(shots_str+' '+frames_str + '/' + duration)
			else:
				raise NotImplementedError('Asset')
				##self.label_shots.setText(('%s assets' % str(shots)).rjust(12))
		else:
			self.label_shots.setText('')
##		self.label_shots.setText('%s shots, '% (str(shots).rjust(5)))
##		self.label_frames.setText('%s frames'% (str(frames).rjust(5)))

	def _afterSelectionChanged(self, view, rows): # @2qr2-1
		sourcedata = [x.sourcedata for x in rows]
		steps_statuses = {}
		for d in sourcedata:
			steps_statuses.setdefault(d['step'], [])
			steps_statuses[d['step']].append(d['status'])
		self.afterSelectionChanged.emit(self._entity_type, self._projectname, steps_statuses)




def _addSpacer(parent, width=1, height=1, expanding=True):
	sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
	spacer = QtGui.QSpacerItem(width, height, sizePolicy, QtGui.QSizePolicy.Minimum)
	parent.addItem(spacer)
	return spacer



_TABWIDGET_STYLESHIT = """
        QTabWidget::pane { /* The tab widget frame */
            border-top: 1px solid rgb(KAKKA);
            margin: 0px,0px,0px,10px;
            border: 3px;
            border-top: 1px solid rgb(KAKKA);
         }
        QTabBar::tab {
            background: rgb(60,60,60);
            border: 1px solid transparent;
            border-bottom: 0px;
            border-top-left-radius: 5px;
            border-top-right-radius: 5px;
            min-width: 50px;
            font-size: 11px;

            padding: 2px;
            padding-left: 10px;
            padding-right: 10px;
            padding-top: 2px;
            margin-top: 1px;
         }
         QTabBar::tab:hover {background-color: rgb(40,40,40);}
         QTabBar::tab:!selected {color: rgb(TEXT_NOT_SELECTED);}
         QTabBar::tab:selected {
             /*font-weight: bold;*/
             color: orange;
             border-bottom: 2px solid grey;
        }
"""
TABWIDGET_STYLESHIT = _TABWIDGET_STYLESHIT.replace('KAKKA','55,55,55')\
    .replace('TAB_HOVER','155,55,55')\
    .replace('TEXT_NOT_SELECTED','222,222,222')\
    .replace('TEXT_SELECTED', '250,250,250')


class _LazyWidget(QtGui.QFrame):
	def __init__(self, parent, build_method, whatsThisShit='',
		         scrollable=False):#, widget_class_, **build_arguments):
		super(_LazyWidget, self).__init__(parent)
		self._built = False
		self._build_method = build_method
		self._whatsThisShit = whatsThisShit
		self._scrollable = scrollable

	def showEvent(self, event):
		super(_LazyWidget, self).showEvent(event)
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def resizeEvent(self, event):
		super(_LazyWidget, self).resizeEvent(event)
		if self.isVisible() \
		   and not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()

	def build(self):
		SPACE = 0
		tm = time.time()
		if not self._built:
			tm = time.time()
			self.child_widget = self._build_method()
			self._built = True
			layout = QtGui.QVBoxLayout(self)
			self.setLayout(layout)
			self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
			layout.addWidget(self.child_widget)

			print '\n\nBUILT LAZY TAB', self.child_widget.__class__.__name__, round(time.time()-tm, 3)
		return self.child_widget



class StatusWindow(MainWindow):
	afterSelectionChanged = QtCore.pyqtSignal(str, str, dict) # @2qr2-1

	# separate signals emitted by SmScheduleBoard - clean up later
	signal_loadShot = QtCore.Signal(list)   # @2qr2-2
	signal_shotUpdated = QtCore.Signal(dict)# @2qr2-2
	_windowShown = QtCore.Signal()

	def __init__(self, parent, defaultWidth=None, defaultHeight=None):
		self._app_id = qshot.__id__[0], qshot.__id__[1]+'-StatusWindow'
		super(StatusWindow, self).__init__(parent, app_id=self._app_id)
		self.DICT = self.__dict__

		import database_config
		if database_config.mysql_test_database:
			self.setWindowTitle('Schedule/Status - TEST DB')
		else:
			self.setWindowTitle('Schedule/Status')

		self.setWindowIcon(qicons2.launcher.calendar.QIcon)
		if defaultWidth and defaultHeight:
			self.resize(defaultWidth, defaultHeight)
		self._app_id = ('qshot', 'statusWasdinasdow2')
		self._ignoreSavedTabIndex = False
		w = QtGui.QWidget(self)
		self.setCentralWidget(w)
		l = QtGui.QHBoxLayout(w)
		w.setContentsMargins(0,10,0,5) # ltrb
		w.setContentsMargins(0,0,0,0)

		self.tabWidget = QtGui.QTabWidget(self)
		self.tabWidget.setStyleSheet(_TABWIDGET_STYLESHIT)

		l.addWidget(self.tabWidget)
		self.tabs = []


	def addTab(self, entity_type, projectname, label):
		def callback(entity_type, projectname, label):
			if entity_type=='Shot':
				widget = StatusWidget(self.tabWidget, entity_type, projectname)
			else:
				# Use old asset gui for now
				import qshot.apps.task_status
				widget = qshot.apps.task_status.StatusWidget(self, 'Asset', projectname)
			widget.afterSelectionChanged.connect(lambda *x: self.afterSelectionChanged.emit(*x))
			return widget

		build = lambda e=entity_type, p=projectname, l=label: callback(e, p, l)
		tab = _LazyWidget(self.tabWidget, build, label)
		self.tabs.append([label, entity_type, projectname, tab])
		self.tabWidget.addTab(tab, label)


	def addSolanWeeklyOutput(self):
		import qshot.apps.sm_schedule.weekly_output.weekly_output_gui as weekly_output
		self.solanWeekly = weekly_output.WeeklyOutputWidget(self.tabWidget)
		self.tabs.append([' Solan Output ', 'Weekly', 'hakkebakke', self.solanWeekly])
		self.tabWidget.addTab(self.solanWeekly, 'Hakke Output')


	def addScheduleBoard(self):
		def callback():
			self.setCursor(Qt.BusyCursor)
			import qshot.apps.sm_schedule.schedule_board as schedule_board
			window = schedule_board.main(self.tabWidget)
			self.setCursor(Qt.ArrowCursor)
			window.signal_loadShot.connect(lambda *x: self.signal_loadShot.emit(*x))
			window.signal_shotUpdated.connect(lambda *x: self.signal_shotUpdated.emit(*x))
			return window

		lazyWidget = _LazyWidget(self.tabWidget, lambda: callback())
		self.tabs.append([' Solan ScheduleBoard ', 'ScheduleBoard',
				          'hakkebakke', lazyWidget])
		self.tabWidget.addTab(lazyWidget, 'Solan TinyBoard')


	def selectTab(self, entity_type, projectname, force=False):
		for i, (l, e, prj, tab) in enumerate(self.tabs):
			if e==entity_type and prj==projectname:
				self.tabWidget.setCurrentIndex(i)
				if force:
					self._ignoreSavedTabIndex = True
				break

	def settingsWrite(self):
		settings = super(StatusWindow, self).settingsWrite()
		settings.setValue('selectedTab', self.tabWidget.currentIndex())
		return settings


	def restoreSettings(self):
		settings = super(StatusWindow, self).restoreSettings()
		selectedTab = settings.value('selectedTab', None)
		if selectedTab and not self._ignoreSavedTabIndex:
			self.tabWidget.setCurrentIndex(selectedTab)


	def showEvent(self, event):
		self.restoreSettings()
		self._windowShown.emit()
		super(StatusWindow, self).showEvent(event)

	def _buildCurrentTab(self):
		self



class Reader(object):
	def __init__(self, entity_type, projectname):
		self._cachedData = None
		self._entity_type = entity_type
		self._projectname = projectname
		self.options = {
		    'use_current_shitcount': True
		    }

	def get_data(self, snapshot, flatten=True, forceRefresh=False, ignore=None, insert_snapshot_data=True):
		if snapshot:
			from qshot.apps.taskstatus.shot_status import _DictOfThings
			cache = ('N:/elias/.config/database_snapshots'
			         '/taskstatus_qshot4_%s.pcl') % snapshot
			import cPickle
			with open(cache, 'r') as f:
				snapshot = cPickle.load(f)
			if flatten:
				flattened = self.flatten(snapshot)
				return snapshot, flattened
			return snapshot
		else:
			if not self._cachedData or forceRefresh:
				from qshot.apps.taskstatus.shot_status import ShotStatus
				#
				if hasattr(self, '_toolBar'):
					ignore = [item.code for item in ignore]
				else:
					ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
				assume_length = None
				data = shot_status.ShotStatus(self._projectname, ignore=ignore,
					                    assume_length=assume_length)
				self._cachedData = data

				if insert_snapshot_data:
					self._insert_snapshot_data(data)

			self.current_total_frames = self._cachedData['total_frames']
			if flatten:
				flattened = self.flatten(self._cachedData)
				return self._cachedData, flattened
			return self._cachedData


	def flatten(self, sourcedata):
		import qshot.config_tasks as config_tasks
		step_config = config_tasks.STEPS3[self._entity_type]

		statusWeights = tsconfig._get_status_weights(self._entity_type)
		gridData = []
		flattened = []
		#self.total_frames = sourcedata['total_frames']

		stepcodes = [x.code for x in config_tasks.get_steps3('Shot', 'elias')
		             if x.code not in ('animatic','editorial')]

		for stepcode in stepcodes:
			stepdata = sourcedata['tasks_by_step'][stepcode]
			# Use project's task status config to decide what to show - not just
			# those statuses that are set on the tasks. Otherwise, the number
			# of rows will change whenever one switches betweent snapshots, which
			# makes the sourcedata harder to read
			status_config = config_tasks.get_statuses('Task', '',  '')
			statuscodes = [x.code for x in config_tasks.get_statuses('Task', 'elias',  stepcode)]
			statuscodes.extend(['NONE','WORK','DONE'])
			if stepcode == 'light':
				statuscodes.insert(-4, 'wish')

			statusdata = dict((status, statusdata)
			                  for status, statusdata in stepdata['tasks_by_status'].items())
			for st in statusdata.keys():
				if st not in statuscodes:# and st != 'wish':
					raise Exception('Unkown status: %s' % st)

				if self.options['use_current_shitcount']:
					total_frames = self._cachedData['total_frames']
				else:
					# wont work w display data just yet
					raise Exception("total_frames = sourcedata['total_frames']")

			for statuscode in statuscodes:
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
				code_sort_hack = tsconfig._getShotRowCode(statuscode, stepcode, statusWeights, step_config),

				status_entry = statusdata.get(statuscode)
				if not status_entry:
					flattened.append(
					    self._placeholder_row(code_sort_hack, stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
					#status_entry['_step'] = stepcode
					#status_entry['_status'] = statuscode
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry.update({
					    'status_percent_frames': percent_frames,
					    '_sortcolumn': code_sort_hack,
					})

					if '_STATUS' not in status_entry:
						# I think this is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode

					row_data = {
						# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
						# this is just a cheap hack to ensure correct sorting, since Qshot is
						# stupid and always defaults to sorting by the code value
						'_sortcolumn':     code_sort_hack,
						'step':           stepcode,
						'status':         statuscode,
						'entities':       status_entry['status_entity_count'],
						#'percent_shots':  666,#statusdata['_status_entity_count'] / sourcedata['total_entity_count'],
						'percent_frames': tsconfig._float_to_int(percent_frames),
						'Shot Ids':       status_entry['status_entity_ids'],
						'entity_type':    self._entity_type,
						'bid_days':       round(status_entry['status_bid_days'],1),
						'days_adjust':    round(status_entry['status_days_adjust'],1),
						'worked':         round(status_entry['status_worked'],1),
					}
					for week in (7,8):
						week_entry = status_entry.get('_snapshot_week%i' % week)
						if week_entry:
							week_percent = 100 * week_entry['status_frames'] / total_frames
							row_data['week_%i' % week] = tsconfig._float_to_int(week_percent)

					if self._entity_type=='Shot':
						row_data.update({
							'Frames':    status_entry['status_frames'],
							'Duration':  time_pretty(status_entry['status_frames']),
							'Sequences': ','.join(status_entry['status_seqnames_short'])})
					else:
						raise NotImplementedError('Asset')

					flattened.append(status_entry)
					status_entry['piss'] = row_data

				gridData.append(row_data)
		return flattened

	def get_display_data(self, flatdata):
		displayrows = []
		for i, row in enumerate(flatdata):
			row_data = {
	            # The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
	            # this is just a cheap hack to ensure correct sorting, since Qshot is
	            # stupid and always defaults to sorting by the code value
	            'id':             i,
	            'code':           row['_sortcolumn'],
	            'step':           row['_STEP'],
	            'status':         row['_STATUS'],
	            'entity_type':    self._entity_type,
			    }
			if not row.get('_PLACEHOLDER'):
				row_data.update({
				    'entities':       row['status_entity_count'],
				    #'percent_shots':  666,#statusdata['_status_entity_count'] / sourcedata['total_entity_count'],
				    'percent_frames': tsconfig._float_to_int(row['status_percent_frames']),
				    'Shot Ids':       row['status_entity_ids'],
				    'bid_days':       round(row['status_bid_days'],1),
				    'days_adjust':    round(row['status_days_adjust'],1),
				    'worked':         round(row['status_worked'],1),
				})

				if self._entity_type=='Shot':
					row_data.update({
						'Frames':    row['status_frames'],
						'Duration':  time_pretty(row['status_frames']),
						'Sequences': ','.join(row['status_seqnames_short'])})
				else:
					raise NotImplementedError('Asset')

			for week in (7,8):
				week_entry = row.get('_snapshot_week%i' % week)
				if week_entry:
					#week_percent = 100 * week_entry['status_frames_percent'] / total_frames
					row_data['week_%i' % week] = tsconfig._float_to_int(week_entry['status_frames_percent'])
				else:
					row_data['week_%i' % week] = None
			displayrows.append(row_data)
		return displayrows



	def _insert_snapshot_data(self, currentdata, weeks=None):
		"""Insert `percent_frames` numbers for previous weeks for which snapshots have been saved"""
		total_frames = self._cachedData['total_frames']
		weeks = sorted(tsconfig.DATABASE_SNAPSHOTS.keys())
		weeks.reverse()
		for weeknum in (8,7):
			snapshot_filename = tsconfig.DATABASE_SNAPSHOTS[weeknum].split(' ')[-1]
			snapshot = self.get_data(snapshot_filename, flatten=False)
			for step, stepdata in snapshot['tasks_by_step'].items():
				for status, snapshot_statusdata in stepdata['tasks_by_status'].items():
					current_status_entry = currentdata['tasks_by_step'][step]['tasks_by_status'].get(status)
					if current_status_entry:
						current_status_entry['_snapshot_week%i' % weeknum] = snapshot_statusdata
						week_percent = 100 * snapshot_statusdata['status_frames'] / total_frames
						snapshot_statusdata['status_frames_percent'] = week_percent

	def _placeholder_row(self, code_sort_hack, stepcode, statuscode):
			row_data = {'_sortcolumn': code_sort_hack,
			            '_STATUS': statuscode,
			            '_STEP': stepcode,
			            '_PLACEHOLDER': True,
			            'entities': [],
			            'entity_type': self._entity_type}
			return row_data





class CompareSnapshots(object):
	"""
	When given two sets of status data - for example last week's data and "live"
	data from the database, figures out the amount of work that has been done
	in given period"""
	def __init__(self, previous, current):
		self.previous = previous
		self.current = current


def main(parent=None, show=False):
	window = StatusWindow(parent,
		                  defaultWidth=600,
		                  defaultHeight=800)
	tabs = [['Asset', 'elias', 'Elias Assets'],
		    ['Shot',  'elias', 'Elias Shots'],
		    #['Shot',  'solan3','Solan3 Shots'],
		    #['Shot',  'knerten4','Knerten4 Shots'],
		    #['Asset', 'odd', 'Odd Assets'],
		    #['Shot',  'odd', 'Odd Shots'],
		    #['Shot',  'hakkebakke',  'Hakke Shots',
		    ]

	for i, (entity_type, projectname, label) in enumerate(tabs):
		window.addTab(entity_type, projectname, label)
	window.addSolanWeeklyOutput()
	window.addScheduleBoard()

	#window.resize(600,800)
	#window.selectTab('Shot', 'solan2')
	if show:
		window.show()
	return window

if __name__=='__main__':
	window = main()
	import qshot.qt.darkscheme as scheme
	darkScheme = scheme.DarkScheme()
	scheme.applyScheme(window)
	if len(sys.argv)>1:
		window.tabWidget.setCurrentWidget(window.solanWeekly)
	window.show()
	qapp.exec_()
