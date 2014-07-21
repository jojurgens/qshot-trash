import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
from qshot.qt import QtCore, QtGui, Qt
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn, FilmStripColumn
from qshot.entities.version.column import VersionColumn, VersionErrorsColumn, VersionCountColumn
import qshot.qgrid.delegates
from qshot.qt.color import Color2
from qshot.qgrid.config import colors as COLORS
import qshot.gui.scratch as guiscratch

RELOAD_SHOTNAME_PAINT = False
class ShortNameDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		item = index.internalPointer()
		data = item.itemData[index.column()]
		fontColor, backgroundColor = super(ShortNameDelegate, self).getColors(painter, option, index, data)
		if RELOAD_SHOTNAME_PAINT:
			reload(guiscratch)
		fontColor = guiscratch.ShortNameDelegate__getColors(data)
		return fontColor, backgroundColor

	def paintText(self, painter, option, index,
	              fontColor, data, text, margin_left=0, margin_right=0,
	              horizontal_align=None, vertical_align=Qt.AlignTop):
		guiscratch.ShortNameDelegate__paintText(self, painter, option, index,
		                                        fontColor, data, text, margin_left, margin_right,
		                                        horizontal_align, vertical_align)


class PriorityColorDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(22,22,22)

		if data['value'] in (1,'1'):
			backgroundColor = Color2((255,224,123)).qbrush
		elif data['value'] in (2,'2'):
			backgroundColor = Color2((254,194,58)).qbrush
		elif data['value'] in (3,'3'):
			backgroundColor = Color2((255,90,90)).qbrush
		else:
			backgroundColor = Color2((120,120,120)).qbrush

		return fontColor, backgroundColor


class FuckYouRasmusDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(22,22,22)

		if data['value'] ==  'c: 1, f: 1':
			backgroundColor = Color2((100,200,85)).qbrush
		elif data['value'] ==  'c: 0, f: 0':
			backgroundColor = Color2((120,220,85)).qbrush
		elif data['value'] == 'c: 1, f: 0':
			backgroundColor = Color2((255,91,90)).qbrush
		elif data['value'] == 'c: 0, f: 1':
			backgroundColor = Color2((144,144, 255)).qbrush
		elif data['value'] == 'NEW':
			backgroundColor = Color2((255,210,0)).qbrush
		else:
			return super(FuckYouRasmusDelegate, self).getColors(painter, option, index, data)

		return fontColor, backgroundColor


class FuckYouMaipoDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(22,22,22)

		if data['value'] ==  'same':
			backgroundColor = Color2((124,190,124)).qbrush
		elif data['value'] ==  'reject':
			backgroundColor = Color2((240,95,95)).qbrush
		elif data['value'] == 'missing':
			backgroundColor = Color2((255,189,68)).qbrush
		else:
			backgroundColor = Color2((120,120,120)).qbrush
		return fontColor, backgroundColor


class FuckYouShortcutDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data=None, alternatingRowColors=-1, hover=-1):
		data = data or index.internalPointer().itemData[index.column()]
		columnCode = data._columnConfig['code']

		fontColor =  QtGui.QColor(40,40,40)

		if data['value'] ==  '2':
			backgroundColor = Color2((154,219,255)).qbrush
		elif data['value'] ==  '3':
			backgroundColor = Color2((255,228,154)).qbrush
		else:
			backgroundColor = Color2((120,120,120)).qbrush
		return fontColor, backgroundColor

import qshot.qt.icons as qicons

class ColumnConfig(qshot.qgrid.columns.ColumnConfig):

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		SOLAN2 = 'solan2' in projectname
		SOLAN = projectname in ('solan', 'solan2', 'solan2_animatic3',
		                             'solan2_animatic35', 'solan2_animatic4')

		self._columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			FilmStripColumn(gridConfig=gridConfig, width=128),
			#ThumbnailColumn(width=180),

			('id',            'Database Id',   'id',       False,   {'hidden': True,
		                                                         'columnGroup': 'Main'}),
			#('shot_collection_id',            'idd',        'id',       False,   {'hidden': False}),


