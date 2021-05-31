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
			('project_name',       'Project',         'str',      False,  {}),
			('username',           'User',            'str',      False,  {}),
			('project_id',         'Prj Id',          'int',      False,  {'hidden': True}),

			('sheet_activity_id',  '',                'int',       False,  {'hidden': True}),
			('sheet_employee_id',  '',                'int',       False,  {'hidden': True}),

			('activity_name',      'Activity',        'str',       False,  {}),
			('category_label',     'Category',       'str',       False,  {}),

			('sheet_sum',          'Sum',                'float',      True,   {}),
			('imported_hours',     '',                'float',      True,   {'hidden': True}),
			('approve_hr',         '',                'float',      True,   {'hidden': True}),

			('days_locked',        '',                'str',       True,   {'hidden': True}),
			('billable',           '',                'bool',      True,   {}),

		]
		for i in range(1, 32):
			self._columns_config.append(('sheet_day %i' % i, str(i), float,  True,
										 {'cellDelegateClass': DayDelegate,
										  'toolTipSetter2019': self._toolTipSetter2019}))

		self._columns_config.extend([
			('code', '', 'str', False, {'dataSetter': self.code_dataSetter}),
			('  ', '', 'str', True, {})
		])

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
				'activity_name': 199,
				'approve_hr': 50,
				'billable': 35,
				'category_label': 81,
				'code': 330,
				'created_at': 85,
				'created_by_str': 50,
				'days_locked': 50,
				'fm': 35,
				'id': 35,
				'imported_hours': 50,
				'project_id': 37,
				'project_name': 152,
				'sheet_activity_id': 43,
				'sheet_day 1':  30,
				'sheet_day 10': 30,
				'sheet_day 11': 30,
				'sheet_day 12': 30,
				'sheet_day 13': 30,
				'sheet_day 14': 30,
				'sheet_day 15': 30,
				'sheet_day 16': 30,
				'sheet_day 17': 30,
				'sheet_day 18': 30,
				'sheet_day 19': 30,
				'sheet_day 2':  30,
				'sheet_day 20': 30,
				'sheet_day 21': 30,
				'sheet_day 22': 30,
				'sheet_day 23': 30,
				'sheet_day 24': 30,
				'sheet_day 25': 30,
				'sheet_day 26': 30,
				'sheet_day 27': 30,
				'sheet_day 28': 30,
				'sheet_day 29': 30,
				'sheet_day 3':  30,
				'sheet_day 30': 30,
				'sheet_day 31': 30,
				'sheet_day 4':  30,
				'sheet_day 5':  30,
				'sheet_day 6':  30,
				'sheet_day 7':  30,
				'sheet_day 8':  30,
				'sheet_day 9':  30,
				'sheet_employee_id': 38,
				'sheet_month': 45,
				'sheet_sum': 50,
				'updated_at': 50,
				'updated_by_str': 50,
				'username': 55},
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

	def code_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = u'{username}/{project_name}/{activity_name}'.format(**rowDataX)

		return {
			'value': code,
			'display': code,
			'group': code,
			'sort': code,
			'hello':   'sw2os09se'
		}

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

