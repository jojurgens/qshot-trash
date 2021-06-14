import qshot
from qshot.entities.task.page import task_columns
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):
	def __init__(self, project, gridConfig):
		self._columns_config = [
			('id',              '',                  'id',       False,  {'hidden':True}),
			('fm',              '',                  'int',      False,  {}),
			('qs_projectname',  'QS Project',        'str',      False,  {}),
			('fm_projectname',  'FM Project',        'str',      False,  {}),
			('project_id',      'Prj Id',            'int',      False,  {'hidden':True}),
			('Name',            '',                  'str',      False,  {}),
			('category_label',  'Category',          'str',      False,  {}),
			('label',                '',              'str',       False,   {}),
			('qs_entity_type',  'EntType',           'str',      True,   {}),
			('qs_asset_type',   'AssType',           'str',      True,   {}),
			('qs_step',         'Step',              'str',      True,   {}),

			('ended_task',          '',          'bool',       False,   {}),
			('activitiesstudio_id', 'Ac Id',          'int',       False,   {'hidden':True}),
			('Number',               '',              'int',       False,   {'hidden':True}),
			('Billable',             '',              'bool',       False,   {}),
			('Starting_date',        '',              'datetime',  False,   {'hidden':True}),
			('Ending_date',          '',              'datetime',  False,   {'hidden':True}),
			('Hours_total_fixed',    'Hr tot Fixed',  'float',     False,   {'hidden':True}),
			('imported_hours',       'Hr imported',   'float',     False,   {'hidden':True}),
			('description',          '',              'str',       False,   {})
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'Name': 212,
									'Number': 55,
									'activitiesstudio_id': 47,
									'category_label': 113,
									'description': 66,
									'fm_projectname': 159,
									'imported_hours': 65,
									'label': 195,
									'project_id': 52,
									'qs_asset_type': 60,
									'qs_entity_type': 70,
									'qs_projectname': 127},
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

		if rowDataX['ended_task']==1:
			fontColor = self._colors['darkGrey']
		elif str(rowDataX['qs_entity_type']).lower()=='asset':
			fontColor = self._colors['yellow']
		elif str(rowDataX['qs_entity_type']).lower()=='sequence':
			fontColor = self._colors['lightblue']
		return fontColor, bgColor

