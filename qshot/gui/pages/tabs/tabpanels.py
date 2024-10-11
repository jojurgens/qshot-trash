from __future__ import print_function, absolute_import
from qshot.qsix import map2

__all__ = [
    'BasicPanel', 'DeadJobTab', 'DeadTaskTab', 'GalleryPanel', 'GitLogTab',
    'LinkedAssetsTab', 'LinkedShotsTab', 'LinkedTakesTab', 'LinkedTasksTab',
    'LinkedVersionsTab', 'NoteTab', 'QloadTab', 'RenderNoteTab', 'SeqList_on_AssPage',
    'SeqTab_Linked_Assets', 'ShotAssetPropertyPanel', 'ShotList_on_AssPage',
    'ShotList_on_SlatePage', 'TaskWorkLinks', 'TaskWorkPivotLinks', 'TaskWorkTab'
]
# import qshot.lib.qdebug; print(sorted([x[0] for x in qshot.lib.qdebug.list_callable(__file__)]))

import time
import warnings

from qshot import loggers
from qshot import api
from qshot import constants as c
from qshot.qgrid import constants as qgconst
import qshot.qt.widgets.stateful
import qshot.config.projects as config_projects
import qshot.gui.readers as rd

from .circlejerk import *
from .tabpanel import PagePanel


