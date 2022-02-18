# coding: utf-8
from __future__ import division
import json, pprint
from datetime import date, timedelta
import qshot
from qshot.qt import QtGui, Qt
import qshot.qgrid.columns as qgrid_columns
import qshot.gui.columns.icon_columns as icon_columns
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.formatters as frm
import qshot.gui.widgets.value_widgets as value_widgets
import qshot.entities.skattefunn.page.skattefunn_config as conf
import qshot.entities.skattefunn.page.skattefunn_actions as ac

import qshot.icons2 as qicons
TT_ICON = qicons.logos.tripletex_16.QPixmap
FM_ICON = qicons.logos.filemaker_16.QPixmap

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		auditing = {'hidden': True, 'columnGroup': 'Auditing'}
		qclock = gridConfig.get('showingInQClock', False)
		self._columns_config = [
			# code               name                 dtype       editable hidden/config
			['source',           ' ',                 'str',      False,   {'dataSetter': self.dataSetter_source,
																			'cellDelegateClass': icon_columns.IconTextDelegate}],
			['projectname',      '',                  'str',      False,   False],
			['ac_category',      'Activity\nCategory','str',      False,   True],
			['ac_label',         'Activity\nLabel',   'str',      False,   True],
			['hrs_label',        'Label',             'str',      False,   False],
			['ac_name',          'Activity\nName',    'str',      False,   True],
			['hrs_name',         'Name',              'str',      False,   True],
			['ac_id',            'Activity\nId',      'int',      False,   True],
			['ac_number',        'Activity\nNumber',  'int',      False,   True],
			['username',         'User',              'str',      False,   False],#{'dataSetter': self.dataSetter_user}],
			['date',             '',                  'date',     False,   {'dataSetter': self.dataSetter_date}],
			['month',            '',                  'int',      False,   {'dataSetter': self.dataSetter_month}],
			['day',              '',                  'int',      False,   True],
			['hours',            'TT/Qore\nHours',    'float',    False,   False],
			['ignore',           '',                  'bool',     True,    False],
			['skattefunny',      'Skatte\nFunny',     'bool',     True,    False],
			['skattehours',      'Skatte\nHours',     'float',    True,    {'singleClick': True,
																			'cellContextMenu': skattehoursMenuFactory,
																			'cellDelegateClass': SkatteHoursDelegate
																			}],
			['skatteproject',   u'Skatte\nProject',   'str',      True,    {#'dataSetter': self.dataSetter_skatteProject,
																			'cellContextMenu': projectMenuFactory,
																			'showMenuOnDoubleClick': True,
																			'cellDelegateClass': ProjectDelegate}],
			['skatteactivity',   u'Skatte\nDelmål',   'str',      True,    {'dataSetter': self.dataSetter_activity,
																			'cellContextMenu': activityMenuFactory,
																			'showMenuOnDoubleClick': True,
																			'cellDelegateClass': ActivityDelegate}],
			['comment',          'TT/Qore\nComment',   'str',     False,   False],
			['skattecomment',    'Skatte\nComment',    'str',     True,    False],

			['code',             '',                  'str',      False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['id',               'Qshot\nid',         'id',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['fm',               'Qa_hours\nid',      'id',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['tt',               'tt csv\nline',      'id',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['key',              '',                  'str',      False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['user_id',          'User\nid',         'int',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['user_fm',          'User\nfm',         'int',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['project_id',       'Project\nid',      'int',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
			['project_fm',        'User\nfm',        'int',       False,   {'hidden': True, 'columnGroup': 'Auditing'}],
		]

		for col in self._columns_config:
			if isinstance(col, list):
				code, name, dtype, editable, config = col
				if config in (True, False):
					config = col[-1] = {'hidden': col[-1]}
				if dtype != 'bool' and not col[-1].get('cellDelegateClass'):
					col[-1]['cellDelegateClass'] = SkatteFunnyDelegate
				if (dtype=='str' and 'dataSetter' not in config
					and code not in ('source', 'skatteactivity', 'comment', 'skattecomment')):
					config['dataSetter'] = self.dataSetter_capitalize

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'ac_label': 215,
									'hrs_label': 215,
									'ac_name': 215,
									'hrs_name': 215,
									'ac_number': 58,
									'ac_category': 51,
									'ac_number': 58,
									'code': 407,
									'comment': 654,
									'created_at': 80,
									'created_by_str': 59,
									'date': 65,
									'day': 37,
									'fm': 44,
									'hours': 46,
									'ignore': 37,
									'key': 52,
									'month': 37,
									'projectname': 177,
									'skatteactivity': 158,
									'skatteproject': 60,
									'skattecomment': 99,
									'skattefunny': 42,
									'skattehours': 46,
									'source': 25,
									'tt': 41,
									'updated_at': 60,
									'updated_by_str': 61,
									'username': 70},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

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
		return {
			'value': what,
			'display': '',
			'group': 'Tripletex' if what=='tt' else 'Qore',
			'pixmap': TT_ICON if what=='tt' else FM_ICON
		}

	def dataSetter_user(self, x, xx, colConfigX, rowDataX):
		user = rowDataX['username']
		return {'value': user, 'display': (user or '').split(' ')[0]}

	def dataSetter_month(self, x, xx, colConfigX, rowDataX):
		return {
			'value': rowDataX['month'],
			'group': rowDataX['date'].strftime('%m'),
			'display': rowDataX['date'].strftime('%b')
		}

	def dataSetter_date(self, x, xx, colConfigX, rowDataX):
		value = date(rowDataX['year'], rowDataX['month'], rowDataX['day'])
		today = date.today()
		datestr = value.strftime('%b %d')

		return {
			'value': value,
			'display': '',
			'display': datestr,
			'cellData-hello':   '1ee',
			'group': date.strftime(value, '%A, %b %d'),
			'groupSort': value, # this not working - shows month number not string
			'sort': date.strftime(value, '%Y-%m-%d')
		}

	def dataSetter_capitalize(self, x, xx, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		return {
			'value': value,
			'display': value.capitalize() if isinstance(value, basestring) else 'KRISEPIKK'
		}


class SkatteHoursDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(SkatteHoursDelegate, self).__init__(*args, **kwargs)
		self._grey = QtGui.QColor(150,150,150)
		self._highlighted = QtGui.QColor('yellow')
		self._error = QtGui.QColor('red')

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		args = {k: v for k, v in locals().items() if k!='self'}
		fontColor, bgColor = super(SkatteHoursDelegate, self).getColors2019(**args)
		if rowDataX['ignore'] and rowDataX['skattefunny']:
			fontColor = self._error
		elif rowDataX['skattefunny']:
			fontColor = self._highlighted
		elif rowDataX['ignore']:
			fontColor = self._grey
		return fontColor, bgColor


class SkatteFunnyDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(SkatteFunnyDelegate, self).__init__(*args, **kwargs)
		self._grey = QtGui.QColor(150,150,150)
		self._highlighted = QtGui.QColor('lightblue')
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


class ProjectDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(ProjectDelegate, self).__init__(*args, **kwargs)
		self._colors = {
			'batch':     QtGui.QBrush(QtGui.QColor(80, 104, 166)),
			'realtime':  QtGui.QBrush(QtGui.QColor(159, 79, 79)),
			'fontColor': QtGui.QColor('white'),
		}
	def getColors2019(self, painter, option, index,  columnConfig,
	                           itemX, colConfigX, rowDataX, cellDataX):
		value = rowDataX[colConfigX.code]
		fontColor, backgroundColor = super(ProjectDelegate, self)\
			.getColors2019(painter, option, index, colConfigX)

		fontColor = self._colors['fontColor']
		if value:
			backgroundColor = self._colors[value]
		return fontColor, backgroundColor


def activityMenuFactory(view):
	values = []
	for key, display, _ in conf.NAMES:
		pixmap = QtGui.QPixmap(12, 12)
		pixmap.fill(QtGui.QColor(conf.COLORS[key][0]))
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


def projectMenuFactory(view):
	values = []
	for name, color in [('batch', 'lightblue'),
						('realtime', 'lightgreen')]:
		pixmap = QtGui.QPixmap(12, 12)
		pixmap.fill(QtGui.QColor(color))
		icon = QtGui.QIcon()
		icon.addPixmap(pixmap)
		values.append({
			'key': name,
			'display': name,
			'icon': icon
		})
	menu = value_widgets.CellValueMenu(view,
									   dataFormat = 'dict',
									   displayKey = 'display',
									   saveKey = 'key',
									   showAddAction = False,
									   data = values)
	return menu

def skattehoursMenuFactory(view):
	values = []
	for i in range(1, 11)[::-1]:
		v = i * 10
		values.append({
			'value': v,
			'display': '%i %%' % v
		})
	class Bababababa(value_widgets.CellValueMenu):
		# fix later - CellValueMenu should take selected cell as argument, and callable as value
		def emitSave(self, value):
			for e in self._entities:
				if e['skattehours']:
					newValue = e['hours'] / 100 * value
					# Fix batch save later
					self.signal_command.emit('youFuckingMoron', {
						'colname': 'skattehours',
						'ids': [e['id']],
						'value': str(newValue), #'%i: %s (%s)' % (e['id'], newValue, value)})
						})

	menu = Bababababa(view,
					  dataFormat = 'dict',
					  displayKey = 'display',
					  saveKey = 'value',
					  showAddAction = False,
					  data = values)
	return menu


##from qshot import api
##class ProjectColumn(qgrid_columns.Column):
##	# based on TaskProjectColumn
##	_projectIcons = {}
##	_projectIcons_notScaled = {}
##	_iconScale = 14
##	_iconScaleBig = 18
##
##	def __init__(self, *args, **kwargs):
##		self._defaults = {
##			'datatype': '  str',
##			'name':        'projectname',
##			'nicename':    'Project',
##			'copyable':    True,
##			'cellDelegateClass': icon_columns.IconTextDelegate_scaleIcon
##		}
##		super(ProjectColumn, self).__init__(*args, **kwargs)
##
##	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
##		projectname = rowDataX['projectname']
##		if rowDataX['project_id']:
##			if projectname not in self._projectIcons:
##				if projectname:
##					icon = api.project.get_project_icon({'code': projectname,
##														 'id': rowDataX['project_id']})
##				else:
##					icon = None
##					projectname = ''
##
##				if icon:
##					icon = icon.QPixmap
##					self._projectIcons_notScaled[projectname] \
##						= icon.scaled(self._iconScaleBig, self._iconScaleBig,
##									  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
##
##					self._projectIcons[projectname] \
##						= icon.scaled(self._iconScale, self._iconScale,
##									  Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
##				else:
##					self._projectIcons[projectname] = None
##					self._projectIcons_notScaled[projectname] = None
##
##		entry = {'value':   projectname,
##				 'display': projectname.capitalize().replace('_',' '),
##				 'group':   projectname,
##				 'sort':    projectname,
##				 'pixmap':  self._projectIcons.get(projectname),
##				 'pixmap_big':  self._projectIcons_notScaled.get(projectname),
##				 'hello':   'e0ejf0e'}
##		return entry