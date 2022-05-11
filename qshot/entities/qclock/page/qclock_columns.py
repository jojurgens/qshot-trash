from datetime import date
import qshot
from qshot.qt import QtGui
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates

class ColumnConfig(qgrid_columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		dayColumn = {
		    'dataSetter': self.daySetter,
		    'cellDelegateClass': DayDelegate,
			'toolTipSetter2019': self._dayToolTipSetter,
			'singleClick': True
		}
		self._columns_config = [
		    ('shittyRowHeightHack',' ',                 'filmstrip', False, {'width':50}),
			('id',                 '',                     'id',    False,  {'hidden': True}),
			('fm',                 '',                     'int',   False,  {'hidden': True}),
			('title',              'Project/Activity',     'float', True,   {'html': True, 'dataSetter': self.titleDataSetter, 'wordwrap': True}),
			('mon',                'Mon',                  'float', True,   dayColumn),
			('tue',                'Tue',                  'float', True,   dayColumn),
			('wed',                'Wed',                  'float', True,   dayColumn),
			('thu',                'Thu',                  'float', True,   dayColumn),
			('fri',                'Fri',                  'float', True,   dayColumn),
			('sat',                'Sat',                  'float', True,   dayColumn),
			('sun',                'Sun',                  'float', True,   dayColumn),
			('empty_spacer_hack',  ' ',                    'float', True,   {'dataSetter': self._emptySpacerHack}),

			('fm_activity_ended' , 'fm_actv\nended',       'bool',  False,  {}),
			('hrs_activity_label', 'hrs\nac label',        'str',   False,  {'wordwrap': True, 'html': True}),
			('hrs_activity_name' , 'hrs\nac name',         'str',   False,  {'wordwrap': True, 'html': True}),
			('fm_activity_id'    , 'fm\nac id',            'int',   False,  {}),
			('fm_activity_label' , 'fm\nac label',         'str',   False,  {'wordwrap': True, 'html': True}),
			('fm_activity_name'  , 'fm\nac name',          'str',   False,  {'wordwrap': True, 'html': True}),
			('fm_activity_number', 'fm\nac number',        'int',   False,  {}),
			('fm_category_label' , 'fm_category\nlabel;',  'str',   False,  {'wordwrap': True, 'html': True}),
			('fm_employee_id'    , 'fm empl\nid',          'int',   False,  {}),
			('fm_project_id'     , 'fm prj\nid',           'int',   False,  {}),
			('fm_project_name'   , 'fm prj\nname',         'str',   False,  {'wordwrap': True, 'html': True}),
			('fm_username'       , 'fm user\nname',        'str',   False,  {'wordwrap': True, 'html': True}),
			('hours'             , '',                     'float', False,  {}),


			('month',              '',                     'int',   True,   {'hidden': False}),
			('year',               '',                     'int',   True,   {'hidden': True}),
			('status',             '',                     'str',   False,  {}),
			('username',           'User',                 'str',   False,  {}),
			('project_id',         'Prj Id',               'int',   False,  {'hidden': True}),

			('sheet_activity_id',  '',                     'int',   False,  {'hidden': True}),
			('sheet_employee_id',  '',                     'int',   False,  {'hidden': True}),

			('activity_name',      'Activity',             'str',   False,  {}),
			('activity_label',     'Category',             'str',   False,  {}),

			('approve_hr',         '',                     'float', True,   {'hidden': True}),
			('days_locked',        '',                     'str',   True,   {'hidden': True}),
			('billable',           '',                     'bool',  True,   {'hidden': True}),
			('data_type',           '',                    'str',   True,   {'hidden': True}),

		]

		self._columns_config.extend([
			('code', '', 'str', False, {'wordwrap': True }),#{'dataSetter': self.code_dataSetter}),
			('  ', '', 'str', True, {})
		])
		for col in self._columns_config:
			if col[0] not in ('shittyRowHeightHack', 'title',
							'mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
				col[-1]['hidden'] = True

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'code': 137,
				'fm_activity_id': 60,
				'fm_category_label': 51,
				'hrs_activity_label': 67,
				'hrs_activity_name': 67,
				'title': 188},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()

	def _emptySpacerHack(self, x, xx, colConfigX, rowDataX):
		return {'value': '', 'display': ''}

	def daySetter(self, x, xx, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code]
		if value==0:
			display = ''
		else:
			decimal = str(value).split('.')[1]
			if len(decimal)==1 and decimal=='0':
				display = str(int(value))
			else:
				display = str(value)
		return {'value': value, 'display': display}

	def _dayToolTipSetter(self, item, colConfigX, rowDataX, cellDataX):
		import qshot.apps.qclock2.scratch as scr
		reload(scr)
		return scr._dayToolTipSetter(self, item, colConfigX, rowDataX, cellDataX)
		if rowDataX['comment']:
			commentstr = '<i>%s</i><br>' % rowDataX['comment']
		else:
			commentstr = ''
		html = ('<b><font color=darkblue>{datestr}</font></b><br>'
				'{hrs_activity_label}<br>'
				'<font color=rgb(44,44,44)>{fm_project_name}<br>'
				'{commentstr}'
				'<font color=darkgrey>Fetched: {fetchedstr}</font><br>'
				.format(commentstr = commentstr,
						datestr = rowDataX['date'].strftime('%A, %B %d'),
						fetchedstr = rowDataX['fetched'].strftime('%H:%M:%S'),
						**rowDataX))
		return html


	def titleDataSetter(self, x, xx, colConfigX, rowDataX):
		#html = (u'<b><font color=lightblue>{fm_project_name}</font></b><br>'
		#		u'<font color=lightgrey>{hrs_activity_label}</font><br>'
		#		'<font color=grey>{fetchedstr}</font><br>'
		html = (u'<b><font color=lightblue>{hrs_activity_label}</font></b><br>'
				u'<font color=lightgrey>{fm_project_name}</font><br>'
				'<font color=grey>{fetchedstr}</font><br>'
				.format(fetchedstr=rowDataX['fetched'].strftime('%H:%M:%S'), **rowDataX))
		return {'value': html, 'display': html, 'group': rowDataX['fm_project_name']}

from qshot.qt import QtGui, QtCore, Qt


class DayDelegate(qgrid_delegates.BaseDelegate):

	def __init__(self, *args, **kwargs):
		super(DayDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    #'darkGrey': QtGui.QColor('darkgrey'),
		    'black': QtGui.QColor('black'),
		    'green': QtGui.QColor('pink'),
		    'orange':   QtGui.QColor('orange'),
		    #'black':    QtGui.QColor(1,1,1),
		    'darkgreen':   QtGui.QColor(40, 100, 40),
		    #'orange':   QtGui.QColor('orange'),
		    'grey200':  QtGui.QColor(200,200,200),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
	                                                                    itemX, colConfigX, rowDataX, cellDataX)
		#day = colConfigX.code.split(' ')[-1]
		#today = date.today()
		if columnConfig.code=='wed':# == str(today.day) and rowDataX['sheet_month']==today.month:
			#fontColor = self._colors['pink']
			bgColor = self._colors['darkgreen']
		return fontColor, bgColor
		#if rowDataX['ended_task']==1:
		#	fontColor = self._colors['darkGrey']
		#elif str(rowDataX['qs_entity_type']).lower()=='asset':
		#	fontColor = self._colors['yellow']
		#elif str(rowDataX['qs_entity_type']).lower()=='sequence':
		#	fontColor = self._colors['lightblue']
		#return fontColor, bgColor

	def paintText2019(self, painter, option, index, colConfigX, rowDataX, cellDataX,
				  fontColor, marginLeft=0, marginRight=0,
				  horizontalAlign=None, verticalAlign=Qt.AlignTop):
		return super(DayDelegate, self).paintText2019(
			painter, option, index, colConfigX, rowDataX, cellDataX,
			fontColor, marginLeft=2, marginRight=3,
			horizontalAlign=Qt.AlignRight, verticalAlign=Qt.AlignVCenter)
