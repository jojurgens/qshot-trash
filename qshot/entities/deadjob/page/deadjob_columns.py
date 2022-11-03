import time
import qshot
from qshot import loggers
from qshot import qgrid
from qshot.qt.color import Color2
import qshot.config.layers as cnf_layers
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.path_columns as path_columns
import qshot.entities.task.page.task_menu as task_menu
from qshot.entities.deadjob.page import getRenderType
from qshot.entities.deadjob.page import deadjob_delegates


from qshot import loggers
DEV = qshot.DEBUGMODE
LAYERS_CACHE = {}

_EDIT = qshot.USERNAME.lower() in ('arnfinn.moseng','jo.jurgens') # dbconfig


def get_layers(parent, option, index):
	project = index.internalPointer().itemRowSourceData['project']
	return cnf_layers.get_layer_names(project['path_root'],
	                                  project['technique'])


class ColumnConfig(qgrid.columns.ColumnConfig3):
	_log = loggers.getLogger(__name__ + '.ColumnConfig')
	_insertCustomColumnsAfter = 'tagstr'

	def __init__(self, project, gridConfig):
		self._log.debug('')

		self._columns_config = [
		    # code              name              type        edit    hidden   config
		    ('id',               'x',             'id',       False,  True,   {'private': True}),
		    ('Stat',             'Status Number', 'int',      False,  True,   {'columnGroup': 'Auditing'}),
		    ('_id',              'Id',            'str',      False,  True,   {'textColor': Color2('grey')}),
		    ('status',           'Job Status',    'str',      False,  False,  {'cellDelegateClass': deadjob_delegates.StatusDelegate}),
			('Batch',            '',              'str',      False,  True,   {}),
			('rendertype',       'Type',          'str',      False,  False,   {'dataSetter': self._dataSetter_renderType,
																				'cellDelegateClass': deadjob_delegates.IconTextDelegate
																			   }),
		    ('code',             'Name',          'str',      False,  False,   {'forceVisible': True,
																				'dataSetter': self._dataSetter_code,
																				'html': True
																			   }),
			deadjob_delegates.TaskStepColumn(),
			deadjob_delegates.TaskStatusColumn(code='task_status', nicename='Task Status',
											   cellContextMenu=task_menu.TaskStatusMenu),
			deadjob_delegates.TaskUserColumn(code='task_artist', nicename='Task User'),

		    ('Date',             'Submitted',      'datetime', False,  False,  {'dataSetter': self._dataSetter_date}),
		    ('DateStart',        'Started',        'datetime', False,  True,   {'dataSetter': self._dataSetter_date}),
		    ('DateComp',         'Completed',      'datetime', False,  False,  {'dataSetter': self._dataSetter_date}),
			('User',             'Deadline User',  'str',      False,  False,  {}),

		    ('statusSummary',    'Frames Summary',  'str',     False,  False ,  {'dataSetter': self._dataSetter_statusSummary,
																				'showCellTooltip': True,
																				'html': True}),
		    ('SuspendedChunks',  'Suspended',      'int',      False,  True ,  {}),
		    ('PendingChunks',    'Pending',         'int',      False,  True ,  {}),
		    ('QueuedChunks',     'Queued',         'int',      False,  True ,  {}),
		    ('RenderingChunks',  'Running',        'int',      False,  True ,  {}),
		    ('FailedChunks',     'Failed',         'int',      False,  True ,  {}),
		    ('CompletedChunks',  'Complete',       'int',      False,  True ,  {}),

		    ('Plug',             '',               'str',      False,  True,   {}),
		    ('projectname',      'Project',        'str',      False,  True,   {}),
		    ('seqname',          'Sequence',       'str',      False,  True,   {}),
		    ('shotname',         'Shot',           'str',      False,  True,   {}),
		    ('versionname',      'Version',        'str',      False,  True,   {}),
		    ('layer',            '',               'str',      False,  False,  {}),
		    ('shot_id',          '',               'int',      False,  True,   {'columnGroup': 'Auditing'}),
		    ('version_id',       '',               'int',      False,  True,   {'columnGroup': 'Auditing'}),
		    ('task_id',          '',               'int',      False,  True,   {'columnGroup': 'Auditing'}),
		    ('OutDir',           '',               'str',      False,  False,  {'cellContextMenu': path_columns.AssetPathMenu}),
		    ('OutFile',          '',               'str',      False,  True,  {}),
		]
		for col in self._columns_config:
			if isinstance(col, (list, tuple)):
				config = col[-1]
				if not config.get('cellDelegateClass') and not config.get('html'):
					config['cellDelegateClass'] = deadjob_delegates.TextDelegate
		self.args = {
			'no_grouping': ['id'],
			'defaultColumnWidths': {'rendertype': 20, 'status': 35, 'layer': 65, 'code': 278, 'RenderingChunks': 35, ' ': 30,
									'CompletedChunks': 35, 'SuspendedChunks': 35, 'statusSummary': 65, 'User': 99,
									'Date': 105, 'FailedChunks': 35, 'Plug': 93, 'DateStart': 100, 'DateComp': 101,
									'version_id': 64, 'step': 79, 'OutDir': 457, 'task_id': 56, 'shotname': 103,
									'versionname': 197, 'QueuedChunks': 35, 'shot_id': 51}

			}
		self.createColumnEntries()

	def _dataSetter_renderType(self, x, xx, colConfig, rowData):
		renderType, icon = getRenderType(rowData['code'], rowData['Plug'])
		if icon:
			icon = icon.QPixmap
		return {
			'value': renderType,
			'display': renderType,
			'pixmap': icon,
			'hello': 'r22f42f22'
		}
	def _dataSetter_code(self, x, xx, colConfig, rowData):
		value = rowData[colConfig.code]

		text = '<span style="color:rgb(180,180,180)">%s</span>' % value
		if rowData['shotname']:
			seq, shot = rowData['shotname'].split('_') # ep
			text = text.replace(rowData['shotname'],
							'<font color=yellow>%s</font>_<font color=lightgreen>%s</font>' % (seq, shot))
		if rowData['layer']:
			text = text.replace( ' - %s - ' % rowData['layer'],
								 ' - <font color=orange>%s</font> - ' % rowData['layer'])

		for basj in ('AssetSim', 'Arnold', 'Ass', 'Cache', 'ClothStitch', 'GroomStitch'):
			text = text.replace(basj, '<font color=lightblue>%s</font>' % basj)

		return {
			'value': value,
			'display': text,
			'hello': '2rf32323edrq'
		}

	def _dataSetter_date(self, x, xx, colConfig, rowData):
		date = rowData[colConfig.code]
		if date:
			datestr = date.strftime('%b %d, %H:%M')
		else:
			datestr = ''

		return {
			'value': date,
			'display': datestr,
			'cellData-hello':   'd11d1',
			#'group': date.strftime('%A, %b %d'),
			#'groupSort': str(date), # this not working - shows month number not string
			'sort': str(date)
		}

	def _dataSetter_statusSummary(self, x, xx, colConfig, rowData):
		text = (
			'<font color="{queue}">{QueuedChunks}</font>'
			' {SuspendedChunks}'
			' <font color="{rendering}">{RenderingChunks}</font>'
			' <font color="{failed}">{FailedChunks}</font>'
			' <font color="{completed}">{CompletedChunks}</font>'
			).format(f1 = 'font color="',
					 f2 = '</font>',
					 queue = 'orange',
					 suspended='grey',
					 rendering = 'lightgreen',
					 failed = 'pink',
					 completed = 'lightblue',
					**rowData)
		longText = ('Queued: {QueuedChunks}, Suspended: {SuspendedChunks},'
					' Rendering: {RenderingChunks}, Failed: {FailedChunks},'
					' Completed: {CompletedChunks}'
				.format(**rowData))
		toolTip = """
	<table>
	  <tr><td>Queued:</td><td>{QueuedChunks}</td></td>
	  <tr><td>Suspended:</td><td>{SuspendedChunks}</td></td>
	  <tr><td>Rendering:</td><td>{RenderingChunks}</td></td>
	  <tr><td>Failed:</td><td>{FailedChunks}</td></td>
	  <tr><td>Completed:</td><td>{CompletedChunks}</td></td>""".format(**rowData)


		return {
			'value': longText,
			'display': text,
			'cellData-hello':   'r2r2r',
			'tooltip': toolTip,
			#'group': date.strftime('%A, %b %d'),
			#'groupSort': 'Completed: ', # this not working - shows month number not string
			'sort': rowData['CompletedChunks']
			}
