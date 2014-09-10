import sys
EDIT = True
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.qgrid as qgrid
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.version.column as version_column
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
		    #('hack',          '.',         'str',         False, {'width':15, 'hidden':True, 'private':True}),
		    FilmStripColumn(gridConfig=gridConfig, width=128),
		    ('id',            'id',         'id',          False, {'hidden': True}),
		    ('shotname',      'Shot',       'str',         False, {'hidden': True,
		                                                           'wordwrap': 1}),

		    ('code',          '',           'str',         False,
			 {'hidden': True,
		      'html': True,
			  'cellClass': version_column.TakeCodeCell,
			  'cellDelegateClass':qshot.qgrid.delegates.HtmlDelegate,
			 }),
		    ('name',          '',           'str',         True,  {}),
		    qgrid.StatusColumn(gridConfig=gridConfig),
		    # ('status',        '',         'str',         False, {}),

		    ('layer',         '',           'str',         True,  {'cellDelegateClass':TakeColorDelegate,
		                                                           'hidden': True}),

		    ('description',   '',           'str',         True,  {'hidden': True,
		                                                           'wordwrap': 1}),
		    ('takenum',       'Take num',   'str',         False, {'cellDelegateClass':TakeColorDelegate,
		                                                           'hidden': True}),
		    ('exposures',      '',          'str',         False, {'cellDelegateClass':TakeColorDelegate,
		                                                          'hidden': True}),
		    ('length_xsheet',   'Length',   'int',         False, {'columnGroup': 'Editorial'}),

		    ('length_real',     'Length on Disk','int',    False, {'columnGroup': 'Editorial',
		                                                              'hidden': 'qshot-dev' not in __file__}),

		    ('head',            'Head In',  'int',         False, {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('cut_in',          'Shot In',  'int',         False, {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('cut_out',         'Shot Out', 'int',         False, {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('tail',            'Tail Out', 'int',         False, {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('audio',           '',         'str',         True,  {'hidden': True, 'columnGroup': 'Editorial'}),
		    ('audio_offset',    '',         'float',       True,  {'hidden': True, 'columnGroup': 'Editorial'}),

		    ('animator',        'Animator', 'str',         True,  {'hidden': False}),
		    ('lighting_camera', 'DOP',      'str',         True,  {'hidden': False}),
		    ('camera_assistant','Cam Asst', 'str',         True,  {'hidden': False}),

		    ('camera',          '',         'str',         True,  {'columnGroup': 'Camera'}),
		    ('lens',            '',         'str',         True,  {'columnGroup': 'Camera', 'align':'right'}),
		    ('iso',             '',         'int',         True,  {'columnGroup': 'Camera', 'align':'right', 'hidden':True}),
		    ('aperture',        '',         'str',         True,  {'columnGroup': 'Camera', 'align':'right'}),
		    ('shutter',         '',         'str',         True,  {'columnGroup': 'Camera', 'align':'right'}),
		    ('aspect',          '',         'str',         True,  {'columnGroup': 'Camera', 'align':'right', 'hidden':True}),
		    ('image_quality',   '',         'str',         True,  {'columnGroup': 'Camera', 'hidden':True}),

		    ('local_shoot',     '',         'bool',         False,  {'hidden':True}),
		    ('moved',           '',         'bool',         False,  {'hidden':True}),
		    ('machine',         '',         'str',          False,  {'hidden':True}),

		    version_column.VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig, hidden=True),
		    ('comment',        '',          'str',       True,  {'wordwrap': True,
		                                                         'lineBreaks': True}),
		    ('path_root',     'Path',       'str',       False, {'wordwrap': True,
		                                                         'hidden':True}),
		    ('load_id',        'Take Load', 'str',       False, {'wordwrap': True,
		                                                         'hidden': True,
		                                                         'private': 'qshot-dev' not in __file__}),
		    ('load_id:version', 'Version Load', 'str',   False, {'wordwrap': True,
		                                                         'hidden': True,
		                                                         'private':  'qshot-dev' not in __file__}),
		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname', 'seqname', 'scenename', 'id', 'name', 'code',
		                    'cut_in', 'cut_out', 'edit_in', 'edit_out', 'audio'],
		    'defaultColumnWidths': {'comment': 200, 'layer': 50, 'code': 153, 'moved': 48, 'updated_at': 50, 'length_xsheet': 46, 'version_latest': 230,
		                            'load_id': 50, 'load_id:version': 32, 'aspect': 31, 'image_quality': 81, 'id': 31, 'audio_offset': 27, 'machine': 56,
		                            'updated_by_str': 52, 'length_real': 77, 'tail': 27, 'camera': 36, 'aperture': 28, 'thumbnail': 50, 'exposures': 27,
		                            'status': 27, 'head': 36, 'description': 166, 'camera_assistant': 57, 'cut_in': 50, 'lens': 42, 'created_by_str': 50,
		                            'name': 139, 'shotname': 86, 'created_at': 50, 'takenum': 35, 'shutter': 50, 'lighting_camera': 67, 'local_shoot': 36,
		                            'iso': 30, 'path_root': 175, 'cut_out': 50, 'audio': 181, 'animator': 59}
,
		    'columns_hide': {},
		    'tooltips': {
		        'length_real': 'Actual number of frames found on disk . This may differ from x-sheet length on takes that have not been conformed yet',
		        'length_xsheet': 'Length of take in Dragon (same as exposure sheet; excluding hidden frames etc)',
		    }
		}
		self.do_that_thing()