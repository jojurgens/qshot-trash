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

	set_window_title       = QtCore.pyqtSignal(str)
	set_url                = QtCore.pyqtSignal(dict)
	view_selection_changed = QtCore.pyqtSignal(list)
	show_panel             = QtCore.pyqtSignal(str)
	database_error         = QtCore.pyqtSignal(str)
	switch_to              = QtCore.pyqtSignal(str, list)
	got_sequence_list      = QtCore.pyqtSignal(list)
	set_pagebuttons_checkstate = QtCore.pyqtSignal(str)


	def __init__(self, parent, globalGridConfig=None, app_id=('x','y'), HACK=False):
		super(Pages, self).__init__(parent)

		self._app_id = app_id

		self.pages = {'Shot':{}, 'Shot2':{}, 'Sequence': {}, 'Take':{},
		              'Cut':{}, 'Render': None, 'Shotgun': None,
		              'Project': None, 'User': None}

		self.stackedLayout = QtGui.QStackedLayout(self)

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
		if etype=='Render':
			page = self.pages['Render'] = self.add_page__render()
		elif etype=='Project':
			page = self.pages['Project'] = self.add_page__project()
		elif etype=='User':
			page = self.pages['User'] = self.add_page__user()
		elif etype=='Shotgun':
			page = self.pages['User'] = self.add_page__shotgun()
		else:
			if projectn in self.pages[etype]:
				raise Exception('page already added')

			if etype=='Sequence':
				page = self.pages['Sequence'][projectn] = self.add_page__sequence(projectn)
			elif etype=='Shot':
				page = self.pages['Shot'][projectn] = self.add_page__shot(projectn)
			elif etype=='Task':
				page = self.pages['Shot2'][projectn] = self.add_page__shot2(projectn)
			elif etype=='Cut':
				page = self.pages['Cut'][projectn] = self.add_page__cut(projectn)
			elif etype=='Take':
				if projectn!='solan':
					raise Exception('This project doesnt use Takes')
				page = self.pages['Take']['solan'] = self.add_page__take()

		try:
			self.stackedLayout.addWidget(page.widget)
		except:
			self.stackedLayout.addWidget(page)

		#page.build()

		try:
			# hack - only some pages have this
			page.widget.show_panel.connect(
				lambda *x: self.emit_signal(self.show_panel, *x))
			page.widget.view_selection_changed.connect(
				lambda *x: self.emit_signal(self.view_selection_changed, *x))
			page.widget.set_window_title.connect(
				lambda *x: self.emit_signal(self.set_window_title, *x))
			page.widget.set_url.connect(
				lambda *x: self.emit_signal(self.set_url, *x))
			page.widget.database_error.connect(
				lambda *x: self.emit_signal(self.database_error, *x))
			page.widget.switch_to.connect(
				lambda *x: self.emit_signal(self.switch_to, *x))
		except:
			pass
