from __future__ import absolute_import
from qshot.qsix import basestring
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.config.projects as config_projects
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.widgets.splitTabManager as splitTabManager

from .circlejerk import *
from .circlejerk import _GALLERY
from . import tabpanels as panels

if qshot.TYPE_CHECKING:
	from qshot.gui.pages import page_config
	from . import tabwidget


class TabConfig(splitTabManager.SplitTabManager):
	def __init__(self, daddy): # type: (tabwidget.EntityTabWidget) -> None
		self.daddy = daddy
		from .tabwidget import EntityTabWidget
		isinstance(daddy, EntityTabWidget)

		self._pageConfig = self.daddy.config_page # type: page_config.PageConfig
		self._pageType = daddy.parentPageType # type: str
		assert self._pageType == self._pageConfig['page_type']

		self._project = self._pageConfig['project'] # type: dict
		self._stopMotion = self._project.get('technique')=='Stop Motion'

		self.tabs = {'bottom': [], 'right': []} # FIXME: make this a class with arg validation

	def addBottomTabs(self):
		TABS = self.tabs['bottom']
		pageType = self._pageType
		pconf = self._pageConfig

		# FileBrowser
		if pconf.subtabs_explorer:
			self.addExplorerTab(TABS)

		if pageType==c.DEADLINE_PAGETYPE:
			TABS.append(['DeadTask',
						 {'class': panels.DeadTaskTab,
						  'trf_pageType': 'DeadTask',
						  'code': 'DeadTask',
						  'title': 'Render Tasks',
						  'icon': qicons.apps.deadline_grey.QIcon,
						  'trf_hello': '1ee1e'}])
			TABS.append(['DeadJob',
						 {'class': panels.DeadJobTab,
						  'trf_pageType': 'DeadJob',
						  'code': 'DeadJob',
						  'title': 'Related Jobs',
						  'icon': qicons.apps.deadline_grey.QIcon,
						  'trf_hello': '1ee1e'}])

		if pageType=='Asset' and not any([qshot._MAC, qshot._FAKE_MAC]):
			self._addQload()

		if pageType in ('Asset', 'Shot', 'Element'):
			assert pconf.subtabs_linked_asset_shot
			self._addLinkedAssetSeqShot()
		else:
			assert not pconf.subtabs_linked_asset_shot

		if pageType == 'Slate':
			self._addSlateStuff()

		def task_taskwork_tabs(pageType, TABS):
			if pageType in ('TaskWork', 'Task'):
				TABS.append([
					'TaskWork>Asset', {
						'class': panels.TaskWorkLinks,
						'trf_pageType': 'Asset',
						'code': 'TaskWork>Asset',
						'title': 'Asset',
						'icon': qicons.shotgun.Asset.QIcon,
						'trf_hello': '54a2age'
					 }
				])
				TABS.append([
					'TaskWork>Shots', {
						'class': panels.TaskWorkLinks,
						'trf_pageType': 'Shot',
						'code': 'TaskWork>Shots',
						'title': 'Shots',
						'icon': qicons.shotgun.Shot.QIcon,
						'trf_hello': '54a2age'
					 }
				])
			if pageType == 'TaskWork':
				TABS.append([
					'TaskWork>Tasks', {
						'class': panels.TaskWorkLinks,
						'trf_pageType': 'Task',
						#'code': 'TaskWork>Task',
						'title': 'Task',
						'icon': qicons.shotgun.Task.QIcon,
						'trf_hello': '54a2age'
					 }
				])

				TABS.append([
					'TaskWork>TaskWork', {
						'class': panels.TaskWorkLinks,
						'trf_pageType': 'TaskWork',
						'title': 'Time Logs',
						#'code': 'TaskWork>Task',
						#'title': (
						#	'All Time Logs on Task'
						#	if pageType=='TaskWork' else 'Time Logs'
						#),
						'icon': ima.icon2('clock-o'),
						'trf_hello': '54a2age'
					 }
				])
				if not getattr(pconf, 'hoursPage', None):
					# GDPR!
					TABS.append([
						'TaskWork>TaskWorkDay', {
							'class': panels.TaskWorkLinks,
							'trf_pageType': 'TaskWork',
							#'code': 'TaskWork>Task',
							'title': 'User/Date',
							'icon': ima.icon2('clock-o'),
							'trf_hello': '54a2age',
							'trf_tabConfig': {'foo': 'barf'}
						 }
					])
					##TABS.append([
					##	'TaskWork>TidsBanken', {
					##		'class': 'qshot.apps.qproject.gui.pages.tidsbanken.tidsbanken_page.TidsbankenPanel',
					##		'trf_pageType': 'TidsBanken',
					##		#'code': 'TaskWork>Task',
					##		'title': 'TidsBanken',
					##		'icon': ima.icon2('clock-o'),
					##		'trf_hello': '54a2age',
					##		'trf_tabConfig': {'foo': 'barf'}
					##	 }
					##])
		if pageType in ('TaskWork', 'Task'):
			task_taskwork_tabs(pageType, TABS)

		if pageType == 'TaskWorkPivot':
			def taskWorkPivotTabs(pageType, TABS):

				self._addTaskWorkTab(tabConfig={'TaskWorkPivot': True})

				TABS.append([
					'TaskWorkPivot>Asset', {
						'class': panels.TaskWorkPivotLinks,
						'trf_pageType': 'Asset',
						'code': 'TaskWork>Asset',
						'title': 'Assets',
						'icon': qicons.shotgun.Asset.QIcon,
						'trf_hello': '54a2age'
					 }
				])
				TABS.append([
					'TaskWorkPivot>Shots', {
						'class': panels.TaskWorkPivotLinks,
						'trf_pageType': 'Shot',
						'code': 'TaskWork>Shots',
						'title': 'Shits',
						'icon': qicons.shotgun.Shot.QIcon,
						'trf_hello': '54a2age'
					 }
				])
			taskWorkPivotTabs(pageType, TABS)

		if self._pageType=='Skattefunn':
			TABS.append(['GitLog', self._addGitLogTab])

		if pageType=='Sequence':
			TABS.append([TABNAMES.shotsLinkedToSeq,
			             {'class': panels.LinkedShotsTab,
			              'trf_pageType': 'Shot',
			              'code': TABNAMES.shotsLinkedToSeq,
			              'title': 'Shots',
			              'icon': qicons.shotgun.Shot.QIcon,
			              'trf_hello': '54ag'}])

		# Version
		if pconf.subtabs_versions:
			TABS.append([TABNAMES.version, self._addLinkedVersionsTab])

		# Gallery
		if pconf.subtabs_gallery:
			TABS.append([TABNAMES.gallery, self._addGalleryTab])

		# LinkedTasks
		if pconf.subtabs_tasks:
			TABS.append([TABNAMES.task, self._addLinkedTasksTab])

		if pconf.subtabs_work:
			TABS.append([TABNAMES.taskWork, self._addTaskWorkTab])

		# LinkedTakes
		if pageType == 'Shot' and (self._stopMotion or self._project['code']=='knerten4'): # dbconfig
			TABS.append([TABNAMES.take,
		                 {'class': panels.LinkedTakesTab,
		                  'trf_pageType': 'Take',
		                  'code': TABNAMES.take,
		                  'title': 'Takes',
		                  'icon': qicons.shotgun.Shot.QIcon,
		                  'trf_hello': '32fq2'}])

		if pageType in ('Shot', 'Version'): # dbconfig
			TABS.append(['DeadJob',
						 {'class': panels.DeadJobTab,
						  'trf_pageType': 'DeadJob',
						  'code': 'DeadJob',
						  'title': 'Renders',
						  'icon': qicons.apps.deadline_grey.QIcon,
						  'trf_hello': 'qd2fr'}])

		if pageType=='User':
			TABS.append([
				'SoftwareAssignment', {
					'class': panels.BasicPanel,
					'pageType': 'SoftwareAssignment',
					'title': 'Software',
					'icon': qicons.launcher.computer.QIcon,
					'trf_hello': 'qd2fr',
					'trf_tabConfig': {'filterColumn': 'user_id'}
				}])


