class LazyWidget(__LazyWidgetBase):

	def showEvent(self, event):
		self._log.debug('')
		if not self._built and self.height() > 100: # and parent stackedlayaout lalala
			self.build()
		# PySide keeps doing this silly thing:
		# TypeError: 'PySide.QtGui.QWidget.showEvent' called with wrong argument types:
		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QResizeEvent)
		# 	Supported signatures:
		# 	PySide.QtGui.QWidget.showEvent(PySide.QtGui.QShowEvent)
		# Probably doesnt matter
		try:
			super(LazyWidget, self).showEvent(event)
		except TypeError as err:
			warnings.warn(repr(err))
			self._log.debug(repr(err))

class EntityTabWidget(__EntityTabWidgetBase):
	def __init__(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
	             tabConfig=None, side='bottom', **kwargs):

		"""
		if cnf:
			def lazyWidgetBuild(*x, **xx):
				print 'Lazy man', x, xx
			def factory(name, title):
				print 'factory:',name, title
				return LazyWidget(self, lazyWidgetBuild)
			self.restoreState(cnf, factory)
		"""

##	def focusInEvent(self):
##		tab = self.visibleTabs()
##		if hasattr(tab, 'content'):
##			tab.content.setFocus()
##		else:
##			tab.setFocus()

	def load(self, data, projectname='', seqname='', what='', caller=''):

		if not data:# or len(data)!=1:
			self.setDisabled(True)
			self.__log.debug('no data; abort entity_tabs.load')
##			self.debugLabelHack.setText('')
			return

		try:
			self.debugLabelHack.setText('{what}: {code} ({id}) - {num} items'\
			                            .format(what=visible_tab.objectName(),
			                                    code=data[0]['code'],
			                                    id=data[0]['id'],
			                                    count=len(data)))
		except:
			self.debugLabelHack.setText('FuckFail')


class EntityTab(qshot.qt.widgets.stateful.StatefulSplitter):
	def setFocus(self):
		self

	def focusInEvent(self):
			self.content.setFocus()
		else:
			self.setFocus()

	def build(self):
		self._log.debug('')
		tm = time.time()

		import qshot.gui.pages.entity_page as entity_page
		if page_module.Page._refactor_page_constructor:
			# Refactor Page.__init__ @934034
			XXX = dict(
			    project     = selfparent_page_config['project'],
			    projectname = parent_page_config['projectname'],
			    #app_id      = parent_page_config['app_id'],
			    config_global = parent_page_config['config_global'],
			    initialView = initialView,
			    widget_name = self._WIDGETNAMEX + '/subtab_page',
			    config_page = config_page,
			    is_subtab = True,

			)

			config_page = {
		    'has_sidebar': False,
		    'has_details': False,
		    'has_subtabs': False,
		    'has_notes': False,
		    'main_area_tabs': False,
		    'gridConfig': gridConfig
		}


class TabConfig(object):
	def addBottomTabs(self):

		# Project > Users/FileSizes
		if pageType == 'Project':
			# try:
			# 	TABS['User'] =  ProjectUsersTab(self, **self.config_page)
			# 	ADD_TAB(TABS['User'], "Users")
			# except:
			# 	print 'PROJECT USERS NADA'
			self.addLazyTab(ProjectFileSizes, 'filesizes', 'File Sizes',  None)

		# =====================================================================
		# RIGHT SIDEBAR

		pageConfig = self.config_page = daddy.config_page
		self.pageType = daddy.parentPageType

		if pageConfig['page_type'] == 'Project':
			TABS.append(['Project Details', self._addProjectDetailsTab])

		if pageConfig['page_type'] == 'Qube':
			TABS.append(['Kuk', self._addQubeTab])

		if pageConfig.get('has_notes'):
			TABS.append(['Note', self._addNoteTab])

		if pageConfig.get('has_notes'):
			TABS.append(['Note', self._addNoteTab])

		if (pageConfig['page_type']=='Shot' and
		    pageConfig.projectname in ('solan2', 'solan3', 'hakkebakke')):
			TABS.append(['QTake', self._addQTakeTab])

##class QTakeTab(PagePanel):
##	_widget_namex = 'Qtake'
##	def __init__(self, parent, APPX, config_page):
##		#self.__debug('')
##		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/QTakeTab'
##		super(QTakeTab, self).__init__(parent, APPX, 'Shot', config_page)
##
##	def build(self):
##		import qshot.ui.take_panel_ui as take
##		self.content = QtGui.QScrollArea(self)
##		ui = take.Ui_ScrollArea()
##		ui.setupUi(self.content)


		##	if qshot.LoggedInUser.name.lower() in ('jo','angel','hugo','carl'):
		##		import qshot.gui.pages.entity_page_SCRATCH as SCRATCH
		##		SCRATCH.addDragonframeTab(self, TABS)

		if pageConfig.get('side_tabs'):
			for name, tabCallable in pageConfig['side_tabs']:
				TABS.append([name, tabCallable])

		##TABS.append(['AnalSverd', self._addWhateverTab])
		if self.pageType=='PublishFile':
			# I know - how to actually add tabs is pretty confusing and done in several ways
			TABS.append(['PublishEvent', self._addPublishEventTab])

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