class NoteTab(PagePanel):
	def __init__(self, *args, **kwargs):
		super(NoteTab, self).__init__(*args, **kwargs)

	def buildPanel(self):
		conf = self.trf_parentPageConfig
		tm = time.time()

		import qshot.entities.note.note_application as note_application
		self.noteApp = note_application.NoteGuiApp(parent_app = self.app18,
		                                           parent_widget = self,
		                                           config_page = conf,
		                                           projectname = conf['projectname'])
		noteWidget = self.noteApp.build(self)
		noteWidget.setContentsMargins(9,4,9,9)# ltrb
		self.content = noteWidget

		if self.trf_parentPageConfig.page_type == 'Note':
			'''Hides the grid that is normally shown in the Note sidebar and
			rearrange the furniture slightly. This is just a quick hack to get the
			NodeSideBar to work with the minuimum of fuzz on the main Note page.'''
			noteWidget.noteGrid.gridView.hide() # need a method for this
			if hasattr(noteWidget, 'show_closed_notes_checkBox'):
				noteWidget._set_show_closed_notes_visibility(False)
			else:
				warnings.warn('Missing show_closed_notes_checkBox')

			def request_reload(ids, caller):
				print("NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller))
				self.reloadGrid(caller, force_load=ids,
								emit_selection_changed=True)

			noteWidget.signal_note_saved.connect(request_reload)
			noteWidget.signal_note_closed.connect(request_reload)
			noteWidget.signal_note_opened.connect(request_reload)

			### notebranch 3
			##def _onNoteUpdated(self, action, data):
			##	self.pageGrid.injectRows([x.extract() for x in data])
			##noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))


	def loadPanel(self, parentPageData):
		# BUG 2022: Seems note panel may be loaded by both
		#           NoteTab.loadPanel() and by LoadManager.loadNotes()
		if not parentPageData:
			self.content.clearWholeShit()
			return
		entity = parentPageData[0]

		if self.trf_parentPageConfig.page_type == 'Task':
			entity['linked_entity'] = {}
			if entity['shot_id']:
				entity['linked_entity'] = {
					'entity_type': 'Shot',
					'id': entity['shot_id']}
			elif entity['asset_id']:
				entity['linked_entity'] = {
					'entity_type': 'Asset',
					'id': entity['asset_id']}

		elif self.trf_parentPageConfig.page_type == c.DEADLINE_PAGETYPE:
			entities = None
			if entity['version_id']:
				entities = qshot.api.find('Version', id=entity['version_id'])
			else:
				entities = qshot.api.find('Shot', id=entity['shot_id'])
			if entities:
				entity = entities[0]
			else:
				entity = 'NO_NOTES_CLEAR_PANEL'

		self.noteApp.set_context(entity)

	def clear(self):
		#self._log.debug('clear notes')
		if self._built:# bug737 lazy showEvent build not working
			self.content.clearNotes()

class RenderNoteTab(NoteTab):
	pass


class LinkedShotsTab(PagePanel):
	_log = loggers.getLogger(__name__+'.LinkedShotsTab')

	def loadPanel(self, parentPageData):
		# VERSION TAB REFACTOR THIS, MAN!
		filters = {'conditions': {
			'conditions': [['sequence_id', 'is', [d['id'] for d in parentPageData]]],
			'operator': 'and'}}
		self.content.loadManager.gigaLoad(filters, clear=False, caller='LinkedShotsTab')


class QloadTab(PagePanel):
	_log = loggers.getLogger(__name__+'.LinkedShotsTab')
	def buildPanel(self):
		#PagePanel.buildPanel(self) # super
		try:
			from qload_beta.launch import launch
			from qload_beta.gui import window as qload_window
		except:
			import _qshot_bootstrap
			from qload.launch import launch
			from qload.gui import window as qload_window

		app, window = launch(self, show=False)
		assert isinstance(window, qload_window.PublishedWindow)

		self.qloadApp = app
		self.qloadWindow = window
		if hasattr(window, 'fileList'):
			self.content = window.fileList
		else:
			self.content = window.groupedView
		window.sidebar.hide()
		try:
			window.fileList.bottomPane.hide()
			window.fileList.gui.page_layout.mainSplitter_contentRight.hide()
		except:
			pass
		self.addWidget(window.centralWidget())

	def loadPanel(self, parentPageData):
		qlapp = self.qloadWindow.app
		qlapp.set_context(
		    entities=self.HACKSHIT_EntityTabWidget_Page.entities(),
		    current_entities = parentPageData
		)


class SeqList_on_AssPage(PagePanel):
	def loadPanel(self, parentPageData):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map2(str, [x['id'] for x in parentPageData])
		if parentPageData[0]['projectname'] in config_projects.link_asset_seq:
			SHITTY_HACK = """
			    SELECT Asset.id AS asset_id,
			           Asset.code AS asset_code,
			           Sequence_1.code AS sequence_code,
			           Sequence_1.id AS sequence_id
			    FROM `Asset`
			    LEFT OUTER JOIN `x_Sequence_Asset` AS `x_Sequence_Asset_1` ON `Asset`.id = `x_Sequence_Asset_1`.`Asset_id`
			    LEFT OUTER JOIN `Sequence` AS `Sequence_1` ON `Sequence_1`.id = `x_Sequence_Asset_1`.`Sequence_id`
			    WHERE `Asset`.retired = 0
			      AND `Asset`.id IN (%s)
			      AND `Sequence_1`.retired = 0""" % ', '.join(ids)
		else:
			SHITTY_HACK	= ("""
				SELECT Asset.id AS asset_id,
				       Asset.code AS asset_code,
				       Shot_1.seqname AS seqname,
				       Shot_1.sequence_id AS sequence_id
				FROM `Asset`
				LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
				LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
				WHERE `Asset`.retired = 0
				  AND `Asset`.project_id = %s
				  AND `Asset`.id IN (%s)
			      AND `Shot_1`.retired = 0
			      AND `Shot_1`.sequence_id IS NOT NULL
				GROUP BY Shot_1.sequence_id, `Asset`.id"""
			    % (parentPageData[0]['project_id'], ', '.join(ids)))

		SHITTY_HACK_result = api.execute_query(SHITTY_HACK)
		seq_ids = [d['sequence_id'] for d in SHITTY_HACK_result]
		filters = {'conditions': {'conditions': [['id', 'is', seq_ids]],
				                  'operator': 'and'}}
		self.content.loadManager.gigaLoad(
			filters, clear=False, caller='Linked_Asset_to_Seqs')



class SeqTab_Linked_Assets(PagePanel):
	def loadPanel(self, parentPageData):
		# VERSION TAB REFACTOR THIS, MAN!
		if parentPageData[0]['projectname'] not in ('knutsen','elias'): # if track_assets_on=='Sequence'
			warnings.warn('knutsen/elias dont have asset/shot')
			return

		ids = map2(str, [x['id'] for x in parentPageData])
		SHITTY_HACK	= """
	        SELECT Asset.id AS asset_id,
	               Asset.code AS asset_code,
	               Shot_1.seqname AS seqname,
	               Shot_1.sequence_id AS sequence_id
	        FROM Asset
	        LEFT OUTER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Asset.id = x_Shot_Asset_1.Asset_id
	        LEFT OUTER JOIN Shot AS Shot_1 ON Shot_1.id = x_Shot_Asset_1.Shot_id
	        WHERE Asset.retired = 0
	          AND Asset.project_id = %s
	          AND Shot_1.sequence_id IN (%s)
	        GROUP BY Shot_1.sequence_id, Asset.id""" % (parentPageData[0]['project_id'], ', '.join(ids))

		SHITTY_HACK_result = api.execute_query(SHITTY_HACK)
		filters = {'conditions': {
		                'conditions': [['id', 'is', [d['asset_id'] for d in SHITTY_HACK_result]]],
		                'operator': 'and'}}
		self.content.loadManager.gigaLoad(filters, clear=False, caller='Linked_Asset_to_Seqs')


class ShotList_on_AssPage(PagePanel):

	def loadPanel(self, parentPageData):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map2(str, [a['id'] for a in parentPageData])
		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
WHERE `Asset`.retired = 0
	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = api.execute_query(SHITTY_HACK)
		if not SHITTY_HACK_result \
		   or all([a['shot_id'] is None for a in SHITTY_HACK_result]):
			self.content.clear()
			return
		filters = {'conditions': {
		             'conditions': [['id', 'is', [d['shot_id'] for d in SHITTY_HACK_result]]],
		             'operator': 'and'}}
		self.content.loadManager.gigaLoad(filters, clear=False,
		                                  caller='ShotList_on_AssPage')

class ShotList_on_SlatePage(PagePanel):

	def loadPanel(self, parentPageData):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map2(str, [a['id'] for a in parentPageData])
##		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
##FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
##LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
##WHERE `Asset`.retired = 0
##	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = api.execute_query(SHITTY_HACK)
		if not SHITTY_HACK_result \
		   or all([a['shot_id'] is None for a in SHITTY_HACK_result]):
			self.content.clear()
			return
		filters = {'conditions': {
		             'conditions': [['shotnames', 'contains', [d['shot_id'] for d in SHITTY_HACK_result]]],
		             'operator': 'and'}}
		self.content.loadManager.gigaLoad(filters, clear=False,
		                                  caller='ShotList_on_AssPage')


class LinkedVersionsTab(PagePanel):
	_log = loggers.getLogger(__name__+'.LinkedVersions')

	def buildPanel(self):
		super(LinkedVersionsTab, self).buildPanel()
		self.content.GUI.toolBar.filtersChanged.connect(
			lambda *x: self.loadPanel(self.parentSelectedEntities())
		)
		self.content.widget.signal_afterGridSelectionChanged.connect(
			self._emitSubTabSelectionChanged
		)

	def _on_steps_changed(self, steps):
		parentPageSelected = self.parentSelectedEntities()
		if parentPageSelected:
			self.loadPanel(parentPageSelected)

	def _emitSubTabSelectionChanged(self, data):
		try:
			self.signal_subTabSelectionChanged.emit(self, data)
		except Exception as err:
			print(err)

	def loadPanel(self, parentPageData):
		if not parentPageData:
			self.content.clear()
			return

		limit = self.content.GUI.toolBar.get_max_items()
		parentPageData = parentPageData[:limit]

		data = parentPageData
		if not data:
			self.content.clear()
			return

		first = data[0]

		if first['entity_type'] in ('Task', c.DEADLINE_ENTITY_TYPE):
			project = first['project']['code'] if first['entity_type']=='Task' else None
			conditions = {
				'project': project,
				'conditions': {
					'operator': 'all',
					'hello': 'LinkedVersionsTab.loadPanel',
					'conditions': [
						['shot_id', 'is', [x['shot_id'] for x in data if x.get('shot_id')]],
						['step', 'is', list(set([x['step'] for x in data if x.get('step')]))]
					]
				}
			}
			self.content.loadManager.gigaLoad(conditions, clear=False, caller='LinkedVersionsTab')

		elif first['entity_type']=='Shot':
			shot_ids = [x['id'] for x in data]
			filters = {
				'conditions': {
					'conditions': [['shot_id', 'is', shot_ids]],
					'operator': 'all'
				}}

			if '/SubTabs-bottom/Version':
				additionalFilters = self.content.toolBar.filterValues() # type: dict[str, list[str]]

				if any([v for v in additionalFilters.values()]):
					additionalFilterClauses = []
					for column, values in additionalFilters.items():
						if values:
							additionalFilterClauses.append([column, 'is', values])
					filters['conditions']['conditions'].extend(additionalFilterClauses)
			self.setGrouping('shotname', shot_ids)

			if self.content.GUI.toolBar.skipPurged.isChecked():
				filters['conditions']['conditions'].append(
					['status', 'is_not', ['purge', 'purged']]
				)

			self.content.loadManager.gigaLoad(
				filters, clear=False, caller='LinkedVersionsTab'
			)
			self.content.SUBTAB_PARENT_ENTITIES_HACK = data




class GitLogTab(LinkedVersionsTab):
	__debug = loggers.getLogger(__name__+'.GitLogTab').debug

	def buildPanel(self):
		super(LinkedVersionsTab, self).buildPanel()
		self.content.GUI.toolBar.toolbarFiltersChanged\
			                                   .connect(self.onToolbarFiltersChanged)

	def onToolbarFiltersChanged(self):
		parentPageSelected = self.parentSelectedEntities()
		if parentPageSelected:
			self.loadPanel(parentPageSelected)

	def loadPanel(self, parentPageData):
		date = parentPageData[0]['date']
		filters = [['date', 'startswith', date]]

		for what in ('author', 'repo'):
			slected = getattr(self.content.GUI.toolBar, what+'Combo').getCheckedData()
			if len(slected)==1:
				filters.append([what, 'is', slected[0]['code']])
			elif len(slected) > 1:
				filters.append([what, 'is', [x['code'] for x in slected]])

		data = api._gui_find('GitLog', filters)
		if data:
			self.content.pageGrid.LOADER.fillGrid(data, caller='GitLogTab.loadPanel')
		else:
			self.content._clearPage()

class LinkedTasksTab(PagePanel):
	_log = loggers.getLogger(__name__+'.LinkedTasks')

	def buildPanel(self):
		super(LinkedTasksTab, self).buildPanel()
		self.content.GUI.toolBar.filtersChanged.connect(
			lambda *x: self.loadPanel(self.parentSelectedEntities())
		)

	def loadPanel(self, parentPageData):
		self._log.debug(self.objectName())

		if not parentPageData:
			self.content.clear()
			return

		limit = self.content.GUI.toolBar.get_max_items()
		parentPageData = parentPageData[:limit]

		data = parentPageData

		if qshot.DEBUGMODE:
			tmp = []
			for entity in data: # type: dict
				tmp.append({
					'id': entity['id'],
					'code': entity['code'],
					'entity_type': entity['code'],
					'asset_id': entity.get('asset_id', -1),
					'shot_id': entity.get('shot_id', -1),
					'sequence_id': entity.get('sequence_id', -1),
					'version': entity.get('version'),
					'shortname': entity.get('shortname'),
					'link_type': entity.get('link_type')
				})
			data = tmp

		if not data:
			self.content.clear()
			return

		page_type = self.trf_parentPageConfig['page_type']
		filters = {'conditions': [], 'operator': 'all'}

		ids = [e['id'] for e in data]

		if not ids:
			self.content.clear()
			return

		api2 = self.app18.preferences2018.get('api2', False) and qshot._API2_SWITCH
		if page_type=='Assetfile':
			asset_ids = []
			shot_ids = []
			project_or_sequence = False
			for d in data:
				if d['link_type'] in ('Project','Sequence'):
					project_or_sequence = True
				elif d['link_type'] == 'Asset':
					if d['asset_id']:
						asset_ids.append(d['asset_id'])
				elif d['link_type'] == 'Shot':
					if d['shot_id']:
						shot_ids.append(d['shot_id'])
			if project_or_sequence and not asset_ids and not shot_ids:
				pass
			elif asset_ids and shot_ids:
				filters['conditions'] = [
					['shot_id', 'is', shot_ids],
					['asset_id', 'is', asset_ids]
				]
				filters['operator'] = 'or'
			elif asset_ids:
				filters['conditions'] = [['asset_id', 'is', asset_ids]]
			elif shot_ids:
				filters['conditions'] = [['shot_id', 'is', shot_ids]]

		elif page_type == 'Asset':
			filters['conditions'] = [['asset_id', 'is', ids]]

		elif page_type=='Shot':
			# Custom'ish query for tasks on shot page
			result = rd.find_tasks(
			    [['shot_id', 'is', ids]],
			    use_seq_id = False,
			    shots_seqs_passed = {s['id']: s['sequence_id'] for s in data}
			)

			if not result:
				self.content.clear()
			else:
				result.sort_by(['link', 'step'], in_place=True)
				self.content.pageGrid.LOADER.fillGrid(result, caller='LinkedTasksTab.load')
			return

		elif page_type == 'User':
			shortnames = [x['shortname'] for x in data if x.get('shortname')]
			if shortnames:
				filters['conditions'] = [
					['usernames', 'is', shortnames],
					['status', 'is', ('ip', 'apr', 'view', 'rev', 'rej', 'tchk', 'tfix')]
				]

		elif page_type == 'Sequence':
			filters['conditions'] = [['sequence_id', 'is', ids]]

		elif page_type == 'Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]
			if asset_ids and shot_ids:
				filters['conditions'] = [
					['shot_id', 'is', shot_ids],
					['asset_id', 'is', asset_ids]
				]
				filters['operator'] = 'or'
			elif asset_ids:
				filters['conditions'] = [['asset_id', 'is', asset_ids]]
			elif shot_ids:
				filters['conditions'] = [['shot_id', 'is', shot_ids]]

		elif page_type == 'Movie':
			shot_ids = list(set([x['shot_id'] for x in data if x.get('shot_id')]))
			if shot_ids:
				filters['conditions'] = [['shot_id', 'is', shot_ids]]

		elif page_type == 'Version':
			shot_ids = list(set([x['shot_id'] for x in data if x.get('shot_id')]))
			if shot_ids:
				filters['conditions'] = [['shot_id', 'is', shot_ids]]

		elif page_type in ('PlayItem', c.DEADLINE_PAGETYPE):
			shot_ids = []
			for d in data:
				sid = d.get('shot_id')
				if not sid and d.get('version', {}).get('shot_id'):
					sid = d['version']['shot_id']
				if sid:
					shot_ids.append(sid)
			if shot_ids:
				filters['conditions'] = [['shot_id', 'is', shot_ids]]

		elif page_type == 'Take':
			print('Take page tasks disabled')
			return

		else:
			raise Exception('Unsupported page type: %s' % page_type)

		if not filters['conditions']:
			self.content.clear()
			return

		additionalFilters = self.content.toolBar.filterValues() # type: dict[str, list[str]]
		if any([v for v in additionalFilters.values()]):
			additionalFilterClauses = []
			for column, values in additionalFilters.items():
				if values:
					additionalFilterClauses.append([column, 'is', values])
			if filters['operator'] == 'or':
				filters = {
					'conditions': [filters] + additionalFilterClauses,
					'operator': 'all'
				}
			else:
				filters['conditions'].extend(additionalFilterClauses)

		result = rd.find_tasks(filters)

		if not result:
			self.content.clear()
		else:
			result.sort_by(['link', 'step'], in_place=True)
			self.content.pageGrid.LOADER.fillGrid(result, caller='LinkedTasksTab.load')



class TaskWorkTab(PagePanel):
	__debug = loggers.getLogger(__name__+'.LinkedTasks').debug

	def loadPanel(self, parentPageData):

		if self._trf_tabConfig.get('TaskWorkPivot'):
			taskgroup_ids = list(set([x['taskgroup.id'] for x in parentPageData]))
			user_ids = list(set([x['user.id'] for x in parentPageData]))
			filters = [
			        ['taskgroup_id', 'is', taskgroup_ids],
			        ['user_id', 'is', user_ids],
			        ['date', 'larger_or_equal',  '{year}-{month}-1'.format(**parentPageData[0])],
			        ['date', 'smaller_or_equal', '{year}-{month}-31'.format(**parentPageData[0])],
			    ]
			data = rd.get_stuff('TaskWork', None, filters)
			self.content.pageGrid.LOADER.fillGrid(data, caller='TaskWorkTab.load')
		else:
			#self.content._clearPage()

			match_column = 'task_id'
			ids = parentPageData[0]['id']

			if parentPageData[0]['entity_type']=='User':
				match_column = 'user_id'
				ids = [x['id'] for x in parentPageData]
			elif parentPageData[0]['entity_type']=='Task':
				# FixMe: This doesnt work with shot tasks, since it's the seq task that we're after
				match_column = 'task_id'
				ids = [x['id'] for x in parentPageData]
			else:
				ids = [t['id'] for t in parentPageData[0].get(qshot.RELX+'tasks', [])]

			if ids:
				data = rd.get_stuff(
				    'TaskWork',
				    project = None,
				    filters = [
				        [match_column, 'is', ids],
				        ['hours', 'larger', 0],
				        ['hours', 'is_not', None]
				    ])
				self.content.pageGrid.LOADER.fillGrid(data, caller='TaskWorkTab.load')
			else:
				self.content._clearPage()

	def _pageArgs(self):
		args = super(TaskWorkTab, self)._pageArgs()
		args['has_toolbar'] = False
		return args


class GalleryPanel(PagePanel):
	"""Feeble attempt at refactoring this godawful mess"""
	_tabRefactor = True

	def buildPanel(self): # bug737 lazy showEvent build not working
		PagePanel.buildPanel(self) # super
		self.content.link_type = self.trf_parentPageConfig.page_type # hack hack hack

		# @d939 Subtab change NotePanel etc
		# (object, object, object, list) # @d939 Subtab change NotePanel etc
		self.content.widget.signal_gridSelectionChanged\
		    .connect(lambda data: self.gridSelectionChanged(data))

	def gridSelectionChanged(self, data):
		"""Receives the following from Grid ::

		  {'selectionInfo': self.getSelected(),
		   'selectedRowsData':  rowdata,
		   'time': time.time(),
		   'what': 'gridSelectionChanged',
		   'caller': caller,
		   'view': self}

		Emits signal_subTabSelectionChanged, wich is passed on to Page.signal_subTabSelectionChanged
		def _onSubTabSelectionChanged(self, subtab, subpage, view, rows)
		"""
		import qshot.gui.pages.entity_page as p
		import qshot.qgrid.view as v
		p.EntityPage._onSubTabSelectionChanged, v._ViewBase._selectionChanged # IDE shortcuts
		p.EntityPage._onSubTabSelectionChanged

		# Emits object, object, object, list - (subtab, subpage, view, entities)
		from qshot.qgrid.config import CRASHY
		if CRASHY.emitLessSelectionData:
			args = (self, self.content, object(), data[qgconst.SL_ROWDATA])
		else:
			args = (self, self.content, data[qgconst.SL_VIEW], data[qgconst.SL_ROWDATA])
		self.signal_subTabSelectionChanged.emit(*args)

	def loadPanel(self, parentPageData):
		self.content._loadGalleryPage(parentPageData)


class LinkedAssetsTab(PagePanel):
	_widget_namex = 'LinkedAssetsTab'

	def loadPanel(self, parentPageData):
		linktype = self._trf_tabConfig['linked_entity_type']
		if linktype=='Sequence':
			if parentPageData[0]['entity_type'] == 'Shot':
				ids = [x['sequence_id'] for x in parentPageData]
				ids = list(set(ids))
			else:
				ids = [x['id'] for x in parentPageData]
		else:
			ids = [d['id'] for d in parentPageData]

		condition = api.requests.assets_linked_to_seqshots(linktype, ids)
		self.content.pageGrid.LOADER.load17(condition)


class ShotAssetPropertyPanel(PagePanel):
	_widget_namex = 'ShotAssetPropertyPanel'

	def __init__(self, *args, **kwargs):
		#self._linked_entity_type = kwargs['linked_entity_type']
		kwargs['trf_gridConfig'] = {'ShotAssetPropertyPanel': True,
		                            'doubleTallHeader': True}
		super(ShotAssetPropertyPanel, self).__init__(*args, **kwargs)

	def loadPanel(self, parentPageData):
		# Ugly hacking. Just need to get this up and running

		entity = [parentPageData[0]]
		shot_ids  = [x['id'] for x in entity]
		cloth_sim = [x['id'] for s in entity for x in s.get(c.CUSTCOL_CLOTHSIM, {})]
		hands     = [x['id'] for s in entity for x in s.get(c.CUSTCOL_HANDS, {})]
		sword     = [x['id'] for s in entity for x in s.get(c.CUSTCOL_SWORD, {})]
		condition = api.requests.assets_linked_to_seqshots('Shot', shot_ids)
		asset_ids = condition['conditions']['conditions'][0][2]
		columnValues = {}
		for assid in asset_ids:
			columnValues[assid] = {
			    c.CUSTCOL_CLOTHSIM: assid in cloth_sim,
			    c.CUSTCOL_HANDS: assid in hands,
			    c.CUSTCOL_SWORD: assid in sword,
			    'SHOT_NAMES': entity[0]['code'],
			    'SHOT_IDS':  [s['id'] for s in entity]
			}

		self.content.pageGrid.LOADER.load17(condition['conditions'],
		                                    injectDataIntoRows=columnValues)

class LinkedTakesTab(PagePanel):
	def loadPanel(self, parentPageData):
		self._log.debug('Load takes')
		# This method is a pile of bugs. Fix for Knerten 5
		entities = parentPageData
		# Some kind of bug here, not always reproducible. It seems that after take
		# is created, we may be passed the first row in shotlist, not the actual one
		passed_id = entities[0]['id']
		parentPageSelection = self.parentSelectedEntities()
		if not parentPageSelection:
			self.content.clear()
			return
		if parentPageSelection[0]['id'] != entities[0]['id']:
			entities = parentPageSelection
			qshot.RAISE_HELL('Take tab AFTER CREATED mismatch')

		# stupid bug: reload signal passed directly to grid, not through this tab
		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]],
	                    #['project_id','is', self.trf_parentPageConfig['project']['id']],
	                    ['status','is_not', 'planned']]
		print('take fancyfilters #9e494 %s' % fancyfilters)
		self.content.pageGrid.LOADER.load17(fancyfilters)

	def reload(self):
		raise Exception('reload')
		##self.content.pageGrid.reload()


