from qshot import C
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.projects as config_projects
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.widgets.splitTabManager as splitTabManager

from  circlejerk import *
from circlejerk import _GALLERY
import tabpanels as panels

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


##class TabConfig(splitTabManager.SplitTabManager):
class TabConfig(splitTabManager.SplitTabManager):
	def __init__(self, daddy):
		self.daddy = daddy
		from tabwidget import EntityTabWidget
		isinstance(daddy, EntityTabWidget)

		self._pageConfig = self.daddy.config_page
		self._pageType = daddy.parentPageType
		assert self._pageType == self._pageConfig['page_type']

		self._project = self._pageConfig['project']
		self._stopMotion = self._project.get('technique')=='Stop Motion'

##		super(TabConfig, self).__init__(daddy)
		self.tabs = {'bottom': [], 'right': []}

	def addBottomTabs(self):
		TABS = self.tabs['bottom']
		pageType = self._pageType

		# FileBrowser
		if pageType in ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
				        'Movie', 'Version'):
			TABS.append([TABNAMES['explore'], self._addExploreTab])

		self._addLinkedAssetSeqShot()

		if pageType=='Sequence':
			TABS.append([TABNAMES['shot'], self._addLinkedShotsTab])

		# Version
		if pageType in ('Shot', 'Task', 'Take', 'Movie'):
			TABS.append([TABNAMES['version'], self._addLinkedVersionsTab])

		# Gallery
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', _GALLERY)\
		   and not (pageType=='Shot' and self._stopMotion):
			TABS.append([TABNAMES['gallery'], self._addGalleryTab])
			TABS.append([TABNAMES['gallery']+'2', self._addGalleryTab2])
			TABS.append([TABNAMES['gallery']+'3', self._addGalleryTab3])
			TABS.append([TABNAMES['gallery']+'4', self._addGalleryTab4])
			TABS.append([TABNAMES['gallery']+'5', self._addGalleryTab5])

		# LinkedTasks
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', _GALLERY, 'Task'):
			TABS.append([TABNAMES['task'], self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and self._stopMotion:
			TABS.append([TABNAMES['task'], self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and self._stopMotion:
			TABS.append([TABNAMES['smcuts'], self._addSmCutsTab])

		if pageType == 'Shot' and (self._stopMotion or self._project['code']=='knerten4'): # dbconfig
			TABS.append([TABNAMES['take'], self._addLinkedTakesTab])


	def _addLinkedAssetSeqShot(self):
		TABS = self.tabs['bottom']
		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		self._project = self._pageConfig['project']
		link_asset_shot = self._project['code'] in config_projects.link_asset_shot
		link_asset_seq  = self._project['code'] in config_projects.link_asset_seq

		if self._pageType == 'Shot':
			# Shot page Asset tab
			linked_entity_type = ['Sequence','Shot'][link_asset_shot]
			if link_asset_shot or link_asset_seq:#self._pageConfig['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SHOTPAGE'],
				             {'class': panels.LinkedAssetsTab,
				              'code': TABNAMES['ASSLIST_ON_SHOTPAGE'],
				              'name': 'Assets',
				              'icon': qicons.shotgun.Asset.QIcon,
				              'tip': TABNAMES['ASSLIST_ON_SHOTPAGE'] +linked_entity_type,
				              'args': {'linked_entity_type': linked_entity_type}}])

		elif self._pageType == 'Sequence':
			# Seq page Asset tab
			if link_asset_seq:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': panels.LinkedAssetsTab,
				                                              'code': TABNAMES['ASSLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (seq)',
				                                              'icon': qicons.shotgun.Asset.QIcon,
				                                              'args': {'linked_entity_type': 'Sequence'}}])

			elif link_asset_shot:# self._pageConfig['projectname'] in self.has_asset_shot:
				TABS.append([TABNAMES['ASSLIST_ON_SEQPAGE'], {'class': panels.SeqTab_Linked_Assets,
				                                              'code': TABNAMES['ASSSHOTLIST_ON_SEQPAGE'],
				                                              'name': 'Assets (shot)',
				                                              'icon': qicons.shotgun.Asset.QIcon}])

		elif self._pageType == 'Asset':
