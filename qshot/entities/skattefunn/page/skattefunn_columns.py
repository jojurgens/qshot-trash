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
		"""
		id          = sq.Column(sq.Integer, primary_key=True)
		projectname = sq.Column(sq.Unicode(128))
		ac_label    = sq.Column(sq.Unicode(235))
		ac_number   = sq.Column(sq.Integer)
		comment     = sq.Column(sq.Unicode(1234))
		username    = sq.Column(sq.Unicode(128))
		date        = sq.Column(sq.Date)
		hours       = sq.Column(sq.Float)
		fm          = sq.Column(sq.Integer)
		tt          = sq.Column(sq.Integer)
		key         = sq.Column(sq.String(32))
		year        = sq.Column(sq.Integer)
		month       = sq.Column(sq.Integer)
		day         = sq.Column(sq.Integer)
		"""
		self._columns_config = [
			# code               name                 dtype       editable hidden/config
			['id',               '',                  'id',       False,   True],
			['fm',               '',                  'id',       False,   True],
			['tt',               '',                  'id',       False,   True],
			['source',           '',                  'str',      False,   {'dataSetter': self.dataSetter_source}],
			['code',             '',                  'str',      False,   False],
			['key',              '',                  'str',      False,   False],
			['projectname',      'Project',           'str',      False,   {'dataSetter': self.dataSetter_capitalize}],
			['ac_label',         'Activity',          'str',      False,   {'dataSetter': self.dataSetter_capitalize}],
			['ac_number',        'Activity Number',   'str',      False,   True],
			['username',         'User',              'str',      False,   False],
			['date',             '',                  'date',     False,   False],
			['month',            '',                  'int',      False,   True],
			['day',              '',                  'int',      False,   True],
			['hours',            'Hours',             'float',    False,   False],
			['comment',          '',                  'str',      False,   False],
		]
		for col in self._columns_config:
			if col[-1] in (True, False):
				col[-1] = {'hidden': col[-1]}
			col[-1]['cellDelegateClass'] = WorkDelegate
			col[-1]['validateColumn'] = workValidator

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {' ': 30,
									'code': 100,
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

	def dataSetter_source(self, x, xx, colConfigX, rowDataX):
		what = 'tt' if rowDataX['tt'] else 'qr'
		return {'value': what, 'display': what}

	def dataSetter_date(self, x, xx, colConfigX, rowDataX):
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

	def dataSetter_capitalize(self, x, xx, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		return {
			'value': value,
			'display': value.capitalize()
		}

	def metadata_dataSetter(self, x, xx, colConfigX, rowDataX):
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