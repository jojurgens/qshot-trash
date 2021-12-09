import json, pprint
from datetime import date, timedelta
import qshot
from qshot.qt import QtGui
from qshot.entities.task.page import task_columns
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.formatters as frm

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		auditing = {'hidden': True, 'columnGroup': 'Auditing'}
		qclock = gridConfig.get('showingInQClock', False)
		self._columns_config = [
			# code               name                 dtype       editable hidden/config
			('id',               '',                  'id',       False,   {'hidden': qclock}),
			('fm',               '',                  'id',       False,   {'hidden': qclock}),
			('code',               '',                'str',      False,   {'hidden': True}),
			('fm_project_name',   'Project',          'str',      False,   {'hidden': False}),
			('fm_category_label', 'Category',         'str',      False,   {'hidden': qclock,
																			'dataSetter': self.dataSetter_capitalize}),
			('fm_activity_label', 'Activity',         'str',      False,   {'dataSetter': self.dataSetter_capitalize}),
			('fm_username',       'User',             'str',      False,   {'hidden': qclock}),
			#('year',               '',                'int',      False,   True),
			#('month',              '',                'int',      False,   True),
			#('day',                '',                'int',      False,   True),
			('date',               '',                'date',     False,   {'hidden': qclock,
																			'dataSetter': self.dataSetter_date}),
			('hours',              '',                'float',    True,    {'singleClick': qclock, 'multiEdit':False}),
			('comment',            '',                'str',      True,    {'singleClick': qclock, 'multiEdit':False}),
			('status',             '',                'str',      False,   {'hidden': qclock}),
			('fm_project_id',      '',                'int',      False,   auditing),
			('fm_employee_id',     '',                'int',      False,   auditing),
			('fm_activity_id',     '',                'int',      False,   auditing),
			('fm_activity_ended',  '',                'bool',     False,   auditing),
			('user_id',            '',                'int',      False,   auditing),
		    ('task_id',            '',                'int',      False,   auditing),
		    ('qs_meta',            'Metadata',        'str',      False,  {'hidden': True,
																		   'columnGroup': 'Auditing',
																		   'showCellTooltip': True,
																		   'dataSetter': self.metadata_dataSetter})
		]
		for col in self._columns_config:
			col[-1]['cellDelegateClass'] = WorkDelegate
			col[-1]['validateColumn'] = workValidator

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {' ': 30,
									'code': 381,
									'comment': 175,
									'created_at': 86,
									'fm_activity_id': 62,
									'fm_activity_label': 199,
									'fm_employee_id': 59,
									'fm_project_name': 150,
									'fm_username': 70,
									'date': 80,
									'hours': 49},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def dataSetter_date(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = date(rowDataX['year'], rowDataX['month'], rowDataX['day'])
		today = date.today()
		if value == date.today():
			datestr = 'Today'
		elif value == today-timedelta(days=1):
			datestr = 'Yesterday'
		elif value.month==rowDataX['month']:
			datestr = value.strftime('%a, %b %d')
		elif value.year==today.year:
			datestr = value.strftime('%b %d')
		elif value.year==today.year:
			datestr = value.strftime('%b %d, %Y')

		return {
			'value': value,
			'display': datestr,
			'cellData-hello':   'weow313e1',
			'sort': date.strftime(value, '%Y-%m-%d')
		}

	def dataSetter_capitalize(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		return {
			'value': value,
			'display': value.capitalize()
		}

	def metadata_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		if rowDataX['_metadata']:
			meta = json.loads(rowDataX['_metadata'])
			text = '<pre>%s</pre>' % pprint.pformat(meta)
			return {
			     'value': text,
			     'display': text
		}
		else:
			return qgrid_columns.EMPTY_CELL


def workValidator(widget, rowData, value):
	if rowData.get('fm_activity_ended'):
		QtGui.QMessageBox.warning(widget, 'Ended Activity',
								  'This activity has been closed in Qore',
								  QtGui.QMessageBox.Ok)
		return False, value, ''
	return True, value, ''

class WorkDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(WorkDelegate, self).__init__(*args, **kwargs)
		self._grey = QtGui.QColor(150,150,150)

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = super(WorkDelegate, self).getColors2019(**args)
		if rowDataX.get('fm_activity_ended'):
			fontColor = self._grey
		return fontColor, bgColor