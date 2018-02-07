from __future__ import division
import time, sys
import datetime as dt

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
from qshot.qt.color import Color2
from qshot.lib.edl.timecode import time_pretty
from qshot.qt.window import MainWindow
import qshot.entities.task.page.task_columns as task_columns
import qshot.lib.debug as debug
import qshot.apps.taskstatus.shot_status as shot_status
import qshot.apps.taskstatus.config as tsconfig
from qshot.apps.taskstatus.config import DISPLAYCOLUMNS as DIS

# som bug with grid colors with this specific gui
import qshot.qgrid.config as qgcnf
qgcnf.colors.update({'gridLines':  [(55, 55, 55), (55, 55, 55)],
                     'hoverCells': [(62, 76, 52), (62, 76, 52)],
                     'rowDark':    [(65, 65, 65), (65, 65, 65)],
                     'rowHover':   [(36, 50, 87), (36, 50, 87)],
                     'rowLight':   [(57, 57, 57), (57, 57, 57)]})

if QSHOT_3:
	from qshot.qgrid2.controller import Controller
else:
	from qshot.qgrid.controller import Controller


class StatusGrid(Controller):
	__name = 'StatusGrid'
	def __init__(self, parent, data, entity_type, project_name, app_id):
		self._entity_type = entity_type
		self._projectname = project_name
		self._collapsedGroups = []
		self._expandedGroups = []

		Controller.__init__(
		    self, parent,
		    name = self.__name,
		    app_id = app_id,
		    columnConfig = self.columns().columns
		)
		import qshot.qgrid.config as qgcnf
		qgcnf.colors.update({'gridLines':  [(55, 55, 55), (55, 55, 55)],
		                     'hoverCells': [(62, 76, 52), (62, 76, 52)],
		                     'rowDark':    [(65, 65, 65), (65, 65, 65)],
		                     'rowHover':   [(36, 50, 87), (36, 50, 87)],
		                     'rowLight':   [(57, 57, 57), (57, 57, 57)]})

	def columns(self):
		if self._entity_type=='Shot':
			import qshot.qgrid.columns
			class ColumnConfig(qshot.qgrid.columns.ColumnConfig):
				_headerTooltips = {}#{'percent_frames': 'Percent of frames on shots that have this vshklaghgjkh'}
				def __init__(self):
					self._columns_config = [
					    (' ',                     ' ',                'int',      False,    {'hidden': True, 'private': True, 'groupHack': True, 'width':30}),
					    (DIS["x21_id"],          'id',                'int',      False,    {'hidden': True, 'private': True}),
					    (DIS["x21_code"],        'Sort Column',       'str',      False,    {'hidden':True}),
					    task_columns.TaskStepColumn3(editable=False,  code=DIS["step"],  nicename='Step'),
					    task_columns.TaskStatusColumn(editable=False, code=DIS["status"], nicename='Status'),
					    (DIS["percent_frames"],  'Percent\nframes',   'int',      False,    { 'delegate': 'ProgressBar'}),
					    ##('percent_shots',      'Percent\nshots',    'int',      False,    { 'delegate': 'ProgressBar', 'hidden': True}),
					    (DIS["entity_count"],    'Shots',             'int',      False,    {}),
					    (DIS["entcount_orig"],   'Actual\nShots',     'int',      False,    {'hidden':True, 'yet_another_color_config': Color2((90,90,90))}),
					    (DIS["frames"],          'Frames',            'int',      False,    {}),
					    (DIS["framecount_orig"], 'Actual\nFrames',    'int',      False,    {'hidden':True, 'yet_another_color_config': Color2((90,90,90))}),
					    (DIS["duration"],        'Duration',          'str',      False,    {'align': 'right'}),
					    (DIS["entity_ids"],      'Shot Ids',          'str',      False,    {'hidden': True}),
					    ('Sequences',            'Sequences',         'str',      False,    {}),
					    ('entity_type',          'Entity Type',       'str',      False,    {'hidden': True, 'private': True}),
					    ]

					self.args = {
				        'gridConfig': {},
				        'no_grouping': {},
				        'defaultColumnWidths': {DIS["duration"]: 59,
				                                DIS["frames"]: 46,
				                                'Sequences': 257,
				                                DIS["x21_code"]: 0,
				                                DIS["entity_count"]: 40,
				                                DIS["entity_ids"]: 0,
				                                DIS["entity_type"]: 0,
				                                DIS["x21_id"]: 0,
				                                DIS["percent_frames"]: 75,
				                                DIS["status"]: 90,
				                                DIS["step"]: 70}}
					self.do_that_thing()
					tips = {'percent_frames': 'fuck your face'}
					for key, text in self._headerTooltips.items():
						self.columns_by_name[key]['tooltip'] = text

				def _add_auditing_columns(self, *args, **kwargs):
					pass

		return ColumnConfig()

	def load(self, data, *args, **kwargs):
		if not kwargs.pop('initialLoad', None):
			self.collapsedGroups()
		super(StatusGrid, self).load(data, *args, **kwargs)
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
		return self._collapsedGroups

	def setDefaultGrouping(self):
		if not self._collapsedGroups:
			self._collapsedGroups = [x for x in self.groups()
			                         if x not in ['light','render','cache_anim',
			                                      'anim','water','comp',]]
			# oh just fuck it - this isnt working
			if not self._collapsedGroups:
				import qshot.config_tasks as config_tasks
				steps = config_tasks.get_steps3('Shot','elias')
				self._collapsedGroups = [x.code for x in steps
				                         if x.code not in ['light','render','cache_anim',
				                                           'anim','water','comp',]]

		self.setGroupingNEW(DIS.step, caller='StatusWidget')

		for index in self.VIEW.getIndexes():
			item = index.internalPointer()
			if item.isGroupingRow:
				text = self.getGroupText(index)
				if text in self._collapsedGroups:
					print 'COLLAPSE', text
					self.VIEW.collapse(index)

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

