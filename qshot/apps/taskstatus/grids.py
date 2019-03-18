import qshot
from qshot.qt.color import Color2
from qshot.qgrid2.controller import Controller
import qshot.entities.task.page.task_columns as task_columns
import qshot.gui.columns.status as status_column
from qshot.apps.taskstatus.config import DISPLAYCOLUMNS as COL

# som bug with grid colors with this specific gui
import qshot.qgrid2.config as qgcnf

# 3.0 incompatibility
##qgcnf.colors.update({'gridLines':  [(55, 55, 55), (55, 55, 55)],
##                     'hoverCells': [(62, 76, 52), (62, 76, 52)],
##                     'rowDark':    [(65, 65, 65), (65, 65, 65)],
##                     'rowHover':   [(36, 50, 87), (36, 50, 87)],
##                     'rowLight':   [(57, 57, 57), (57, 57, 57)]})


FloatCell, IntCell = None, None # fix later

class ShotStatusColumn(status_column.StatusColumn):
	def defaults(self):
		defaults = super(ShotStatusColumn, self).defaults()
		defaults['cellContextMenu'] = None	
		
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX['status']
		if value in ('NONE', 'WORK', 'DONE'):
			return {
			    'value':   value,
			    'display': value,
			    'group':   value,
			    'sort':    {'NONE':'1', 'WORK': '2', 'DONE': 3}[rowDataX['status']],
			    'pixmap':  None,
			    'hello':   'ew3pkwkw'}		
		else:
			return super(ShotStatusColumn, self).dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
	
class StatusGrid(Controller):
	__name = 'TaskStatusGrid'
	def __init__(self, parent, app, data, entity_type, project_name, objectName2018):
		self._entity_type = entity_type
		self._projectname = project_name
		self._collapsedGroups = []
		self._expandedGroups = []

		Controller.__init__(self, parent, objectName2018 = objectName2018,
		                    APPX = app, columnConfig = self.columns().columns)
##		import qshot.qgrid2.config as qgcnf
##		qgcnf.colors.update({'gridLines':  [(55, 55, 55), (55, 55, 55)],
##		                     'hoverCells': [(62, 76, 52), (62, 76, 52)],
##		                     'rowDark':    [(65, 65, 65), (65, 65, 65)],
##		                     'rowHover':   [(36, 50, 87), (36, 50, 87)],
##		                     'rowLight':   [(57, 57, 57), (57, 57, 57)]})

	def columns(self):
		if self._entity_type=='Shot':
			import qshot.qgrid2.columns
			class ColumnConfig(qshot.qgrid2.columns.ColumnConfig):
				_headerTooltips = {}#{'percent_frames': 'Percent of frames on shots that have this vshklaghgjkh'}
				def __init__(self):
					self._columns_config = [
					    (' ',                     ' ',                'int',      False,    {'hidden': True, 'private': True,
					                                                                         'groupHack': True, 'width':30}),

					    (COL["x21_id"],          'id',                'int',      False,    {'hidden': True, 'private': True}),
					    (COL["x21_code"],        'Sort Column',       'str',      False,    {'hidden':True}),
					    task_columns.TaskStepColumn(editable=False,  code=COL["step"],   nicename='Step'),
					    (COL["percent_frames"],  'Percent\nframes',   'int',      False,    {'delegate': 'ProgressBar',
					    ShotStatusColumn(editable=False, code=COL["status"], nicename='Status'),
					                                                                         'cellClass': FloatCell}),
					    (COL["percent_orig"],    'Actual Percent\nframes',
					                                                  'int',      False,    {'delegate': 'ProgressBar',
					                                                                         'hidden':True,
					                                                                         'cellClass': FloatCell}),
					    ##('percent_shots',      'Percent\nshots',    'int',      False,    { 'delegate': 'ProgressBar', 'hidden': True}),
					    (COL["entity_count"],    'Shots',             'int',      False,    {}),
					    (COL["entcount_orig"],   'Actual\nShots',     'int',      False,    {'hidden':True,
					                                                                         'yet_another_color_config': Color2((90,90,90))}),
					    (COL["frames"],          'Frames',            'int',      False,    {}),
					    (COL["framecount_orig"], 'Actual\nFrames',    'int',      False,    {'hidden':True,
					                                                                         'yet_another_color_config': Color2((90,90,90))}),
					    (COL["duration"],        'Duration',          'str',      False,    {'align': 'right'}),
					    (COL["duration_orig"],   'Actual\nDuration',  'str',      False,    {'hidden':True,
					                                                                         'yet_another_color_config': Color2((90,90,90)),
					                                                                         'align': 'right'}),
					    (COL["entity_ids"],      'Shot Ids',          'str',      False,    {'hidden': True}),
					    ('Sequences',            'Sequences',         'str',      False,    {}),
					    ('entity_type',          'Entity Type',       'str',      False,    {'hidden': True, 'private': True}),
					    ]


					self.args = {
				        'gridConfig': {},
				        'no_grouping': {},
				        'defaultColumnWidths': {COL["duration"]: 60,
				                                COL["duration_orig"]: 60,
				                                COL["frames"]: 53,
				                                COL["framecount_orig"]: 57,
					                            'Sequences': 666,
				                                COL["x21_code"]: 20,
				                                COL["entity_count"]: 50,
				                                COL["entcount_orig"]: 40,
				                                COL["entity_ids"]: 20,
				                                COL["entity_type"]: 20,
				                                COL["x21_id"]: 20,
				                                COL["percent_frames"]: 75,
				                                COL["percent_orig"]: 75,
				                                COL["status"]: 90,
				                                COL["step"]: 70}}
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
##		if not self._collapsedGroups:
##			self._collapsedGroups = [x for x in self.groups()
##			                         if x not in ['light','render','cache_anim',
##			                                      'anim','water','comp',]]
##			# oh just fuck it - this isnt working
##			if not self._collapsedGroups:
##				import qshot.config.tasks as config_tasks
##				steps = config_tasks.get_steps3('Shot','elias')
##				self._collapsedGroups = [x.code for x in steps
##				                         if x.code not in ['light','render','cache_anim',
##				                                           'anim','water','comp',]]

		self.setGroupingNEW(COL.step, caller='StatusWidget')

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
		return item.groupKey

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
	__name = 'TaskDetailsGrid'

	def columns(self):
		import qshot.qgrid2.columns
		class ColumnConfig(qshot.qgrid2.columns.ColumnConfig):
			def __init__(self):
				self._columns_config = [
				    task_columns.TaskStepColumn(editable=False,  nicename='Step', hidden=True),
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
		steps = [x[COL.w_step] for x in self.DATA.gridRows18]
		if len(set(steps)) > 1:
			self.setGroupingNEW(COL.w_step, caller='StatusWidget')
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