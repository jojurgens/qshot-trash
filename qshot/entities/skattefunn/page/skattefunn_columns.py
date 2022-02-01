import json, pprint
from datetime import date, timedelta
import qshot
from qshot.qt import QtGui, Qt
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.formatters as frm
import qshot.gui.widgets.value_widgets as value_widgets
import qshot.entities.skattefunn.page.skattefunn_config as conf
import qshot.entities.skattefunn.page.skattefunn_actions as ac

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		auditing = {'hidden': True, 'columnGroup': 'Auditing'}
		qclock = gridConfig.get('showingInQClock', False)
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
			['hours',            'TT/Qore\nHours',    'float',    False,   False],
			['ignore',           '',                  'bool',     True,    False],
			['skattefunny',      'Skatte\nFunny',     'bool',     True,    False],
			['skattehours',      'Skatte\nHours',     'float',    True,    True],#'validateColumn': self.setSkatteHours}],
			['skatteactivity',   'Skatte\nActivity',  'str',      True,    {'dataSetter': self.dataSetter_activity,
																			'cellContextMenu': activityMenuFactory,
																			'showMenuOnDoubleClick': True,
																			'cellDelegateClass': ActivityDelegate}],
			['comment',          'TT/Qore\nComment',   'str',     False,   False],
			['skattecomment',    'Skatte\nComment',    'str',     True,    False],
		]

		for col in self._columns_config:
			if col[-1] in (True, False):
				col[-1] = {'hidden': col[-1]}
			if col[2] != 'bool' and not col[-1].get('cellDelegateClass'):
				col[-1]['cellDelegateClass'] = SkatteFunnyDelegate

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

##	def setSkatteHours(self, widget, rowData, value):
##		if not rowData['skattefunny']:
##			set

	def dataSetter_activity(self, x, xx, colConfigX, rowDataX):
		value = rowDataX['skatteactivity']
		if not value:
			return qgrid_columns.EMPTY_CELL
		else:
			return {
				'value': value,
				#'sort': value,
				'display': conf.NAMES_DICT[value]['display']
			}

	def dataSetter_source(self, x, xx, colConfigX, rowDataX):
		what = 'tt' if rowDataX['tt'] else 'qr'
		return {'value': what, 'display': what}

	def dataSetter_user(self, x, xx, colConfigX, rowDataX):
		user = rowDataX['username']
		return {'value': user, 'display': user.split(' ')[0]}

	def dataSetter_date(self, x, xx, colConfigX, rowDataX):
		value = date(rowDataX['year'], rowDataX['month'], rowDataX['day'])
		today = date.today()
		datestr = value.strftime('%b %d')

		return {
			'value': value,
			'display': datestr,
			'cellData-hello':   '1ee',
			'group': date.strftime(value, '%m'),
			'groupSort': value, # this not working - shows month number not string
			'sort': date.strftime(value, '%Y-%m-%d')
		}

	def dataSetter_capitalize(self, x, xx, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		return {
			'value': value,
			'display': value.capitalize()
		}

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


class ActivityDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(ActivityDelegate, self).__init__(*args, **kwargs)
		self._brushes = {}
		for key, (fg, bg) in conf.COLORS.items():
			self._brushes[key] = QtGui.QBrush(QtGui.QColor(fg))

	def paint(self, painter, option, index):
		r = option.rect
		itemX, colConfigX, _, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index, cell)
		if not cellDataX['value']:
			self.paintBackground(painter, option, index, colConfigX)
			return

		r = option.rect
		fontColor, backgroundColor = self.getColors2019(painter, option, index, colConfigX)

		self.paintBackground(painter, option, index, colConfigX)
		if cellDataX['value']:
			self.paintBackground(painter, option, index, colConfigX)

			painter.fillRect(r.x()+1, r.y()+5, 13, 13,
			                 self._brushes[cellDataX['value']])
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x()+18,
			                 r.y() + 2,
			                 r.width() - 10,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 cellDataX['display'])

def activityMenuFactory(view):
	values = []
	for key, display, _ in conf.NAMES:
		pixmap = QtGui.QPixmap(12, 12)
		pixmap.fill(QtGui.QColor(conf.COLORS[key][0]));
		icon = QtGui.QIcon()
		icon.addPixmap(pixmap)
		values.append({
			'key': key,
			'display': display,
			'icon': icon
		})
	menu = value_widgets.CellValueMenu(view,
									   dataFormat = 'dict',
									   displayKey = 'display',
									   saveKey = 'key',
									   showAddAction = False,
									   data = values)
	return menu

