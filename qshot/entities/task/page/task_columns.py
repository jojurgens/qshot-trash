import os, sys
edit = True
import qshot.config_tasks as config_tasks
import qshot.qgrid.columns as qgrid_columns
import qshot.entities.qgrid
import qshot.qgrid.data
import qshot.entities.prettydate as prdate
import qshot.entities.task.page.task_cell as task_cell #import task_cell.TaskCodeColumn, task_cell.TaskStatusColumn, task_cell.TaskStepColumn, task_cell.TaskUserColumn
import qshot.entities.task.page.task_summary as task_summary
import qshot.entities.task.page.task_menu as task_menu
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.gui.columns.entity_columns import PriorityDelegate
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.configg.gui as QCONFIG2
import qshot.icons2 as qicons
from qshot.qt.color import Color2

IS_DEV = False

TIP = """<hr><b>Default Days:</b>
The default estimate of how long each step on each sequence
should take. This is calculated automatically by Qshot based
on various mathematical rules.

<b>Worked Days:</b>
The number of days that has been spent on a task step on <i>all</i>
 shots in a sequence. These numbers are extracted from Tripletex,
and so may not be available on older tasks.

<b>Remaining Days:</b>
The number of days that remain on a task step on <i>all</i> shots in a
sequence. This is calculated by subtracting the number of <i>Worked</i>
days from the <i>Default</i> Days.
"""

##<b>Estimated Days:</b>
##The actual amount of time a sequence step has been given by the
##scheduling monkey (usually done in Microsoft Project). This will
##decrease as less and less time remains. The number is updated
##irregularly, so the column is hidden by default.

class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None, **swallow):

		self.args = {
		    'gridConfig': gridConfig or {},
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
		                            'projectname': 48,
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
		                            'worked': 36},
		'columns_hide': {}
		}
		defaultWidths = self.args['defaultColumnWidths']

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'hidden':True, 'private':True}),
			('SORT_FIELD',   '',          'int',      False,   {'hidden':True, 'private':True}),
			TaskThumbnailColumn(width=defaultWidths['thumbnail'],
		                        gridConfig=gridConfig),
			('id',            '',          'id',       False,   {'hidden': True}),
		    ('projectname',   'Project',   'str',      False  , {}),

		    ('link',    'Link',          'str',        False,
		            {'cellClass':task_cell.TaskLinkCell,
		             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate
		             }),
		    ('asset_type',   'Asset Type',   'str',      False  , {'hidden': True}),

			('asset_id',            '',          'id',       False,   {'hidden': True}),
			('shot_id',            '',          'id',       False,   {'hidden': True}),
			#('sequence_id',            '',          'id',       False,   {'hidden': True}),

		    ('seq_asstype',    'Sequence',          'str',        False,
		            {'cellClass':task_cell.TaskLinkSeqAssTypeCell, 'hidden':True}),

		    TaskStepColumn(gridConfig=gridConfig),
		    TaskCodeColumn(gridConfig=gridConfig),
		    TaskNoteCountColumn(gridConfig=gridConfig),
		    TaskStatusColumn(gridConfig=gridConfig),
		    TaskUserColumn(gridConfig=gridConfig),

		    ('priority',     '',                'int',     True  , {'cellDelegateClass': PriorityDelegate}),
		    ('custom_task',  '',                'bool',    True  , {'hidden':True}),

		    ('bid_days',     'Bid Days',        'float',   True  , {'tip': TIP,
		                                                            'cellClass': BidDaysCell,
		                                                            'cellDelegateClass': FunkyDelegate}),
		    ('days_adjust',  'Days Adjust',     'float',   True  , {'tip': TIP}),
		    #('days_adjust2',  'Days Adjust 2',  'float',   True  , {'hidden':True, 'tip': 'The Days Adjust value for each individual shot'}),

##		    ('duration',   'Estimated Days',   'float',      True,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': False,
##		      'hidden': True,
##		      'tooltip': TIP}),

##		    ('duration_str',   'Assigned Time',   'str',      False,
##		     {'cellContextMenu': task_menu.TaskDateMenu,
##		      'showMenuOnDoubleClick': True,
##		      'align': 'right'}),

		    #('progress',   '',   'int',      True  , {}),
		    ('worked',     'Worked Days',     'float',   True  , {'tip': TIP}),
		    #('worked2',       'Worked 2',     'float',   True  , {'hidden':True, 'tip': 'The Worked value for each individual shot'}),
		    ('remaining',  'Remaining Days',  'float',   True  , {'tip': TIP,
		                                                          'cellClass': RemainingCell,
		                                                          'cellDelegateClass': FunkyDelegate}),

		    #('remaining2',    'Remaining 2',     'float',   True  , {'hidden':True, 'tip': 'The Remaining value for each individual shot'}),
		    #('remaining2',  'Remaining Days',  'float',   True  , {'tip': TIP}),

		    ('status_changed_by', '',   'str',      False  , {'hidden':False}),
		    ('status_changed',   '',   'date',      False  , {'hidden':False, 'width':75}),

			('start_date',    '',          'datetime',        False,
		            {'wordwrap': True,
		             'cellClass': prdate.TaskDateCell,
		             'hidden': True,
		             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True,
		             }),

			('due_date',      'Deadline',          'datetime', False,
		            {'wordwrap': True,
		             'cellClass': prdate.TaskDateCell,
		             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True}),

			#('sg',            'Shotgun Id',  'int',        False, {'hidden': not IS_DEV}),
			#('comment',       '',          'str',        edit , {'wordwrap': True})
		]
		if qshot._SYLVIAS_HACK:
			self._columns_config.extend([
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

		self.do_that_thing()
		self.columns_by_name['created_at']['hidden'] = False


class TaskCodeColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'name': 'code',
        'editable': True,
	    'hidden': True,
        'nicename': 'Name',
        'cellClass': task_cell.TaskCodeCell,
	    #'cellDelegateClass': task_cell.TaskCodeDelegate,
	    'html': True,
	    'wordwrap': True,
        'cellContextMenu': None
    }


class TaskNoteCountColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'code': 'note_count',
        'name': 'Notesx',
        'editable': False,
	    'hidden': False,
        'nicename': 'Notes',
	    'align': 'right',
        'cellClass': task_cell.TaskNoteCountCell,
	    'cellDelegateClass': task_cell.TaskNoteCountDelegate,
	    'html': True,
	    'wordwrap': True,
        'cellContextMenu': None
    }


class TaskSummaryColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'task',
        'name': 'task',
        'editable': False,
        'nicename': 'task',
        'cellClass': task_summary.TaskSummaryCell,
        'cellDelegateClass': task_summary.TaskSummaryDelegate,
        'cellContextMenu': task_menu.TaskSummaryMenu,
        'showMenuOnDoubleClick': True
    }

class TaskThumbnailColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'filmstrip',
        'name': 'thumbnail',
        'code': 'thumbnail',
        'editable': False,
        'nicename': 'Thumbnail',
        'cellClass': qshot.gui.datatypes.thumbnail.FilmStripCell,
        'cellContextMenu': None,
        'showMenuOnDoubleClick': False
    }


# merge this w ProjectStatus and shit
class TaskStepColumn(qgrid_columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
	    'editable': True
    }


class TaskStepColumn3(qgrid_columns.Column):
	'''only used by TaskStatus. Doing refactory to replace steps1 w steps3'''
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StepCell3,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
    }

##	def __init__(self, *args, **kwargs):
##		super(TaskStepColumn, self).__init__(*args, **kwargs)


# merge this w ProjectStatus and shit
class TaskStatusColumn(qgrid_columns.Column):
	_statuses = qshot.config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'status',
        'width': 69,
        'name': 'status',
        'nicename': 'Status',
        'listValues': [st.name for st in _statuses],
        'cellClass': task_cell.StatusCell,
        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
        'cellContextMenu': task_menu.TaskStatusMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }
##	def __init__(self, *args, **kwargs):
##		super(TaskStatusColumn,  self).__init__(*args, **kwargs)
##		#if self.editable is False:
##		self.cellContextMenu =  None


# merge this w ProjectStatus and shit
class TaskUserColumn(qgrid_columns.Column):
	_defaults = {
        'datatype': 'str',
        'code': 'usernames',
        'width': 69,
        'name': 'usernames',
        'nicename': 'Artist',
        #'listValues': [st.name for st in _statuses],
        #'cellClass': StatusCell,
        #'cellDelegateClass': IconTextDelegate,
        'cellContextMenu': task_menu.TaskUserMenu,
        'showMenuOnDoubleClick': True
        #'cellContextMenu': TaskStatusMenu
    }

import qshot.qgrid.data
class BidDaysCell(qshot.qgrid.data.Cell):
	def set_data(self):
		sourcedata = self._rowSourceData
		if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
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

class RemainingCell(qshot.qgrid.data.Cell):
	def set_data(self):
		sourcedata = self._rowSourceData
		if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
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

class Remaining2Cell(qshot.qgrid.data.Cell):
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

import qshot.qgrid.delegates as dlg
import qshot.scratch
from qshot.qt import Qt, QtCore, QtGui


class FunkyDelegate(dlg.BaseDelegate):
	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=Qt.AlignTop):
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

		rowData = data._rowSourceData
		if col=='bid_days':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowData['bid_days']
			else:
				bid1, bid2 = rowData['bid_days'], rowData['bid2']
				value = (bid2 or bid1) or None

		elif col=='bid2' and qshot._SYLVIAS_HACK:
			if not qshot._REAL_BID:
				value = rowData['bid2']
			else:
				value = None

		elif col=='remaining':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				value = rowData['remaining']
			else:
				bid2, adj, work = ((rowData['bid2'] or rowData['bid_days']) or 0,
					               rowData['days_adjust'] or 0,
					               rowData['worked'] or 0)
				value = bid2 + adj - work

		elif col=='remaining2':
			if not qshot._SYLVIAS_HACK or qshot._REAL_BID:
				if rowData['bid2']:
					bid2, adj, work = ((rowData['bid2'] or rowData['bid_days']) or 0,
						               rowData['days_adjust'] or 0,
						               rowData['worked'] or 0)
					value = bid2 + adj - work
				else:
					value = None
			else:
				value = None
		text = '' if value in ('', None, 0) else str(value)

		paintRect = QtCore.QRect(rect.x() + 2 + margin_left,
		                         rect.y() + 2,
		                         rect.width() - 4 - (margin_left + margin_right),
		                         height - 4)
		painter.setClipRect(paintRect)
		painter.drawText(paintRect, vertical_align | horizontal_align, text)

		painter.restore()