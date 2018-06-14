from qshot import constants as c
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
		self.tabs = {'bottom': [], 'right': []} # FIXME: make this a class with arg validation

	def addBottomTabs(self):
		TABS = self.tabs['bottom']
		pageType = self._pageType

		# FileBrowser
		if pageType in ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
				        'Movie', 'Version'):
			self.addExplorerTab(TABS)

		if pageType == 'Asset':
			self.addQload()

		if pageType in ('Asset','Sequence','Shot'):
			self._addLinkedAssetSeqShot()

		if pageType=='Sequence':
			TABS.append([TABNAMES.shotsLinkedToSeq,
			             {'class': panels.LinkedShotsTab,
			              'trf_pageType': 'Shot', 'code': TABNAMES.shotsLinkedToSeq,
			              'title': 'Shots', 'icon': qicons.shotgun.Shot.QIcon}])

		# Version
		if pageType in ('Shot', 'Task', 'Take', 'Movie'):
			TABS.append([TABNAMES.version, self._addLinkedVersionsTab])

		# Gallery
		if pageType in ('Project', 'Asset', 'Sequence', 'Task', 'Shot', _GALLERY)\
		   and not (pageType=='Shot' and self._stopMotion):
			TABS.append([TABNAMES.gallery, self._addGalleryTab])

		# LinkedTasks
		if pageType in ('Asset','Shot', 'Take', 'Version', 'Movie', _GALLERY, 'Task'):
			TABS.append([TABNAMES.task, self._addLinkedTasksTab])

		# ShotCards
		if pageType == 'Shot':
			if self._stopMotion or self._project['code']=='knerten4': # dbconfig
				TABS.append([TABNAMES.take,
					         {'class': panels.LinkedTakesTab,
					          'trf_pageType': 'Take', 'code': TABNAMES.take,
					          'title': 'Takes', 'icon': qicons.shotgun.Shot.QIcon}])

			TABS.append([TABNAMES.take,
		                 {'class': 'qshot.entities.render.page.render_page.RenderTab',
		                  'trf_pageType': 'Render', 'code': TABNAMES.render,
		                  'title': 'Render', 'icon': qicons.logos.qube_artistview.QIcon}])

##			if self._stopMotion:
##				TABS.append([TABNAMES.shotcards,
##					         {'class': 'qshot.sm.shotcards.shotcard_widget.ShotCardWidget',
##					          'trf_pageType': 'ShotCards', 'code': TABNAMES.shotcards,
##					          'title': 'ShotCards', 'icon': qicons.view.shotcard_form.QIcon}])

		# Sequence > SmCuts
		if pageType == 'Sequence':
			#self.tabs['Task'] =  LinkedTasksTab(self, self._pageConfig)
			#ADD_TAB(self.tabs['Task'], qicons2.shotgun.Task.getQIcon(), 'Shot Tasks')

			if self._stopMotion:
				TABS.append([TABNAMES.smcuts,
					         {'class': 'qshot.entities.smcuts.page.smcuts_tab.SmCutsTab',
					          'trf_pageType': 'SmCuts', 'code': TABNAMES.smcuts,
					          'title': 'DragonFrame',
				              'icon': qicons.shotgun.dragon_scenefolder_16.QIcon}])


	def addExplorerTab(self, TABS):
		##	if page_type=='Render':
		##		import qshot.entities.render.page.render_explorer_panel as ex
		##		self.tabs['Explore'] = ex.RenderExplorerPanel(self, self.config_page)
		##	else:
		##	self.tabs['Explore'] = ExploreTab(self, self.config_page)#, app_id, config_global)
		TABS.append([TABNAMES.explore,
	                 {'class': 'qshot.gui.explorer.explorer_tab.ExploreTab',
	                  'trf_pageType': TABNAMES.explore,
		              'code': TABNAMES.explore,
	                  'title': 'File Browser',
		              'icon': ima.icon('browse_tab')}])

	def addQload(self):
		self.tabs['bottom'].append(['qload',
		                            {'class': qshot.gui.pages.tabs.tabpanels.QloadTab,
		                             'trf_pageType': 'QLoad',
		                             'code': TABNAMES.explore,
		                             'title': 'QLoad',
		                             'icon': qicons.qshot.load4_grey.QIcon}])


	def _addLinkedAssetSeqShot(self):
		TABS = self.tabs['bottom']
		def tooltip(tab, tip):
			if 'qshot-dev' in __file__:
				tab.setToolTip(tip)
		self._project = self._pageConfig['project']
		link_asset_shot = self._project['code'] in config_projects.link_asset_shot
		link_asset_seq  = self._project['code'] in config_projects.link_asset_seq
		config_projects.link_asset_seq

		if self._pageType == 'Shot':
			# Shot page Asset tab
			linked_entity_type = ['Sequence','Shot'][link_asset_shot]
			if link_asset_shot or link_asset_seq:#self._pageConfig['projectname'] in self.has_asset_shot:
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

			if link_asset_shot:
				TABS.append([TABNAMES.shotList_on_AssPage,
					         {'class': panels.ShotList_on_AssPage,
					          'trf_pageType': 'Shot',
					          'code': TABNAMES.shotList_on_AssPage,
					          'title': 'Shots',
					          'trf_hello': 'FADsa;D',
					          'icon': qicons.shotgun.Shot.QIcon}])

	def _addGalleryTab(self):
		label = ['Gallery',' Related Images2'][self._pageType==_GALLERY]
		self.daddy.addLazyTab(class_ = panels.GalleryPanel,
		                      trf_pageType = 'AssetFile',
		                      tabname = TABNAMES.gallery,
		                      label = label+'2',
		                      icon = 'icons.gallery_grey',
		                      trf_tabConfig = {'link_type': self._pageType})

	def _addLinkedVersionsTab(self):
		self.daddy.addLazyTab(panels.LinkedVersionsTab, TABNAMES.version,
		                      'Versions', qicons.shotgun.Version.QIcon,
		                      trf_pageType='Version')

	def _addLinkedTasksTab(self):
		self.daddy.addLazyTab(panels.LinkedTasksTab, tabname=TABNAMES.task, trf_pageType='Task',
		                      label = ['Tasks','Related Tasks'][self._pageType in (_GALLERY, 'Task')],
		                      icon = 'shotgun.Task',
		                      trf_initialView = 'initialView',
		                      trf_sortBy='SORT_FIELD')

	def _addLinkedTakesTab(self):
		self.daddy.addLazyTab(panels.LinkedTakesTab, TABNAMES.take, 'Takes',
				              qicons.qshot.take.getQIcon())

	# SidebarRight tabs
	def _addNoteTab(self):
		self.daddy.addLazyTab(class_ = panels.NoteTab,
		                      trf_pageType = 'Note',
		                      tabname = TABNAMES.notes,
		                      label = 'Notes',
		                      icon = 'qshot.Note')