def _help(column):
	DOC = {
		('status',    "The job's Qube status"),
		('id',        "Qube id"),
		('name',      "Qube job name"),
		('waiting',   'Number of job chunks pending in Qube'),
		('fucked',    'Number of job chunks killed or failed in Qube'),
		('running',   'Number of job chunks running in Qube'),
		('complete',  'Number of job chunks completed in Qube'),
		('peak',      'Maximum amount of memory used rendering the job (Arnold only)'),
		('cpu_use',   'Maximum CPU use while rendering the job (Arnold only)'),
		('cpu_avg',   'Average amount of CPU use while rendering the job (Arnold only)'),
		('cpu_hours', ('Total amount of time spent rendering the job, including retries.'
		              '\n\nNote that because of a bug in Qube, this number isn\'t always'
		              ' accurate. If, for example you kill a job and then retry it a'
		              ' week later, Qube may claim that the job took a week to render.')),
		('work_avg',  'Average render time per chunk'),
		('week',      ("The week the job was completed. If it still isn't done, the"
		              " week number indicates the week that the job was submitted"))
	}
	TOOLTIPS = dict((k,v) for k,v in DOC)
	return TOOLTIPS.get(column,'') if column else DOC


if __name__=='__main__':
	colConfig = ColumnConfig()
	for code, text in _help(None):
		print(colConfig.columns_by_name[code]['nicename'].replace('\n', ' ').strip())
		print(text)
		print('-'*100)