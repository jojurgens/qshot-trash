import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.projects as config_projects
import qshot.lib.spyder.icon_manager as ima

import tabpanels as panels
from  circlejerk import *
from circlejerk import _GALLERY

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


class TabConfig(object):
	def __init__(self, daddy):
		self.daddy = daddy
		from tabwidget import EntityTabWidget
		isinstance(daddy, EntityTabWidget)
		self.parentPageType = self.daddy.parentPageType
		self.config_page = self.daddy.config_page
		tabs = self.TABS = []

		pageType = self.parentPageType
		project = self.config_page['project']

		STOPMOTION = self.config_page['project']['technique']=='Stop Motion'
		TABS = self.TABS
		# FileBrowser
		if pageType in ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
				        'Movie', 'Version'):
			TABS.append([TABNAMES['explore'], self._addExploreTab])

		# self._addAssetSeqShotLinkTabs(project['config'])
		self._tabConfig_addLinkedAssetSeqShot(TABS)

		if pageType=='Sequence':
			TABS.append([TABNAMES['shot'], self._addLinkedShotsTab])

		# Version
		if pageType in ('Shot', 'Task', 'Take', 'Movie'):
			TABS.append([TABNAMES['version'], self._addLinkedVersionsTab])

		# Gallery
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', _GALLERY)\
		   and not (pageType=='Shot' and STOPMOTION):
			TABS.append([TABNAMES['gallery'], self._addGalleryTab])

		# FileStructure
		if pageType == 'Asset'\
		   and CONFIG.debug2.filestructure_shit:
			TABS.append([TABNAMES['filestructure'], self._addProjectFiles])

##		# Project > Users/FileSizes
##		if pageType == 'Project':
##			# try:
##			# 	self.tabs['User'] =  ProjectUsersTab(self, **self.config_page)
##			# 	ADD_TAB(self.tabs['User'], "Users")
##			# except:
##			# 	print 'PROJECT USERS NADA'
##			self.addLazyTab(ProjectFileSizes, 'filesizes', 'File Sizes',  None)

		# LinkedTasks
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', _GALLERY, 'Task'):
			TABS.append([TABNAMES['task'], self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and STOPMOTION:
			TABS.append([TABNAMES['task'], self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and STOPMOTION:
			TABS.append([TABNAMES['smcuts'], self._addSmCutsTab])

		if pageType == 'Shot' and (STOPMOTION or project['code']=='knerten4'): # dbconfig
			TABS.append([TABNAMES['take'], self._addLinkedTakesTab])

##		# =====================================================================
##		# RIGHT SIDEBAR
##
##		pageConfig = self.config_page = daddy.config_page
##		self.parentPageType = daddy.parentPageType
##
##		if pageConfig['page_type'] == 'Project':
##			self.TABS.append(['Project Details', self._addProjectDetailsTab])
##
##		if pageConfig['page_type'] == 'Qube':
##			self.TABS.append(['Kuk', self._addQubeTab])
##
##		if pageConfig.get('has_notes'):
##			self.TABS.append(['Note', self._addNoteTab])
##
##		if pageConfig.get('has_notes'):
##			self.TABS.append(['Note', self._addNoteTab])
##
### activity tab
####		if pageConfig['page_type']=='Shot':
####			self.TABS.append(['Info', self._addInfoTab])
##
##		if (pageConfig['page_type']=='Shot' and
##		    pageConfig.projectname in ('solan2', 'solan3', 'hakkebakke')):
##			self.TABS.append(['QTake', self._addQTakeTab])
##		##	if qshot.LoggedInUser.name.lower() in ('jo','angel','hugo','carl'):
##		##		import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
##		##		SCRATCH.addDragonframeTab(self, self.TABS)
##
##		if pageConfig.get('side_tabs'):
##			for name, tabCallable in pageConfig['side_tabs']:
##				self.TABS.append([name, tabCallable])
##
##		##self.TABS.append(['AnalSverd', self._addWhateverTab])
##		if self.parentPageType=='PublishFile':
##			# I know - how to actually add tabs is pretty confusing and done in several ways
##			self.TABS.append(['PublishEvent', self._addPublishEventTab])


	def _tabConfig_addLinkedAssetSeqShot(self, TABS):

		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		project = self.config_page['project']
		link_asset_shot = project['code'] in config_projects.link_asset_shot
		link_asset_seq  = project['code'] in config_projects.link_asset_seq

		if self.parentPageType == 'Shot':
			# Shot page Asset tab
			linked_entity_type = ['Sequence','Shot'][link_asset_shot]
			if link_asset_shot or link_asset_seq:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SHOTPAGE'],
				             {'class': panels.LinkedAssetsTab,
				              'code': TABNAMES['ASSLIST_ON_SHOTPAGE'],
				              'name': 'Assets',
				              'icon': qicons.shotgun.Asset.QIcon,
				              'tip': TABNAMES['ASSLIST_ON_SHOTPAGE'] +linked_entity_type,
				              'args': {'linked_entity_type': linked_entity_type}}])

		elif self.parentPageType == 'Sequence':
			# Seq page Asset tab
			if link_asset_seq:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': panels.LinkedAssetsTab,
				                                              'code': TABNAMES['ASSLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (seq)',
				                                              'icon': qicons.shotgun.Asset.QIcon,
				                                              'args': {'linked_entity_type': 'Sequence'}}])

			elif link_asset_shot:# self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': panels.SeqTab_Linked_Assets,
				                                              'code': TABNAMES['ASSSHOTLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (shot)',
				                                              'icon': qicons.shotgun.Asset.QIcon}])

		elif self.parentPageType == 'Asset':
