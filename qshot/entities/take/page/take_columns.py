import sys

import qshot.gui.columns.status

EDIT = True
_MAYA = False#'maya' in sys.executable
import qshot
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks
import qshot.gui.tagEditor2 as tagEditor
import qshot.gui.columns.icon_columns as icon_columns
from qshot.entities.version.page.version_cell import VersionErrorsColumn, EntityCell, VersionMasterDelegate, VersionColumn
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns

class TakeColorDelegate(qgrid_delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		item, cell = cell or index.internalPointer().itemData[index.column()]
		fontColor, backgroundColor = \
		    super(TakeColorDelegate, self).getColors(painter, option, index, cell)

		columnCode = cell._columnConfig['code']

		if columnCode == 'layer':
			fontColor = Color2((51,204,102)).qcolor
		elif columnCode == 'takenum':
			fontColor = Color2((204,255,102)).qcolor
		elif columnCode == 'exposure_num':
			fontColor = Color2((229,137,234)).qcolor

		return fontColor, backgroundColor

DEV = qshot.USERNAME == 'jo'

class VersionMasterDelegate(qgrid_delegates.CheckBoxDelegate):
	iconOn  = qicons.gui.checkbox_12_green
	iconOff = qicons.gui.transparent
	"""
	_icons = {}
	def __init__(self, *args, **kwargs):
		self._icons = [qicons.gui.transparent, qicons.gui.checkbox_12_green]
		super(VersionMasterDelegate, self).__init__(*args, **kwargs)

	def paint(self, painter, option, index):
		cell = self.getData(index, True)
		icon = self._icons[1 if cell.value else 0]
		# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
		qgrid_delegates.ImageDelegate.paint(self, painter, option,
		                                          index, cell, icon)
	"""

class ColumnConfig(qgrid_columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		KNERT = projectname in ('knerten4', 'knerten5')
		shot_tip = ('This columns shows read-only data from the shot that each '
		            'take is linked to. Go to the Shot page to edit it.')
		colnames = {
		    'code':    'Code' if KNERT else 'Name',
		    'length':  'Length' if KNERT else 'Xsheet Length',
		    'descr':   'Take Comments' if KNERT else 'Backup/X1 difference',
		    'comment': 'Shot Comments' if KNERT else 'Comments',
		    }
		_audit_column = {'hidden': True,
		                 'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		self._columns_config = [
		    #('hack',          '.',         'str',         False, {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',      '',          'filmstrip', False,    {#'setters':_SETTERS,
		                                                            'width':128}),
		    ('id',             '',          'id',        False, {}),
			('projectname',    'Project',   'str',       DEV, _audit_column),
			('sequence_id',    '',          'int',       DEV, _audit_column),
			('project_id',     '',          'int',       DEV, _audit_column),
		    ('_thumbnail',     'Thumbnail Text','str',   True,  _audit_column),

##		    icon_columns.StatusColumn(name='Shoot Status',
##		                              nicename='Shoot Status',
##		                              editable = False,
##		                              columnGroup = 'Shot',
##		                              cellContextMenu = False,
##		                              showMenuOnDoubleClick = False,
##		                              gridConfig=gridConfig,
##		                              private=KNERT),

		    ('seqname',                 'Sequence Name',    'str',      False,  {'hidden': True,  }),
		    ('shotname',                'Shot Name',        'str',      False,  {'hidden': False, }),
		    ('takenum',                 'Take num',         'int',      False,  {'cellDelegateClass': None if KNERT else TakeColorDelegate,
		                                                                         'hidden': not KNERT}),
##		    ('Shot>title',              'Title',            'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': KNERT}),
##		    ('Shot>id',                 'Database Id',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sched_unit',         'Unit',             'int',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sched_date',         'Shoot Date',       'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
##		    ('Shot>shoot_week',         'Week Shoot',       'int',      False,  {'hidden': False, 'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': KNERT}),
####		    ('Shot>comp_week',          'Week Comp',        'int',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': KNERT}),
##		    ('Shot>location',           'Location',         'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': KNERT}),
####		    ('Shot>time_of_day',        'Time of Day',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
##		    ('Shot>tagstr',             'Tags',             'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sm_camera',          'Camera',           'str',      False,  {'hidden': True,  'columnGroup': 'Shot'}),
####		    ('Shot>sm_moco',            'Moco',             'str',      False,  {'hidden': True,  'columnGroup': 'Shot'}),
##
####		    ('Shot>sm_mattepaint',      'Matte Paint',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip}),
##		    ('Shot>sm_vfx',             'Vfx',              'str',      False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_chromakey',      'Chromakey',        'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_mattepainting',  'Mattepainting',    'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_setextension',   'Set Extension',    'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_rigremoval',     'Rig Removal',      'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_tracking',       'Tracking',         'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_cg',             'Cg',               'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),
##		    ('Shot>vfx_roto',           'Roto',             'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':KNERT}),

		    ('name',                    '',                 'str',      True,   {'hidden': not KNERT,
		                                                                         'private': not KNERT,
		                                                                         'html': True,
		                                                                         'cellClass': TakeCodeCell,
		                                                                         'cellDelegateClass':qgrid_delegates.HtmlDelegate,
		                                                                        }),
		    ('code',                    '',                 'str',      False,  {'hidden': False,
		                                                                         'html': True,
		                                                                         'cellClass': TakeCodeCell,
		                                                                         'cellDelegateClass':qgrid_delegates.HtmlDelegate,
		                                                                        }),

		    ('main',                    'Main Take',        'bool',     True,   {'cellDelegateClass':  VersionMasterDelegate,
		                                                                         'width': 22,
		                                                                         'offsetLeft': 2,
		                                                                         'offsetTop': 5,
		                                                                         'hidden': KNERT}),

		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig),

		    ('layer',                   '',                 'str',      True,   {'cellDelegateClass':TakeColorDelegate,
		                                                                         'hidden': True, 'private': KNERT}),

		    ('comment',                 colnames['comment'],'str',      True,   {'hidden': not KNERT, 'wordwrap': True, 'lineBreaks': True}),
		     tagEditor.TagColumn(),
		    ('exposures',               '',                 'int',      False,  {'hidden': False, 'private': KNERT}),

		    ('length_xsheet',           colnames['length'], 'int',      DEV,    {'columnGroup': 'Editorial'}),

		    ('length_real',             'Files on Disk',    'int',      DEV,    {'columnGroup': 'Editorial', 'private': KNERT}),
		    ('Shot>cut_duration',       'Shot Length',      'int',      False,  {'hidden': KNERT,  'columnGroup': 'Editorial'}),

