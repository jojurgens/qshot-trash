import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.projects as config_projects
import qshot.lib.spyder.icon_manager as ima

from  circlejerk import *
from circlejerk import _GALLERY
import tabpanels as panels

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


class TabConfig(object):
	def __init__(self, daddy):
		self.daddy = daddy
		from tabwidget import EntityTabWidget
		isinstance(daddy, EntityTabWidget)
		self.config_page = self.daddy.config_page
		self.tabs = {
		    'bottom': [],
		    'right': [],
		    'center': [],
		    'left': []

		}
		self.pageType = daddy.parentPageType
		self.project = self.config_page['project']
		self.stopMotion = self.project.get('technique')=='Stop Motion'

	def addBottomTabs(self):
		TABS = self.tabs['bottom']
		pageType = self.pageType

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
		   and not (pageType=='Shot' and self.stopMotion):
			TABS.append([TABNAMES['gallery'], self._addGalleryTab])

		# FileStructure
		if pageType == 'Asset'\
		   and CONFIG.debug2.filestructure_shit:
			TABS.append([TABNAMES['filestructure'], self._addProjectFiles])

		# LinkedTasks
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', _GALLERY, 'Task'):
			TABS.append([TABNAMES['task'], self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot' and self.stopMotion:
			TABS.append([TABNAMES['task'], self._addShotCardstab])

		# Sequence > SmCuts
		if pageType == 'Sequence' and self.stopMotion:
			TABS.append([TABNAMES['smcuts'], self._addSmCutsTab])

		if pageType == 'Shot' and (self.stopMotion or self.project['code']=='knerten4'): # dbconfig
			TABS.append([TABNAMES['take'], self._addLinkedTakesTab])


	def _addLinkedAssetSeqShot(self):
		TABS = self.tabs['bottom']
		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		self.project = self.config_page['project']
		link_asset_shot = self.project['code'] in config_projects.link_asset_shot
		link_asset_seq  = self.project['code'] in config_projects.link_asset_seq

		if self.pageType == 'Shot':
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

		elif self.pageType == 'Sequence':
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

		elif self.pageType == 'Asset':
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
		import qshot.gui.explorer.explorer_tab as explorer_tab
		self.daddy.addLazyTab(explorer_tab.ExploreTab,
		                      TABNAMES['explore'], 'File Browser',
		                      ima.icon('browse_tab'))

	def _addGalleryTab(self):
		title = ['Gallery',' Related Images '][self.pageType==_GALLERY]
		self.daddy.addLazyTab(panels.AssetfileTab, TABNAMES['gallery'], title,
				              qicons.icons.gallery_grey.getQIcon(),
				              link_type=self.pageType)

	def _addProjectFiles(self):
		# todo 2015-03-06 make sure tecchnique is included in self.project dict
		import qshot.entities.filestructure.page.filestructure_tab as tab
		self.daddy.addLazyTab(tab.SmCutsTab, TABNAMES['filestructure'],
		                      'Folder Structure',
				              qicons.filetypes.folders.filestructure.getQIcon())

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
				              ['Tasks','Related Tasks'][self.pageType in (_GALLERY, 'Task')],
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
		#self.tabs['bottom']['Movie']  = self.movieTab
		self.daddy.addLazyTab(movie_widgets.MoviePanel, 'Movie', 'Movie',
				              qicons.filetypes.mov.getQIcon())

	def addRightTabs(self):
		TABS = self.tabs['bottom']
		pageConfig = self.config_page
		if pageConfig['page_type'] == 'Project':
			self.tabs['bottom'].append(['Project Details', self._addProjectDetailsTab])

		if self.pageType == 'Candidate':
			self.tabs['bottom'].append(['Candidate', self._addCandidateTab])

		if pageConfig['page_type'] == 'Qube':
			self.tabs['bottom'].append(['Kuk', self._addQubeTab])

		if pageConfig.get('has_notes'):
			self.tabs['bottom'].append(['Note', self._addNoteTab])

		if pageConfig['page_type'] in ('Shot', 'Asset', 'Task'):
			self.tabs['bottom'].append(['Info', self._addMovieTab])

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				self.tabs['bottom'].append([name, tabCallable])

		if self.pageType=='PublishFile':
			self.tabs['bottom'].append(['PublishEvent', self._addPublishEventTab])

	def _addPublishEventTab(self):
		import qshot.apps.published.projectfile.projectfile_entity_tabs as tabs
		self.daddy.addLazyTab(tabs.PublishEventTab,
	                          'PublishEvent', 'Publish/Save',
	                          qicons.actions.save_grey.getQIcon())

	def _addProjectDetailsTab(self):
		import qshot.entities.self.project.page.project_details as project_details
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
		## or self.config_page['projectname'] == 'odd': what the...?
		# todo 2015-03-06 make sure tecchnique is included in project dict
		import qshot.entities.render.page.render_page as page
		self.tabs['Render'] = page.RenderTab(self, self.config_page)
		ADD_TAB(self.tabs['Render'],
				qicons2.logos.qube_artistview.getQIcon(), 'Render')
	elif page_type == 'Sequence':
		self.tabs['Task'] =  LinkedTasksTab(self, self.config_page)
		ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Shot Tasks')

"""