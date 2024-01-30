from __future__ import print_function, division
import time

import qshot
from qshot import constants as c
from qshot import qgrid
import qshot.qt as qt
import qshot.api as api
from qshot.api.asset import AssetInfo
import qshot.config.tasks as config_tasks
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.columns.status as stepstatus_columns
import qshot.entities.task.page.task_summary as task_summary
import qshot.gui.columns.entity_columns as entity_columns
import qshot.gui.columns.path_columns as path_columns
EDIT = True
_MAYA = False #'maya' in sys.executable


def _get_asset_columnvalues(what, project_id, refresh=False):
	# FixMe: Cache values, this gets called each time type/subtype combos are displayed]
	values = qshot.api.find(
		'Asset', project_id=project_id,
		columns=[what], qq_group_by=what,
	).execute()
	return sorted([x[what] for x in values if x[what]], key=lambda x: str(x).lower)

def _refresh_type_subtype(what, project_id, view, value):
	# FixMe: Silly page reload when creat8ing new type
	values = _get_asset_columnvalues(what, project_id, refresh=True)
	page = view.CONTROLLER.appGrid.page()
	if what=='type':
		with qt.BlockAppSignals():
			page.sidebar.boxes[c.sb_asset_type].loadListFilterBox(values)
	elif what=='subtype':
		with qt.BlockAppSignals():
			page.sidebar.boxes[c.sb_asset_subtype].loadListFilterBox(values)
"""
def afterTagsChanged(view, value):
	view.topLevelWidget().currentPage().sidebar.boxes['tags'].load()
"""
class ColumnConfig(qgrid.columns.ColumnConfig2):
	_insert_tasks_after_column = 'shotcount'
	_insertCustomColumnsAfter = 'tagstr'

	def getColumnsData(self):
		projectname, gridConfig = self.project['code'], self.gridConfig
		SM = projectname in ('hakkebakke','solan3','kardemommeby')

		PROPTS = self.gridConfig.get('ShotAssetPropertyPanel')
		if PROPTS:
			qshot.RAISE_HELL('ShotAssetPropertyPanel')

		typeColumn = {
		    'code': 'type',
		    'editable': True,
		    'cellDelegateClass': qgrid.delegates.CompleterDelegate,
		    'html': True, 'wordwrap': True,
		    'cellDelegateArgs': {
		        'listGetter': lambda *x: _get_asset_columnvalues('type', self.project['id']),
		        'allow_custom': True,
		        'whatsThisThing': 'Asset Type',
		        'after_delegate_setvalue': lambda *x: _refresh_type_subtype('type', *x),
		        'listWidth': 80
		    }
		}
		subTypeColumn = {
		    'code': 'subtype',
		    'nicename': 'SubType', 'editable': True,
		    'cellDelegateClass': qgrid.delegates.CompleterDelegate,
		    'html': True, 'wordwrap': True,
		    'hidden': False,
		    'cellDelegateArgs': {
		        'listGetter': lambda *x: _get_asset_columnvalues(
		            'subtype', self.project['id']
		        ),
		        'allow_custom': True,
		        'whatsThisThing': 'Asset SubType',
		        'after_delegate_setvalue': lambda *x: _refresh_type_subtype(
		            what='subtype', project_id=self.project['id'], view=None, value=x
		        ),
		        'listWidth': 150
		    }
		}

		columns = [
		    ('hack',          '.',            'str',       False, {'width':15, 'hidden':True, 'private':True}),
		    ('thumbnail',     '',             'thumbnail', False, {}),
		    ('id',            '',             'id',        False, {'hidden': True}),
		    ('projectname',   'Project',      'str',       False, {'wordwrap': True, 'hidden':
		                                                           projectname not in ('All', 'qvisten_assets')}),
		    entity_columns.AssetCodeColumn(),
		    ('shortname',     'Short Name',   'str',        True,  {'hidden':not SM}),
		    stepstatus_columns.StatusColumn(gridConfig=self.gridConfig),
		    typeColumn,
		    subTypeColumn,
		    ('description',   '',             'str',        True,  {}),

		    tagEditor.TagColumn1(),

		    ('shot_info',     'Shots',        'str',        False, {'hidden': False, 'align':'right',
		                                                            'dataSetter': self.dataSetter_shotCount,
		                                                            'toolTipSetter2019': self._toolTipSetter2019}),
		    ('screen_time',   'Shot Length',  'float',      True,  {'hidden': True,  'dataSetter': self.dataSetter_screenTime}),
		    ('shot_count',    'Shot Count',   'int',        True,  {'hidden': True}),
		    #('path_root',    '',              'str',       True,  {'columnGroup': 'Paths', 'hidden': True, 'private': True}),
		    #('path_ref',     '',              'str',       True,  {'columnGroup': 'Paths', 'hidden': True, 'private': True}),
		    #('_path_meta',    '',             'str',       True,  {'columnGroup': 'Paths', 'hidden': True, 'private': True}),

		    ('tooltip_data', '',               'int',       True,  {'hidden': True, 'private': True, 'columnGroup': 'Debug'}),
		    #('url',         'Url',            'str',       True,  {'wordwrap': True,
		    #                                                       'html':True,
		    #                                                       'hidden': True}),
		]

		return columns

	def getSettingsData(self):
		settings = {
		    'no_grouping':  ['code', 'thumbnail','id','hack','path_ref'],
		    'defaultColumnWidths': {'code': 126,
		                            'description': 196,
		                            'hack': 0,
		                            'id': 30,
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

		# Hide certain task columns.
		# FixMe: Make dbconfig for this!
		## if projectname=='knutsen' and step not in ('layout','block','anim', 'light'):
		## if projectname in ('solan2_animatic35', ':# and step not in ('anim', 'light'):
		## if projectname=='elias' and step.code=='fur':
		for y, step in enumerate(steps):
			if step in ('animatic','resize','denoise','offline'):
				continue # dbconfig
			i += 1

			width = 25 if step in ('xsheet','convert','editorial') else 30
			task_column = task_summary.TaskSummaryColumn(step, width=width)

			if projectname=='solan2' and step not in ('shoot', 'editorial', 'comp', 'cleanup'):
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
			return qgrid.columns.EMPTY_CELL

		result = {'value': frames, 'sort': frames}

		if frames > 3600:
			result['display'] = '{0:.1f} min'.format((frames / 24) / 60)
		else:
			result['display'] = '{0:01d} sec'.format(frames // 24)
		return result

	def dataSetter_shotCount(self, item, rowObject, colConfig, rowData):
		frames = rowData.get('screen_time')
		if not frames:
			return qgrid.columns.EMPTY_CELL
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
		if values is qgrid.columns.EMPTY_CELL:
			return 0
		else:
			return values['value']['open']