##		    ('head',                    'Head In',          'int',      False,  {'hidden': True,  'columnGroup': 'Editorial', 'private': KNERT}),
		    ('cut_in',                  'Shot In',          'int',      False,  {'hidden': not KNERT,    'columnGroup': 'Editorial'}),
		    ('cut_out',                 'Shot Out',         'int',      False,  {'hidden': not KNERT,    'columnGroup': 'Editorial'}),
		    ('cut_in_tc',               'TC In',            'str',      False,  {'hidden': not KNERT,   'columnGroup': 'Editorial', 'private': not KNERT}),
		    ('cut_out_tc',              'TC Out',           'str',      False,  {'hidden': not KNERT,   'columnGroup': 'Editorial', 'private': not KNERT}),
##		    ('tail',                    'Tail Out',         'int',      False,  {'hidden': True,  'columnGroup': 'Editorial', 'private': KNERT}),
##		    ('audio',                   '',                 'str',      True,   {'hidden': True,  'columnGroup': 'Editorial'}),
##		    ('audio_offset',            '',                 'float',    True,   {'hidden': True,  'columnGroup': 'Editorial'}),

		    ('animator',                'Animator',         'str',      True,   {'hidden': KNERT, 'private': KNERT}),
		    ('lighting_camera',         'DOP',              'str',      True,   {'hidden': KNERT, 'private': KNERT}),
		    ('camera_assistant',        'Cam Asst',         'str',      True,   {'hidden': KNERT, 'private': KNERT}),

		    ('camera',                  '',                 'str',      True,   {'columnGroup': 'Camera'}),
		    ('lens',                    '',                 'str',      True,   {'columnGroup': 'Camera', 'align':'right'}),
		    ('aperture',                '',                 'str',      True,   {'columnGroup': 'Camera', 'align':'right', 'hidden':True, 'private': KNERT}),
		    ('shutter',                 '',                 'str',      True,   {'columnGroup': 'Camera', 'align':'right', 'hidden':True, 'private': KNERT}),
##		    ('aspect',                  '',                 'str',      True,   {'columnGroup': 'Camera', 'align':'right', 'hidden':True}),
		    ('rotate',                  '',                 'int',      True,   {'columnGroup': 'Camera', 'align':'right', 'hidden':True, 'private': KNERT}),
##		    ('image_quality',           '',                 'str',      True,   {'columnGroup': 'Camera', 'hidden':True}),


		    # Deprecated until next SM movie
		    ##('local_shoot',             '',                 'bool',     True,   {'hidden':True,  'private': KNERT, 'columnGroup': 'Files'}),
		    ##('moved',                   '',                 'bool',     True,   {'hidden':False, 'private': KNERT, 'columnGroup': 'Files'}),
		    ##('machine',                 '',                 'str',      True,   {'hidden':False, 'private': KNERT, 'columnGroup': 'Files'}),
		    ##('local_purged',            '',                 'bool',     True,   {'hidden':True,  'private': KNERT, 'columnGroup': 'Files'}),

		    ('started',                 '',                 'datetime', DEV,    {'private': KNERT}),
		    ('oldest_frame',            'Oldest Frame',     'datetime', DEV,    {'private': KNERT, 'hidden': True}),
		    ('description',             colnames['descr'],  'str',      True,   {'hidden': not KNERT,
		                                                                         'columnGroup': ('' if KNERT else 'Files')}),
		    ('finished',                '',                 'datetime', DEV,    {'private': KNERT}),

		    VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig, hidden=True),