class DeadTaskTab(PagePanel):
	_log = loggers.getLogger(__name__+'.LinkedShotsTab')

	def loadPanel(self, parentPageData):
		parentSelection = self.parentSelectedEntities()
		if parentSelection:
			self.content.loadManager.gigaLoad({'JobID': self.parentSelectedEntities()[0]['_id']},
				                              clear=False, caller='DeadTaskTab')
		else:
			self.content.clear()


class DeadJobTab(PagePanel):
	_log = loggers.getLogger(__name__+'.DeadJobsTab')

	def loadPanel(self, parentPageData):
		parentSelection = self.parentSelectedEntities()
		if parentSelection:
			parentSelection = parentSelection[0]
			if parentSelection['entity_type']=='Shot':
				filters = {'Props.Ex6': str(parentSelection['id'])}
			elif parentSelection['entity_type']=='Version':
				filters = {'Props.Ex7': str(parentSelection['id'])}
			else:
				filters = {'Props.Batch': self.parentSelectedEntities()[0]['Batch']}
			self.content.loadManager.gigaLoad(filters, clear=False,
			                                  caller='DeadTaskTab')
		else:
			self.content.clear()

	def _gridConfig(self, trf_gridConfig, trf_sortBy, trf_defaultGrouping):
		trf_gridConfig = trf_gridConfig or {}
		trf_gridConfig.setdefault('defaultSortColumn', 'Date')
		trf_gridConfig.setdefault('defaultGrouping', 'Batch')
		return trf_gridConfig

