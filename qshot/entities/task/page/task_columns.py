from __future__ import print_function
import os, sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.qt.color import Color2
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.config._stupid_gui_config as QCONFIG2
import qshot.config.tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
from qshot.gui.columns.status import StatusColumn
import qshot.gui.columns.entity_columns as entity_columns
from qshot.entities.version.page.version_cell import VersionColumn, VersionErrorsColumn
import qshot.entities.task.page.task_menu as task_menu
import qshot.entities.task.page.task_summary as task_summary

class ColumnConfig(qgrid_columns.ColumnConfig2):
	entity_type = 'Task'
	def getColumnsData(self):
		gridConfig = self.gridConfig

		columnConfig = [
			('hack',          '.',         'str',        False, {'hidden':True, 'private':True}),
		    ('SORT_FIELD',   '',           'int',        False, {'hidden':True, 'private':True}),
			('thumbnail',     '',          'filmstrip',  False, {}),
			('id',            '',          'id',         False, {'hidden': True}),
		    TaskProjectColumn(),
		    TaskLinkColumn('link', ),

		    ('asset_type',   'Asset Type',   'str',      False  , {'hidden': True}),

			('asset_id',           '',          'int',       False,   {'columnGroup':'Auditing', 'hidden': True}),
			('shot_id',            '',          'int',       False,   {'columnGroup':'Auditing', 'hidden': True}),
			('int1',            'Ms Unique Id', 'int',       True,    {'columnGroup':'Auditing', 'hidden': True}),
			('_metadata',          'Data',      'str',       True,    {'columnGroup':'Auditing', 'hidden': True}),
			#('sequence_id',            '',          'id',       False,   {'hidden': True}),

		    TaskCodeColumn('code', 'Name', gridConfig=gridConfig, textColor=(28, 197, 89)),
		    TaskStepColumn(gridConfig=gridConfig),
		    StatusColumn(cellContextMenu=task_menu.TaskStatusMenu),

		    ('usernames',    'Artist',          'str',     True  , {'cellContextMenu': task_menu.TaskUserMenu,
		                                                            'showMenuOnDoubleClick': True}),
		    ('priority',     '',                'int',     True  , {'cellDelegateClass': entity_columns.PriorityDelegate}),
		    ('custom_task',  '',                'bool',    True  , {'hidden':True}),

		    ('bid_days',     'Bid Days',        'float',   True  , {'cellDelegateClass': FunkyDelegate}),
		    ('days_adjust',  'Days Adjust',     'float',   True  , {}),
		    ('worked',       'Worked Days',     'float',   True  , {}),
		    ('remaining',    'Remaining Days',  'float',   True  , {'cellDelegateClass': FunkyDelegate}),

		    ('status_changed_by', '',   'str',       False  , {'hidden':False}),
		    ('status_changed',   '',    'date',      False  , {'hidden':False, 'width':75}),

			##('start_date',    '',       'datetime',        False,
		    ##        {'wordwrap': True,
		    ##         'hidden': True,
		    ##         'cellDelegateClass': icon_columns.IconTextDelegate,
		    ##         'cellContextMenu': task_menu.TaskDateMenu,
		    ##         'showMenuOnDoubleClick': True,
		    ##         }),
            ##
			##('due_date',      'Deadline',          'datetime', False,
		    ##        {'wordwrap': True,
		    ##         'cellDelegateClass': icon_columns.IconTextDelegate,
		    ##         'cellContextMenu': task_menu.TaskDateMenu,
		    ##         'showMenuOnDoubleClick': True}),
		]

		if qshot._SYLVIAS_HACK:
			columnConfig.extend([
			    ('bid2',         '*Bid Days',       'float',   True  , {'hidden':  not qshot._REAL_BID and not qshot._SYLVIAS_HACK,
			                                                            'private': not qshot._REAL_BID and not qshot._SYLVIAS_HACK,
			                                                            'cellDelegateClass': FunkyDelegate,
			                                                            'yet_another_color_config': Color2([72,63,77]),
			                                                            'tip': 'Shhhh, dont tell anyone'}),

		    ('remaining2',  '*Remaining Days',  'float',   True  , {'hidden':  not qshot._REAL_BID and not qshot._SYLVIAS_HACK,
		                                                            'private':  not qshot._REAL_BID and not qshot._SYLVIAS_HACK,
		                                                            'cellClass': Remaining2Cell,
		                                                            'cellDelegateClass': FunkyDelegate,
		                                                            'yet_another_color_config': Color2([72,63,77])})
			])
		return columnConfig

	def getSettingsData(self, *x):
		settings = {
		    'no_grouping': ['code', 'thumbnail','id','hack',  'created_by_str',
		                    'created_at', 'updated_by_str', 'updated_at', 'sg'],
		    'defaultColumnWidths': {' ': 0,
		                            'SORT_FIELD': 0,
		                            'bid_days': 31,
		                            'code': 163,
		                            'created_at': 65,
		                            'created_by_str': 52,
		                            'due_date': 74,
		                            'hack': 0,
		                            'id': 38,
		                            'priority': 29,
		                            'link': 116,
		                            'note_count': 20,
		                            'projectname': 16,
		                            'remaining': 49,
		                            'seq_asstype': 61,
		                            'sg': 71,
		                            'start_date': 111,
		                            'status': 27,
		                            'step': 74,
		                            'thumbnail': 39,
		                            'updated_at': 64,
		                            'updated_by_str': 75,
		                            'usernames': 65,
		                            'worked': 36}}
		return settings

	def _remaining2_getter(self, itemX, rowObjectX, colConfigX, rowDataX):
		data = {'value': rowDataX['remaining']}
		if data['value'] in ('',None,0):
			data['display'] = ''
			data['sort'] = 'zzzZZZzzz'
		else:
			data['display'] = data['sort'] = str(data['value'])
		return data


