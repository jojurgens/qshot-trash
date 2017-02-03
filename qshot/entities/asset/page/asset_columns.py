import time

import qshot
import qshot.api as api
import qshot.config_tasks as config_tasks
import qshot.gui.tagEditor2 as tagEditor2
import qshot.gui.columns.icon_column as icon_columns
import qshot.entities.task.page.task_summary as task_summary
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.configg.gui import COLORS

if qshot.QGRID1:
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns
else:
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.columns as qgrid_columns

EDIT = True
_MAYA = False#'maya' in sys.executable


def get_types(parent, option, index, projectname=None):
	# fastgrid
	if not projectname:
		it = index.internalPointer()
		it.itemRowSourceData['projectname']
	# fastgrid//
	return get_types_query(projectname)

def get_types_query(projectname): # mov this to AssetCache
	types = api.requests.select('Asset', 'type',
	                        'type!="" AND projectname="%s" AND retired=0' % projectname,
	                        'type', 'type')
	types = [x['type'].capitalize() for x in types]
	#for x in  ['Char', 'Prop', 'Set', 'Setdress', 'Vehicle']:
	#	if x not in types:
	#		types.append(x)
	return sorted(set(types))

def get_subtypes(parent, option, index):
	return api.asset.AssetCache().get_subtypes()

def get_techniques(parent, option, index):
	return api.asset.AssetCache().get_techniques()

def invalidate_assetType_cache(view, value):
	types = get_types(None,None,None, view.topLevelWidget().current_page().projectname)
	view.topLevelWidget().current_page().sidebar.boxes['assetType2'].load(types)
	cc = api.asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api.asset.AssetCache()._subtypes = None

def refresh_sidebar_after_adding_new_asset_type(page):
	types = get_types_query(page.projectname)
	page.sidebar.boxes['assetType2'].load(types)

def invalidate_assetType_cache(view, value):
	view.topLevelWidget().current_page().sidebar.boxes['assetType2'].load(
	    get_types(None,None,None,view.topLevelWidget().current_page().projectname))
	cc = api.asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api.asset.AssetCache()._subtypes = None

def invalidate_asset_subtypes_cache(value):
	cc = api.asset.AssetCache()
	if cc._subtypes and value not in cc._subtypes:
		api.asset.AssetCache()._subtypes = None

def invalidate_asset_techniques_cache(value):
	cc = api.asset.AssetCache()
	if cc._techniques and value not in cc._techniques:
		api.asset.AssetCache()._techniques = None

def afterTagsChanged(view, value):
	view.topLevelWidget().current_page().sidebar.boxes['tags'].load()


import qshot.entities.qgrid as qgrid_entities
class AssetPathCell(qgrid_entities.PathCell):

	def setCellData(self):
		super(AssetPathCell, self).set_data()
		#tm = time.time()
		#super(AssetPathCell, self).setCellData()
		self.setTextColor()
		#self._cellTime = time.time()-tm

	def setTextColor(self):
		meta = self._rowSourceData['path_meta']
		if not meta:
			return
		code = self._columnConfig.code
		color = ''
		if code=='path_root':
			if meta['root_exists'] is False:
				color = 'red'
			elif meta['root_exists'] is None:
				color = 'grey'

		elif code=='path_ref':
			if meta['ref_exists'] is False:
				color = 'red'
			elif meta['ref_exists'] is None:
				color = 'grey'
		if color:
			self.value_display = '<font color=grey>%s</font>' % self.value_display


class AssetPathMenu(qgrid_entities.PathContextMenu):
	def add_items(self):
		super(AssetPathMenu, self).add_items()
		#self.__debug('')
		data = self.first.sourcedata



class AssetCell(qgrid_data.Cell):
	# almost identical to titsEditor.Cell

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = []
		text = self.value
		asstype = self._rowSourceData['type'].lower()
		if asstype == 'char':
			text = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
		elif 'morten' in asstype or 'bakery' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
		elif 'bakery' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
		elif asstype.startswith('prop'):
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop, text)
		elif 'set' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.set, text)
		else:
			text = '<font color=lightgrey>%s</font>' % text

		self.value_display = text
		self.value_sort = self.value or 'zzzzzz'



