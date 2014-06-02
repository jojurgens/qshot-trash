import sys
EDIT = True
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn, FilmStripColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
import qshot.icons as qicons

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
		    #('hack',          '.',         'str',        False, {'width':15, 'hidden':True, 'private':True}),
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',        'id',         False, {'hidden': True}),

		    ('code',          '',          'str',        False, {}),
		    ('name',          '',          'str',        False, {}),
		    ('status',        '',          'str',        False, {}),

		    ('shotname',      'Shot',      'str',        False, {'hidden': True,
		                                                         'wordwrap': 1}),
		    ('takenum',       'Take num',  'str',        False, {'hidden': True}),
		    ('layer',         '',          'str',        False, {'hidden': True}),
		    ('exposure_num',  'Exp num',   'str',        False, {'hidden': True}),

		    ('animator',        'Animator',       'str', True,  {'hidden': True}),
		    ('lighting_camera', 'Cinematography', 'str', True,  {'hidden': True}),
		    ('camera_assistant','Cam Asst',       'str', True,  {'hidden': True}),

		    ('camera',         '',          'str',       True,  {}),
		    ('lens',           '',          'str',       True,  {}),
		    ('iso',            '',          'int',       True,  {'hidden':True}),
		    ('aperture',       '',          'int',       True,  {}),
		    ('shutter',        '',          'str',       True,  {}),
		    ('aspect',         '',          'str',       True,  {'hidden':True}),
		    VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig),
		    ('comment',        '',          'str',       True,  {'wordwrap': True,
		                                                         'lineBreaks': True}),
		    ('audio',          '',          'str',       True,  {'hidden':True}),
		    ('path_root',     'Path',       'str',       False, {'wordwrap': True,
		                                                         'hidden':True}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname', 'seqname', 'scenename',
		                    'shotname', 'seconds','cut_in', 'cut_out', 'edit_in',
		                    'edit_out', 'cut_duration'],
		    'defaultColumnWidths': {'animator': 50,
		                            'aperture': 28,
		                            'aspect': 31,
		                            'audio': 289,
		                            'camera': 27,
		                            'camera_assistant': 50,
		                            'code': 158,
		                            'exposure': 27,
		                            'hack': 0,
		                            'id': 31,
		                            'iso': 30,
		                            'layer': 50,
		                            'lens': 65,
		                            'lighting_camera': 67,
		                            'comments': 331,
		                            'shotname': 86,
		                            'shutter': 50,
		                            'take': 29,
		                            'thumbnail': 50},
		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		self.do_that_thing()