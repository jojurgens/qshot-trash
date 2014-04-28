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
import qshot.qgrid._dependencies.window2 as qtwindow
import qshot.loggers

SPLASH.showMessage('qshot.gui.pages.entity_page')
import qshot.gui.pages.entity_page



class Pages(QtGui.QWidget):

	__logname = 'qgui.Pages'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	__error = qshot.loggers.register_logger(__logname+'.signals').error

	signal_go_to_project          = QtCore.pyqtSignal(object, bool)
	signal_set_window_title       = QtCore.pyqtSignal(str)
	signal_set_url                = QtCore.pyqtSignal(dict)
	signal_view_selection_changed = QtCore.pyqtSignal(object, list)
	signal_data_loaded            = QtCore.pyqtSignal(list)
	signal_database_error         = QtCore.pyqtSignal(str)
	signal_set_dirty              = QtCore.pyqtSignal(dict)
	signal_show_message           = QtCore.pyqtSignal(str, str, str)


	show_panel             = QtCore.pyqtSignal(str)
	switch_to              = QtCore.pyqtSignal(str, list)
	#signal_got_sequence_list = QtCore.pyqtSignal(list)
	set_pagebuttons_checkstate = QtCore.pyqtSignal(str)

	show_info_popup4 = QtCore.pyqtSignal(list, int)


	def __init__(self, parent,
	             globalGridConfig=None,
	             app_id=None,
	             HACK=False):
		super(Pages, self).__init__(parent)

		self._app_id = app_id
		self.DICT = self.__dict__

		self.pages = {'Overview': {},
		              'Asset':{},
		              'Sequence': {},
		              'Shot':{},
		              'Take':{},
		              'Note':{},
		              'Cut':{},
		              'Task':{},
		              'Version':{},
		              'Project': None,
		              'MyTasks': None,
		              'User': None}

		self.stackedLayout = QtGui.QStackedLayout(self)
		self.emptyWidget = QtGui.QWidget(self)
		self.stackedLayout.addWidget(self.emptyWidget)

		butt = QtGui.QPushButton

		if HACK:
			# couple of hacks to call this standalone, rather than from the main window
			# this is mainly for testing purposes

			self.globalGridConfig = globalGridConfig or {
				'showGridLines': True,
				'hoverCells': False}
		else:
			self.globalGridConfig = globalGridConfig

		# backwards compatible hackiness
		self.gui = self
		self.centralwidget = self
		self.widget = self
		self._beta = False

		if HACK:
			self.add_page('pelle2', 'Shot')

	# linkbar
	def add_page(self, projectn, etype, build=True):
		self.__debug('')
		self.stackedLayout.setCurrentWidget(self.emptyWidget)
		QtGui.QApplication.processEvents()

		# single pages (top bar, not project specific)
		if etype in ('Project', 'MyTasks', 'User', 'Note'):
			#if etype=='Project':
			page = self.pages[etype] = self.add_entity_page(etype)
##			elif etype=='User':
##				page = self.pages['User'] =  self.add_entity_page('User')
##			elif etype=='MyTasks':
##				page = self.pages['MyTasks'] =  self.add_entity_page('MyTasks')
####			if etype=='Render':
####				page = self.pages['Render'] = self.add_page__render()
##			else:
##				print NotImplementedError(etype)
		else:
			if projectn in self.pages[etype]:
				raise Exception('page already added')

			page = self.pages[etype][projectn] =\
			    self.add_entity_page(etype, projectname=projectn)

##			add_page_methods = {
##			    'Asset': self.add_page__asset,
##			    'Sequence':self.add_page__sequence,
##			    'Shot':    self.add_page__shot
##			    'Task':    self.add_page__task,
##			    'Take':    self.add_page__take,
##			    'Cut':     self.add_page__cut,
##			    'Version': self.add_page__version,
##			}
			#page = self.pages['Asset'][projectn] = add_page_methods(projectname=projectn)
