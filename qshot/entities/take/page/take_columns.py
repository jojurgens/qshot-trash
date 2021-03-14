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
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.editorial_columns as editorial_columns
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

EDIT = qshot.USERNAME == 'jo.jurgens'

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

class ColumnConfig(qgrid_columns.ColumnConfig3):

	def __init__(self, project, gridConfig=None, **swallow):
		self.project = project
		SM = project['technique'] =='Stop Motion'
		K5 = project['code']=='knerten5'
		MOMME = project['code']==qshot.KARDEMOMMEBY
		NOT_SM = not SM

		shot_tip = ('This columns shows read-only data from the shot that each '
		            'take is linked to. Go to the Shot page to edit it.')
		colName = {
		    'code':       'Code'          if NOT_SM else 'Name',
		    'length':     'Length'        if NOT_SM else 'Xsheet Length',
		    'cut_in':     'Source In'     if NOT_SM else 'Shot In',
		    'cut_out':    'Source Out'    if NOT_SM else 'Shot Out',
		    'cut_in_tc':  'Source In Tc'  if NOT_SM else 'Shot In',
		    'cut_out_tc': 'Source Out'    if NOT_SM else 'Shot Out',
		    'started':    'Shoot Date'    if NOT_SM else 'Started',
		    'comment':    'Dragon Layer Notes' if MOMME else 'Take Comments',
		    }
		_audit_column = {'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		HIDE, SHOW = True, False
		hide, show = False, True
		sm, not_sm = SM, NOT_SM
		self._columns_config = [
		    # code                      name                            edit     show   configs
		    ('cut_in',                  colName['cut_in'],  'int',      False,   SM,    {'columnGroup': 'Editorial'}),

		    ('thumbnail',               '',                 'filmstrip', False, SHOW,   {}),
		    ('id',                      '',                 'int',       False, SHOW,   {}),
			('projectname',             'Project',          'str',       EDIT,  HIDE,   _audit_column),
			('project_id',              '',                 'int',       EDIT,  HIDE,   _audit_column),
			('sequence_id',             '',                 'int',       EDIT,  HIDE,   _audit_column),
			('slate_id',                '',                 'int',       EDIT,  HIDE,   _audit_column),
		    ('seqname',                 'Sequence',         'str',       EDIT,  HIDE),
		    ('shotname',                'Shot',             'str',       EDIT,  SHOW),
		    ('main',                    'Main Take',        'bool',      True,  SHOW,   {'cellDelegateClass':  VersionMasterDelegate,
		                                                                                 'width': 22,
		                                                                                 'offsetLeft': 2,
		                                                                                 'offsetTop': 5}),
		    qshot.gui.columns.status.StatusColumn(gridConfig=gridConfig),
		    ('name',                    '',                 'str',      True,   SM,     {'private': SM,
		                                                                                 'html': True,
		                                                                                 'cellClass': TakeCodeCell,
		                                                                                 'cellDelegateClass':qgrid_delegates.HtmlDelegate}),
		    ('code',                    '',                 'str',      False,  K5,     {'html': True,
		                                                                                 'cellClass': TakeCodeCell,
		                                                                                 'cellDelegateClass':qgrid_delegates.HtmlDelegate}),
		    ('takenum',                 'Take num',         'int',       False, HIDE,   {'cellDelegateClass': TakeColorDelegate,
		                                                                                 'private': NOT_SM}),
		    ('layer',                   '',                 'str',      True,   SHOW,   {'cellDelegateClass':TakeColorDelegate}),
		    ('comment',                 colName['comment'], 'str',      True,   HIDE,   {'wordwrap': True, 'lineBreaks': True}),
		     tagEditor.TagColumn(),
		    ('exposures',               '',                 'int',      False,  NOT_SM, {'private': NOT_SM}),
		    ('length_xsheet',           colName['length'],  'int',      EDIT,   SHOW,   {'columnGroup': 'Editorial'}),
		    ('length_real',             'Files on Disk',    'int',      EDIT,   SHOW,   {'columnGroup': 'Editorial', 'private': NOT_SM}),
		    ('Shot>cut_duration',       'Shot Length',      'int',      False,  NOT_SM, {'columnGroup': 'Editorial', 'private': MOMME}),
		    ('cut_in',                  colName['cut_in'], 'int',       EDIT,   SHOW,   {'columnGroup': 'Editorial', 'private': MOMME}),
		    ('cut_out',                 colName['cut_out'],'int',       EDIT,   SM,     {'columnGroup': 'Editorial', 'private': MOMME}),
##		    ('cut_in_tc',               'TC In',            'str',      False,  SM,     {'columnGroup': 'Editorial', 'private': SM}),
##		    ('cut_out_tc',              'TC Out',           'str',      False,  SM,     {'columnGroup': 'Editorial', 'private': SM}),
		    editorial_columns.TimeCodeColumn('cut_in_tc',  name='Source In TC',  editable=EDIT, hidden=SM, columnGroup='Editorial', private=MOMME),
		    editorial_columns.TimeCodeColumn('cut_out_tc', name='Source Out TC', editable=EDIT, hidden=SM, columnGroup='Editorial', private=MOMME),
		    #('audio',                  '',                 'str',      True,   HIDE,  {'columnGroup': 'Editorial'}),
		    #('audio_offset',           '',                 'float',    True,   HIDE,  {'columnGroup': 'Editorial'}),
		    ('animator',                'Animator',         'str',      True,   NOT_SM, {'private': NOT_SM or MOMME}),
		    ('lighting_camera',         'DOP',              'str',      True,   NOT_SM, {'private': NOT_SM}),
		    ('camera_assistant',        'Cam Asst',         'str',      True,   NOT_SM, {'private': NOT_SM}),
		    ('camera',                  '',                 'str',      True,   NOT_SM, {'columnGroup': 'Camera'}),
		    ('lens',                    '',                 'str',      True,   SHOW,   {'columnGroup': 'Camera', 'align':'right'}),
		    ('aperture',                '',                 'str',      True,   SHOW,   {'columnGroup': 'Camera', 'align':'right'}),
		    #('shutter',                 '',                 'str',      True,   HIDE,   {'columnGroup': 'Camera', 'align':'right', 'private': NOT_SM}),
		    ('rotate',                  '',                 'int',      True,   NOT_SM, {'columnGroup': 'Camera', 'align':'right', 'private': NOT_SM}),

			('local_shoot',            '',                 'bool',     True,   HIDE,  {'private': NOT_SM or MOMME, 'columnGroup': 'Files'}),
		    ('moved',                  '',                 'bool',     True,   SHOW,  {'private': NOT_SM or MOMME, 'columnGroup': 'Files'}),
		    ('machine',                '',                 'str',      True,   SHOW,  {'private': NOT_SM,          'columnGroup': 'Files'}),
			('local_purged',           '',                 'bool',     True,   HIDE,  {'private': NOT_SM or MOMME, 'columnGroup': 'Files'}),
		    ('started',                 colName['started'], 'datetime', EDIT,   SHOW),
		    ##('oldest_frame',          'Oldest Frame',     'datetime', EDIT,   HIDE,  {'private': NOT_SM}),
		    #('description',             colName['descr'],  'str',      True,    HIDE,  {'private': NOT_SM,
		    #                                                                            'columnGroup': ('' if NOT_SM else 'Files')}),
		    ('finished',                '',                 'datetime', EDIT,   SHOW,  {'private': NOT_SM}),
		    ('slatename',               'Slate',            'str',      False,   False,  {}),
		    #('slate_status',            '',                 'str',      False,   False,  {}),
			qshot.gui.columns.status.StatusColumn(code='slate_status', hidden=True, gridConfig=gridConfig),
		    VersionColumn('version_latest',  'Latest Version', gridConfig=gridConfig),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': ['projectname',
		                    'cut_in', 'cut_out', 'edit_in', 'edit_out'], # 'seqname', 'code', 'name'
		    'defaultColumnWidths': {'comment': 306, 'layer': 50, 'code': 158, 'updated_at': 50, 'length_xsheet': 50, 'version_latest': 230, 'load_id': 50, 'load_id:version': 32,
		                            'aspect': 31, 'image_quality': 81, 'id': 31, 'exposure_num': 27, ' ': 0, 'length_full': 69, 'updated_by_str': 50, 'length_real': 70, 'camera': 36,
		                            'aperture': 46, 'thumbnail': 50, 'status': 50, 'description': 167, 'lens': 42, 'camera_assistant': 57, 'created_by_str': 50, 'name': 130,
		                            'shotname': 86, 'created_at': 50, 'takenum': 35, 'shutter': 50, 'lighting_camera': 67, 'iso': 30, 'path_root': 175, 'audio': 181, 'animator': 59,
		                            'machine': 60, 'cut_in_tc': 67, 'cut_out_tc': 67, 'started': 80},
		    'columns_hide': {},
		    'tooltips': {
		        'length_real':   'Actual number of frames found on disk . This may differ from x-sheet length on takes that have not been conformed yet',
		        'length_xsheet': 'Length of take in Dragon (same as exposure sheet; excluding hidden frames etc)',
		        'started':       'The oldest frame in the main take X1 folder, not including deleted frames',
		        'oldest_frame':  'The oldest frame in the whole take folder, including frames removed by conform'
		    }
		}
		if NOT_SM:
			self.args['defaultColumnWidths'].update({'code':         170,
			                                         'name':         155,
			                                         'comment':      257,
			                                         'cut_in':        62,
			                                         'cut_out':       69,
			                                         'description':  167,
			                                         'name':         140,
			                                         'seqname':       59,
			                                         'status':        27,
			                                         'tagstr':        66,
			                                         'layer':         35,
			                                         'takenum':       35,
			                                         'thumbnail':     49})

		self.createColumnEntries()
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
		if self._rowSourceData['projectname'] == 'NOT_SMen4':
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