##			import qshot.apps.published.published_tab as tab
##			TABS.append(['qload', {'class': tab.ProjectFilesTab,
##		                           'code': 'qload',
##		                           'name': 'QLoad',
##		                           'icon': qicons.qshot.load4.QIcon}])

			# Asset page Seq/Shot tabs 'Sequences'
			if link_asset_seq:#self.config_page['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['SEQLIST_ON_ASSPAGE'], {'class': panels.SeqList_on_AssPage,
				                                              'code': TABNAMES['SEQLIST_ON_ASSPAGE'],
				                                              'name': 'Sequences',
				                                              'icon': qicons.qshot.Sequence.QIcon}])

			if link_asset_shot:
				TABS.append([TABNAMES['SHOTLIST_ON_ASSPAGE'], {'class': panels.ShotList_on_AssPage,
				                                               'code': TABNAMES['SHOTLIST_ON_ASSPAGE'],
				                                               'name': 'Shots',
				                                               'icon': qicons.shotgun.Shot.QIcon}])

	def _addExploreTab(self):
		self.daddy.addLazyTab(panels.ExploreTab, TABNAMES['explore'], 'File Browser',
		                      ima.icon('browse_tab'))

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self.parentPageType==_GALLERY]
		self.daddy.addLazyTab(panels.AssetfileTab, TABNAMES['gallery'], title,
				              qicons.icons.gallery_grey.getQIcon(),
				              link_type=self.parentPageType)

	def _addProjectFiles(self):
		# todo 2015-03-06 make sure tecchnique is included in project dict
		import qshot.entities.filestructure.page.filestructure_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, TABNAMES['filestructure'],
		                      'Folder Structure',
				              qicons.filetypes.folders.filestructure.getQIcon())

	def _addLinkedShotsTab(self):
		self.daddy.addLazyTab(panels.LinkedShotsTab, 'Shot',
				              'Shots', qicons.shotgun.Shot.getQIcon())

	def _addShotCardstab(self):
		self.daddy.addLazyTab(panels.ShotCardTab, TABNAMES['shotcards'],
				              'ShotCards', qicons.view.shotcard_form.getQIcon())

	def _addLinkedVersionsTab(self):
		self.daddy.addLazyTab(panels.LinkedVersionsTab, TABNAMES['version'],
				              'Versions', qicons.shotgun.Version.getQIcon())

	def _addLinkedTasksTab(self):
		self.daddy.addLazyTab(panels.LinkedTasksTab, 'Task',
				              ['Tasks','Related Tasks'][self.parentPageType in (_GALLERY, 'Task')],
				              qicons.shotgun.Task.getQIcon())

	def _addSmCutsTab(self):
		import qshot.entities.smcuts.page.smcuts_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, TABNAMES['smcuts'], 'DragonFrame',
				              qicons.apps.dragon_scenefolder_16.getQIcon())

	def _addLinkedTakesTab(self):
		self.daddy.addLazyTab(panels.LinkedTakesTab, 'Take', 'Takes',
				              qicons.qshot.take.getQIcon())

	# SidebarRight tabs
	def _addNoteTab(self):
		self.daddy.addLazyTab(panels.NoteTab, 'NotePanelXYZ', 'Notes',
				              qicons.qshot.Note.getQIcon())

	# SidebarRight tabs
	def _addQubeTab(self):
		import qshot.entities.qube.page.qube_frames_tab as qubetab
		self.daddy.addLazyTab(qubetab.QubeFramesTab,
		                      'QubeFramesTab', 'Work/Frames',
				              qicons.apps.qube_grey.getQIcon())
		self.daddy.addLazyTab(qubetab.ZabbixTab,
		                      'ZabbixTab', 'Zabbix',
				              qicons.apps.qube_grey.getQIcon())

	# SidebarRight tabs
	def _addQTakeTab(self):
		self.daddy.addLazyTab(panels.QTakeTab, 'QTake', 'QTake',
				              qicons.qshot.take.getQIcon())

	def _addWhateverTab(self):
		if self.config_page['page_type'] == 'Config':
			import qshot.entities.config.page.config_page as page
			self.daddy.addLazyTab(page.EditDataWidget,
						          'Edit', 'Edit',
						          qicons.actions.edit_document.getQIcon())

	def _addMovieTab(self):
		# Not lazy enough - shouldnt need to import module yet
		import qshot.entities.movie.page.movie_widgets as movie_widgets
