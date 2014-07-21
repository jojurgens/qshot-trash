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


from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
from qshot.gui.splashscreen import SPLASH

SPLASH.showMessage('Loading qshot.qgrid')
import qshot.loggers
import qshot.config as CONFIG
import qshot.configg.gui as config2

SPLASH.showMessage('qshot.gui.pages.entity_page')
import qshot.gui.pages.entity_page



class PageManager(QtGui.QWidget):
	pages = {'Help': None,
	         'Overview': {},
	         'Asset':{},
	         'Sequence': {},
	         'Scene':{},
	         'Shot':{},
	         'Take':{},
	         'Assetfile':{},
	         'Note':{},
	         'Cut':{},
	         'Task':{},
	         'Version':{},
	         'Project': None,
	         'MyTasks': None,
	         'Ticket': None,
	         'User': None}

	__logname = 'qgui.PageManager'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	__error = qshot.loggers.register_logger(__logname+'.signals').error

	signal_go_to_project          = QtCore.pyqtSignal(object, bool)
	signal_command                = QtCore.pyqtSignal(str, dict)
	signal_set_window_title       = QtCore.pyqtSignal(str)
	signal_set_url                = QtCore.pyqtSignal(dict)
	signal_database_error         = QtCore.pyqtSignal(str)
	signal_set_dirty              = QtCore.pyqtSignal(dict)
	signal_show_message           = QtCore.pyqtSignal(str, str, str)
	signal_show_info_popup        = QtCore.pyqtSignal(str, int)
	#signal_show_takes		      = QtCore.pyqtSignal(bool)

	#show_panel             = QtCore.pyqtSignal(str)
	#switch_to              = QtCore.pyqtSignal(str, list)
	set_pagebuttons_checkstate = QtCore.pyqtSignal(str)
	#show_info_popup4 = QtCore.pyqtSignal(list, int)

	signal_data_loaded                          = QtCore.pyqtSignal(list)
	signal_view_doubleclicked                   = QtCore.pyqtSignal(object, object)
	#signal_page__grid_selection_changed         = QtCore.pyqtSignal(object, object, list)
	#signal_page__grid_selection_changed_v2      = QtCore.pyqtSignal(object, object)
	if CONFIG.EMIT_INDEXES:
		signal_view_selection_changed_INDEXES = QtCore.pyqtSignal(object, object, list)
		signal_after_view_selection_changed_INDEXES = QtCore.pyqtSignal(object, object, list)
	if CONFIG.EMIT_DATA:
		signal_view_selection_changed       = QtCore.pyqtSignal(object, object, list)
		signal_after_view_selection_changed = QtCore.pyqtSignal(object, object, list)

	def __init__(self, parent,
	             config_global=None,
	             app_id=None,
	             HACK=False):
		super(PageManager, self).__init__(parent)
		self.__debug('')

		self._app_id = app_id
		self.DICT = self.__dict__
		self.history = []
		self.history_current = -1

		self.config_global = config_global

		self.stackedLayout = QtGui.QStackedLayout(self)
		self.emptyWidget = QtGui.QWidget(self)
		self.emptyWidget.page_type = 'emptyWidget'
		self.emptyWidget.projectname = 'hacky schmacky'
		self.stackedLayout.addWidget(self.emptyWidget)

		if config2.look['colors']['fuckShot']:
			self.setStyleSheet(config2.look['colors']['fuckShot'])
		butt = QtGui.QPushButton

		# backwards compatible hackiness
		self.gui = self
		self.centralwidget = self
		self.widget = self

		if HACK:
			self.add_page('pelle2', 'Shot') # decr

	# linkbar
	def add_page(self, project, etype, build=True):
		self.__debug('')
		if isinstance(project, basestring):
			raise TypeError('project')
		self.__debug('')
		self.stackedLayout.setCurrentWidget(self.emptyWidget)
		if CONFIG.process_events:
			QtGui.QApplication.processEvents() #

		# single pages (top bar, not project specific)
		if etype in ('Help', 'Project', 'MyTasks', 'User', 'Note', 'Ticket'):
			#if etype=='Project':
			page = self.pages[etype] = self.add_entity_page(etype, {'code': 'HACK SHIT'})
		else:
			if project['code'] in self.pages[etype]:
				raise Exception('page already added')

			page = self.pages[etype][project['code']] =\
			    self.add_entity_page(etype, project=project)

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
			def emit_view_selection_changed_INDEXES(*x):
				self.signal_view_selection_changed_INDEXES.emit(*x)
			w.signal_view_selection_changed_INDEXES.connect(emit_view_selection_changed_INDEXES)
	##	        lambda *x: EMIT('signal_view_selection_changed_INDEXES',
	##		                    self.signal_view_selection_changed_INDEXES, *x))
			#w.signal_after_view_selection_changed.connect(        lambda *x: emit(self.signal_page__after_grid_selection_changed, *x))

			def emit_after_view_selection_changed_INDEXES(*x):
				self.signal_after_view_selection_changed_INDEXES.emit(*x)
			w.signal_after_view_selection_changed_INDEXES.connect(emit_after_view_selection_changed_INDEXES)
	##		    lambda *x: EMIT('signal_after_view_selection_changed_INDEXES',
	##		                    self.signal_after_view_selection_changed_INDEXES, *x))

		if CONFIG.EMIT_DATA:
			def emit_view_selection_changed(*x):
				self.signal_view_selection_changed.emit(*x)
			w.signal_view_selection_changed.connect(emit_view_selection_changed)
	##	        lambda *x: EMIT('signal_view_selection_changed',
	##		                    self.signal_view_selection_changed, *x))
			#w.signal_after_view_selection_changed.connect(        lambda *x: emit(self.signal_page__after_grid_selection_changed, *x))

			def emit_after_view_selection_changed(*x):
				self.signal_after_view_selection_changed.emit(*x)
			w.signal_after_view_selection_changed.connect(emit_after_view_selection_changed)
	##		    lambda *x: EMIT('signal_after_view_selection_changed',
	##		                    self.signal_after_view_selection_changed, *x))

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

		page.widget.signal_database_error.connect(
	        lambda *x: EMIT('signal_database_error', self.signal_database_error, *x))

		def emit_set_dirty(*x):
			self.signal_set_dirty.emit(*x)
		page.widget.signal_set_dirty.connect(emit_set_dirty)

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

		SPLASH.showMessage('Build %s page' % entity_type, True)
		page = module.Page(self.gui.centralwidget, **args)
		SPLASH.showMessage('Built %s page' % entity_type, True)
		self.__debug('add_entity_page done')
		return page


	def set_page(self, project, page_type, after_switch_args=None,
	             add_to_history=True, clear=False, processEvents=None):
		self.__debug('')
		if isinstance(project, basestring):
			raise TypeError('project')

		if page_type=='Take' and project['code'] not in ('solan','solan2','hakkebakke_pilot'):
			page_type = 'Shot'
		self.__debug('')
		if add_to_history:
			if self.history_current != -1:
				self.history = self.history[:self.history_current+1]
				self.history_current = -1
			self.history.append((project, page_type))
		previous_page = self.current_page()

		if previous_page:
			top_pages = ('Help', 'Project','Task','User','Note', 'Ticket')
			if previous_page.page_type=='Task' and page_type=='MyTasks':#blahhrgggh
				self.__debug('same page 0')
				return
			if previous_page.page_type in top_pages:
				if previous_page.page_type == page_type:
					self.__debug('same page 1')
					return
			elif page_type not in top_pages\
			     and (previous_page.page_type, previous_page.projectname) == (page_type, project['code']):
				self.__debug('same page 2')
				return
			else:
				self.__debug('Previous page is emptyWidget')

		if project and project['code'] in ('All', 'assetlib') and page_type not in ('Project','User','MyTasks', 'Note'):
			self.__debug('HACK: only show Asset page on AssetLib')
			page_type = 'Asset'
		self.signal_set_window_title.emit('')
		self.set_pagebuttons_checkstate.emit(page_type)

		#previous_page.widget.hide()
		if CONFIG.process_events and processEvents is not False:
			QtGui.QApplication.processEvents() #

		if page_type in ('Help', 'Project', 'User', 'MyTasks', 'Note', 'Ticket'):
			if not self.pages[page_type]:
				page = self.add_page({'code': 'HACK SHIT'}, page_type)
			else:
				page = self.pages[page_type]
		else:
			if not self.pages.get(page_type, {}).get(project['code']):
				page = self.add_page(project, page_type)
				if not page:
					return

			page = self.pages[page_type][project['code']]

		self.stackedLayout.currentWidget().hide()
		if CONFIG.process_events and processEvents is not False:
			QtGui.QApplication.processEvents() #

		if page_type=='Help':
			self.stackedLayout.setCurrentWidget(page)
			return page
		else:
			self.stackedLayout.setCurrentWidget(page.widget)

		# darn ugly hack to fix problem with disappearing sideBar layouts
		window = self.parent().parent()
		window.resize(window.width()+1, window.height()+1)
		window.resize(window.width()-1, window.height()-1)