##			('projectname',    'Project',   'str',     False,   {'hidden': True,
##		                                                         'columnGroup': 'Main'}),
			('seqname',        'Sequence',  'str',     False,   {'hidden': True,
		                                                         'columnGroup': 'Main'}),
			('scenename',      'Scene',     'str',     False,   {'hidden': not _MAYA,
		                                                         'wordwrap': True,
		                                                         'columnGroup': 'Main'}),


			('code',          'Name',      'str',      projectname=='solan2_animatic35' ,
		                                               {'wordwrap': True,
		                                                'delegate': 'shot',
		                                                'columnGroup': 'Main'}),
			('shortname',     'Short Name', 'str',      True, {'cellDelegateClass': ShortNameDelegate,
		                                                       'hidden': not SOLAN2,'private': not SOLAN2,
		                                                       'columnGroup': 'Main'}),
			('shotgroup_name',            'Group',        'str',       False,   {'hidden': not SOLAN2,'private': not SOLAN2, 'wordwrap':True}),


			('title',          '',         'str',      True,    {'hidden': not SOLAN,
		                                                         'wordwrap': 1,
		                                                         'columnGroup': 'Main'}),
			('location',       '',         'str',      True,    {'hidden': not SOLAN}),
		    ('int_ext',        'Int Ext',  'str',      True,    {'hidden': True}),
			('time_of_day',    'Time of Day','str',    True   , {'hidden': not SOLAN}),
			('sm_notes',    'Breakdown Notes','str',   True,    {'private': not SOLAN,
		                                                         'hidden': not SOLAN,
		                                                         'showTooltip': True,
		                                                         'wordwrap': True,
		                                                         'lineBreaks': True}),

		    ('description',    '',         'str',      edit   , {'hidden': True,
		                                                         'lineBreaks': True,
		                                                         'width':50,
		                                                         'showTooltip': True}),
##			('priority',       '',         'int',      edit   , {'hidden': projectname!='solan2_animatic2',
##		                                                         'private': projectname!='solan2_animatic2',
##				                                                 'width':50,
##		                                                         'showTooltip': True,
##				                                                 'cellDelegateClass': PriorityColorDelegate}),
			('cut_in',        'Cut In',    'int',      True   , {'hidden': not _MAYA,
		                                                         'columnGroup': 'Editorial'}),
			('cut_out',       'Cut Out',   'int',      True   , {'hidden': not _MAYA,
		                                                         'columnGroup': 'Editorial'}),

			('edit_in',       'Edit In',   'int',      True   , {'hidden': not _MAYA and projectname!='solan2_animatic35',
		                                                         'columnGroup': 'Editorial'}),
			('edit_out',      'Edit Out',  'int',      True   , {'hidden': not _MAYA,
		                                                         'columnGroup': 'Editorial'}),

		    ('cut_duration',  'Frames',    'int',      False,   {'align': 'right',
		                                                         'columnGroup': 'Editorial'}),

			('seconds',       'Seconds',   'str',      False,   {'align': 'right',
		                                                         'columnGroup': 'Editorial'}),
			('fps',           '',          'int',      False,   {'align': 'right',
		                                                         'hidden': True,
		                                                         'columnGroup': 'Editorial'}),
		    ('audio',         'Audio',         'str',  True,    {'wordwrap': 1,
		                                                         'hidden':True,
		                                                         'showTooltip': True,
		                                                         'columnGroup': 'Editorial'}),
		    ('audio_offset',  'Audio Offset',  'int',  True,    {'hidden':True,
		                                                         'columnGroup': 'Editorial'}),
		    ('has_dialogue',  'Dialogue',              'bool',  True,   {'hidden': not SOLAN2,
		                                                                 'private': not SOLAN2,
		                                                                 'columnGroup': 'Editorial'}),


			('sm_match',  'Cut/Frames match',       'str',      False,  {'hidden': not SOLAN2,'private': not SOLAN2,
		                                                                 'cellDelegateClass': FuckYouRasmusDelegate,
		                                                                 'columnGroup': 'Solan Animatic Merge'}),
			('sm_breakdown_status',  'BD Status',   'str',      True,   {'hidden': not SOLAN2,'private': not SOLAN2,
		                                                                 'cellDelegateClass': FuckYouMaipoDelegate,
		                                                                 'columnGroup': 'Solan Animatic Merge'}),
		    ('sm_anm_cuts',   'Cuts 2/3',           'str',      False,  {'hidden': not SOLAN2,
		                                                                 'columnGroup': 'Solan Animatic Merge'}),
		    ('sm_anm_source',   'Animatic Source',  'int',      False,  {'hidden': not SOLAN2,'private': not SOLAN2,
		                                                                 'cellDelegateClass': FuckYouShortcutDelegate,
		                                                                 'columnGroup': 'Solan Animatic Merge'}),

