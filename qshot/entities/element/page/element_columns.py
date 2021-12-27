import time

import qshot
from qshot import constants as c
import qshot.qt as qt
import qshot.api as api
from qshot.api.asset import AssetInfo
import qshot.config.tasks as config_tasks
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

class ColumnConfig(qgrid_columns.ColumnConfig3):
	_insert_tasks_after_column = 'tag_str'

	def _stuffChanged(self, what, view, value):
		_refreshSidebar_and_invalidateCache(what, self.project['id'], view, value)

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig

		HIDE, SHOW = True, False
		DBUG = qshot.DEBUGMODE
		statusColumn = stepstatus_columns.StatusColumn(gridConfig=gridConfig)
		columns = [
		    # code              name         datatype       edit      show     configs

			('hack',            '.',         'str',         False,    HIDE,    {'width':15, 'private':True}),
			('thumbnail',       '',          'thumbnail',   False,    SHOW,    {}),
			('id',              '',          'id',          False,    DBUG,    {}),
			('projectname',     'Project',   'str',         False,    HIDE,    {'wordwrap': True}),
			('code',            '',          'str',         False,    SHOW,    {'wordwrap': True}),
		    statusColumn,

		    {'code': 'element_type',
		     'editable': True,
		     'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		     'html': True, 'wordwrap': True,
		     'cellDelegateArgs': {
		        'listGetter': lambda *x: getAssetInfo('type', self.project['id']),
		        'allow_custom': True,
		        'whatsThisThing': 'Element Type',
		        'after_delegate_setvalue': lambda *x: self._stuffChanged('type', *x),
		        'listWidth': 80
		     }
		    },{'code': 'subtype',
		       'nicename': 'SubType',
			   'editable': True,
		       'cellDelegateClass': qgrid_delegates.CompleterDelegate,
		       'html': True, 'wordwrap': True,
		       'cellDelegateArgs': {
		           'listGetter': lambda *x: getAssetInfo('subtype', self.project['id']),
		           'allow_custom': True,
		           'whatsThisThing': 'Element SubType',
		           'after_delegate_setvalue': lambda *x: self._stuffChanged('subtype', *x),
		           'listWidth': 150
		       }
		    },
		    # code              name         datatype       edit      show     configs
			('description',     '',         'str',          True,     SHOW,   {'wordwrap': True}),
		    tagEditor.TagColumn1(),

		    path_columns.AssetPathColumn(code = 'path_base',
		                                 nicename = 'Root Folder',
		                                 html = True,
		                                 cellContextMenu = path_columns.AssetPathMenu,
		                                 hidden = False,
										 editable=True),

		    # code              name         datatype       edit      show     configs
			('image',           '',         'bool',         True,     SHOW,    {}),
			('image_sequence',  '',         'bool',         True,     SHOW,    {}),
			('movie',           '',         'bool',         True,     SHOW,    {}),
			('geometry',        '',         'bool',         True,     SHOW,    {}),
			('other',           '',         'bool',         True,     SHOW,    {}),
			('url',           'Url',         'str',         True,     SHOW,    {'wordwrap': True, 'html':True}),
			]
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
			                        'thumbnail': 25 if self.gridConfig.get('ShotAssetPropertyPanel') else 50,
			                        'type': 50},
			'columns_hide': {},
			'tooltips': self._tooltips()}
		return settings

	def insert_task_columns(self, insert_after): # move to super- same as shotcols
		projectname = self.project['code']
		steps = config_tasks.get_steps('Element', projectname)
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
		    'path_root': ("""The Element's root folder. <br><br>If the path is shown in
		                     grey, that means the asset folder couldn't be found on disk, and the path
		                     shown is simply the default one. <br><br>

		                     If the path is red, that means the folder is supposed to exist, but is
		                     missing. <br><br>

		                     To refresh the list of which folders that exist, shake your fist in the
		                     air"""),

		    'path_ref': ("""The main Element file that is used for referencing into animation scenes.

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

	def _serializePathMeta(self, rowData):
		values = self.dataSetter(None, None, None, rowData)
		if values is qgrid_columns.EMPTY_CELL:
			return 0
		else:
			return values['value']['open']