##		if pageType == 'TaskWorkPivot' and not pconf.get('foo-barf-ding-dang-dong'):
##			self._addTaskWorkTab(tabConfig={'TaskWorkPivot': True})


	def addExplorerTab(self, TABS):
		if qshot._NAVIGATION_HELPER:
			from qshot.gui.explorer.explorer_tab import ExploreTab, ExplorerWidget # type: ignore
			from qshot.gui.explorer.legacy.oldexpl_tab import OldExploreTab, OldExplorerWidget # type: ignore
		if (
			self._pageType in ('Task', 'Version', 'PlayItem')
			or (
				self._pageType in ('Shot', 'Asset')
				and self._project['path_template'] >= 2023
			)
		):
			className = 'qshot.gui.explorer.explorer_tab.ExploreTab'
		else:
			className = 'qshot.gui.explorer.legacy.oldexpl_tab.OldExploreTab'

		TABS.append([
			TABNAMES.explore,
			{
				'class': className,
				'trf_pageType': TABNAMES.explore,
				'code': TABNAMES.explore,
				'title': 'File Browser',
				'icon': ima.icon2('fa.folder'),
				'trf_hello': '322ras',
			}
		])

	def _addQload(self):
		self.tabs['bottom'].append([
			'qload',
			{
				'class': qshot.gui.pages.tabs.tabpanels.QloadTab,
				'trf_pageType': 'QLoad',
				'code': TABNAMES.qload,
				'title': 'QLoad',
				'icon': qicons.qshot.load4_grey.QIcon,
				'trf_hello': '23e2',
			}]
		)

	# SidebarRight tabs
	def _addGitLogTab(self):
		self.tabs['bottom'].append(
			['GitLogTab',
			 {'class': qshot.gui.pages.tabs.tabpanels.GitLogTab,
			  'trf_pageType': 'GitLog',
			  'code': 'GitLogTab',
			  'title': 'Git Log',
			  'icon': ima.icon2('fa.github'),
			  'trf_hello': '1e2e2ew1'
		}])


	def _addLinkedAssetSeqShot(self):
		TABS = self.tabs['bottom']
		self._project = self._pageConfig['project']
		link_asset_seq  = self._project['code'] in config_projects.link_asset_seq

		if self._pageType == 'Shot':
			linked_entity_type = 'Sequence' if link_asset_seq else 'Shot'
			TABS.append([TABNAMES.shotPage_linkedAssets,
						 {'class': panels.LinkedAssetsTab,
						  'trf_pageType': 'Asset',
						  'code': TABNAMES.shotPage_linkedAssets,
						  'title': 'Assets',
						  'icon': qicons.shotgun.Asset.QIcon,
						  'trf_hello': 'skdsqaodk',
						  'trf_tabConfig': {'linked_entity_type': linked_entity_type}}])

		elif self._pageType == 'Sequence':
			# Seq page Asset tab - projects that track assets on a seq by seq basis
			if link_asset_seq:
				TABS.append([TABNAMES.seqPage_assetsLinkedToSeqs,
				             {'class': panels.LinkedAssetsTab,
				              'trf_pageType': 'Asset',
				              'code': TABNAMES.seqPage_assetsLinkedToSeqs,
				              'title': 'Assets',
				              'icon': qicons.shotgun.Asset.QIcon,
				              'trf_hello': '33kdked',
				              'trf_tabConfig': {'linked_entity_type': 'Sequence'}}])

			elif link_asset_shot:
				# Seq page Asset tab - projects that track assets on a seq by seq basis
				TABS.append([TABNAMES.seqPage_assetsLinkedToShots,
				             {'class': panels.SeqTab_Linked_Assets,
				              'trf_pageType': 'Asset',
				              'code': TABNAMES.seqPage_assetsLinkedToShots,
				              'title': 'Assets',
				              'trf_hello': '23e2qsd',
				              'icon': qicons.shotgun.Asset.QIcon}])

		elif self._pageType == 'Asset':
			if link_asset_seq:
				TABS.append([TABNAMES.seqList_on_AssPage,
					         {'class': panels.SeqList_on_AssPage,
					          'trf_pageType': 'Sequence',
					          'code': TABNAMES.seqList_on_AssPage,
					          'title': 'Sequences',
					          'trf_hello': 'eekep3w',
					          'icon': qicons.qshot.Sequence.QIcon}])

			else:
				TABS.append([TABNAMES.shotList_on_AssPage,
					         {'class': panels.ShotList_on_AssPage,
					          'trf_pageType': 'Shot',
					          'code': TABNAMES.shotList_on_AssPage,
					          'title': 'Shots',
					          'trf_hello': 'FADsa;D',
					          'icon': qicons.shotgun.Shot.QIcon}])

	def _addSlateStuff(self):
		import qshot.entities.slate.page.slate_tabs as sltabs
		TABS = self.tabs['bottom']

		TABS.append([TABNAMES.slatePage_assets,
                     {'class': sltabs.SlateAssetsTab,
                      'trf_pageType': 'Asset',
                      'code': TABNAMES.slatePage_assets,
                      'title': 'Assets',
                      'icon': qicons.shotgun.Asset.QIcon,
                      'trf_hello': '022jkolk'}])

		TABS.append([TABNAMES.slatePage_shots,
                     {'class': sltabs.SlateShotsTab,
                      'trf_pageType': 'Shot',
                      'code': TABNAMES.slatePage_shots,
                      'title': 'Shots',
                      'icon': qicons.shotgun.Shot.QIcon,
                      'trf_hello': '121edw3lk'}])

		TABS.append([TABNAMES.slatePage_takes,
                     {'class': sltabs.SlateTakesTab,
                      'trf_pageType': 'Take',
                      'code': TABNAMES.slatePage_takes,
                      'title': 'Takes',
                      'icon': qicons.qshot.take.QIcon,
                      'trf_hello': 'qwdqd111'}])

	def _addGalleryTab(self):
		# Disabled on Gallery page for now
		label = ['Gallery',' Related Images'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.GalleryPanel,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES.gallery,
		                      label = label,
		                      icon = 'icons.gallery_grey',
		                      trf_tabConfig = {'link_type': self._pageType},
		                      trf_hello = '20dk')

	def _addLinkedVersionsTab(self):
		label = 'Related Versions' if self._pageType==c.DEADLINE_PAGETYPE else 'Versions'
		self.daddy.addLazyTab(panels.LinkedVersionsTab, TABNAMES.version,
		                      label, qicons.shotgun.Version.QIcon,
		                      trf_pageType='Version',
		                      trf_hello = '24rf2')

	def _addLinkedTasksTab(self):
		if self._pageType in (_GALLERY, 'Task'):
			label = 'Related Tasks'
		elif self._pageType==c.DEADLINE_PAGETYPE:
			label = 'Shot Tasks'
		else:
			label = 'Tasks'

		self.daddy.addLazyTab(panels.LinkedTasksTab,
							  tabname = TABNAMES.task,
							  trf_pageType = 'Task',
		                      label = label,
		                      icon = 'shotgun.Task',
		                      trf_initialView = 'initialView',
		                      trf_sortBy='defaultSortColumn',
		                      trf_defaultGrouping='',
		                      trf_hello = '24rta')

	def _addTaskWorkTab(self, tabConfig=None):
		self.daddy.addLazyTab(
			panels.TaskWorkTab,
			tabname = TABNAMES.taskWork,
			trf_pageType = 'TaskWork',
			label = 'Time Logs',
			icon = ima.icon2('clock-o'),
			trf_initialView = 'initialView',
			trf_defaultGrouping='',
			trf_tabConfig = tabConfig,
			trf_hello = 'eeiq'
		)

	def _addLinkedTakesTab(self):
		self.daddy.addLazyTab(panels.LinkedTakesTab, TABNAMES.take, 'Takes',
				              qicons.qshot.take.getQIcon())

	# SidebarRight tabs
	def _addNoteTab(self):
		if self._pageType == 'DeadJob':
			panelClass = panels.RenderNoteTab
		else:
			panelClass = panels.NoteTab
		self.daddy.addLazyTab(class_ = panelClass,
		                      trf_pageType = 'Note',
		                      tabname = TABNAMES.notes,
		                      label = 'Notes',
		                      icon = 'qshot.Note',
		                      trf_hello = 'f3442')

	def addRightTabs(self):
		TABS = self.tabs['bottom']
		pageConfig = self._pageConfig

		if pageConfig.has_notes:
			TABS.append(['Note', self._addNoteTab])

		from _qshot_bootstrap import _IS_NUKE
		if (self._pageConfig.subtabs_info
		    and not _IS_NUKE):
			self._addInfoTab()

		# Attempt at editing Shot/asset properties in an Asset list.
		# Way too much hassle - will have to wait!
		# 2022: Still waiting...
		if self._pageType=='Shot' and self._pageConfig['projectname']=='sabeltann':
			# bigtime hacking
			TABS.append([TABNAMES.shotPage_assetPropertyPanel,
	                     {'class': panels.ShotAssetPropertyPanel,
	                      'trf_pageType': 'Asset',
	                      'code': TABNAMES.shotPage_assetPropertyPanel,
	                      'title': 'Properties',
	                      'icon': qicons.gui.grid.QIcon,
	                      'trf_hello': 'sk23-9dsq',
	                      'trf_tabConfig': {'linked_entity_type': 'Shot'}}])

		if self._pageType == 'Config':
			import qshot.entities.config.page.config_page as page
			TABS.append(['Edit',
				         {'class': page.EditTab,
				          'trf_pageType': 'ConfigEdit',
				          'code': 'edit',
				          'title': 'ConfigEdit',
				          'icon': 'qicons.actions.edit_document',
			              'trf_hello': '9er2'}])

		if pageConfig.get('side_tabs'):
			# Add tabs defined in Page._config_overrides['pageConfig2017']
			for name, sidetabConfig in pageConfig.side_tabs:
				TABS.append(['jobinfo',
					         {'class': sidetabConfig['class'],
					          'trf_pageType': 'fuckIfIKnow',
					          'code': sidetabConfig['code'],
					          'title': sidetabConfig.get('name',
														 sidetabConfig.get('title', 'error-79875')),
					          'icon': sidetabConfig['icon'],
					          'trf_hello': '253axc'}])

		if hasattr(pageConfig, 'rightTabs2023'):
			if (len(pageConfig.rightTabs2023) == 2
				and isinstance(pageConfig.rightTabs2023[0], basestring)):
				entries = [pageConfig.rightTabs2023]
			else:
				entries = pageConfig.rightTabs2023
			for name, tabConfig in entries:
				TABS.append([name, tabConfig])

		if self._pageType in ('Asset', 'Shot') and 'dev' in __file__.lower():
			className = 'qshot.gui.explorer.explorer_tab.ExploreTab'
			TABS.append([
				TABNAMES.explore,
				{
					'class': className,
					'trf_pageType': TABNAMES.explore,
					'code': TABNAMES.explore,
					'title': 'File Browser 2',
					'icon': ima.icon2('fa.folder'),
					'trf_hello': '322ras',
				}
			])


	def _addInfoTab(self):
		def lazyLoadMoviePanel(parent, app, config_page, **kwargs):
			from .infopanel import InfoPanel
			return InfoPanel(parent, app,
			                 objectname = 'lskdlskdlksldkslkdlskd',
			                 parentPageType=config_page.page_type, **kwargs)

		cnf = {'class': lazyLoadMoviePanel,
		       'trf_pageType': 'Info',
		       'parentPageType': self._pageType,
	           'code': TABNAMES.movie,
	           'title': 'Info',
	           'icon': ima.icon2('info-circle'),
		       'trf_hello': '56qd'}
		self.tabs['bottom'].append(['Info', cnf])

	def _addPublishEventTab(self): # used by QLoad
		cnf =  {'class': 'qload.projectfile.projectfile_entity_tabs.PublishEventTab',
		        'trf_pageType': 'PublishEvent',
		        'code': 'PublishEvent',
		        'title': 'Snapshots',
		        'icon': 'actions.save_grey',
		        'trf_hello': '6g2a'}
		self.tabs['bottom'].append(['PublishEvent', cnf])