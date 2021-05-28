from datetime import date
import qshot
from qshot.qt import QtGui
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates

class ColumnConfig(qgrid_columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		self._columns_config = [
			('id',                 '',                'id',       False,  {'hidden': True}),
			('fm',                 '',                'int',       False,  {'hidden': True}),
			('sheet_month',        'Month',           'int',       True,  {'hidden': False}),
			('project name',       'Project',         'str',      False,  {}),
			('username',           'User',            'str',      False,  {}),
			('project_id',         'Prj Id',          'int',      False,  {'hidden': True}),

			('sheet_activity_ID',  '',                'int',       False,  {'hidden': True}),
			('sheet_employee_ID',  '',                'int',       False,  {'hidden': True}),

			('activity name',      'Activity',        'str',       False,  {}),
			('category_label',     'Category',       'str',       False,  {}),

			('sheet_Sum',          'Sum',                'float',      True,   {}),
			('imported_hours',     '',                'float',      True,   {'hidden': True}),
			('approve_hr',         '',                'float',      True,   {'hidden': True}),

			('days_locked',        '',                'str',       True,   {'hidden': True}),
			('billable',           '',                'bool',      True,   {}),

		]
		for i in range(1, 32):
			self._columns_config.append(('sheet_day %i' % i, str(i), float,  True,
										 {'cellDelegateClass': DayDelegate,
										  'toolTipSetter2019': self._toolTipSetter2019}))

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'activity name': 204,
				'billable': 35,
				'project name': 176,
				'username': 75,
				'sheet_Sum': 50
				},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def _toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		day = colConfigX.code.split(' ')[-1]
		data = {
			'code': (u'{sheet_year}/{sheet_month:1d}<br>'
					 '{project name} - {username}'
					   .format(**rowDataX)),
			'hours': rowDataX['sheet_day '+day],
			'comment': rowDataX['sheet_day %s text' % day] or '',
			#'flag': rowDataX['sheet_day %s flag' % day]
			}

		html = (u'<b>{code}</b><br>'
				u'{hours}h<br><br>'
				u'{comment}').format(**data)
		return html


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
		day = colConfigX.code.split(' ')[-1]
		today = date.today()
		if day == str(today.day) and rowDataX['sheet_month']==today.month:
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