class TaskWorkLinks(PagePanel):
	_log = loggers.getLogger(__name__+'.TaskWorkLinks')

	def _pageArgs(self):
		args = super(TaskWorkLinks, self)._pageArgs()
		args['project'] = qshot.config.projects.default_projects['NO_PROJECT']
		args['config_page'] = {'project': qshot.config.projects.default_projects['NO_PROJECT']} # fick
		return args

	def loadPanel(self, parentPageData):
		parentSelection = self.parentSelectedEntities()
		filters = []
		if parentSelection:
			parentSelection = parentSelection[0]

			if self._trf_pageType=='Shot':
				if self.trf_parentPageConfig.page_type=='TaskWork':
					if parentSelection['sequence.id']:
						filters = [['sequence_id', 'is', parentSelection['sequence.id'] or -1]]
				else:
					filters = [['id', 'is', parentSelection['shot_id'] or -1]]

			elif self._trf_pageType=='Asset':
				id = parentSelection.get(
					'asset.id', parentSelection.get('asset_id')
				)
				filters = [['id', 'is', id or -1]]

			elif self._trf_pageType=='Task':
				if parentSelection['task.id']:
					filters.append(['id', 'is', parentSelection['task.id']])
				if parentSelection['sequence.id']:
					filters.append(['sequence_id', 'is', parentSelection['sequence.id']])
				if parentSelection['asset.id']:
					filters.append(['asset_id', 'is', parentSelection['asset.id']])

			elif self._trf_tabConfig.get('foo'):
				filters.extend([
					['user_id', 'is', parentSelection['user.id']],
					['date', 'is', parentSelection['date']],
				])

			elif self._trf_pageType=='TaskWork':
				# QuickFix while making linje happy: ONLY show selected month/user
				import calendar, datetime as dt
				year, month = parentSelection['year'], parentSelection['month']
				filters = [
					['task_id', 'is', parentSelection['task']['id']],
					['user_id', 'is', parentSelection['user']['id']],
					['date', 'larger_or_equal',  dt.date(year, month, 1)],
					['date', 'smaller_or_equal', dt.date(year, month, calendar.monthrange(year, month)[1])]
				]
				"""
				if parentSelection['entity_type']=='Task':
					qshot.RAISE_HELL('too much hassle at the moment')
					if parentSelection['shot_id']:
						# Ugly hack, fix with Api 2!
						# need to get seq id of selected tasks's shot
						# no, wait, first ythe sequence, THEN the seq task. Too much hassle right now...
						seq_id = qshot.api.find_one(
							'Shot', id=parentSelection['shot_id'], columns=['sequence_id']
						)
						filters.append(['sequence_id', 'is', seq_id or -1])
					else:
						filters.append(['task_id', 'is', parentSelection['id']])
				elif parentSelection.get('task.id'):
					filters.append(['task_id', 'is', parentSelection['task.id']])
				"""

		if filters:
			self.content.loadManager.gigaLoad({
				'conditions': {
					'conditions': filters,
					'operator': 'and'
				}
			})
		else:
			self.content.clear()


