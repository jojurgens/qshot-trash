import qshot
from qshot.entities.task.page import task_columns
import qshot.qgrid2.columns as qgrid_columns

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		self._columns_config = [
			('thumbnail',      '',          'filmstrip',False,  {'width':32}),
			('id',         '',   'id',       False,   {'hidden': True}),
			task_columns.TaskProjectColumn(),
			task_columns.TaskStepColumn(gridConfig=gridConfig),
			#task_columns.TaskLinkColumn('link', ),
			('groupname','Group',  'str',      False,  {'hidden': True}),
			('code',         '',   'str',      False,  {'wordwrap': True}),
			('name',         '',   'str',      False,  {'wordwrap': True, 'hidden': True}),
		    ('date',         '',   'date',     True,   {'dataSetter': self.date_dataSetter}),
		    ('username',     '',   'str',      False,  {'hidden': True}),
		    ('hours',        '',   'float',    True,   {'singleClick': True}),
		    ('project_id',   '',   'int',      False,  {'hidden': True}),
		    ('task_id',      '',   'int',      False,  {'hidden': True}),
		    ('fm',           '',   'int',      False,  {'hidden': True}),
		    ('status', 'Sync Status', 'str',   True,  {'hidden': True}),
		    ('comment',      '',   'str',      True,   {'singleClick': True}),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {'code': 150,
									'name': 150,
									'date': 89,
									'hours': 57,
									'id': 50,
									'project_id': 52,
									'projectname': 35,
									'step': 71,
									'username': 50},
		    'columns_hide': {},
		    'tooltips': {}
		}
		self.do_that_thing()

	def date_dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		#import calendar
		import qshot.qgrid2.formatters as frm
		cellData = frm.date_dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		cellData['display'] = cellData['display'].replace(', 00:00', '')
		return cellData
##		## qgrid.formatters.date_dataSetter
##		#if colConfigX.code not in rowDataX:
##		#	warnings.warn('rowdata missing key %s' % colConfigX.code)
##		#	return ''
##		#date = rowDataX[colConfigX.code]
##		#if not date:
##		#	date = dt.datetime(1900, 1, 1, 0, 0, 0)
##		#elif qshot.database_config.sqlite:
##		#	date = dt.datetime.strptime(date.split('.')[0], '%Y-%m-%d %H:%M:%S')
##        #
##		datestr =
##		cellData = {
##			'value': date,
##			'display': frm.prettyDate(colConfigX.code, date),
##			'cellData-hello':   'weo3e1',
##			'sort': date.strftime('%Y-%m-%d %H:%M:%S')
##			}
##
##		# Hack: We want to sort date groups so that newest goes first
##		timestamp = calendar.timegm(date.timetuple())
##		cellData['groupSort'] = timestamp * -1
##		#if (dt.datetime.now() -  date).days < 14:
##
##		if '\n' in cellData['display']:
##			tokens = cellData['display'].split('\n')
##			tokens[0] = tokens[0].split(',')[0]
##			if 'days' in tokens[1]:
##				cellData['group'] = '{0} ({1})'.format(*tokens)
##			else:
##				cellData['group'] = tokens[1]
##		else:
##			cellData['group'] = cellData['display'].split(',')[0]
##
##		return cellData