#			if etype=='Asset':
##				page = self.pages['Asset'][projectn] = self.add_page__asset(projectn)
##
##			elif etype=='Sequence':
##				page = self.pages['Sequence'][projectn] = self.add_page__sequence(projectn)
##
##			elif etype=='Shot':
##				page = self.pages['Shot'][projectn] = self.add_page__shot(projectn)
##
##			elif etype=='Task':
##				page = self.pages['Task'][projectn] = self.add_page__task(projectn)
##
##			elif etype=='Cut':
##				if projectn not in ('pelle2','solan','rulletrappen'):
##					return
##				page = self.pages['Cut'][projectn] = self.add_page__cut(projectn)
##
##			elif etype=='Take':
##				return
##				page = self.pages['Take'][projectn] = self.add_page__take()

		try:
			self.stackedLayout.addWidget(page.widget)
		except:
			self.stackedLayout.addWidget(page)

		# todo: maybe bump this up to mainwindow
		page.widget.signal_go_to_project.connect(
	        lambda *x: self.emit_signal(self.signal_go_to_project, *x))

		page.widget.signal_view_selection_changed.connect(
	        lambda *x: self.emit_signal(self.signal_view_selection_changed, *x))

		page.widget.signal_data_loaded.connect(
		    lambda x: self.signal_data_loaded.emit(x))

		page.widget.signal_set_window_title.connect(
	        lambda *x: self.emit_signal(self.signal_set_window_title, *x))

		page.widget.signal_set_url.connect(
	        lambda *x: self.emit_signal(self.signal_set_url, *x))

		page.widget.signal_database_error.connect(
	        lambda *x: self.emit_signal(self.signal_database_error, *x))

		page.widget.signal_set_dirty.connect(
	        lambda *x: self.emit_signal(self.signal_set_dirty, *x))

		page.widget.signal_show_message.connect(
	        lambda *x: self.emit_signal(self.signal_show_message, *x))

##			page.widget.switch_to.connect(
##				lambda *x: self.emit_signal(self.switch_to, *x))
##		except:
##			pass
##		#page.widget.model_data_changed.connect(self.set_debug_text)
##		#page.widget.model_data_changed.connect(self.set_debug_text)
##		#page.widget.model_sorted.connect(lambda *x: self.set_debug_text())
##		#page.widget.model_edited.connect(self.set_debug_text)
##		page.widget.signal_set_window_title.connect(lambdaself.signal_set_window_title)
###		page.widget.set_debug_text.connect(self.set_debug_text)
##		#page.widget.signal_set_window_title.connect(self.set_debug_text)
##		page.widget.signal_database_error.connect(self.show_database_error)
##
##		page.widget.switch_to.connect(self.switch_page)
##
##		# hacky: auto load pages have their data loaded as part of the
##		# build/after_build calls, so signal_set_window_title is connected too late
##		# for the initial load, Just run it explicitely every time a page is built
##		if getattr(page, 'SHOTLIST', None):
##			self.signal_set_window_title(page.get_info())
##		#page.widget.set_window_statustip.connect(
##		#    lambda x: self.window.setWindowTitle('qshot 1.6.2 - '+str(x)))


##		if hasattr(page.widget, 'show_info_popup3'):
##			page.widget.show_info_popup3.connect(
##			    lambda *x: self.show_info_popup4.emit(*x))
		#self.show()
		return page

	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)


	def _get_module(self, entity_type, projectname):
		import qshot
		return qshot._get_page_module(entity_type, projectname, 'page')


	def add_entity_page(self, entity_type, projectname='', **kwargs):
		if entity_type=='Overview':
			import qshot.entities.project.page.overview as module
		else:
			module = self._get_module(entity_type, projectname)

		# default_args
		args = {
		    'app_id': self._app_id,
		    'projectname': projectname,
		    'globalGridConfig': self.globalGridConfig}
		args.update(kwargs)

		return module.Page(self.gui.centralwidget, **args)


