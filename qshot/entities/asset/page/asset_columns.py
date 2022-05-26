from __future__ import print_function, division
import time

import qshot
from qshot import constants as c
import qshot.qt as qt
import qshot.api as api
from qshot.api.asset import AssetInfo
import qshot.config.tasks as config_tasks
import qshot.lib.helpers as h
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.columns.icon_columns as icon_columns
import qshot.gui.columns.status as stepstatus_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.entity_columns as entity_columns
import qshot.gui.columns.path_columns as path_columns
from qshot.config._stupid_gui_config import COLORS
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.columns as qgrid_columns

EDIT = True
_MAYA = False #'maya' in sys.executable


def getAssetInfo(what, project_id, refresh=False):
	assinfo = api.asset.AssetInfo()
	if what=='type':
		return assinfo.get_types(project_id, refresh=refresh)
	if what=='subtype':
		return assinfo.get_subtypes(project_id=project_id, refresh=refresh)
	##if what=='technique':
	##	return assinfo.get_techniques()

def _refreshSidebar_and_invalidateCache(what, project_id, view, value):
	types = getAssetInfo(what, project_id, refresh=True)
	page = view.CONTROLLER.appGrid.page()
	if what=='type':
		with qt.BlockAppSignals():
			page.sidebar.boxes['assetType2'].loadListFilterBox(types)
	elif what=='subtype':
		with qt.BlockAppSignals():
			page.sidebar.boxes['asset_subtype'].loadListFilterBox(types)

def afterTagsChanged(view, value):
	view.topLevelWidget().currentPage().sidebar.boxes['tags'].load()