##def _gridGroupColSummary(columnNames, ROWDATA, columnList=None):
##	result = {}
##	if len(ROWDATA) < 2:
##		return {}
##	sourcedata = ROWDATA[0]['id']._rowSourceData
##
##	sum_columns = ['bid_days','days_adjust','worked',
##	               'too_much','frames', 'entities']
##	result.update(dict((x,0) for x in sum_columns))
##	for k in sum_columns:
##		if k in ROWDATA[0]:
##			numbers = [row[k].value for row in ROWDATA
##			           if row[k].value and row['status'].value not in ('NONE','WORK','DONE')]
##			value = sum(numbers)
##			#if (value > 99.5 and value < 100) or (value > 100 and value < 101):
##			#	value = 100
##			if value != 0:
##				result[k] = tsconfig._float_to_int(value)
##
####	count_columns = ['entity_ids']
####	result.update(dict((x,0) for x in count_columns))
####	for k in count_columns:
####		if k in ROWDATA[0]:
####			result[k] = k
##	return result

class DetailsGrid(StatusGrid):
	__name = 'DetailsGrid2'

	def columns(self):
		import qshot.qgrid.columns
		class ColumnConfig(qshot.qgrid.columns.ColumnConfig):
			def __init__(self):
				self._columns_config = [
				    task_columns.TaskStepColumn3(editable=False,  nicename='Step', hidden=True),
				    ('id',              'id',               'int',      False,    {'hidden':True}),
				    ('weeknum',         'Week',             'str',      False,    {'align':'right'}),
				    ('date',            'Date',             'str',      False,    {}),
				    ('done_percent',    'Percent\nDone',    'str',      False,    {'delegate': 'ProgressBar'}),
				    ('change_percent',   'Percent\nChange',  'int',      False,    {'yet_another_color_config': Color2((67,83,128))}),
				    ('change_frames',    'Frames\nChange',   'int',      False,    {'yet_another_color_config': Color2((67,83,128))}),
				    ('done_shotcount',   'Shots\nDone',      'int',      False,    {'yet_another_color_config': Color2((51, 79, 46))}),
				    ('frames_done',      'Frames\nDone',     'int',      False,    {'yet_another_color_config': Color2((51, 79, 46))}),
				    ('total_shotcount',  'Week\nShotCount',   'int',      False,    {'hidden':False}),
				    ('total_frames',     'Week\nTotal Frames', 'int',      False,  {'hidden':False}),
				    ('  ',   ' ',    'int',      False,    {}),
				    ###{'name': 'Sequences','datatype': 'str', 'width': 80}
				]
				self.args = {
				    'gridConfig': {},
				    'no_grouping': {},
				    'defaultColumnWidths':{'date': 70,
				                           'done_percent': 68,
				                           'done_shotcount': 47,
				                           'weeknum': 40,
				                           'work_percent': 52,
				                           'work_shotcount': 38}}
				self.do_that_thing()

		return ColumnConfig()


	def setDefaultGrouping(self):
		steps = [x[DIS.w_step] for x in self.DATA.sourceData]
		if len(set(steps)) > 1:
			self.setGroupingNEW(DIS.w_step, caller='StatusWidget')
		else:
			self.setGroupingNEW('turnOffMotherFucker', caller='StatusWidget')


	def _randomData(self):
		data = []
		from random import randint
		for i in range(11):
			data.append({'week': i,
			             'code': '%04d-%02d-%02d' % (randint(2016,2017), randint(1,12), randint(1,31)),
			             'work_percent':   randint(1,100),
			             'work_shotcount': randint(1,1200),
			             'done_percent':   randint(1,100),
			             'done_shotcount': randint(1,1200)})
		return data