##		#page.widget.model_data_changed.connect(self.set_debug_text)
##		#page.widget.model_data_changed.connect(self.set_debug_text)
##		#page.widget.model_sorted.connect(lambda *x: self.set_debug_text())
##		#page.widget.model_edited.connect(self.set_debug_text)
##		page.widget.set_window_title.connect(lambdaself.set_window_title)
###		page.widget.set_debug_text.connect(self.set_debug_text)
##		#page.widget.set_window_title.connect(self.set_debug_text)
##		page.widget.database_error.connect(self.show_database_error)
##
##		page.widget.switch_to.connect(self.switch_page)
##
##		# hacky: auto load pages have their data loaded as part of the
##		# build/after_build calls, so set_window_title is connected too late
##		# for the initial load, Just run it explicitely every time a page is built
##		if getattr(page, 'SHOTLIST', None):
##			self.set_window_title(page.get_info())
##		#page.widget.set_window_statustip.connect(
##		#    lambda x: self.window.setWindowTitle('qshot 1.6.2 - '+str(x)))
		return page

	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)


	def get_page_class(self, entity_type):
		if entity_type=='Project':
			import qshot.entities.project.page.project_page as page
			return page.Page
		if entity_type=='User':
			import qshot.entities.user.page.user_page as page
			return page.Page

	def add_entity_page(self, entity_type, **kwargs):
		page_class = self.get_page_class(entity_type)

		# default_args
		args = {
		    'parent':  self.gui.centralwidget,
		    'app_id': self._app_id,
		    'globalGridConfig': self.globalGridConfig}

		args.update(kwargs)

		return page_class(**args)


	def add_page__sequence(self, projectn):
		self.__debug('')
		import qshot.gui.pages.entitypage_seq as page

		return page.SeqPage(
		                self.gui.centralwidget, self._app_id,
		                projectname = projectn,
		                beta = self._beta,
		                globalGridConfig = self.globalGridConfig
		                )


	def add_page__shot(self, projectn):
		self.__debug('')
		import qshot.entities.shot.page.shot_page

		ARGS = dict(
		    projectname = projectn,
		    app_id = self._app_id,
		    datasource = 'cache',
		    globalGridConfig = self.globalGridConfig
		)
		return qshot.entities.shot.page.shot_page.ShotPage(
		    self.gui.centralwidget, beta=self._beta, **ARGS)


	def add_page__cut(self, projectn):
		self.__debug('')
		import qshot.gui.pages.entitypage_cut

		ARGS = dict(
		    projectname = projectn,
		    app_id = self._app_id,
		    globalGridConfig = self.globalGridConfig
		)
		return qshot.gui.pages.entitypage_cut.CutPage(
		    self.gui.centralwidget, beta=self._beta, **ARGS)


	def add_page__shotgun(self, projectname='cock'):
		self.__debug('')
		#from qshot.gui.pages.entitypage_cut import CutPage
		return qshot.gui.pages.entity_page.WEBTEST(self.gui.centralwidget,
		                                           projectname = projectname,
		                                           app_id = self._app_id,
		                                           globalGridConfig = self.globalGridConfig)


	def add_page__take(self):
		self.__debug('')
		from qshot.solan.solan_page_take import SolanPage_Take
		return SolanPage_Take(
		                self.gui.centralwidget,
		                app_id = self._app_id,
		                beta = self._beta,
		                globalGridConfig = self.globalGridConfig)


	def add_page__project(self):
		self.__debug('')
		return self.add_entity_page('Project')


	def add_page__user(self):
		self.__debug('')
		return self.add_entity_page('User')


	def set_page(self, projectname, name, after_switch_args=None):
		self.__debug('')
		name = str(name)
		self.set_window_title.emit('')
		self.set_pagebuttons_checkstate.emit(name)

		previous_page = self.current_page()
		#previous_page.widget.hide()
		QtGui.QApplication.processEvents()

		if name.startswith('Shot') and 'Shotgun' not in name:
			if self.globalGridConfig['sql_error']:
				name = 'Shot' # use old ShotPage - simpler version with no sql

			if not self.pages.get(name,{}) or projectname not in self.pages[name]:
				x = self.add_page(projectname, name)

			page = self.pages[name][projectname]

		else:

			if name in ('Project', 'User', 'Render', 'Shotgun'):
				if not self.pages[name]:
					page = self.add_page('HACK SHIT', name)
				if name=='Shotgun':
					# temp hack wtf
					self.pages[name] = page
				else:
					page = self.pages[name]


			else:
				if not self.pages.get(name, {}).get(projectname):
					self.add_page(projectname, name)
				page = self.pages[name][projectname]

		self.stackedLayout.setCurrentWidget(page.widget)
		#previous_page.widget.show()

		after_switch_args = after_switch_args or {}
		page._after_page_selected(previous_page, **after_switch_args)

##		if page._defaults.get('has_thumbnails') is False:
##			self.gui.button_setView_columns.hide()
##			self.gui.button_setView_thumbnails.hide()
##		else:
##			self.gui.button_setView_columns.show()
##			self.gui.button_setView_thumbnails.show()

##		show_thumbslider = page.CONTROLLER.views.which == 'listView'
##		self.gui.thumbSlider2.setVisible(show_thumbslider)

		return page

	def switch_page(self, what, names):
		##		if what=='Shot':
		##			def callback():
		##				pass
		##		if what=='Take':
		##			def callback():
		##				self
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