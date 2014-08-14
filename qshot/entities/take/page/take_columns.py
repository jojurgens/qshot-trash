import sys
EDIT = True
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.entities.qgrid as qgrid
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn, FilmStripColumn
from qshot.entities.version.column import VersionColumn, TakeCodeCell
from qshot.entities.version.column import VersionColumn
import qshot.qgrid.delegates


from qshot.qt.color import Color2
class TakeColorDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = \
		    super(TakeColorDelegate, self).getColors(painter, option, index, data)

		columnCode = data._columnConfig['code']

		if columnCode == 'layer':
			fontColor = Color2((51,204,102)).qcolor
		elif columnCode == 'takenum':
			fontColor = Color2((204,255,102)).qcolor
		elif columnCode == 'exposure_num':
			fontColor = Color2((229,137,234)).qcolor

		return fontColor, backgroundColor


class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname

		self._columns_config = [
		    #('hack',          '.',         'str',        False, {'width':15, 'hidden':True, 'private':True}),
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',        'id',         False, {'hidden': True}),

		    ('code',          '',          'str',        False,
			 {'html': True,
			  'cellClass': TakeCodeCell,
			  'cellDelegateClass':qshot.qgrid.delegates.HtmlDelegate,
			 }),
		    ('name',          '',          'str',        True, {}),
		    qgrid.StatusColumn(gridConfig=gridConfig,
		                       hidden = not CONFIG.NEW_STYLE_STATUSES,
		                       private = not CONFIG.NEW_STYLE_STATUSES),
		    # ('status',        '',          'str',        False, {}),

		    ('description',   '',           'str',       True, {'hidden': False,
		                                                        'wordwrap': 1}),

		    ('shotname',      'Shot',      'str',        False, {'hidden': True,
		                                                         'wordwrap': 1}),
		    ('layer',         '',          'str',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),
		    ('takenum',       'Take num',  'str',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),
		    ('exposure_num',  'Exp num',   'str',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),
		    ('length_full',    '',         'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': 'qshot-dev' not in __file__}),
		    ('length_xsheet',  '',         'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': 'qshot-dev' not in __file__}),
		    ('length_real',    '',         'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': 'qshot-dev' not in __file__}),

		    ('animator',        'Animator',       'str', True,  {'hidden': True}),
		    ('lighting_camera', 'Cinematography', 'str', True,  {'hidden': True}),
		    ('camera_assistant','Cam Asst',       'str', True,  {'hidden': True}),

		    ('camera',         '',          'str',       True,  {}),
		    ('lens',           '',          'str',       True,  {}),
		    ('iso',            '',          'int',       True,  {'hidden':True}),
		    ('aperture',       '',          'str',       True,  {}),
		    ('shutter',        '',          'str',       True,  {}),
		    ('aspect',         '',          'str',       True,  {'hidden':True}),
		    ('image_quality',  '',          'str',       True,  {'hidden':True}),
		    VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig),
		    ('comment',        '',          'str',       True,  {'wordwrap': True,
		                                                         'lineBreaks': True}),
		    ('audio',          '',          'str',       True,  {'hidden':True}),
		    ('path_root',     'Path',       'str',       False, {'wordwrap': True,
		                                                         'hidden':True}),
		    ('load_id',        'Take Load',     'str',   False, {'wordwrap': True,
		                                                          'private': 'qshot-dev' not in __file__}),
		    ('load_id:version', 'Version Load', 'str',   False, {'wordwrap': True,
		                                                          'private':  'qshot-dev' not in __file__}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname', 'seqname', 'scenename',
		                    'cut_in', 'cut_out', 'edit_in',
		                    'edit_out'],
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