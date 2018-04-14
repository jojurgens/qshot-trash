# -*- coding: utf-8
DOCKWIDGET_SETTINGS_HACK = True
WINDOW_SAVE_GEOMETRY = False

import os, sys, time

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.hooks
from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
from qshot.gui.splashscreen import SPLASH

SPLASH.showMessage('Loading qshot.qgrid')
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
from qshot.config import default_projects

SPLASH.showMessage('qshot.gui.pages.entity_page')
import qshot.gui.pages.entity_page
STUPID_WEBKIT_SHITHACK = False


class PageManager(QtGui.QWidget):
	pages = {
	    'standalone_pages': ('Help', 'Project', 'MyTasks', 'User', 'Note', 'Ticket', 'Candidate'),

	    'Note':{},
	    'Cut':{},
	    'Task':{},
	    'Help': None,
	    'Project': None,
	    'MyTasks': None,
	    'Ticket': None,
	    'User': None,
	    'Candidate': None,

	    'Overview': {},
	    'Asset':{},
	    'Sequence': {},
	    'Scene':{},
	    'Shot':{},
	    'Take':{},
	    'Version':{},
	    'Movie':{},
	    'Render':{},
	    'Playlist': {},
	    'Assetfile':{}}


	_topShitBangs = ['Help', 'Project', 'User', 'Task', 'Note']
	_pageOrder = ['Overview', 'Asset', 'Sequence', 'Shot', 'Take', 'Version',
	              'Assetfile', 'Movie']

	__debug = loggers.make_logger(_LOGNAME)
	__debug2 = loggers.make_logger(_LOGNAME, 2)

	__signal = loggers.register_logger(_LOGNAME+'.signals').warn
	__error = loggers.register_logger(_LOGNAME+'.signals').error

	signal_go_to_project          = QtCore.pyqtSignal(object, bool)
	signal_command                = QtCore.pyqtSignal(str, dict)
	signal_set_window_title       = QtCore.pyqtSignal(str)
	signal_set_url                = QtCore.pyqtSignal(dict)
	signal_set_dirty              = QtCore.pyqtSignal(dict)
	signal_show_message           = QtCore.pyqtSignal(str, str, str)
	signal_show_info_popup        = QtCore.pyqtSignal(str, int)

	set_pagebuttons_checkstate = QtCore.pyqtSignal(str)

	signal_data_loaded                          = QtCore.pyqtSignal(list)
	signal_view_doubleclicked                   = QtCore.pyqtSignal(object, object)
	if CONFIG.EMIT_INDEXES:
		signal_view_selection_changed_INDEXES    = QtCore.pyqtSignal(object, object, list)
		signal_after_view_selection_changed_INDEXES = QtCore.pyqtSignal(object, object, list)
	if CONFIG.EMIT_DATA:
		signal_view_selection_changed_DATA       = QtCore.pyqtSignal(object, object, list)
		signal_after_view_selection_changed_DATA = QtCore.pyqtSignal(object, object, list)
	if CONFIG.EMIT_VIEW:
		signal_view_selection_changed_VIEW       = QtCore.pyqtSignal(object)
		signal_after_view_selection_changed_VIEW = QtCore.pyqtSignal(object)

	def __init__(self, parent, APP):
		super(PageManager, self).__init__(parent)
		self.__debug('')

		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self.APP = APP
		if qshot.MEGA:
			self._app_id = APP.app_id
			self.config_global = APP.global_config
		else:
			assert not APP
			self._app_id = parent.parent()._app_id
			self.config_global = parent.parent().config_global
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self.DICT = self.__dict__
		self.history = []
		self.history_current = -1

		self.stackedLayout = QtGui.QStackedLayout(self)
		self.emptyWidget = QtGui.QWidget(self)
		self.emptyWidget.page_type = 'emptyWidget'
		self.emptyWidget.projectname = 'hacky schmacky'
		self.stackedLayout.addWidget(self.emptyWidget)
		butt = QtGui.QPushButton

		# backwards compatible hackiness
		self.gui = self
		self.centralwidget = self
		self.widget = self

	# linkbar
	def add_page(self, project, etype, build=True, select_initial_entity=None):
		self.__debug('')
		if isinstance(project, basestring):
			raise TypeError('project')
		self.__debug('')
		self.stackedLayout.setCurrentWidget(self.emptyWidget)

		# single pages (top bar, not project specific)
		if etype in self.pages['standalone_pages']:
			page = self.pages[etype] = self.add_entity_page(etype, default_projects['NO_PROJECT'])
		else:
			if etype=='emptyWidget':
				return
			if project['code'] in self.pages[etype]:
				raise Exception('page already added')

			page = self.pages[etype][project['code']] =\
			    self.add_entity_page(etype, project=project,
			                         select_initial_entity=select_initial_entity)

		if STUPID_WEBKIT_SHITHACK and etype=='MyTasks' and not page.isSubTab():
			tabWidget = QtGui.QTabWidget(self.widget)
			tabWidget.setTabPosition(QtGui.QTabWidget.West)
			tabWidget.addTab(page.widget, 'Task List')

			from qshot.qt import QtWebKit
			self.taskWebWidget =  QtWebKit.QWebView(tabWidget)
			#self.taskWebWidget.setUrl(
			#    QtCore.QUrl('http://examples.sencha.com/extjs/6.0.2/examples/kitchensink/'))
			self.taskWebWidget.setUrl(QtCore.QUrl('http://10.1.1.70:1234'))
			tabWidget.addTab(self.taskWebWidget, 'Pivot Table')

			self.stackedLayout.addWidget(tabWidget)
			self._TASK_TABWIDGET_HACK = tabWidget

		else:
			try:
				self.stackedLayout.addWidget(page.widget)
			except:
				self.stackedLayout.addWidget(page)

		if etype=='Help':
			return page

		self._connect_slots(page)
		return page

	def _connect_slots(self, page):
		self.__debug('')
		QSHOT3 = page._QSHOT3
		EMIT = self.emit_signal
		page.widget.signal_command.connect(
	        lambda *x: EMIT('signal_command',
		                    self.signal_command, *x))

		# todo: maybe bump this up to mainwindow
		page.widget.signal_go_to_project.connect(
	        lambda *x: EMIT('signal_go_to_project',
		                    self.signal_go_to_project, *x))
		# old style
		w = page.widget

		if CONFIG.EMIT_INDEXES:
			w.signal_view_selection_changed_INDEXES.connect(
			    lambda *x:self.signal_view_selection_changed_INDEXES.emit(*x))
			w.signal_after_view_selection_changed_INDEXES.connect(
			    lambda *x:self.signal_after_view_selection_changed_INDEXES.emit(*x))

		if CONFIG.EMIT_DATA:
			if QSHOT3: # qshot3 hackiness
				#signal shit has changed, fix later
				def qs3_afterGridSelectionChanged(*x):
					x
				w.signal_afterGridSelectionChanged.connect(qs3_afterGridSelectionChanged)
				#	lambda *x:self.signal_after_view_selection_changed_DATA.emit(*x))
				pass
			else:
				if hasattr(w, 'signal_view_selection_changed_DATA'):
					w.signal_view_selection_changed_DATA.connect(
						lambda *x:self.signal_view_selection_changed_DATA.emit(*x))
					w.signal_after_view_selection_changed_DATA.connect(
						lambda *x:self.signal_after_view_selection_changed_DATA.emit(*x))

		if CONFIG.EMIT_VIEW:
			w.signal_view_selection_changed_VIEW.connect(
			    lambda *x:self.signal_view_selection_changed_VIEW.emit(*x))
			w.signal_after_view_selection_changed_VIEW.connect(
			    lambda *x:self.signal_after_view_selection_changed_VIEW.emit(*x))


		if not QSHOT3: # qshot3 hackiness
			w.signal_data_loaded.connect(
				lambda *x: EMIT('signal_data_loaded',
				                self.signal_data_loaded, *x))
			w.signal_view_doubleclicked.connect(
			    lambda *x: EMIT('signal_view_doubleclicked',
			                    self.signal_view_doubleclicked, *x))

		# todo: get rid of signal_set_window_title
		page.widget.signal_set_window_title.connect(
	        lambda *x: EMIT('signal_set_window_title',
		                    self.signal_set_window_title, *x))

		page.widget.signal_set_url.connect(
		    lambda *x: EMIT('signal_set_url', self.signal_set_url, *x))

		def emit_set_dirty(*x):
			self.signal_set_dirty.emit(*x)
		page.widget.signal_set_dirty.connect(emit_set_dirty)

		if not QSHOT3: # qshot3 hackiness
			# qshot3 hackiness - these signals only exist in Qshot 2
			page.widget.signal_show_message.connect(
	        lambda *x: EMIT('signal_show_message',
			                self.signal_show_message, *x))

			page.widget.signal_show_info_popup.connect(
				lambda *x: EMIT('signal_show_info_popup', self.signal_show_info_popup, *x))


	def emit_signal(self, name, signal, *args):
		try:
			self.__signal(u'emit %s(*%s)' % (name, str(args)[:200]))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)
		self.__signal(u'emit %s done' % name)


	def _get_module(self, entity_type, projectname):
		import qshot
		return qshot._get_page_module(entity_type, projectname, 'page')


	def add_entity_page(self, entity_type, project=None, **kwargs):
		self.__debug(entity_type)
		#if entity_type == 'Cut':
		#	entity_type = 'Shot'
		if isinstance(project, basestring):
			raise TypeError('project')
		if entity_type=='Help':
			import qshot.gui.misc
			page = qshot.gui.misc.HelpPage(self)
			self.pages['Help'] = page
			return page

		if entity_type=='Overview':
			import qshot.entities.project.page.overview as module
		else:
			module = self._get_module(entity_type, project['code'])

		# default_args
		args = {
		    'app_id': self._app_id,
		    'project': project,
		    'projectname': project['code'],
		    'config_global': self.config_global}
		args.update(kwargs)

		if entity_type=='Assetfile' and os.path.exists(r'c:\qvisten_pipeline\qshot_testing\qshot_3_compat'):
			self.APP._init_qshot3_app()
			page = self.APP.qs3.add_page(self.gui.centralwidget, 'Assetfile', project)
		else:
			SPLASH.showMessage('Building %s page' % entity_type, True)
			page = module.Page(self.gui.centralwidget, **args)
			self.__debug('add_entity_page done')
		return page

	def set_page(self, project, page_type, after_switch_args=None,
	             add_to_history=True, clear=False, processEvents=None,
	             select_initial_entity=None):
		self.__debug('')

		if isinstance(project, basestring):
			raise TypeError('project')

		project = qshot.hooks.before_set_project(project)

		if page_type=='Take' \
		   and not (project['technique'] == 'Stop Motion'
		            or project['code'] == 'knerten4'):
			# Just set type to Shot if we're switching from a sm to a 3d project
			page_type = 'Shot'

		if page_type=='Movie' and qshot.LOCATION=='animando':
			# Just set type to Shot if we're switching from a sm to a 3d project
			page_type = 'Shot'
		self.__debug('')

		if add_to_history:
			# this may have some issues with double entries, but i dont remember how it works
			if self.history_current != -1:
				self.history = self.history[:self.history_current+1]
				self.history_current = -1
			if not self.history or self.history[-1] != (project, page_type):
				self.history.append((project, page_type))

		previous_page = self.current_page()
		standalone_pages = self.pages['standalone_pages']

		def _pageAlreadySelected():
			# dont try to load page if it is already selected
			if previous_page:
				if previous_page.page_type=='Task' \
				   and page_type=='MyTasks':# blahhrgggh - probably redundant
					return True
				if previous_page.page_type in standalone_pages \
				   and previous_page.page_type == page_type:
					return True
				elif page_type not in standalone_pages\
				     and previous_page.page_type == page_type\
				     and previous_page.projectname == project['code']:
						return True
			return False

		if _pageAlreadySelected():
			if after_switch_args:
				headerWidget = self.parent().parent().gui#.widget
				headerWidget.setActive(False)
				previous_page._after_page_selected('unused_argument', **after_switch_args)
				headerWidget.setActive(True)
			return previous_page


		if 0:
			if previous_page:
				# dont try to load page if it is already selected
				standalone_pages = ('Help', 'Project','Task','User','Note', 'Ticket')
				if previous_page.page_type=='Task' and page_type=='MyTasks':# blahhrgggh - probably redundant
					self.__debug('same page 0')
					return previous_page
				if previous_page.page_type in standalone_pages:
					if previous_page.page_type == page_type:
						self.__debug('same page 1')
						return previous_page
				elif page_type not in standalone_pages\
					 and (previous_page.page_type, previous_page.projectname) == (page_type, project['code']):
					self.__debug('same page 2')
					return previous_page
				else:
					self.__debug('Previous page is emptyWidget')

		# hack for library projects that should only have asset page
		if project and project['code'] in ('All', 'qvisten_assets', 'qvisten_characters',
		                                   'assetlib', 'assetlib_demo', 'mayarigs')\
		   and page_type not in ('Project','User','MyTasks', 'Note'):
			self.__debug('HACK: only show Asset page on AssetLib')
			page_type = 'Asset'
		self.signal_set_window_title.emit('')
		self.set_pagebuttons_checkstate.emit(page_type)

		if processEvents:
			print 'DEPRECATTED ARGUMENT: processEvents'

		#if page_type=='Candidate':
		#	# When debugging, destroy the last one that was built
		#	# and build a new one each time
		#	if self.pages['Candidate']:
		#		self.pages['Candidate'].widget.deleteLater()
		#		self.pages['Candidate'] = None

		if page_type in ('Help', 'Project', 'User', 'MyTasks', 'Note', 'Ticket', 'Candidate'):
			if not self.pages[page_type]:
				page = self.add_page(default_projects['NO_PROJECT'], page_type)
			else:
				page = self.pages[page_type]
		else:
			if page_type=='Playlist':
				page_type = 'Render' # hack, I'm too laszy to fix the gui
			if not self.pages.get(page_type, {}).get(project['code']):
				page = self.add_page(project, page_type,
				                     select_initial_entity=select_initial_entity)
				if not page:
					return

			page = self.pages[page_type][project['code']]

		headerWidget = self.parent().parent().gui#.widget
		headerWidget.setActive(False)
		self.stackedLayout.currentWidget().hide()

		if page_type=='Help':
			self.stackedLayout.setCurrentWidget(page)
			headerWidget.setActive(True)
			return page
		elif STUPID_WEBKIT_SHITHACK and page_type=='MyTasks':
			self.stackedLayout.setCurrentWidget(self._TASK_TABWIDGET_HACK)
		else:
			self.stackedLayout.setCurrentWidget(page.widget)

		# darn ugly hack to fix problem with disappearing sideBar layouts
		# no idea if we still need this
		window = self.parent().parent()
		window.resize(window.width()+1, window.height()+1)
		window.resize(window.width()-1, window.height()-1)

		if clear:
			page.clear()
		self.stackedLayout.currentWidget().show()

		if processEvents is not False:
			QtGui.QApplication.processEvents() # so that page becomes visible as fast as possible, or maybe not

		after_switch_args = after_switch_args or {}
		page._after_page_selected('unused_argument', **after_switch_args)
		headerWidget.setActive(True)

		try:
			page.GRID.view2().setFocus()
		except:
			pass
		return page

	setPage = set_page

	def cyclePages(self, direction):
		currentPage =  self.current_page()
		if currentPage.page_type in self._topShitBangs:
			self.__debug('Top links selected; go to shot')
			self.set_page(currentPage.project, 'Shot')
			return
		widget = QtGui.QApplication.focusWidget()
		subtabHasFocus = False
		i = 0
		while i<50:
			i += 1
			if hasattr(widget, 'IS_SUBTAB_HACKBANG'):
				subtabHasFocus = True
				break
		if subtabHasFocus:
			self.__debug('Go to subtab')
			currentTabIndex = currentPage.sub_tabs.currentIndex()
			if currentTabIndex == len(currentPage.sub_tabs)-1:
				currentTabIndex = -1
			currentPage.sub_tabs.setCurrentIndex(currentTabIndex+direction)
			return
		goTo = self._pageOrder[self._pageOrder.index(currentPage.page_type)+direction]
		if goTo == 'Take' and currentPage.project.get('technique') != 'Stop Motion':
			goTo = 'Shot' if direction==-1 else 'Version'
		self.__debug('Go to page %s/%s' % (currentPage.project['code'], goTo))
		self.set_page(currentPage.project, goTo)


	def history_go(self, where):
		self.__debug('history_go')
		import qshot.gui.misc as misc
		misc.history_go(self, where)


	def current_page(self):
		self.__debug2('')
		try:
			return self.stackedLayout.currentWidget().daddy
		except Exception as err:
			return self.stackedLayout.currentWidget()


	def reload_page(self):
		self.__debug('')
		page = self.current_page()
		page.load('Main.reload_page', maintain_selection=True)


	# ugly hack party
	def _on_page_selected(self, name):
		'''self.set_page(name) > StackedLayout.set_page(name) > StackedLayout.page_selected.emit(name)> here'''
		self.__debug(name)
		name = str(name)
		self.__debug('PageManager._on_page_selected')

		shitbuttons = {
		    'Sequence': self.gui.pageLink_Sequence,
		    'Shot': self.gui.pageLink_Shot,
		    'Take': self.gui.pageLink_Take,
		    'Render': self.gui.pageLink_Render,
		}

		for what, button in shitbuttons.items():
			if name==what:
				shitbuttons[what].setChecked(True)
			else:
				shitbuttons[what].setChecked(False)

		self.__debug('PageManager._on_page_selected - done, processEvents')


if __name__=='__main__':
	qtwindow.launch(PageManager, HACK=True, dark=True)