##		    ('Shot>title',              'Title',            'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': NOT_SM}),
##		    ('Shot>id',                 'Database Id',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sched_unit',         'Unit',             'int',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sched_date',         'Shoot Date',       'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
##		    ('Shot>shoot_week',         'Week Shoot',       'int',      False,  {'hidden': False, 'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': NOT_SM}),
####		    ('Shot>comp_week',          'Week Comp',        'int',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': NOT_SM}),
##		    ('Shot>location',           'Location',         'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip, 'private': NOT_SM}),
####		    ('Shot>time_of_day',        'Time of Day',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
##		    ('Shot>tagstr',             'Tags',             'str',      False,  {'hidden': True,  'columnGroup': 'Shot', 'tooltip':shot_tip}),
####		    ('Shot>sm_camera',          'Camera',           'str',      False,  {'hidden': True,  'columnGroup': 'Shot'}),
####		    ('Shot>sm_moco',            'Moco',             'str',      False,  {'hidden': True,  'columnGroup': 'Shot'}),
##
####		    ('Shot>sm_mattepaint',      'Matte Paint',      'str',      False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip}),
##		    ('Shot>sm_vfx',             'Vfx',              'str',      False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_chromakey',      'Chromakey',        'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_mattepainting',  'Mattepainting',    'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_setextension',   'Set Extension',    'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_rigremoval',     'Rig Removal',      'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_tracking',       'Tracking',         'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_cg',             'Cg',               'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),
##		    ('Shot>vfx_roto',           'Roto',             'bool',     False,  {'hidden': True,  'columnGroup': 'Shot/Vfx', 'tooltip':shot_tip, 'private':NOT_SM}),