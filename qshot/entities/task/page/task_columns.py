import sys
from qshot.qt import QtGui, QtCore, Qt
import qshot.configg.gui as QCONFIG2
import qshot.icons2 as qicons
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.config_tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
#import qshot.gui.menus
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.entities.prettydate as prdate
import qshot.entities.task.page.task_cell as task_cell
import qshot.entities.task.page.task_menu as task_menu
import qshot.entities.task.page.task_summary as task_summary
from qshot.gui.columns.status import StatusColumn
from qshot.entities.version.page.version_cell import VersionColumn, VersionErrorsColumn

class ColumnConfig(qgrid_columns.ColumnConfig2):

	def getColumnsData(self):
		gridConfig = self.gridConfig
		isSubTab = self.gridConfig['config_page'].is_subtab

		columnConfig = [
			('hack',          '.',         'str',        False, {'hidden':True, 'private':True}),
		    ('SORT_FIELD',   '',           'int',        False, {'hidden':True, 'private':True}),
			('thumbnail',     '',          'filmstrip',  False, {}),
			('id',            '',          'id',         False, {'hidden': True}),
		    #('projectname',   'Project',   'str',        False, {'hidden': isSubTab, 'private': isSubTab}),
		    TaskProjectColumn(),
		    TaskLinkColumn('link'),

		    ('asset_type',   'Asset Type',   'str',      False  , {'hidden': True}),

			('asset_id',           '',          'int',       False,   {'columnGroup':'Auditing', 'hidden': True}),
			('shot_id',            '',          'int',       False,   {'columnGroup':'Auditing', 'hidden': True}),
			('int1',            'Ms Unique Id', 'int',       True,   {'columnGroup':'Auditing', 'hidden': True}),
			#('sequence_id',            '',          'id',       False,   {'hidden': True}),

		    TaskCodeColumn('code', 'nAmE'),
		    TaskStepColumn2018(gridConfig=gridConfig),
		    TaskCodeColumn(gridConfig=gridConfig),
		    TaskNoteCountColumn(gridConfig=gridConfig),
		    StatusColumn(cellContextMenu=task_menu.TaskStatusMenu),

		    ('usernames',    'Artist',          'str',     True  , {'cellContextMenu': task_menu.TaskUserMenu,
		                                                            'showMenuOnDoubleClick': True}),
		    ('priority',     '',                'int',     True  , {}),
		    ('custom_task',  '',                'bool',    True  , {'hidden':True}),

		    ('bid_days',     'Bid Days',        'float',   True  , {}),
		    ('days_adjust',  'Days Adjust',     'float',   True  , {}),
		    ('worked',      'Worked Days',     'float',   True   , {}),
		    ('remaining',   'Remaining Days',  'float',   True   , {}),

		    ('status_changed_by', '',   'str',       False  , {'hidden':False}),
		    ('status_changed',   '',    'date',      False  , {'hidden':False, 'width':75}),

			('start_date',    '',       'datetime',        False,
		            {'wordwrap': True,
		             'hidden': True,
		             'cellDelegateClass': icon_columns.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True,
		             }),

			('due_date',      'Deadline',          'datetime', False,
		            {'wordwrap': True,
		             'cellDelegateClass': icon_columns.IconTextDelegate,
		             'cellContextMenu': task_menu.TaskDateMenu,
		             'showMenuOnDoubleClick': True}),
		]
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

	def setHeaderToolTips(self):
		schedule = """<hr><b>Bid Days:</b><br>
The estimated time each task should take. For shot tasks, this indicates the
total amount of work for the entire sequence - not each individual shot. This
estimate is usually made by the production manager.
<br>
<br>
<b>Days Adjust:</b><br>
Adds o subtracts time from the Bid Days value. The total amount of time given
to a task is <i>Bid Days + Days Adjust.</i><br>
<br>
<br>
<b>Worked Days:</b>
The number of days that has been spent on a task  - or on the corresonding
step for <i>all</i> shots in a sequence. These numbers are extracted from Tripletex.

<b>Remaining Days:</b>
The number of days that remain on a task step - or on that step for <i>all</i> shots in a
sequence. This is calculated by subtracting the number of <i>Worked</i>
days from the value of <i>Bid Days + Days Adjust.</i>.
"""
		columns = self.columns_by_name
		for code in ('bid_days', 'days_adjust', 'worked', 'remaining'):
			columns[code]['headerToolTip'] = schedule
			columns[code]['tooltip'] = schedule