##			('screenplay',      '',         'str',     edit,    {'hidden':  'solan2_animatic2' not in projectname,
##		                                                         'private': 'solan2_animatic2' not in projectname,
##		                                                         'width':250,
##		                                                         'lineBreaks': True,
##		                                                         'showTooltip': True}),


		    ('created_by_str', 'Created by',   'str',      False, {'hidden': True,
		                                                           'columnGroup': 'Auditing',
		                                                           'auditing':True}),
			('created_at',     'Created on',   'str',      False, {'hidden': True,
		                                                           'columnGroup': 'Auditing',
		                                                           'auditing':True}),
			('updated_by_str', 'Updated by',   'str',      False, {'hidden': True,
		                                                           'columnGroup': 'Auditing',
		                                                           'auditing':True}),
			('updated_at',     'Updated on',   'str',      False, {'hidden': True,
		                                                           'columnGroup': 'Auditing',
		                                                           'auditing':True}),

		    #VersionInfoColumn('image_sequence_info', 'Version Info', hidden=True),
		    #VersionCountColumn('version_count', 'Count'),
		    VersionColumn('version_latest',  'Latest Version', hidden=SOLAN, gridConfig=gridConfig),
		    VersionErrorsColumn('version_errors',  'Render Errors', hidden=True, gridConfig=gridConfig),
		]

		if SOLAN:
			for code in ('sm_anim sm_set sm_prop_anim sm_prop_special sm_puppet sm_passes '
						 'sm_rig sm_camera sm_moco sm_cheese sm_mattepaint sm_vfx vfx_chromakey vfx_mattepainting '
						 'vfx_setextension vfx_rigremoval vfx_tracking vfx_cg vfx_roto').split(' '):
				name = code.replace('sm_', '').replace('_', ' ').capitalize()
				type = ['str','bool'][code.startswith('vfx_')]

				cellClass = [None, ListOfThings][code in
				                ('sm_prop_anim', 'sm_prop_special', 'sm_puppet')]

				self._columns_config.append([code, name, type, True,
				                             {'private': not SOLAN,
				                              'hidden': not SOLAN,
				                              'wordwrap': False,
				                              'columnGroup': ['Solan Breakdown', 'Solan Vfx']['vfx' in code],
				                              #'cellContextMenu': contextmenus.get(code),
				                              'lineBreaks': code.startswith('sm_'),
				                              'showTooltip': code.startswith('sm_'),
				                              'cellClass': cellClass,
				                              'width': 50}])


		self.args = {
	                'gridConfig': gridConfig or {},
	                'no_grouping': ['id',
		                #'seconds','cut_in', 'cut_out', 'edit_in', 'edit_out',
		                'audio_offset', 'description', 'screenplay', 'shortname', 'title',
		                'sm_notes', 'sm_passes', 'sm_anim', 'sm_camera', 'sm_moco', 'sm_notes', 'sm_prop_anim',
		                'sm_prop_special', 'sm_puppet', 'sm_rig', 'sm_set', 'sm_vfx',
		                'version_latest'],

	                'defaultColumnWidths': {'thumbnail': 75,
		                                    'aspect_ratio': 43,
		                                    'audio': 130,
		                                    'audio_offset': 64,
		                                    'code': 85,
		                                    'cut_duration': 48,
		                                    'cut_in': 40,
		                                    'cut_out': 50,
		                                    'data': 50,
		                                    'sm_notes': 119,
		                                    'description': 119,
		                                    'edit_in': 41,
		                                    'edit_out': 48,
		                                    'fps': 27,
		                                    'hack': 0,
		                                    'id': 30,
		                                    'int_ext': 50,
		                                    'location': 93,
		                                    'movie_date': 84,
		                                    'priority': 20,
		                                    'projectname': 53,
		                                    'scenename': 97,
		                                    'screenplay': 250,
		                                    'seconds': 53,
		                                    'seqname': 50,
		                                    'sm_anim': 150,
		                                    'sm_camera': 121,
		                                    'sm_moco': 50,
		                                    'sm_notes': 50,
		                                    'sm_prop_anim': 50,
		                                    'sm_prop_special': 90,
		                                    'sm_puppet': 127,
		                                    'sm_rig': 107,
		                                    'sm_set': 61,
		                                    'sm_vfx': 103,
		                                    'time_of_day': 100,
		                                    'title': 155,
		                                    'version_errors': 10,
		                                    'version_latest': 230,
		                                    'vfx_cg': 34,
		                                    'vfx_chromakey': 50,
		                                    'vfx_mattepainting': 50,
		                                    'vfx_rigremoval': 50,
		                                    'vfx_setextension': 50,
		                                    'vfx_tracking': 50},
	            'columns_hide': {},
		        'tooltips': {
		                    'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		                }
	            }
		self.insert_task_columns(insert_after='title')
		self.do_that_thing()

		if SOLAN:# and 'jj' in __file__:
			import qshot.gui.pages.details as det
			contextmenus = {
	            'sm_mattepaint':   det.AssetContextMenu ,
	            'location':        det.AssetContextMenu ,
	            'time_of_day':     det.AssetContextMenu ,
			    'sm_cheese':       det.AssetContextMenu ,
			    'sm_breakdown_status': det.AssetContextMenu,
	            #'sm_prop_anim':    det.AssetContextMenu,
	            #'sm_prop_special': det.AssetContextMenu
	        }

			for code, col in self.columns_by_name.items():
				if not self.columns_by_name[code].get('cellContextMenu')\
				   and contextmenus.get(code):
					self.columns_by_name[code]['cellContextMenu'] = contextmenus[code]


	def insert_task_columns(self, insert_after):
		steps = config_tasks.get_steps('Shot', self.projectname)
		i = [i for i,x in enumerate(self._columns_config) \
		     if isinstance(x, (list, tuple)) and x[0]==insert_after][0]
		i += 1

		for y, step in enumerate(steps):
			task_column = TaskSummaryColumn('task:'+step,
						                    step.capitalize(),
						                    editable = False,
						                    width = 66,
			                                columnGroup = 'Tasks',
						                    step = step,
						                    headerIcon = config_tasks.get_step_icon(step).getQPixmap())
			if self.projectname=='knutsen' and step not in ('layout','block','anim', 'light'):
				task_column.hidden = True
			if self.projectname=='solan2' and step not in ('xsheet', 'anim', 'light'):
				task_column.hidden = True
			self._columns_config.insert(i+y, task_column)


	def set_colors(self):
		return
		# background colors
		named = self.columns_by_name
		for cn in 'cut_in cut_out audio audio_offset audio_in audio_out'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  (
					[(228, 228, 240), (36,42,51)],
					# dark row > windows theme / maya theme
					[(222, 222, 240), (31,37,44)])

		if 'edit_in' in named:
			for cn in ('edit_in', 'edit_out'):
				named[cn]['backgroundColor'] = (
					[(242, 227, 225), (36,50,38)],
					[(237, 219, 216), (33,45,32)])

		for cn in ('cut_duration', 'seconds'):
			named[cn]['backgroundColor'] = (
				[(228,242,225), (50,36,48)],
				[(219,237,216), (44,32,45)])

		colors = {
			'layout': (84, 123, 100),
			'block':  (76, 106, 73),
			'anim':   (62, 98, 59),
			'light':  (110, 80, 107),
			'cleanup':(110, 80, 107),
			'clean':(110, 80, 107),
			'render': (110, 80, 107),
			'vfx':    (53, 67, 95),
			'fx':     (53, 67, 95),
			'comp':   (81, 75, 107)
		}

		for c in self.columns:
			if c.get('step') in colors:
				color = colors[c['step']]
				c['backgroundColor'] =  ([color,color],[color,color])


		# ------------------------------------------------------------------------------

	def set_tooltip(self):
		_tip = '''\
	    The in/out point of the shot in the Maya timeline.

	    The Maya frame numbers will (normally) correspond with
	    the frame numbering when rendering.

	    source_in | <-------------------------------------------------------------------------------> | source_out
	      head_in |----> <-------cut_in  --------------------------------------  cut_out-----> | <----| tail_out
	              |      <-------edit_in --------------------------------------  edit_out----->|
	                           |--------------|------------------------------------------------|-------------|
	                           |--------------|------------------------------------------------|-------------|
	    '''

		if 'cut_in' in self.columns_by_name:
			_tip = '''\
The in/out point of the shot in the Maya timeline. These are usually
different than the frame numbers in the final edit (Premiere/FinalCut)
and Maya's Camera Sequencer. They are usually the same as the frame
numbers that are used when rendering.'''
			self.columns_by_name['cut_in']['tooltip'] = _tip
			self.columns_by_name['cut_out']['tooltip'] = _tip

		if 'edit_in' in self.columns_by_name:
			_tip = '''\
The shot's in/out in the sequence. These numbers
are used in the Maya Camera Sequencer.'''
			self.columns_by_name['edit_in']['tooltip'] = _tip
			self.columns_by_name['edit_out']['tooltip'] = _tip

		if 'scenename' in self.columns_by_name:
			self.columns_by_name['scenename']['tooltip'] = 'The Maya scene file that contains this shot'


		if 'solan' in self.projectname:
			import qshot.gui.pages.details_config as cnf
			for code, col in self.columns_by_name.items():
				if 'f_'+code in cnf.CONFIG:
					col['tooltip'] = cnf.CONFIG['f_'+code].get('help', '')






class ListOfThings(qshot.qgrid.data.Cell):
	_lazy = True

	def set_data(self):
		super(ListOfThings, self).set_data()
		#self.value = self._rowSourceData.get(self._columnConfig.code)
		#self.value = sourcedata
		if self.value:
			#self.value_sort = str(self.value)
			self.value_display = ', '.join([x.strip() for x in self.value.split('\n') if x])
			self.value_edit = self.value_display +', '
		else:
			#self.value_sort = 'zzzzzz'
			self.value_edit = self.value_display = ''

		self.value_edit = self.value_display
		return self.value_display

	def validate(self, value):
		if value:
			value = '\n'.join([x.strip() for x in value.split(',') if x])
		return value