##class TaskDemoColumn(entity_columns.EntityTypeColumn):
##	_steps_by_entity_type = {}
##	_steps = {}
##
##	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
##		col = colConfigX.code
##		step = rowDataX['step']
##		if step not in self._steps:
##			# This is a bit of a pain when dealing with steps with the
##			# SAME name on different entity types
##			self._getStep(rowDataX.get('link_type', rowDataX['entity_type']), step, rowDataX)
##		return self._steps[step]
##
##	def _getStep(self, entity_type, step, rowDataX):
##		if entity_type not in self._steps_by_entity_type:
##			steps = config_tasks.get_steps(entity_type)
##			self._steps_by_entity_type[entity_type] = dict((st.code, st) for st in steps)
##		steps = self._steps_by_entity_type[entity_type]
##
##		if rowDataX['link_type'] in ('Sequence', 'Shot') and 'cache' in rowDataX['step']:
##			code = '_'.join(rowDataX['code'].split('_')[:2])
##		else:
##			code = '_'.join(rowDataX['code'].split('_')[:-1])
##
##		if step not in steps:
##			self._steps[step] = {
##		        'value': step,
##		        'display': code + '\n' + step.capitalize(),
##		        'sort': 'zzzZZZzzz',
##		        'groupSort': 'zzzZZZzzz',
##		        'pixmap': None,
##		        'hello': '0fale1'
##		    }
##		else:
##			cnf = steps[step]
##			print('TaskStepColumn', cnf.weight, cnf.name)
##			self._steps[cnf.code] = {
##		        'value': cnf.code,
##		        'display': code + '\n' + step.capitalize(),
##		        'sort': cnf.weight,
##		        #'groupSort': '%06d' % cnf.weight,
##		        'pixmap': cnf.icon.QPixmap,
##		        'hello': 'k93ued'
##				}
##		return self._steps[step]

class TaskStepColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'name': 'step',
        'editable': qshot.DEV,
	    'hidden': True,
        'nicename': 'Step',
        'cellDelegateClass': icon_columns.IconTextDelegate,
    }
	_steps_by_entity_type = {}
	_steps = {}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		col = colConfigX.code
		step = rowDataX['step']
		if step not in self._steps:
			# This is a bit of a pain when dealing with steps with the
			# SAME name on different entity types
			self._getStep(rowDataX.get('link_type', rowDataX['entity_type']), step)
		return self._steps[step]

	def _getStep(self, entity_type, step):
		if entity_type not in self._steps_by_entity_type:
			steps = config_tasks.get_steps(entity_type)
			self._steps_by_entity_type[entity_type] = dict((st.code, st) for st in steps)
		steps = self._steps_by_entity_type[entity_type]

		if step not in steps:
			self._steps[step] = {
		        'value': step,
		        'display': step.capitalize(),
		        'sort': 'zzzZZZzzz',
		        'groupSort': 'zzzZZZzzz',
		        'pixmap': None,
		        'hello': '0fale1'
		    }
		else:
			cnf = steps[step]
			print('TaskStepColumn', cnf.weight, cnf.name)
			self._steps[cnf.code] = {
		        'value': cnf.code,
		        'display': cnf.name,
		        'sort': cnf.weight,
		        #'groupSort': '%06d' % cnf.weight,
		        'pixmap': cnf.icon.QPixmap,
		        'hello': 'k93ued'
				}
		return self._steps[step]


