import qshot
from qshot.entities.task.page import task_columns
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):
	"""
	id                  = sq.Column(INTEGER(11), primary_key=True)
	created             = sq.Column(TIMESTAMP, nullable=False, server_default=text("current_timestamp()"))
	project_id          = sq.Column(INTEGER(11))
	Name                = sq.Column(sq.String(1000, u'utf8mb4_danish_ci'))
	Number              = sq.Column(INTEGER(11))
	Starting_date       = sq.Column('Starting date', Date, comment=u'Not used in any part yet')
	Ending_date         = sq.Column('Ending date', Date, comment=u'Not used in any part yet')
	Billable            = sq.Column(INTEGER(11), comment=u'0 means not billable & 1 means billable')
	ended_task          = sq.Column('Ended task', INTEGER(11), server_default=text("0"), comment=u'0 means active & 1 means completed')
	Hours               = sq.Column(INTEGER(11), comment=u'deprecated')
	Hours_price         = sq.Column('Hours price', INTEGER(11), comment=u'deprecated')
	Hours_cost          = sq.Column('Hours cost', INTEGER(11), comment=u'deprecated')
	Hours_total_fixed   = sq.Column('Hours total fixed', DECIMAL(11, 2), comment=u'Static field to store the hours of a project')
	imported_hours      = sq.Column(DECIMAL(11, 2), comment=u'HistoryField - Import Hours from Tripletex')
	activitiesstudio_id = sq.Column(INTEGER(11), comment=u'link to studio available activities')
	description         = sq.Column(sq.String(64, u'utf8mb4_danish_ci'))
	type                = sq.Column(sq.String(24, u'utf8mb4_danish_ci'), comment=u'which qshot asset types to map to')
	step                = sq.Column(sq.String(16, u'utf8mb4_danish_ci'), comment=u'which qshot step in production')
	label               = sq.Column(sq.String(64, u'utf8mb4_danish_ci'))
	qs_entity_type      = sq.Column(sq.String(32, u'utf8mb4_danish_ci'))
	qs_asset_type       = sq.Column(sq.String(32, u'utf8mb4_danish_ci'))
	qs_step             = sq.Column(sq.String(16, u'utf8mb4_danish_ci'))
	"""
	def __init__(self, project, gridConfig):
		"""
			created           = sq.Column(TIMESTAMP, nullable=False)#, server_default=text("current_timestamp()"))
	sheet_month       = sq.Column(INTEGER(11))
	sheet_activity_ID = sq.Column('sheet_activity ID', INTEGER(11))
	sheet_employee_ID = sq.Column('sheet_employee ID', INTEGER(11))
	sheet_year        = sq.Column(INTEGER(11))
	activity_name     = sq.Column('activity name', sq.Text)
	project_name      = sq.Column('project name', sq.Text)
	sheet_Sum         = sq.Column(DECIMAL(11, 2), comment=u'calculation field, done inside filemaker')
	imported_hours    = sq.Column(DECIMAL(11, 2), comment=u'import total hours from the old system in this field')
	approve_hr        = sq.Column(INTEGER(11), comment=u'Flag for approve of the hr')
	approve_pm        = sq.Column(INTEGER(11), comment=u'Flag for approve of the project manager')
	days_locked       = sq.Column(sq.String(1000),
								  comment=u'contains a list of days that are locked by FileMaker Example:(11/2/2020),(25/7/2021),(30/4/2021)')
	activity_type     = sq.Column(INTEGER(11), comment=u'1 means project activity & 0 means non-project activity')
	billable          = sq.Column(INTEGER(11), comment=u'1 means yes & 0 means no')
	project_id        = sq.Column(INTEGER(11))
	sheet_flag        = sq.Column(INTEGER(1))
	qs_projectname      = sq.Column(sq.String(32,))
	"""
		self._columns_config = [
			('id',              '',                'id',       False,  {'hidden': True}),
			('sheet_month',        '',            'int',       False,  {'hidden': True}),
			('project name',     'Project',        'str',      False,  {}),
			('qs_username',      'User',        'str',      False,  {}),
			('project_id',      'Prj Id',          'int',      False,  {'hidden': True}),

			('sheet_activity_ID',  '',            'int',       False,  {'hidden': True}),
			('sheet_employee_ID',  '',            'int',       False,  {'hidden': True}),

			('activity name',      '',            'str',       False,  {}),

			('sheet_Sum',          '',           'float',      True,   {}),
			('imported_hours',     '',           'float',      True,   {'hidden': True}),
			('approve_hr',         '',           'float',      True,   {'hidden': True}),

			('days_locked',        '',           'str',       True,   {'hidden': True}),
			('billable',           '',           'bool',      True,   {}),

		]
		for i in range(1, 32):
			self._columns_config.append(('sheet_day %i' % i, str(i), float,  True,  {}))

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'Billable': 50,
									'Ending_date': 50,
									'Hours_total_fixed': 50,
									'Name': 173,
									'Number': 50,
									'Starting_date': 50,
									'activitiesstudio_id': 47,
									'description': 223,
									'id': 50,
									'imported_hours': 65,
									'label': 195,
									'project_id': 52,
									'qs_asset_type': 60,
									'qs_entity_type': 70,
									'qs_projectname': 144,
									'qs_step': 50,
									'step': 71,
									'type': 109},
		    'columns_hide': {},
		    'tooltips': {}
		}
		for col in self._columns_config:
			col[-1]['cellDelegateClass'] = ActivityDelegate
		self.do_that_thing()


import qshot.qgrid2.delegates as qgrid_delegates
from qshot.qt import QtGui
class ActivityDelegate(qgrid_delegates.BaseDelegate):

	def __init__(self, *args, **kwargs):
		super(ActivityDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    #'darkGrey': QtGui.QColor('darkgrey'),
		    'lightblue': QtGui.QColor('lightblue'),
		    'green': QtGui.QColor('pink'),
		    'orange':   QtGui.QColor('orange'),
		    #'black':    QtGui.QColor(1,1,1),
		    'yellow':   QtGui.QColor('lightgreen'),
		    #'orange':   QtGui.QColor('orange'),
		    'grey200':  QtGui.QColor(200,200,200),
		    'darkGrey': QtGui.QColor('darkgrey')
		}

	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(self, painter, option, index, columnConfig,
	                                                                    itemX, colConfigX, rowDataX, cellDataX)
		return fontColor, bgColor
		#if rowDataX['ended_task']==1:
		#	fontColor = self._colors['darkGrey']
		#elif str(rowDataX['qs_entity_type']).lower()=='asset':
		#	fontColor = self._colors['yellow']
		#elif str(rowDataX['qs_entity_type']).lower()=='sequence':
		#	fontColor = self._colors['lightblue']
		#return fontColor, bgColor