class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'
	def load(self, entities):
		self.__debug('Load takes')
		# some kind of bug here, not always reproducible
		# seems after take is created, we may be passed the first row in shotlist,
		# not the actual one
		passed_id = entities[0]['id']
		parentPageSelection = self.HACKSHIT_EntityTabWidget.HACK_SHIT_daddy_Page.get_selected_entities()
		if parentPageSelection[0]['id'] != entities[0]['id']:
			entities = parentPageSelection
			raise Exception('Take tab AFTER CREATED mismatch')

		# stupid deprecated knerten hack>
		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['cut_in', 'smaller_or_equal', entities[0]['cut_in']],
		##		                ['cut_out', 'larger_or_equal', entities[0]['cut_out']],
		##		                ['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##else:
		# stupid bug: reload signal passed directly to grid, not through this tab
		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]],
	                    #['project_id','is', self.parent_page_config['project']['id']],
	                    ['status','is_not', 'planned']]
		print 'take fancyfilters #9e494', fancyfilters
		self.content.pageGrid.LOADER.load17(fancyfilters)

		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                 ['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##else:
		##	# stupid bug: reload signal passed directly to grid, not through this tab
		##	fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]],
		##		            #['project_id','is', self.parent_page_config['project']['id']],
		##		            ['status','is_not', 'planned']]
		####	if hasattr(self.content.toolBar, 'subtabLabel'):
		####		self.content.toolBar.subtabLabel.setText(
		####			','.join([x['code'] for x in data])[:100])
		##self.content.pageGrid.load(fancyfilters, LOAD_ID=LOAD_ID)

class __ProjectUsersTab(_base):
	_widget_namex = 'ProjectUsers'
##	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
##
##	def __init__(self, parent, page_type, projectname, app_id, config_global):
##		tm = time.time()
##		super(ProjectUsersTab, self).__init__(parent)
##
##		kwargs = {'projectname': projectname,
##				  'app_id': app_id,
##				  'config_global': config_global}
##
##		from qshot.entities.user.page.user_page import Page
##
##		# build the BASIC version of the user page. This is so hacky that it hurts
##		self.content = ProjectUserTabGui(self, **kwargs)
##		self.content.build(subtabNameHack=True)
##
##		layout = QtGui.QVBoxLayout(self)
##		self.setLayout(layout)
##		layout.setMargin(0)
##		layout.addWidget(self.content.widget)
##		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)
##
##	def load(self, project_id):
##		import qshot.sql.model as m
##		# linked='users'
##		query = m.Project.query().filter(m.Project.id==project_id)
##		query = query.options(m.sq.orm.joinedload('users'))
##		entity = query.one()
##		linked_entities = entity.users
##		linked_entities = [e.extract() \
##				           for e in sorted(linked_entities, key=lambda x: x.firstname)]
##		self.content.pageGrid.LOADER.fillGrid(linked_entities, caller='ProjectUsersTab.load')
##		self._setDebugLabelText(entities)
##
##	def clear(self):
##		self.content.pageGrid.clear()

##import qshot.entities.user.page.user_page
##class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
##	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
##	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True





_base = QtGui.QWidget
if _SPLITTABWIDGET:
	_base = _TabWidget

class ProjectFileSizes(_base):
	_widget_namex = 'ProjectFileSizes'
	_WIDGETNAMEX = 'ProjectFileSizes'
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, parent, config_page):
		tm = time.time()
		super(ProjectFileSizes, self).__init__(parent)
		from qshot.qt.QtWebKit import QWebView
		self.webView = QWebView()
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self.webView)
		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)

	def clear(self):
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

	def load(self, project):
		report = project['report']
		if os.getenv('USERDOMAIN', '')=='knut' and report:
			report = report.replace('R:/qshot/foldersizes_reports', 'S:/foldersizes_reports')
		if report:
			self.webView.setUrl(QtCore.QUrl('file:///'+report+'/report_qshot.html'))
		else:
			self.clear()



def demo():
	mainWidget = QtGui.QWidget(None)
	layout = QtGui.QVBoxLayout(mainWidget)
	tabWidget = EntityTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
	tabWidget._WIDGETNAMEX = 'boing'
	layout.addWidget(tabWidget)

	#(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
	#             tabConfig=None, **kwargs):
	tabWidget.setContentsMargins(5,5,5,5)
	if not _SPLITTABWIDGET:
		tabBar = tabWidget.tabBar()
		tabBar.setExpanding(True)

	qwidget = QtGui.QWidget
	if _SPLITTABWIDGET:
		qwidget = _TabWidget
	#widget.setDocumentMode(True)
	for x in ('a','b','c','d','e'):
		tab = qwidget(tabWidget)
		tabWidget.addTab(tab, x)

	ARGS = {'name': 'shotcard',
		    'projectname': '',
		    'project': {},
		    'app_id':('qshit','xxx'),
		    'config_global': {}}

	args = ARGS.copy(); args['name'] = 'explore'
	tab = ExploreTab(tabWidget, args)
	tabWidget.addTab(tab, 'Explore')

	args = ARGS.copy(); args['name'] = 'shotcard'
	tab = ShotCardTab(tabWidget, args)
	tabWidget.addTab(tab, 'ShotCards')

	return mainWidget

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	from qshot.qt.darkscheme import applyScheme
	mainWidget = demo()
	applyScheme(mainWidget)
	mainWidget.show()
	mainWidget.move(100,100)
	qapp.exec_()