##		self.movieTab = movie_widgets.MoviePanel()
##		self.tabWidget.addTab(self.movieTab,
##		                      qicons.filetypes.mov.getQIcon(),
##		                      'Movies')
		#self.tabs['Movie']  = self.movieTab
		self.daddy.addLazyTab(movie_widgets.MoviePanel, 'Movie', 'Movie',
				              qicons.filetypes.mov.getQIcon())



class SidebarRight_TabConfig(TabConfig):
	def __init__(self, daddy):
		self.daddy = daddy
		self.parentPageType = daddy.parentPageType
		pageConfig = self.config_page = daddy.config_page
		self.TABS = []

		if pageConfig['page_type'] == 'Project':
			self.TABS.append(['Project Details', self._addProjectDetailsTab])

		if self.parentPageType == 'Candidate':
			self.TABS.append(['Candidate', self._addCandidateTab])

		if pageConfig['page_type'] == 'Qube':
			self.TABS.append(['Kuk', self._addQubeTab])

		if pageConfig.get('has_notes'):
			self.TABS.append(['Note', self._addNoteTab])

		if pageConfig.get('has_notes'):
			self.TABS.append(['Note', self._addNoteTab])

# activity tab
##		if pageConfig['page_type']=='Shot':
##			self.TABS.append(['Info', self._addInfoTab])

		if (pageConfig['page_type']=='Shot' and
	        pageConfig.projectname in ('solan2', 'solan3', 'hakkebakke')):
			self.TABS.append(['QTake', self._addQTakeTab])
		##	if qshot.LoggedInUser.name.lower() in ('jo','angel','hugo','carl'):
		##		import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
		##		SCRATCH.addDragonframeTab(self, self.TABS)

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				self.TABS.append([name, tabCallable])

		##self.TABS.append(['AnalSverd', self._addWhateverTab])
		if self.parentPageType=='PublishFile':
			# I know - how to actually add tabs is pretty confusing and done in several ways
			self.TABS.append(['PublishEvent', self._addPublishEventTab])

	def _addPublishEventTab(self):
		import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
		self.daddy.addLazyTab(tabs.PublishEventTab,
	                          'PublishEvent', 'Publish/Save',
	                          qicons.actions.save_grey.getQIcon())

	def _addProjectDetailsTab(self):
		import qshot.entities.project.page.project_details as project_details
		self.daddy.addLazyTab(project_details.ProjectDetails,
	                          'Fuxk UO', 'Shickamaboing',
	                          qicons.actions.edit_document.getQIcon())

	def _addCandidateTab(self):
		import qshot.entities.candidate.form.candidate_form as form
		self.daddy.addLazyTab(form.Form, 'Candidate', 'Details',
		                      qicons.shotgun.User.getQIcon())