class TaskCodeDelegate(icon_columns.IconTextDelegate):
	def paint(self, painter, option, index):
		super(TaskCodeDelegate, self).paint(painter, option, index) # PySide2 error?
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if cellDataX['note_icon']:
			painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
			                   option.rect.y()+3,  cellDataX['note_icon'])


class TaskCodeColumn(TaskStepColumn):
	_defaults = {
	    'editable': True,
        'cellDelegateClass': TaskCodeDelegate}

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		taskcode = rowDataX['code']
		entcode = rowDataX['code'].split(':')[0].split('_')
		if ':' in entcode[-1]:
			entcode[-1] = entcode[-1]
		entcode = '_'.join(entcode[:-1])

		step = rowDataX['step']
		if step not in self._steps:
			stepconf = self._getStep(rowDataX['link_type'], step)
		else:
			stepconf = self._steps[step]

		entry = {
			'value':   taskcode,#.replace('_',' '),
			'display': taskcode,
			'sort':   '%s-%s' % (entcode, stepconf['sort']),
		    'pixmap': stepconf['pixmap'],
		    'note_icon': self._getNoteCountIcon(rowDataX),
		    'hello':   '35e5d'}
		return entry

	def _getNoteCountIcon(self, rowDataX):
		if rowDataX['_note_count']:
			noteCount = eval(rowDataX['_note_count'])
			if noteCount['open']:
				if noteCount['open_todo']:
					return qicons.qshot.note_yellow_10.getQPixmap()
				else:
					return qicons.qshot.note_10.getQPixmap()

	def validateColumn(self, widget, rowData, value):
		import qshot.api.task as api_task
		task_entity = api_task.linked_entity(rowData)
		expected = '%s_%s' % (task_entity['code'], rowData['step'])
		if value != expected:
			question = ((
			    "Are you sure that you want to rename this task to '%s'?\n"
			    " The correct name would normally be '%s'"
			) % (value, expected))

			qmsg = QtGui.QMessageBox
			reply = qmsg.question(widget, 'Edit name', question,
				                  qmsg.Ok | qmsg.Cancel, qmsg.Ok)
			if reply==qmsg.Cancel:
				return False, None, ''
		return True, value, ''