##	def add_page__asset(self, projectn):
##		self.__debug('')
##		import qshot.entities.asset.page.asset_page as page
##
##		ARGS = dict(
##		    projectname = projectn,
##		    app_id = self._app_id,
##		    globalGridConfig = self.globalGridConfig
##		)
##		return page.Page(self.gui.centralwidget, beta=self._beta, **ARGS)
##
##
##	def add_page__sequence(self, projectn):
##		self.__debug('')
##		import qshot.entities.sequence.page.sequence_page as page
##
##		ARGS = dict(
##		    projectname = projectn,
##		    app_id = self._app_id,
##		    globalGridConfig = self.globalGridConfig
##		)
##		return page.Page(self.gui.centralwidget, beta=self._beta, **ARGS)
##
##
##	def add_page__shot(self, projectn):
##		self.__debug('')
##		import qshot.entities.shot.page.shot_page as page
##
##		ARGS = dict(
##		    projectname = projectn,
##		    app_id = self._app_id,
##		    datasource = 'cache',
##		    globalGridConfig = self.globalGridConfig
##		)
##		return page.Page(self.gui.centralwidget, beta=self._beta, **ARGS)
##
##
##	def add_page__cut(self, projectn):
##		self.__debug('')
##		import qshot.entities.cut.page.cut_page as page
##
##		ARGS = dict(
##		    projectname = projectn,
##		    app_id = self._app_id,
##		    globalGridConfig = self.globalGridConfig
##		)
##		return page.CutPage(
##		    self.gui.centralwidget, beta=self._beta, **ARGS)
##
##
##	def add_page__task(self, projectn):
##		self.__debug('')
##		import qshot.entities.task.page.task_page as page
##
##		ARGS = dict(
##		    projectname = projectn,
##		    app_id = self._app_id,
##		    globalGridConfig = self.globalGridConfig
##		)
##		return page.Page(self.gui.centralwidget, beta=self._beta, **ARGS)
##
##
##	def add_page__version(self, projectn):
##		self.__debug('')
##		raise Exception 'kukskduskduk'
##
##
####	def add_page__shotgun(self, projectname='cock'):
####		self.__debug('')
####		#from qshot.gui.pages.entitypage_cut import CutPage
####		return qshot.gui.pages.entity_page.WEBTEST(self.gui.centralwidget,
####		                                           projectname = projectname,
####		                                           app_id = self._app_id,
####		                                           globalGridConfig = self.globalGridConfig)
##
##
##	def add_page__take(self):
##		self.__debug('')
##		from qshot.solan.solan_page_take import SolanPage_Take
##		return SolanPage_Take(
##		                self.gui.centralwidget,
##		                app_id = self._app_id,
##		                beta = self._beta,
##		                globalGridConfig = self.globalGridConfig)
##
##
####	def add_page__project(self):
####		self.__debug('')
####		return self.add_entity_page('Project')
####
####
####	def add_page__user(self):
####		self.__debug('')
####		return self.add_entity_page('User')


	def set_page(self, projectname, page_type, after_switch_args=None):
		self.__debug('')
		previous_page = self.current_page()

		if previous_page:
			top_pages = ('Project','Task','User','Note')
			if previous_page.page_type=='Task' and page_type=='MyTasks':#blahhrgggh
					self.__debug('same page 0')
					return
			if previous_page.page_type in top_pages:
				if previous_page.page_type == page_type:
					self.__debug('same page 1')
					return
			elif (previous_page.page_type, previous_page.projectname) == (page_type, projectname):
				self.__debug('same page 2')
				return

		if projectname in ('All', 'assetlib') and page_type not in ('Project','User','MyTasks', 'Note'):
			self.__debug('HACK: only show Asset page on AssetLib')
			page_type = 'Asset'
		self.signal_set_window_title.emit('')
		self.set_pagebuttons_checkstate.emit(page_type)

		#previous_page.widget.hide()
		QtGui.QApplication.processEvents()


		if page_type in ('Project', 'User', 'MyTasks', 'Note'):
			if not self.pages[page_type]:
				page = self.add_page('HACK SHIT', page_type)
			else:
				page = self.pages[page_type]
		else:
			if not self.pages.get(page_type, {}).get(projectname):
				page = self.add_page(projectname, page_type)
				if not page:
					return

			page = self.pages[page_type][projectname]


##			if page_type in ('Project', 'User', 'Render', 'Shotgun'):
##				if not self.pages[page_type]:
##					page = self.add_page('HACK SHIT', page_type)
##				if page_type=='Shotgun':
##					# temp hack wtf
##					self.pages[page_type] = page
##				else:
##					page = self.pages[page_type]
##
##			else:
##				if not self.pages.get(page_type, {}).get(projectname):
##					self.add_page(projectname, page_type)
##				page = self.pages[page_type][projectname]



		self.stackedLayout.currentWidget().hide()
		QtGui.QApplication.processEvents()

		self.stackedLayout.setCurrentWidget(page.widget)

		# darn ugly hack to fix problem with disappearing sideBar layouts
		window = self.parent().parent()
		window.resize(window.width()+1, window.height()+1)
		window.resize(window.width()-1, window.height()-1)

		after_switch_args = after_switch_args or {}
		page._after_page_selected(previous_page, **after_switch_args)

		self.stackedLayout.currentWidget().show()
		return page

	def switch_page(self, what, names):
		self.__debug('Switch page, filter by selected')
		self.set_page(what, after_switch_args={'names': names, 'filter_by_selected':True})


	def current_page(self):
		self.__debug('')
		try:
			return self.stackedLayout.currentWidget().daddy
		except:
			return None

	def reload_page(self):
		page = self.current_page()
		page.load('Main.reload_page', maintain_selection=True)


	# ugly hack party
	def _on_page_selected(self, name):
		'''self.set_page(name) > StackedLayout.set_page(name) > StackedLayout.page_selected.emit(name)> here'''
		name = str(name)
		self.__debug('')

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

		QtGui.QApplication.processEvents()

if __name__=='__main__':
	qtwindow.launch(Pages, HACK=True, dark=True)