#One has to jump between the Workers, Running Instances and Jobs tabs all the time - as all contain important info

	# SidebarRight tabs
	def _addQubeTab(self):
		import qshot.entities.qube.page.qube_frames_tab as qubetab
		tabs = self.tabs['bottom']
		tabs.append(['QubeFramesTab',
		             {'class': qubetab.QubeFramesTab,
		              'trf_pageType': 'QubeFramesTab',
		              'code': 'QubeFramesTab',
		              'title': 'Work/Frames',
		              'icon': 'qicons.apps.qube_grey'}])
##
##		tabs.append(['QubeFramesTab',
##                     {'class': qubetab.ZabbixTab,
##                      'trf_pageType': 'Zabbix',
##                      'code': 'Zabbix',
##                      'title': 'Zabbix',
##                      'icon': 'qicons.apps.qube_grey'}])


	def _addWhateverTab(self):
		pass

	def addRightTabs(self):
		TABS = self.tabs['bottom']
		pageConfig = self._pageConfig
		if self._pageType == 'Project':
			TABS.append(['Project Details', self._addProjectDetailsTab])

		if self._pageType == 'Render':
			def lazyLoadJobInfoPanel(*x, **xx):
				from qshot.entities.render.page.jobinfo_panel import JobInfoPanel
				return JobInfoPanel(*x, **xx)
			lazyLoadJobInfoPanel._tabRefactor = True
			TABS.append(['jobinfo',
				         {'class': lazyLoadJobInfoPanel,
				          'trf_pageType': 'jobinfo',
				          'code': 'render',
				          'title': 'Job Info',
				          'icon': 'qicons.logos.qube_artistview'}])

		if self._pageType == 'Candidate':
			TABS.append(['Candidate', self._addCandidateTab])

		if self._pageType == 'Qube':
			TABS.append(['Kuk', self._addQubeTab])

		if pageConfig.get(c.HAS_NOTES):
			TABS.append(['Note', self._addNoteTab])

			from _qshot_bootstrap import _IS_NUKE
		if self._pageType in ('Shot', 'Asset', 'Task') and not _IS_NUKE:
			self._addInfoTab()

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				TABS.append([name, tabCallable])

		if self._pageType == 'Config':
			import qshot.entities.config.page.config_page as page
			TABS.append(['Edit',
				         {'class': page.EditTab,
				          'trf_pageType': 'ConfigEdit',
				          'code': 'edit',
				          'title': 'ConfigEdit',
				          'icon': 'qicons.actions.edit_document'}])

	def _addInfoTab(self):
		def lazyLoadMoviePanel(*x, **xx):
			from qshot.entities.movie.page.movie_widgets import MoviePanel
			return MoviePanel(*x, **xx)

		cnf = {'class': lazyLoadMoviePanel,
	           'trf_pageType': 'Info',
	           'code': TABNAMES.movie,
	           'title': 'Info',
	           'icon': 'qicons.filetypes.mov'}
		self.tabs['bottom'].append(['Info', cnf])

	def _addPublishEventTab(self):
		cnf =  {'class': 'qshot.apps.published.projectfile.projectfile_entity_tabs.PublishEventTab',
		        'trf_pageType': 'PublishEvent',
		        'code': 'PublishEvent',
		        'title': 'Snapshots',
		        'icon': 'actions.save_grey'}
		self.tabs['bottom'].append(['PublishEvent', cnf])

	def _addProjectDetailsTab(self):
		import qshot.entities.project.page.project_details as project_details
		self.daddy.addLazyTab(project_details.ProjectDetails,
	                          'Fuxk UO', 'Shickamaboing',
	                          qicons.actions.edit_document.getQIcon())

	def _addCandidateTab(self):
		import qshot.entities.candidate.form.candidate_form as form
		cnf =  {'class': form.Form,
		        'trf_pageType': 'Candidate',
		        'code': 'candidate',
		        'name': 'Candidate',
		        'icon': 'shotgun.User'}
		self.tabs['bottom'].append(['Candidate', cnf])
		#self.daddy.addLazyTab(form.Form, TABNAMES.candidate, 'Details',
		#                      qicons.shotgun.User.getQIcon())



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