class TaskProjectColumn(qgrid_columns.Column):
	_projectIcons = {}
	_projectIcons_notScaled = {}
	_iconScale = 14
	_iconScaleBig = 18

	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': '  str',
			'name':        'projectname',
			'nicename':    'Project',
			'copyable':    True,
			'cellDelegateClass': icon_columns.IconTextDelegate_scaleIcon
		}
		super(TaskProjectColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		projectname = rowDataX['projectname']
		if projectname not in self._projectIcons:
			import qshot.api.project as api_project
			icon = api_project.get_project_logo(projectname)
			if icon:
				icon = icon.QPixmap
				self._projectIcons_notScaled[projectname] \
				    = icon.scaled(self._iconScaleBig, self._iconScaleBig,
				                  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)

				self._projectIcons[projectname] \
				    = icon.scaled(self._iconScale, self._iconScale,
				                  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
			else:
				self._projectIcons[projectname] = None
				self._projectIcons_notScaled[projectname] = None

		entry = {'value':   projectname,
	             'display': projectname.capitalize().replace('_',' '),
	             'group':   projectname,
	             'sort':    projectname,
	             'pixmap':  self._projectIcons[projectname],
		         'pixmap_big':  self._projectIcons_notScaled[projectname],
	             'hello':   'e0ejf0e'}
		return entry


class TaskLinkColumn(entity_columns.EntityTypeColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			#'copyable':    False,
			'cellDelegateClass': icon_columns.IconTextDelegate
		}
		super(TaskLinkColumn, self).__init__(*args, **kwargs)
		self._iconCache = {
		        'Asset': qicons.shotgun.Asset.QPixmap,
		        'Shot': qicons.shotgun.Shot.QPixmap,
		        'Sequence': qicons.qshot.Sequence.QPixmap
		    }

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX['code'].split('_')
		if ':' in code[-1]:
			code[-1] = code[-1]
		if rowDataX['link_type'] in ('Sequence', 'Shot') and 'cache' in rowDataX['step']:
			code = '_'.join(code[:2])
		else:
			code = '_'.join(code[:-1])

		if not code:
			entry = self._empty
		else:
			entry = {
				'value':   code,
				'display': code,
				'group':   code,
				'sort':    code.lower(),
				'pixmap':  self._iconCache.get(rowDataX['link_type']),
				'hello':   '34y5yg15er2y4'}
		return entry


class TaskNoteCountDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		self._icon_grey   = qicons.qshot.note_10.getQPixmap()
		self._icon_yellow = qicons.qshot.note_yellow_10.getQPixmap()
		super(TaskNoteCountDelegate, self).__init__(*args, **kwargs)

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		if itemX.isGroupingRow:
			self.paintGroupRow(painter, option, index)
			return None

		note_count = rowDataX.get('note_count')
		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					noteIcon = self._icon_grey
				else:
					noteIcon = self._icon_yellow

				pos = (option.rect.x() + option.rect.width() / 2) - 6
				painter.drawPixmap(pos, option.rect.y()+3,  noteIcon)
		else:
			self.paintBackground(painter, option, index, colConfigX)


# merge this w ProjectStatus and shit
class TaskUserColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'code': 'usernames',
        'width': 69,
        'name': 'usernames',
        'nicename': 'Artist',
        'cellContextMenu': task_menu.TaskUserMenu,
        'showMenuOnDoubleClick': True
    }

"""
# s7lv1a
import qshot.qgrid2.data
class BidDaysCell(qshot.qgrid2.data.Cell):
	def set_data(self):
		sourcedata = self._rowSourceData
		if qshot._REAL_BID:
			self.value = sourcedata['bid_days']
		else:
			bid1, bid2 = sourcedata['bid_days'], sourcedata['bid2']
			self.value = bid2 or bid1

		if self.value in ('',None,0):
			self.value_display = ''
			self.value_sort = 'zzzZZZzzz'
		else:
			self.value_display = str(self.value)
			self.value_sort = str(self.value)
		return self.value_display

class RemainingCell(qshot.qgrid2.data.Cell):
	def set_data(self):
		sourcedata = self._rowSourceData
		if qshot._REAL_BID:
			self.value = sourcedata['remaining']
		else:
			bid2, adj, work = ((sourcedata['bid2'] or sourcedata['bid_days']) or 0,
			                   sourcedata['days_adjust'] or 0,
			                   sourcedata['worked'] or 0)
			self.value = bid2 + adj - work

		if self.value in ('',None,0):
			self.value_display = ''
			self.value_sort = 'zzzZZZzzz'
		else:
			self.value_display = str(self.value)
			self.value_sort = str(self.value)
		return self.value_display

class Remaining2Cell(qshot.qgrid2.data.Cell):
	def set_data(self):
		sourcedata = self._rowSourceData
		self.value = sourcedata['remaining']
		if self.value in ('',None,0):
			self.value_display = ''
			self.value_sort = 'zzzZZZzzz'
		else:
			self.value_display = str(self.value)
			self.value_sort = str(self.value)
		return self.value_display
"""
import qshot.qgrid2.delegates as dlg
import qshot.scratch
from qshot.qt import Qt, QtCore, QtGui
class FunkyDelegate(dlg.BaseDelegate):
	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
	                  fontColor, marginLeft=0, marginRight=0,
	                  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		rect = option.rect
		height = rect.height()
		painter.save()
		try:
			painter.setPen(fontColor.toRgb()) # cache this! # fontColor.toRgb().red(),fontColor.toRgb().green(),fontColor.toRgb().blue()
		except:
			painter.setPen(fontColor)

		vertical_align = Qt.AlignTop
		horizontal_align = Qt.AlignRight
		col = self.columnSingle.code

		if col=='bid_days':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowDataX['bid_days']
			else:
				bid1, bid2 = rowDataX['bid_days'], rowDataX['bid2']
				value = (bid2 or bid1) or None

		elif col=='bid2' and qshot._SYLVIAS_HACK:
			if not qshot._REAL_BID:
				value = rowDataX['bid2']
			else:
				value = None

		elif col=='remaining':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowDataX['remaining']
			else:
				bid2, adj, work = ((rowDataX['bid2'] or rowDataX['bid_days']) or 0,
					               rowDataX['days_adjust'] or 0,
					               rowDataX['worked'] or 0)
				value = bid2 + adj - work

		elif col=='remaining2':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				if rowDataX['bid2']:
					bid2, adj, work = ((rowDataX['bid2'] or rowDataX['bid_days']) or 0,
						               rowDataX['days_adjust'] or 0,
						               rowDataX['worked'] or 0)
					value = bid2 + adj - work
				else:
					value = None
			else:
				value = None
		text = '' if value in ('', None, 0) else str(value)

		paintRect = QtCore.QRect(rect.x() + 2 + marginLeft,
		                         rect.y() + 2,
		                         rect.width() - 4 - (marginLeft + marginRight),
		                         height - 4)
		painter.setClipRect(paintRect)
		painter.drawText(paintRect, vertical_align | horizontal_align, text)

		painter.restore()