##		if self.current_page().config_page['main_area_tabs_for_fucks_sake']:
##			if not hasattr(page, 'BUILT_FOR_FUCKS_SAKE_puthiswhereitbelongs'):
##				if hasattr(page, 'CONTROLLER'):
##					page.CONTROLLER.signal_load_called.connect(self.SYNC_HACKBANG)
##				#	    lambda x: self.SYNC_HACKBANG(page, x))
##				page.BUILT_FOR_FUCKS_SAKE_puthiswhereitbelongs = True

		#page.clear()
##		if before_page_show:
##			before_page_show()

		if clear:
			page.clear()
		self.stackedLayout.currentWidget().show()

		if processEvents is not False:
			QtGui.QApplication.processEvents() # so that page becoms visible as fast as possible, or maybe not

		after_switch_args = after_switch_args or {}
		page._after_page_selected(previous_page, **after_switch_args)
		return page


##	if CONFIG.SOLAN_SUBPAGE:
##		def SYNC_HACKBANG(self, page, filters):
##			page


	def history_go(self, where):
		self.__debug('history_go')
		import qshot.gui.misc as misc
		misc.history_go(self, where)


	def current_page(self):
		self.__debug('')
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

		if self.projectname=='pelle2' and name=='Take':
			self.__debug('project hack: don\'t set page to Take on pelle2')
			name = 'Shot'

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
		if CONFIG.process_events:
			QtGui.QApplication.processEvents() #


if __name__=='__main__':
	qtwindow.launch(PageManager, HACK=True, dark=True)