class TaskWorkPivotLinks(PagePanel):
	"""Sequence and Asset tabs in TaskWorkPivot page"""
	_log = loggers.getLogger(__name__+'.TaskWorkPivotLinks')

	def _pageArgs(self):
		args = super(TaskWorkPivotLinks, self)._pageArgs()
		args['project'] = qshot.config.projects.default_projects['NO_PROJECT']
		args['config_page'] = {'project': qshot.config.projects.default_projects['NO_PROJECT']} # fick
		return args

	def loadPanel(self, parentPageData):
		parentSelection = self.parentSelectedEntities()
		filters = []
		if parentSelection:
			parentSelection = parentSelection[0]

			if self._trf_pageType=='Shot':
				filters.append(
				    ['sequence_id', 'is', parentSelection['task']['sequence_id'] or -1]
				)

			elif self._trf_pageType=='Asset':
				id = parentSelection['task']['asset_id']
				filters = [['id', 'is', id or -1]]

			elif self._trf_pageType=='Task':
				if parentSelection['task.id']:
					filters.append(['id', 'is', parentSelection['task.id']])
				if parentSelection['sequence.id']:
					filters.append(['sequence_id', 'is', parentSelection['sequence.id']])
				if parentSelection['asset.id']:
					filters.append(['asset_id', 'is', parentSelection['asset.id']])

		if filters:
			self.content.loadManager.gigaLoad({
			    'conditions': {
			        'conditions': filters,
			        'operator': 'and'
			        }
			    }
			)
		else:
			self.content.clear()


class BasicPanel(PagePanel):
	#def __init__(self, filterColumn='', *args, **kwargs):
	#	super(BasicPanel, self).__init__(*args, **kwargs)
	#	self._filterColumn = filterColumn

	def loadPanel(self, parentPageData):
		self.content.loadManager.gigaLoad({
		    'conditions': {
		        'conditions': [
		            [self._trf_tabConfig['filterColumn'], 'is', parentPageData[0]['id']]
		        ],
		        'hello': 'SoftwareAssignment.loadPanel',
		        'operator': 'all',
		    }})