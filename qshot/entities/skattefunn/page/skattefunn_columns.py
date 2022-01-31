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
			['code',             '',                  'str',      False,   True],
			['key',              '',                  'str',      False,   True],
			['project',          '',                  'str',      False,   {'dataSetter': self.dataSetter_capitalize}],
			['ac_label',         'Activity',          'str',      False,   {'dataSetter': self.dataSetter_capitalize}],
			['ac_number',        'Activity Number',   'int',      False,   True],
			['username',         'User',              'str',      False,   {'dataSetter': self.dataSetter_user}],
			['date',             '',                  'date',     False,   {'dataSetter': self.dataSetter_date}],
			['month',            '',                  'int',      False,   True],
			['day',              '',                  'int',      False,   True],
			['hours',            'Logged\nHours',     'float',    False,   False],
			['ignore',           '',                  'bool',     True,    False],
			['skattefunny',      'Skatte\nFunny',     'bool',     True,    False],
			['skattehours',      'Skatte\nHours',     'float',     True,    False],
			['skatteactivity',   'Skatte\nActivity',  'bool',     True,    False],
			['comment',          'tt/qore\nComment',   'str',     False,   False],
			['skattecomment',    'Skatte\nComment',    'str',     False,   False],
		]

		for col in self._columns_config:
			if col[-1] in (True, False):
				col[-1] = {'hidden': col[-1]}
			if col[2] != 'bool':
				col[-1]['cellDelegateClass'] = SkatteFunnyDelegate
			col[-1]['validateColumn'] = rowValidator

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'ac_label': 204,
									'code': 72,
									'comment': 654,
									'created_at': 86,
									'date': 65,
									'day': 20,
									'fm': 38,
									'hours': 38,
									'month': 25,
									'project': 116,
									'skatteactivity': 147,
									'skattecomment': 10,
									'source': 37,
									'username': 49},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def dataSetter_source(self, x, xx, colConfigX, rowDataX):
		what = 'tt' if rowDataX['tt'] else 'qr'
		return {'value': what, 'display': what}

	def dataSetter_user(self, x, xx, colConfigX, rowDataX):
		user = rowDataX['username']
		return {'value': user, 'display': user.split(' ')[0]}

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


def rowValidator(widget, rowData, value):
	return True, value, ''

class SkatteFunnyDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(SkatteFunnyDelegate, self).__init__(*args, **kwargs)
		self._grey = QtGui.QColor(150,150,150)
		self._highlighted = QtGui.QColor('yellow')
		self._error = QtGui.QColor('red')

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = super(SkatteFunnyDelegate, self).getColors2019(**args)
		if rowDataX['ignore'] and rowDataX['skattefunny']:
			fontColor = self._error
		elif rowDataX['skattefunny']:
			fontColor = self._highlighted
		elif rowDataX['ignore']:
			fontColor = self._grey
		return fontColor, bgColor