##			import qshot.apps.published.published_tab as tab
##			TABS.append(['qload', {'class': tab.ProjectFilesTab,
##		                           'code': 'qload',
##		                           'name': 'QLoad',
##		                           'icon': qicons.qshot.load4.QIcon}])

			# Asset page Seq/Shot tabs 'Sequences'
			if link_asset_seq:#self._pageConfig['projectname'] in self.has_asset_shot:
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
		import qshot.gui.explorer.explorer_tab as explorer_tab
		self.daddy.addLazyTab(explorer_tab.ExploreTab,
		                      TABNAMES['explore'], 'File Browser',
		                      ima.icon('browse_tab'))

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self._pageType==_GALLERY]
		self.daddy.addLazyTab(panels.AssetfileTab, TABNAMES['gallery'], title,
				              qicons.icons.gallery_grey.getQIcon(),
				              link_type=self._pageType)

	def _addGalleryTab2(self):
		label = ['Gallery',' Related Images2'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.AssetfileTab2,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES['gallery'],
		                      label = label+'2',
		                      icon = qicons.icons.gallery_grey.QIcon,
		                      trf_tabConfig = {'link_type': self._pageType})

	def _addGalleryTab3(self):
		label = ['Gallery3',' Related Images3'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.AssetfileTab2,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES['gallery'],
		                      label = label+'3',
		                      icon = qicons.icons.gallery_grey.QIcon,
		                      trf_tabConfig = {'link_type': self._pageType})

	def _addGalleryTab4(self):
		label = ['Gallery4',' Related Images4'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.AssetfileTab2,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES['gallery'],
		                      label = label+'4',
		                      icon = qicons.icons.gallery_grey.QIcon,
		                      trf_tabConfig = {'link_type': self._pageType})

	def _addGalleryTab5(self):
		label = ['Gallery5',' Related Images5'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.AssetfileTab2,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES['gallery'],
		                      label = label+'5',
		                      icon = qicons.icons.gallery_grey.QIcon,
		                      trf_tabConfig = {'link_type': self._pageType})

	def _addLinkedShotsTab(self):
		self.daddy.addLazyTab(panels.LinkedShotsTab, 'Shot',
				              'Shots', qicons.shotgun.Shot.getQIcon())

	def _addShotCardstab(self):
		from qshot.sm.shotcards.shotcard_widget import ShotCardWidget
		self.daddy.addLazyTab(ShotCardWidget, TABNAMES['shotcards'],
				              'ShotCards', qicons.view.shotcard_form.getQIcon())

	def _addLinkedVersionsTab(self):
		self.daddy.addLazyTab(panels.LinkedVersionsTab, TABNAMES['version'],
				              'Versions', qicons.shotgun.Version.getQIcon())

	def _addLinkedTasksTab(self):
		self.daddy.addLazyTab(panels.LinkedTasksTab, 'Task',
				              ['Tasks','Related Tasks'][self._pageType in (_GALLERY, 'Task')],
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
		if self._pageType == 'Config':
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
		#self.tabs['bottom']['Movie']  = self.movieTab
		self.daddy.addLazyTab(movie_widgets.MoviePanel, 'Movie', 'Movie',
				              qicons.filetypes.mov.getQIcon())

	def addRightTabs(self):
		TABS = self.tabs['bottom']
		pageConfig = self._pageConfig
		if self._pageType == 'Project':
			self.tabs['bottom'].append(['Project Details', self._addProjectDetailsTab])

		if self._pageType == 'Candidate':
			self.tabs['bottom'].append(['Candidate', self._addCandidateTab])

		if self._pageType == 'Qube':
			self.tabs['bottom'].append(['Kuk', self._addQubeTab])

		if pageConfig.get('has_notes'):
			self.tabs['bottom'].append(['Note', self._addNoteTab])

		if self._pageType in ('Shot', 'Asset', 'Task'):
			self.tabs['bottom'].append(['Info', self._addMovieTab])

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				self.tabs['bottom'].append([name, tabCallable])

		if self._pageType=='PublishFile':
			self.tabs['bottom'].append(['PublishEvent', self._addPublishEventTab])

	def _addPublishEventTab(self):
		import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
		self.daddy.addLazyTab(tabs.PublishEventTab,
	                          'PublishEvent', 'Publish/Save',
	                          qicons.actions.save_grey.getQIcon())

	def _addProjectDetailsTab(self):
		import qshot.entities.self._project.page.project_details as project_details
		self.daddy.addLazyTab(project_details.ProjectDetails,
	                          'Fuxk UO', 'Shickamaboing',
	                          qicons.actions.edit_document.getQIcon())

	def _addCandidateTab(self):
		import qshot.entities.candidate.form.candidate_form as form
		self.daddy.addLazyTab(form.Form, 'Candidate', 'Details',
		                      qicons.shotgun.User.getQIcon())



""" 2.6.7 render/seqtask tab

	# Sequence > SmCuts
	if page_type == 'Shot' and projectname in \
	   ('elias','knutsen','olsenbanden_2016', 'odd', 'rulletrappen',
		'olsenbanden_2017','kongsberg_protector','kutoppen'): # dbconfig
		## or self._pageConfig['projectname'] == 'odd': what the...?
		# todo 2015-03-06 make sure tecchnique is included in project dict
		import qshot.entities.render.page.render_page as page
		self.tabs['Render'] = page.RenderTab(self, self._pageConfig)
		ADD_TAB(self.tabs['Render'],
				qicons2.logos.qube_artistview.getQIcon(), 'Render')
	elif page_type == 'Sequence':
		self.tabs['Task'] =  LinkedTasksTab(self, self._pageConfig)
		ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Shot Tasks')

"""