##		    ('comment_shot',            'Shot Comments',     'str',      True,  {'wordwrap': True, 'lineBreaks': True, 'private': not KNERT}),
##		    ('path_root',     'Path',       'str',       False, {'wordwrap': True,
##		                                                         'hidden':True}),
##		    ('load_id',        'Take Load', 'str',       False, {'wordwrap': True,
##		                                                         'hidden': True,
##		                                                         'private': 'qshot-dev' not in __file__}),
##		    ('load_id:version', 'Version Load', 'str',   False, {'wordwrap': True,
##		                                                         'hidden': True,
##		                                                         'private':  'qshot-dev' not in __file__}),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname',
		                    'cut_in', 'cut_out', 'edit_in', 'edit_out'], # 'seqname', 'code', 'name'
		    'defaultColumnWidths': {'comment': 306, 'layer': 50, 'code': 158, 'updated_at': 50, 'length_xsheet': 50, 'version_latest': 230, 'load_id': 50, 'load_id:version': 32,
		                            'aspect': 31, 'image_quality': 81, 'id': 31, 'exposure_num': 27, ' ': 0, 'length_full': 69, 'updated_by_str': 50, 'length_real': 70, 'camera': 36,
		                            'aperture': 28, 'thumbnail': 50, 'status': 50, 'description': 167, 'lens': 42, 'camera_assistant': 57, 'created_by_str': 50, 'name': 130,
		                            'shotname': 86, 'created_at': 50, 'takenum': 35, 'shutter': 50, 'lighting_camera': 67, 'iso': 30, 'path_root': 175, 'audio': 181, 'animator': 59,
		                            'machine': 60},
		    'columns_hide': {},
		    'tooltips': {
		        'length_real':   'Actual number of frames found on disk . This may differ from x-sheet length on takes that have not been conformed yet',
		        'length_xsheet': 'Length of take in Dragon (same as exposure sheet; excluding hidden frames etc)',
		        'started':       'The oldest frame in the main take X1 folder, not including deleted frames',
		        'oldest_frame':  'The oldest frame in the whole take folder, including frames removed by conform'
		    }
		}
		if KNERT:
			self.args['defaultColumnWidths'].update({
			                                         'code': 143,
			                                         'comment': 257,
			                                         'cut_in_tc': 62,
			                                         'cut_out_tc': 62,
			                                         'description': 167,
			                                         'name': 134,
			                                         'seqname': 59,
			                                         'shotname': 33,
			                                         'status': 27,
			                                         'tagstr': 144,
			                                         'takenum': 35,
			                                         'thumbnail': 49,})

		self.do_that_thing()
		self.setColumnColors()

	def setColumnColors(self):
		import qshot.entities.shot.page.shot_columns as shot_columns
		shot_columns.setColumnColors(self)


class TakeCodeCell(qgrid_data.Cell):
	def setCellData(self):
		# slate: A056 take: C016 date: 160331 R10R
		# A056C016_160331_R10R
		key = self._columnConfig.code
		code = self._rowSourceData[key]
		tokens = code.split('_')
		if self._rowSourceData['projectname'] == 'knerten4':
			if ' - ' in code and self._rowSourceData['status'] in('ip','rej'):
				seq, code = code.split(' - ')
				text = ('<font color=grey>seq {seq} - <font color=lightblue>{slate}</font>'
			            '<font color=#3c6> {take}</font> '
			            '<font color=#cf6>{date}</font> {whatev}').format(seq=seq,
			                                                              slate=code[:4],
			                                                              take=code[4:8],
			                                                              date=code[9:15],
			                                                              whatev=code[16:])
			else:
				text = ('<font color=grey><font color=lightblue>{slate}</font>'
			            '<font color=#3c6> {take}</font> '
			            '<font color=#cf6>{date}</font> {whatev}').format(slate=code[:4],
			                                                             take=code[4:8],
			                                                             date=code[9:15],
			                                                             whatev=code[16:])
		elif len(tokens)==4:
			seq, shot, layer, take = tokens
			text = ('<font color=grey><font color=lightblue>{seq}_<b>{shot}</b></font>_'
		            '<font color=#3c6>{layer}</font>_'
		            '<font color=#cf6>{take}</font>').format(**locals())
		##         '<font color=#e589ea>{exposure}</font>').format(**locals())
		else:
			try:
				if tokens[0][0]+tokens[0][4] + tokens[1][0]+tokens[1][4]==u'q.s.':
					text = ('<font color=lightblue>{0}_<b>{1}</b></font><font color=#cf6>_{2}</font>'
				            .format(tokens[0], tokens[1], '_'.join(tokens[2:])))
				else:
					text = code
			except:
				text = code

		self.value_display = text
		self.value_sort = code
		return text