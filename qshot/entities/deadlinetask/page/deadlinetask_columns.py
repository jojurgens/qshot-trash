import time
import qshot
from qshot import loggers
from qshot import qgrid
from qshot.qt.color import Color2
import qshot.config.layers as cnf_layers
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.path_columns as path_columns
import qshot.entities.task.page.task_menu as task_menu
from qshot.entities.deadline.page import getRenderTypeIcon
from qshot.entities.deadline.page import deadline_delegates
from qshot.entities.deadline.page import scratch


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
		    # code              name                type          edit      hidden   config
		    ('id',               'x',               'id',         False,    True,   {'private': True}),
		    ('Stat',             'Status Number',   'int',        False,    True,   {'columnGroup': 'Auditing'}),
		    ('_id',              'Id',              'str',        False,    True,   {'textColor': Color2('grey')}),
		    ('status',           'Job Status',      'str',        False,    False,  {'cellDelegateClass': deadline_delegates.StatusDelegate}),
		    ('code',             'Name',            'str',        False,    False,   {'forceVisible': True,
																					  #'dataSetter': self._dataSetter_code,
																					  #'cellDelegateClass': deadline_delegates.IconTextDelegate}
																			     }),
		    ('Frames',           '',                'str',        False,    False,   {}),
		    ('Prog',            'Progress',         'str',        False,    True,   {}),
		    ('Slave',           'Worker',           'str',        False,    False,   {}),
		    ('Start',           'Start Load',       'datetime',   False,    True,   {'dataSetter': self._dataSetter_date}),
		    ('StartRen',        'Started',          'datetime',   False,    False,   {'dataSetter': self._dataSetter_date}),
		    ('Comp',            'Completed',        'datetime',   False,    False,   {'dataSetter': self._dataSetter_date}),
		    #('RenderTime',      'Render Time',       'str',      False,    False,   {'dataSetter': self._dataSetter_date}),
			#('TotalClock',      'Total Time',          'datetime',      False,  False,   {'dataSetter': self._dataSetter_date}),
			#('UsedClock',       'Used Time',          'datetime',      False,  False,   {'dataSetter': self._dataSetter_date}),
		]
		for col in self._columns_config:
			if isinstance(col, (list, tuple)):
				config = col[-1]
				if not config.get('cellDelegateClass') and not config.get('html'):
					config['cellDelegateClass'] = deadline_delegates.TextDelegate
		self.args = {
			'no_grouping': ['id'],
			'defaultColumnWidths': {'Comp': 89,
									'Frames': 69,
									'Prog': 47,
									'RenderTime': 52,
									'Slave': 123,
									'Start': 93,
									'StartRen': 84,
									'_id': 182,
									'code': 35,
									'status': 35}

			}
		self.createColumnEntries()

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

if __name__=='__main__':
	colConfig = ColumnConfig()
	for code, text in _help(None):
		print(colConfig.columns_by_name[code]['nicename'].replace('\n', ' ').strip())
		print(text)
		print('-'*100)