class ColumnConfig(qgrid_columns.ColumnConfig2):
	_insert_tasks_after_column = 'shotcount'
	_insertCustomColumnsAfter = 'tagstr'

	def _stuffChanged(self, what, view, value):
		_refreshSidebar_and_invalidateCache(what, self.project['id'], view, value)

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig
		SM = projectname in ('hakkebakke','solan3','kardemommeby')

		PROPTS = self.gridConfig.get('ShotAssetPropertyPanel')

		statusColumn = stepstatus_columns.StatusColumn(gridConfig=gridConfig)
		columns = [
			('hack',          '.',         'str',      False, {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     '',          'thumbnail',False, {}),
			('id',            '',          'id',       False, {'hidden': True}),
			('projectname',   'Project',   'str',      False, {'wordwrap': True, 'hidden': 
		                                                       projectname not in ('All', 'qvisten_assets')}),
		    entity_columns.AssetCodeColumn(),
			('shortname',     'Short Name', 'str',      True,  {'hidden':not SM}),
		    statusColumn,

		    {'code': 'type',
		     'editable': True,
		     'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		     'html': True, 'wordwrap': True,
		     'cellDelegateArgs': {
		        'listGetter': lambda *x: getAssetInfo('type', self.project['id']),
		        'allow_custom': True,
		        'whatsThisThing': 'Asset Type',
		        'after_delegate_setvalue': lambda *x: self._stuffChanged('type', *x),
		        'listWidth': 80
		     }
		    },{'code': 'subtype',
		       'nicename': 'SubType', 'editable': True,
		       'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		       'html': True, 'wordwrap': True,
		       'hidden': projectname not in AssetInfo().get_projects_with_subtypes() or PROPTS,
		       'cellDelegateArgs': {
		           'listGetter': lambda *x: getAssetInfo('subtype', self.project['id']),
		           'allow_custom': True,
		           'whatsThisThing': 'Asset SubType',
		           'after_delegate_setvalue': lambda *x: self._stuffChanged('subtype', *x),
		           'listWidth': 150
		       }
		    },
			('description',   '',           'str',      True,  {'hidden': not SM}),
			#('animatable',    '',           'str',      True,  {'hidden': not SM, 'private': not SM}),

		    tagEditor.TagColumn1(),

		    ('shot_info',      'Shots',             'str',    False, {'hidden': False, 'align':'right',
																	  'dataSetter': self.dataSetter_shotCount,
																	  'toolTipSetter2019': self._toolTipSetter2019}),
			('screen_time',    'Shot Length',       'float',  True,  {'hidden': True,  'dataSetter': self.dataSetter_screenTime}),
			('shot_count',     'Shot Count',        'int',    True,  {'hidden': True}),
			('tooltip_data',   '',                  'int',    True,  {'hidden': True, 'private': True, 'columnGroup': 'Debug'}),
		]

		if PROPTS:
			index = columns.index(statusColumn)
			columns.insert(index, ('SHOT_NAMES',   'Shots',     'str',  False, {}))
			columns.insert(index+1, (c.CUSTCOL_CLOTHSIM, 'ClothSim off', 'bool', True,  {}))
			columns.insert(index+1, (c.CUSTCOL_SWORD, 'Sword off', 'bool', True,  {}))
			columns.insert(index+1, (c.CUSTCOL_HANDS, 'Hands off', 'bool', True,  {}))

		columns.extend([
		    path_columns.AssetPathColumn(code = 'path_root',
		                                 nicename = 'Root Folder',
		                                 html = True,
		                                 cellContextMenu = path_columns.AssetPathMenu,
		                                 hidden = True,
										 editable=True,
		                                 columnGroup = 'Files'),
		    path_columns.AssetPathColumn(code = 'path_ref',
		                                 nicename = 'Master File',
		                                 html = True,
		                                 cellContextMenu = path_columns.AssetPathMenu,
										 editable=True,
		                                 hidden = True,
		                                 columnGroup = 'Files'),
			##('_path_meta',      'Path Metadata', 'str',    True,  {'wordwrap': True,
		    ##                                                       'html':True,
		    ##                                                       'hidden': True,
		    ##                                                       'includeInExport': False,
		    ##                                                       'columnGroup': 'Files'
		    ##                                                       }),
            ##
		    path_columns.AssetPathColumn2(code = 'path',
		                                  html = True,
		                                  cellContextMenu = path_columns.AssetPathMenu2,
		                                  hidden = PROPTS,
		                                  editable = False,
		                                  copyText = True,
		                                  width = 200,
		                                  columnGroup = 'Files'),

			('root_exists',   'AssetDir Exists',       'int',  True,  {'hidden': True, 'columnGroup': 'Files'}),
			('root_default',  'AssetDir Default',      'int',  True,  {'hidden': True, 'private': not qshot.DEV, 'columnGroup': 'Files'}),
			('rig_exists',    'Rig Exists',            'int',  True,  {'hidden': True, 'columnGroup': 'Files'}),
			('rig_default',   'Rig Default',           'int',  True,  {'hidden': True, 'private': not qshot.DEV, 'columnGroup': 'Files'}),

			('url',           'Url',    'str',        True,  {'wordwrap': True,
		                                                    'html':True,
		                                                    'hidden':False}),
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
			                        'screen_time': 60,
			                        'tag_str': 72,
			                        'url': 72,
			                        'technique': 50,
									'shot_info': 70,
			                        'thumbnail': 25 if self.gridConfig.get('ShotAssetPropertyPanel') else 50,
			                        'type': 50},
			'columns_hide': {},
			'tooltips': self._tooltips()}
		return settings

	def insert_task_columns(self, insert_after): # move to super- same as shotcols
		projectname = self.project['code']
		steps = config_tasks.get_steps('Asset', projectname)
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
			#if projectname=='knutsen' and step not in ('layout','block','anim', 'light'):
			#	task_column.hidden = True
			if projectname=='solan2' and step not in ('shoot','editorial','comp','cleanup'):
				task_column.hidden = True
			#if projectname in ('solan2_animatic35', ':# and step not in ('anim', 'light'):
			#	task_column.hidden = True
			if projectname=='elias' and step.code=='fur':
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
			result['display'] = '{0:.1f} min'.format((frames / 24) / 60)
		else:
			result['display'] = '{0:01d} sec'.format(frames // 24)
		return result

	def dataSetter_shotCount(self, item, rowObject, colConfig, rowData):
		frames = rowData.get('screen_time')
		if not frames:
			return qgrid_columns.EMPTY_CELL
		return {
		    'value': frames,
		    'sort': frames,
		    'display': rowData.get('shot_info','')}

	def _toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):

		data = rowDataX.get('tooltip_data')
		if data:
			return '<br>'.join([' %s ' % q for q in data['seqs']])
			#if len(data['seqs']) > 3 and len(data['shots']) > 10:
			#	return '\n'.join([' %s ' % q for q in data['seqs']])
			#else:
			#	# List shots with line breaks for each new seq
			#	shots = []
			#	for i, s in enumerate(data['shots']):
			#		if i > 1 and s.split('_')[0] not in shots[-1]:
			#			shots.extend(['\n', s])
			#		else:
			#			shots.append(s)
            #
			#	return ' '.join(shots)

	def _serializePathMeta(self, rowData):
		values = self.dataSetter(None, None, None, rowData)
		if values is qgrid_columns.EMPTY_CELL:
			return 0
		else:
			return values['value']['open']