class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'path_root'

	def getColumnsData(self):
		projectname, gridConfig = self.projectname, self.gridConfig
		SM = projectname in ('hakkebakke','solan3')
		SM_ODD = projectname in ('hakkebakke','odd','solan3')
		SHOW_SHOTCOUNT = SM and not gridConfig.get('subtabNameHack')
		columns = [
			('hack',          '.',         'str',      False, {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False, {'hidden': True}),
			('projectname',   'Project',   'str',      False, {'wordwrap': True, 'hidden': projectname != 'All'}),

			('code',          'Name',       'str',      True,  {'cellClass': AssetCell,
		                                                        'html':False,
		                                                        'wordwrap': True}),
			('shortname',     'Short Name', 'str',      True,  {'hidden':not SM}),
		    #                                                    'cellDelegateClass': EntityCodeDelegate}),
		    icon_columns.StatusColumn(gridConfig=gridConfig,
		                              progressBar=False,
		                              hidden=not SM_ODD),

		    ('type', 'Type', 'str',  True, {
		        #'cellClass': AssetCell,
		        'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		        'html': True,
		        'wordwrap': True,
		        'cellDelegateArgs': {
		            'listGetter': get_types,
		            'allow_custom': True,
		            'whatsThisThing': 'Asset Type',
		            'after_delegate_setvalue': invalidate_assetType_cache,
		            'listWidth': 80
		        }
		    }),
		    ('subtype',  'SubType',  'str', True,  {'hidden':True}),
			('description',   '',           'str',      True,  {'hidden': not SM}),
			('animatable',    '',           'str',      True,  {'hidden': not SM, 'private': not SM}),
			#('track_shots',   'Track Shots','bool', True,  {'hidden': not SM}),

		    tagEditor2.Column(),

		    ('shot_count',
		     'Seq Count' if projectname in ('elias','knutsen') else 'Shot Count',
		     'str', False,
		     {'align':'right',
			  # hidden: SHOW_SHOTCOUNT
		      'hidden':projectname not in ('elias','solan','solan1','solan2','solan3','knutsen','odd')}),

##		    ('subtype', 'SubType', 'str',  True, {
##		        'cellDelegateClass': qgrid_delegates.CompleterDelegate,
##		        'cellDelegateArgs': {
##		            'listGetter': get_subtypes,
##		            'allow_custom': True,
##		            'whatsThisThing': 'Asset SubType',
##		            'listWidth': 200
##		        },
##		        'hidden': projectname not in api.asset.AssetCache().get_projects_with_subtypes()
##		    }),

		    ('technique', 'Technique', 'str',  True, {
		        'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		        'cellDelegateArgs': {
		            'listGetter': get_techniques,
		            'allow_custom': True,
		            'whatsThisThing': 'Asset Technique',
		            'after_delegate_setvalue': invalidate_asset_techniques_cache,
		            'listWidth': 300
		        },
		        'hidden': True
		    })]

		if projectname=='solan3':
			import qconfig.naming as nam
			for q in [u'q001.0', u'q003.0', u'q004.0', u'q005.0', u'q006.0', u'q007.0', u'q008.0', u'q009.0', u'q010.0', u'q011.0', u'q012.0', u'q013.0', u'q014.0', u'q015.0', u'q016.0', u'q017.0', u'q018.0', u'q019.0', u'q020.0', u'q021.0', u'q022.0', u'q024.0', u'q025.0', u'q026.0']:
				seqnum = nam._seqshot_num('Sequence',q, False)
				from qshot.qt.color import Color2
				columns.append(('shotcount_seq_'+q, str(seqnum),  'int', False,
				                {'columnGroup':'Sequences',
				                 'cellClass':  AssetSeqCountCell,
				                 'textColor': Color2([160,160,160]),
				                 'saveWidth': False,
				                 'hidden': not SHOW_SHOTCOUNT,
				                 'width':      20}))



		columns.extend([
			('path_root',     'Root Folder', 'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'cellContextMenu': AssetPathMenu,
		                                                           'cellClass': AssetPathCell}),

			('path_ref',      'Master File', 'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'isFileName': True,
		                                                           #'cellContextMenu': AssetPathMenu,
		                                                           'cellClass': AssetPathCell}),
			('url',           'Web Page',    'str',        True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'hidden':True}),
			#('default_sort',  '',          'str',        False, {'wordwrap': True, 'hidden': not IS_DEV}),
		])
		return columns

	def getSettingsData(self):
		settings = {
			'no_grouping':  ['code', 'thumbnail','id','hack','path_ref'],
			'defaultColumnWidths': {'code': 126,
			                        'description': 196,
			                        'hack': 0,
			                        'id': 30,
			                        'path_ref': 184,
			                        'path_root': 165,
			                        'scenes': 70,
			                        'scenes': 50,
			                        'sequences': 56,
			                        'shots': 50,
			                        'subtype': 50,
			                        'tag_str': 72,
			                        'url': 72,
			                        'technique': 50,
			                        'thumbnail': 49,
			                        'type': 50},
			'columns_hide': {},
			'tooltips': self._tooltips()}
		return settings

	def insert_task_columns(self, insert_after): # move to super- same as shotcols
		steps = config_tasks.get_steps('Asset', self.projectname)
		i = [i for i,x in enumerate(self._columns_config) \
		     if isinstance(x, (list, tuple)) and x[0]==insert_after][0]

		for y, step in enumerate(steps):
			if step in ('animatic','resize','denoise','offline'):
				continue
			i += 1
			width = 66
			if (self.projectname=='knutsen' and step=='block')\
			   or step in ('xsheet','convert','editorial'):
				width = 25

			task_column = task_summary.TaskSummaryColumn(step, width = 30)
			#if self.projectname=='knutsen' and step not in ('layout','block','anim', 'light'):
			#	task_column.hidden = True
			if self.projectname=='solan2' and step not in ('shoot','editorial','comp','cleanup'):
				task_column.hidden = True
			#if self.projectname in ('solan2_animatic35', ':# and step not in ('anim', 'light'):
			#	task_column.hidden = True
			if self.projectname=='elias' and step.code=='fur':
				task_column.hidden = True
			self._columns_config.insert(i, task_column)


	def _tooltips(self):
		tips = {
		    'path_root': ("""The Asset's root folder. <br><br>If the path is shown in
		                     grey, that means the asset folder couldn't be found on disk, and the path
		                     shown is simply the default one. <br><br>

		                     If the path is red, that means the folder is supposed to exist, but is
		                     missing. <br><br>

		                     To refresh the list of which folders that exist, shake your fist in the
		                     air"""),

		    'path_ref': ("""The main Asset file that is used for referencing into animation scenes.

		                     <br><br>If the path is shown in grey, that means the file couldn't be
		                     found on disk, and the path shown is simply the default one. <br><br>

		                     If the path is red, that means the file is supposed to exist, but is
		                     missing. <br><br>

		                     To refresh the list of which files that exist, shake your fist in the
		                     air""")}

		for k, v in tips.items():
			v = v.replace('\n',' ').replace('\t', ' ')
			while '  ' in v:
				v = v.replace('  ', ' ')
			tips[k] = v
		return tips


class AssetSeqCountCell(qgrid_data.Cell):
	def get_tooltip(self):
		return self._column.code