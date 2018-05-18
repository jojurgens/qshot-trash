import time

import qshot
import qshot.api as api
import qshot.config_tasks as config_tasks
import qshot.gui.tagEditor2 as tagEditor2
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.status as stepstatus_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.entity_columns as entity_columns
import qshot.gui.columns.path_columns as path_columns
from qshot.configg.gui import COLORS
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns

EDIT = True
_MAYA = False#'maya' in sys.executable


def get_types(parent, option, index, projectname=None):
	if not projectname:
		it = index.internalPointer()
		it.itemRowSourceData['projectname']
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
	pid = index.internalPointer().itemRowSourceData['project_id']
	return api.asset.AssetCache().get_subtypes(project_id=pid)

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


class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'path_root'

	def getColumnsData(self):
		projectname, gridConfig = self.projectname, self.gridConfig
		SM = projectname in ('hakkebakke','solan3')
		#SHOW_SHOTCOUNT = SM and not gridConfig.get('subtabNameHack')
		SHOW_SHOTCOUNT = (projectname in ('elias','knutsen','odd','sabeltann') or SM)
		SEQ_SHOT_STR = 'Seq' if projectname in ('elias','knutsen','sabeltann') else 'Shot'

		columns = [
			('hack',          '.',         'str',      False, {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     '',          'thumbnail',False, {}),
			('id',            '',          'id',       False, {'hidden': True}),
			('projectname',   'Project',   'str',      False, {'wordwrap': True, 'hidden': projectname != 'All'}),

			#('code',          'Name',       'str',      True,  {'cellClass': AssetCell,
		    #                                                    'html':False,
		    #                                                    'wordwrap': True}),
		    entity_columns.AssetCodeColumn(),
			('shortname',     'Short Name', 'str',      True,  {'hidden':not SM}),
		    #                                                    'cellDelegateClass': EntityCodeDelegate}),
		    stepstatus_columns.StatusColumn(gridConfig=gridConfig),

		    ##('type', 'Type', 'str',  True, {
		    ##    #'cellClass': AssetCell,
		    ##    'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		    ##    'html': True,
		    ##    'wordwrap': True,
		    ##    'cellDelegateArgs': {
		    ##        'listGetter': get_types,
		    ##        'allow_custom': True,
		    ##        'whatsThisThing': 'Asset Type',
		    ##        'after_delegate_setvalue': invalidate_assetType_cache,
		    ##        'listWidth': 80
		    ##    }
		    ##}),
		    ##('subtype', 'SubType', 'str',  True, {
		    ###'cellClass': AssetCell,
		    ##'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		    ##'html': True,
		    ##'wordwrap': True,
		    ##'hidden': projectname not in api.asset.AssetCache().get_projects_with_subtypes(),
		    ##'cellDelegateArgs': {
		    ##    'listGetter': get_subtypes,
		    ##    'allow_custom': True,
		    ##    'whatsThisThing': 'Asset SubType',
		    ##    'after_delegate_setvalue': invalidate_assetType_cache,
		    ##    'listWidth': 150
		    ##}
		    ##}),

		    {'code': 'type',
		     'editable': True,
		     'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		     'html': True, 'wordwrap': True,
		     'cellDelegateArgs': {
		         'listGetter': get_types,
		         'allow_custom': True,
		         'whatsThisThing': 'Asset Type',
		         'after_delegate_setvalue': invalidate_assetType_cache,
		         'listWidth': 80}
		    },{'code': 'subtype',
		       'nicename': 'SubType', 'editable': True,
		       'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		       'html': True, 'wordwrap': True,
		       'hidden': projectname not in api.asset.AssetCache().get_projects_with_subtypes(),
		       'cellDelegateArgs': {
		           'listGetter': get_subtypes,
		           'allow_custom': True,
		           'whatsThisThing': 'Asset SubType',
		           'after_delegate_setvalue': invalidate_assetType_cache,
		           'listWidth': 150}
		    },
			('description',   '',           'str',      True,  {'hidden': not SM}),
			('animatable',    '',           'str',      True,  {'hidden': not SM, 'private': not SM}),

		    tagEditor2.TagColumn(),

		    ('shotcount_text', SEQ_SHOT_STR+' Count/Length', 'str',    False, {'align':'right', 'private': not SHOW_SHOTCOUNT, 'dataSetter': self.dataSetter_shotCount}),
			('screen_time',    SEQ_SHOT_STR+' Length',       'float',  True,  {'hidden': True,  'private': not SHOW_SHOTCOUNT, 'dataSetter': self.dataSetter_screenTime}),
			('shotcount',      SEQ_SHOT_STR+' Count',        'int',    True,  {'hidden': True,  'private': not SHOW_SHOTCOUNT}),

		    {'code': 'technique', 'editable': True, 'hidden': True,
		     'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		     'cellDelegateArgs': {
		         'listGetter': get_techniques,
		         'allow_custom': True,
		         'whatsThisThing': 'Asset Technique',
		         'after_delegate_setvalue': invalidate_asset_techniques_cache,
		         'listWidth': 300
		        },
		    }]

		columns.extend([
		    path_columns.AssetPathColumn(code = 'path_ref',
		                                 nicename = 'Master File',
		                                 html = True,
		                                 cellContextMenu = path_columns.AssetPathMenu),
		    path_columns.AssetPathColumn(code = 'path_root',
		                                 nicename = 'Root Folder',
		                                 html = True,
		                                 cellContextMenu = path_columns.AssetPathMenu),
			#('path_root',     'Root Folder', 'str',        True,  {'wordwrap': True,
		    #                                                       'html':True,
		    #                                                       'cellContextMenu': path_columns.AssetPathMenu,
		    #                                                       'dataSetter': path_columns.AssetPathCell}),
            #
##			('path_ref',      'Master File', 'str',        True,  {'wordwrap': True,
##		                                                           'html':True,
##		                                                           'isFileName': True,
##		                                                           #'cellContextMenu': AssetPathMenu,
##		                                                           'cellClass': path_columns.AssetPathCell}),

			('_path_meta',      'Path Metadata', 'str',    True,  {'wordwrap': True,
		                                                           'html':True,
		                                                           'hidden': True,
		                                                           #'cellContextMenu': AssetPathMenu,
		                                                           #'cellClass': path_columns.AssetPathCell
		                                                           }),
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
		for i, conf in enumerate(self._columns_config):
			if isinstance(conf, (list, tuple)):
				if conf[0] == insert_after:
					break
			elif conf['code'] == insert_after:
				break

		for y, step in enumerate(steps):
			if step in ('animatic','resize','denoise','offline'):
				continue
			i += 1
			width = 25 if step in ('xsheet','convert','editorial') else 66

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

	def dataSetter_screenTime(self, item, rowObject, colConfig, rowData):
		frames = rowData.get('screen_time')
		if not frames:
			return qgrid_columns.EMPTY_CELL

		result = {'value': frames, 'sort': frames}

		if frames > 3600:
			result['display'] = '{0:.1f} min'.format((float(frames) / 24) / 60)
		else:
			result['display'] = '{0:01d} sec'.format(frames / 24)
		return result

	def dataSetter_shotCount(self, item, rowObject, colConfig, rowData):
		frames = rowData.get('screen_time')
		if not frames:
			return qgrid_columns.EMPTY_CELL
		return {
		    'value': frames,
		    'sort': frames,
		    'display': rowData.get('shotcount_text','')}