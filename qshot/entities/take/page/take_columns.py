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
		    ('shotname',      'Shot',      'str',        False, {'hidden': False,
		                                                         'wordwrap': 1}),

		    ('code',          '',          'str',        False,
			 {'hidden': True,
		      'html': True,
			  'cellClass': TakeCodeCell,
			  'cellDelegateClass':qshot.qgrid.delegates.HtmlDelegate,
			 }),
		    ('name',          '',          'str',        True, {}),
		    qgrid.StatusColumn(gridConfig=gridConfig,
		                       hidden = not CONFIG.NEW_STYLE_STATUSES,
		                       private = not CONFIG.NEW_STYLE_STATUSES),
		    # ('status',        '',          'str',        False, {}),

		    ('layer',         '',          'str',        True, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),

		    ('description',   '',           'str',       True, {'hidden': False,
		                                                        'wordwrap': 1}),
		    ('takenum',       'Take num',  'str',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),
		    ('exposures',      '',  'str',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': True}),
		    ('length_full',    '',         'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': tuple}),
		    ('length_xsheet',  'Length',   'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': 'qshot-dev' not in __file__}),
		    ('length_real',    '',         'int',        False, {'cellDelegateClass':TakeColorDelegate,
		                                                         'hidden': 'qshot-dev' not in __file__}),

		    ('animator',        'Animator', 'str', True,  {'hidden': False}),
		    ('lighting_camera', 'DOP',      'str', True,  {'hidden': False}),
		    ('camera_assistant','Cam Asst', 'str', True,  {'hidden': False}),

		    ('camera',         '',          'str',       True,  {}),
		    ('lens',           '',          'str',       True,  {}),
		    ('iso',            '',          'int',       True,  {'hidden':True}),
		    ('aperture',       '',          'str',       True,  {}),
		    ('shutter',        '',          'str',       True,  {}),
		    ('aspect',         '',          'str',       True,  {'hidden':True}),
		    ('image_quality',  '',          'str',       True,  {'hidden':True}),
		    VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig, hidden=True),
		    ('comment',        '',          'str',       True,  {'wordwrap': True,
		                                                         'lineBreaks': True}),
		    ('audio',          '',          'str',       True,  {'hidden':True}),
		    ('path_root',     'Path',       'str',       False, {'wordwrap': True,
		                                                         'hidden':True}),
		    ('load_id',        'Take Load',     'str',   False, {'wordwrap': True,
		                                                         'hidden': True,
		                                                         'private': 'qshot-dev' not in __file__}),
		    ('load_id:version', 'Version Load', 'str',   False, {'wordwrap': True,
		                                                         'hidden': True,
		                                                         'private':  'qshot-dev' not in __file__}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname', 'seqname', 'scenename',
		                    'cut_in', 'cut_out', 'edit_in',
		                    'edit_out'],
		    'defaultColumnWidths': {'comment': 306, 'layer': 50, 'code': 158, 'updated_at': 50, 'length_xsheet': 50, 'version_latest': 230, 'load_id': 50, 'load_id:version': 32,
		                            'aspect': 31, 'image_quality': 81, 'id': 31, 'exposure_num': 27, ' ': 0, 'length_full': 69, 'updated_by_str': 50, 'length_real': 70, 'camera': 36,
		                            'aperture': 28, 'thumbnail': 50, 'status': 0, 'description': 167, 'lens': 42, 'camera_assistant': 57, 'created_by_str': 50, 'name': 50,
		                            'shotname': 86, 'created_at': 50, 'takenum': 35, 'shutter': 50, 'lighting_camera': 67, 'iso': 30, 'path_root': 175, 'audio': 181, 'animator': 59},
		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		self.do_that_thing()