SHOW_FRAME_CALCULATOR_THINGY = False
class DetailsPanel(QtGui.QWidget):
	def __init__(self, parent, entity_type, projectname):
		super(DetailsPanel, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		if SHOW_FRAME_CALCULATOR_THINGY:
			layBottom1 = QtGui.QVBoxLayout(self)
		self.setLayout(lay)

		if SHOW_FRAME_CALCULATOR_THINGY:
			layBottom2 = QtGui.QHBoxLayout()
			layBottom1.addLayout(layBottom2)
			_addSpacer(layBottom2)

			layBottom3 = QtGui.QHBoxLayout()
			layBottom1.addLayout(layBottom3)
			_addSpacer(layBottom3)

		self.grid =  DetailsGrid(self, None,
		                         entity_type, projectname,
		                         ('DetailsGrid', '%s/%s' % (entity_type, projectname)))

		if SHOW_FRAME_CALCULATOR_THINGY:
			self.label_daysRemaining = QtGui.QLabel(self)
			self.label_assume = QtGui.QLabel('Assume')
			self.label_frames_week = QtGui.QLabel('frames a week')
			self.frames = QtGui.QSpinBox(self)
			self.frames.valueChanged.connect(self.updateRemaining)

			self.label_daysRemaining.hide()
			self.label_assume.hide()
			self.label_frames_week.hide()
			self.frames.hide()

			layBottom2.addWidget(self.label_assume)
			layBottom2.addWidget(self.frames)
			layBottom2.addWidget(self.label_frames_week)
			layBottom3.addWidget(self.label_daysRemaining)

		lay.addWidget(self.grid.views.gridView)
		if SHOW_FRAME_CALCULATOR_THINGY:
			lay.addLayout(layBottom1)

	def load(self, data):
		self.data = data
		self.grid.load(data)
		scroll = self.grid.VIEW.verticalScrollBar()
		scroll.setValue(scroll.maximum())
		if SHOW_FRAME_CALCULATOR_THINGY:
			self.frames.setValue(data[-1]['change_frames'])
			self.frames.setSingleStep(500)
			self.frames.setMaximum(99999)
			self.updateRemaining()

	if SHOW_FRAME_CALCULATOR_THINGY:
		def updateRemaining(self, change=None):
			data = self.data
			movie = 105143
			if not change:
				change = data[-1]['change_frames']#self.data[-1]['frames_done'] - self.data[-2]['frames_done']
			remaining_frames = movie - data[-1]['frames_done']
			remaining_days = int((remaining_frames / change) * 7)
			delivery = dt.datetime.now() + dt.timedelta(days=remaining_days)
			behind = delivery - dt.datetime(2017, 6, 6)
			self.label_daysRemaining.setText('Estimated delivery: %s (%s days behind)' % (delivery.strftime('%Y-%m-%d'), behind.days))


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
		self.displayLabel = QtGui.QLabel('Show Statuses:')
		self.displayCombo = QtGui.QComboBox(self)
		self.displayCombo.addItem('Summaries')
		self.displayCombo.addItem('All')
		self.displayCombo.currentIndexChanged.connect(lambda x: self.requestReload.emit())
		self.toolBarLayout.addWidget(self.displayLabel)
		self.toolBarLayout.addWidget(self.displayCombo)

		self.settingsButton = qwidgets.PushButton(self, text='Settings',
		                                          icon=qicons2.icons.tango_preferences_system.QIcon,
		                                          flat=True,
		                                          clicked=self.showSettingsWindow,
		                                          parentLayout=self.toolBarLayout)
		if entity_type == 'Asset':
			fc_layout = self._build_ignore_combo(True)
			self.toolBarLayout.addLayout(fc_layout)

		fc_layout = self._build_ignore_combo()
		self.toolBarLayout.addLayout(fc_layout)

		reloadGridButton = qwidgets.FlatHoverButt2(self, icon=qicons2.actions.reload.QIcon,
		                                           fixedSize=(20,20),
		                                           parentLayout=self.toolBarLayout,
		                                           clicked=self.requestReload)
		self.toolBarLayout.addWidget(reloadGridButton)


	def _buildSnapShotCombo(self):
		self.snapShotLayout = QtGui.QHBoxLayout(self)
		self.snapShotLabel = QtGui.QLabel("SnapShot:", self)
		self.snapshotCombo = QtGui.QComboBox(self)
		self.snapshotCombo.addItem('')
		self.snapshotCombo.DATA = [(None,None,None,None)]
		model = self.snapshotCombo.model()

		weeks = sorted(tsconfig.DATABASE_SNAPSHOTS_WEEKLY[self._projectname])
		weeks.reverse()
		for week, date, label, cachefile in weeks:
			text = ('Week %i - %s %s' % (week, date, label))
			item = QtGui.QStandardItem(text)
			item.DATA = (week, date, label, cachefile)
			model.appendRow(item)

			# dont rememnber how this works so just hack it
			# item.setData((week, date, label, cachefile))
			self.snapshotCombo.DATA.append([text, week, date, label, cachefile])

		self.snapShotLayout.addWidget(self.snapShotLabel)
		self.snapShotLayout.addWidget(self.snapshotCombo)
		self.snapshotCombo.currentIndexChanged.connect(self.setSnapShot)
		return self.snapShotLayout


	def setSnapShot(self, comboIndex):
		if comboIndex==0:
			self.parent().refresh(snapshot=None)
		else:
			# oh you hackshit man
			text, week, date, label, cachefile = self.snapshotCombo.DATA[comboIndex]
			assert self.snapshotCombo.currentText() == text
			self.parent().refresh(snapshot=cachefile)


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
		fc_layout.addWidget(label)

		ENTITY_TYPE = self._entity_type

		entities = shot_status._combo__get_entities(self._entity_type, self._projectname,
		                                            ignore_asset_types)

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
		label.hide()
		combo.hide()
		return fc_layout

	def showSettingsWindow(self):
		page = self.parent()
		self.settingsDialog = SettingsWidget(page, page.app)
		self.settingsDialog.setStatuses.connect(page.app.set_summary_statuses)
		self.settingsDialog.exec_()



class StatusWidget(QtGui.QWidget):
	afterSelectionChanged = QtCore.Signal(str, str, dict) # @2qr2-1

	def __init__(self, parent, entity_type, projectname, app):
		super(StatusWidget, self).__init__(parent)
		set_windows_app_id('TaskStatus')
		self.setWindowTitle('Task Status')
		self.setWindowIcon(qicons2.view.bar_chart_grey.QIcon)
		self.DICT = self.__dict__

		self._entity_type = entity_type
		self._projectname = projectname
		self._built = False
		self._cachedData = None
		self.app = app
		self.DICT = self.__dict__

	def load(self, data, initialLoad=False):
		if self._toolBar.displayCombo.currentText() == 'Summaries':
			data = [x for x in data if x[DIS.status] in DIS.summary_status_names]
		self.grid.load(data, initialLoad=initialLoad)

	def refresh(self, snapshot='', assume_length=None, forceRefresh=False,):
		self.setCursor(Qt.BusyCursor)

		if self._entity_type=='Shot':
			self.getData(snapshot=snapshot, forceRefresh=forceRefresh)
		else:
			raise NotImplementedError('Asset')
		tm = time.time()

		self._update_total_count()
		self.load(self._displayData)
		self.setCursor(Qt.ArrowCursor)

	def getData(self, snapshot='', forceRefresh=False):
		if hasattr(self, '_toolBar'):
			ignore = self._toolBar.ignore_combo.getCheckedData()
		else:
			ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)

		data = self.app.get_data(self._entity_type, self._projectname,
		                         snapshot, forceRefresh=forceRefresh,
		                         ignore=ignore, conform_length=True)
		self._sourceData, self._displayData = data[0],data[2]

	def showEvent(self, event):
		super(StatusWidget, self).showEvent(event)
		if not self._built:
			self.build()


	def build(self):
		self.parent().setCursor(Qt.BusyCursor)
		ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)

		self.verticalLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.verticalLayout)

		self._toolBar = ToolBar(self, self._entity_type, self._projectname)
		self._toolBar.requestReload.connect(lambda: self.refresh(forceRefresh=True))

		self.gridParent = QtGui.QVBoxLayout()

		self._buildGrids()

		label_hbox = QtGui.QHBoxLayout()
		if self._entity_type=='Shot':
			fc_layout = self._build_assume_length(self)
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
		self.verticalLayout.addWidget(self._toolBar)

		self.splitter = QtGui.QSplitter(Qt.Horizontal)
		self.splitter.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		self.splitter.addWidget(self.grid.views.gridView)
		self.splitter.addWidget(self.detailsPanel)
		self.splitter.setSizes([500, 400])

		self.verticalLayout.addWidget(self.splitter)
		self.verticalLayout.addWidget(self.grid.views.boxView)
		from qshot.qt.widgets.separator import Separator
		self.verticalLayout.addWidget(Separator(self))
		self.verticalLayout.addLayout(label_hbox)

		self.grid.VIEW.signal_selectionChanged_DATA.connect(self.selectionChanged)
		self.grid.VIEW.signal_afterSelectionChanged_DATA.connect(self._afterSelectionChanged)


		self._built = True
		self.parent().setCursor(Qt.ArrowCursor)


	def _buildGrids(self):
		self.getData()
		self.grid = StatusGrid(self, self._displayData,
		                       self._entity_type, self._projectname,
		                       ('StatusWidget', '%s/%s' % (self._entity_type, self._projectname)))
		self.load(self._displayData)
		self.detailsPanel = DetailsPanel(self, self._entity_type, self._projectname)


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
		self.assume_length_checkBox.hide()
		self.assume_length_spinBox.hide()
		return fc_layout


	def _update_total_count(self):
		data = self._sourceData
		if tsconfig.COUNT_TOTAL_FRAMES:
			if data['total_frames'] not in (None, ''):
				data['duration'] = time_pretty(data['total_frames'])
			else:
				data['duration'] = '(unknown)'
		else:
			data['total_frames'] = tsconfig.TOTAL_FRAMES[self._projectname]
			data['duration'] = time_pretty(tsconfig.TOTAL_FRAMES[self._projectname])

		if self._entity_type=='Shot':
			self.label_totalCount.setText(
			    'Total: %(total_entity_count)s shots/%(total_frames)s frames (%(duration)s)' % data)
		else:
			self.label_totalCount.setText(
			    'Total: %(total_shotfuckers)s assets' % data)


	def selectionChanged(self, view, rows):
		shots, frames, percent = 0,0,0
		for sourcedata in [r.sourcedata for r in rows]:
			if not r.treeItemx.isGroupingRow:
				if DIS.entity_count in sourcedata:
					shots += sourcedata[DIS.entity_count]
				else:
					print 'sdlsjdosjkdjskdjksjkdj'
				if self._entity_type=='Shot'\
				   and DIS.frames in sourcedata:
					frames  += sourcedata[DIS.frames]
				else:
					print '234234234'
				#percent += int(sourcedata['Percent'][:-2])

		same_step = all([x.sourcedata[DIS.step] == rows[0].sourcedata[DIS.step] for x in rows])

		if same_step:
			if self._entity_type=='Shot':
				shots_str = ('%s shots' % str(shots)).rjust(12)
				frames_str = ('%s frames' % str(frames)).rjust(20)
				duration = time_pretty(frames)
				self.label_shots.setText(shots_str+' selected, '+frames_str + '/' + duration)
			else:
				raise NotImplementedError('Asset')
				##self.label_shots.setText(('%s assets' % str(shots)).rjust(12))
		else:
			self.label_shots.setText('')

		if rows:
			steps = list(set([x.sourcedata[DIS.step] for x in rows]))
			weekdata = self.app.weekdata(self._projectname, steps)
			self.detailsPanel.load(weekdata)
		else:
			items = self.grid.selectedItems()
			if items and items[0].isGroupingRow:
				step = items[0].itemData[0]['value'].lower()
				step = step.split('>')[1].split('<')[0]
				weekdata = self.app.weekdata(self._projectname, step)
				self.detailsPanel.load(weekdata)
			else:
				self.detailsPanel.grid.clear()


	def _afterSelectionChanged(self, view, rows): # @2qr2-1
		#self._toolBar.syncQshot.isChecked
		sourcedata = [x.sourcedata for x in rows]
		steps_statuses = {}
		for d in sourcedata:
			steps_statuses.setdefault(DIS.step, [])
			if d[DIS.status] in DIS.summary_status_names:
				sumr_status_values = self.app.summary_statuses()[d[DIS.status]]
				steps_statuses[d[DIS.step]].extend(sumr_status_values)
			else:
				steps_statuses[d[DIS.step]].append(d[DIS.status])

		self.afterSelectionChanged.emit(self._entity_type, self._projectname,
		                                steps_statuses)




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

	def __init__(self, parent, defaultWidth=None, defaultHeight=None, app=None):
		self._app_id = qshot.__id__[0], qshot.__id__[1]+'-StatusWindow3'
		super(StatusWindow, self).__init__(parent, app_id=self._app_id)
		self.DICT = self.__dict__
		self.APP = app

		import database_config
		if database_config.mysql_test_database:
			self.setWindowTitle('Schedule/Status [TEST DB] Qshot %s' % qshot.__detailed_version__)
		else:
			self.setWindowTitle('Schedule/Status - Qshot %s' % qshot.__detailed_version__)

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
				widget = StatusWidget(self.tabWidget, entity_type, projectname, self.APP)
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
		self.tabWidget.addTab(self.solanWeekly, 'Solan Output')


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

	def page(self):
		return None