class TaskCodeColumn(icon_columns.IconColumn):
	_defaults = {
        'datatype': 'str',
        #'name': 'code',
        'editable': True,
	    'hidden': True,
        #'nicename': 'Name',
        #'cellDelegateClass': icon_columns.IconTextDelegate,
        'cellContextMenu': None
    }

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX[colConfigX.code] or ''
		entry = {
			'value':   code.replace('_',' '),
			'display': 'ts:'+code,
			'group':   code,
		    'hello':   '3d22i'}
		#img = self._icons.get(rowDataX['link_type'])
		#entry['pixmap'] = self.cachedPixmap(img) if img else None
		return entry


class TaskProjectColumn(icon_columns.IconColumn):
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
			icon = api_project.get_project_icon(projectname)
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


class TaskLinkColumn(icon_columns.IconColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = {
			'datatype': '  str',
			'name':        'Link',
			'nicename':    'Link',
			'copyable':    False,
			'cellDelegateClass': icon_columns.IconTextDelegate
		}
		super(TaskLinkColumn, self).__init__(*args, **kwargs)
		self._iconCache = {
		        'Asset': qicons.shotgun.Asset.QPixmap,
		        'Shot': qicons.shotgun.Shot.QPixmap,
		        'Sequence': qicons.qshot.Sequence.QPixmap
		    }

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX['code'].split(':')[0]
		code = code.split('_')
		if ':' in code[-1]:
			code[-1] = code[-1]
		code = '_'.join(code[:-1])

		if not code:
			entry = self._empty
		else:
			entry = {
				'value':   code,
				'display': code,
				'group':   code,
				'sort':    code.lower(),
				'pixmap':  self._iconCache[rowDataX['link_type']],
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


class TaskNoteCountColumn(qgrid_columns.Column):
	def __init__(self, *args, **kwargs):

		self._defaults = {
			'datatype': 'str',
			'code': 'note_count',
			'name': 'Notesx',
			'editable': False,
			'hidden': False,
			'nicename': 'Notes',
			'cellDelegateClass': TaskNoteCountDelegate,
			'html': True,
			'wordwrap': True,
			'cellContextMenu': None
		}
		super(TaskNoteCountColumn, self).__init__(*args, **kwargs)



class TaskStepColumn2018(qgrid_columns.Column):

	_defaults = {
        'datatype': 'str',
        'name': 'step',
        'editable': False,
	    'hidden': True,
        'nicename': 'Step',
        'cellDelegateClass': icon_columns.IconTextDelegate,
        #'cellContextMenu': None
    }
	_steps = {}
##	_icons = {
##        'Asset': qicons.shotgun.Asset,
##        'Shot': qicons.shotgun.Shot,
##        'Sequence': qicons.qshot.Sequence
##    }
	#def __init__(self, code, **kwa)

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		col = colConfigX.code
		step = rowDataX['step']
		if step not in self._steps:
			allSteps = config_tasks.STEPS3._all
			if step not in allSteps:
				self._steps[step] = {
				    'value': step,
				    'display': step.capitalize(),
				    'sort': 'zzzZZZzzz',
				    'icon': None,
				    'hello': '0fale1'
				}
			else:
				cnf = allSteps[step]
				self._steps[cnf.code] = {
				    'value': cnf,
				    'display': cnf.name,
				    'sort': '%06d' % cnf.weight,
				    'pixmap': cnf.icon.QPixmap,
				    'hello': 'k93ued'
				}
		return self._steps[step]
##		else:
##			step
##		value = rowDataX[colConfigX.code] or ''
##		stepconf = s
##		entry = {
##			'value':   value,
##			'display': value,
##			'group':   value,
##		    'hello':   '203ud'
##		}
##		if step not in self._icons:
##			step
##		icon = self._steps[step]
##		img = self._icons.get(step)
##		entry['pixmap'] = self.cachedPixmap(img) if img else None
##		return entry


# merge this w ProjectStatus and shit
class TaskStepColumn(qgrid_columns.Column):
	_statuses = config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        'cellDelegateClass': icon_columns.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
	    'editable': True
    }
	def __init__(self, *args, **kwargs):
		super(TaskStepColumn, self).__init__(*args, **kwargs)


class TaskStepColumn3(qgrid_columns.Column):
	'''only used by TaskStatus. Doing refactory to replace steps1 w steps3'''
	_statuses = config_tasks.get_statuses('Task', '',  '')
	_defaults = {
        'datatype': 'str',
        'code': 'step',
        'width': 74,
        'name': 'step',
        'nicename': 'Step', # clean up this mess, Name is Name, not NiceName BABABABAHWSHSD
        #'listValues': [st.name for st in _statuses],
        #'cellClass': task_cell.StepCell3,
        'cellDelegateClass': icon_columns.IconTextDelegate,
        'cellContextMenu': None,
        'tooltip': 'Pipeline Step',
    }

##	def __init__(self, *args, **kwargs):
##		super(TaskStepColumn, self).__init__(*args, **kwargs)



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