import qshot.ui.taskStatusSettings_ui as ui
class SettingsWidget(QtGui.QDialog):
	setStatuses = QtCore.Signal(dict)

	def __init__(self, parent, app):
		super(SettingsWidget, self).__init__(parent)
		self.APP = app
		self.ui = ui.Ui_Dialog()
		self.ui.setupUi(self)

		statuses = self.APP.summary_statuses()
		self.ui.w_none.setText(' '.join(statuses['NONE']))
		self.ui.w_work.setText(' '.join(statuses['WORK']))
		self.ui.w_done.setText(' '.join(statuses['DONE']))

	def accept(self):
		statuses = {
		    'NONE': [x for x in self.ui.w_none.text().split(' ') if x],
		    'WORK': [x for x in self.ui.w_work.text().split(' ') if x],
		    'DONE': [x for x in self.ui.w_done.text().split(' ') if x],
		}
		self.setStatuses.emit({'widget': self.parent(),
		                       'save': self.ui.w_save_summary_status_default.isChecked(),
		                       'statuses': statuses})
		super(SettingsWidget, self).accept()

	def reject(self):
		super(SettingsWidget, self).reject()


if __name__=='__main__':
	import qshot.apps.taskstatus.app as app
	app = app.StatusApp()
	app.exec_()
