from __future__ import print_function
import os, time

import qshot
from qshot.qt import Qt, QtCore, QtGui
from qshot import constants as c
from qshot import Path
import qshot.gui.pages.entity_page as entity_page
from qshot.lib.qpath import pathstr
from qshot.config import default_projects
import qshot.entities.project.page.project_columns as project_columns
import qshot.entities.project.page.project_menu as project_menu
import qshot.lib.qtemplates as qtp
from qshot.qgrid import constants as qgconst
from qshot import loggers
import qshot.entities.project.form.project_form as project_form
import qshot.config.environment as qenv

_debug = loggers.getLogger(__name__).debug

class Page(entity_page.EntityPage):
	page_type = 'Project'
	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: project_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'siderbar_width': 200,
			'side_tabs': [
	            ('Form', {'class': project_form.ProjectForm,
	                      'trf_pageType': 'Booooooo',
	                      'trf_hello': '3disw-s',
	                      'code': 'slate',
	                      'name': 'Project Details',
	                      'icon': 'shotgun.User'})
			]
	    }
	}

	_log = loggers.getLogger(__name__ + '.Page')

	def __init__(self, *args, **kwargs):
		self._log.debug('')
		self.___BUILT = False
		super(Page, self).__init__(*args, **kwargs)

	@property
	def details(self):
		return self.GUI.details

	def _afterBuild(self):
		self._log.debug('')
		if self.___BUILT:
			print('project.Page.buildPage() called twice')
		self.___BUILT = True

		if self.toolBar:
			self.toolBar.sig_project_toolbar_play.connect(self.cmd_play)
			self.toolBar.sig_project_toolbar_opendir.connect(self.cmd_open_folder)

		try:
			self.GUI.page_layout.pagelayout_filters_changed.connect(
			    lambda flt: self.load(filters=flt, caller='build>pagelayout_filters_changed'))
		except Exception as err:
			self._log.error(repr(err))
		self.GUI.page_layout.sidebarParent.search_lineedit_UGLY.setStatusTip('Search by text')

	# Try to expand panels when gui shown. Doesn't quite work - only on first tab in pageSet
	def _onShow(self):
		if not hasattr(self, '_shown'):
			#QtGui.QApplication.processEvents() # otherwise, Qt may not know width of splitter
			#self.gui.rightPane.expandPanel(force=True)
			self._shown = True

	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		if hasattr(menu, 'signal_go_to_project'):
			menu.signal_go_to_project.connect(lambda x, y:
							self.widget.signal_go_to_project.emit(x['sourcedata'], y))

	def _startfile(self, what):
		self._log.debug(what)
		rows = self.view3().getSelected()
		if len(rows)>20:
			sdafad21sd = ('files','movies')[what=='movie']
			QtGui.QMessageBox.warning(self.GUI.page_layout.gui.tabWidget_2, u'Warning',
			    'Opening %i %s may not be such a great idea.' % (len(rows), sdafad21sd),
			    QtGui.QMessageBox.Ok)
			return

		for row in rows:
			path = row.sourcedata['path_root']
			if what=='path_movie':
				path = row.sourcedata['path_movie']
			if path:
				os.startfile(path)

	def _cmd_open_thing(self, what):
		self._log.debug(what)
		entities = self._pageSelectedEntities()

		def thing_exists(thing):
			if not Path(thing).exists():
				msg = ("Could not find %s\n"
				       "It may have been moved, or you don't have access to the"
				       "server it's on") % thing
				self._mainWindow.showError(msg, '%s not found' % what.capitalize())
				return False
			return True

		if len(entities)>20:
			sdafad21sd = ('files','movies')[what=='movie']
			QtGui.QMessageBox.warning(self.GUI.page_layout.gui.tabWidget_2, u'Warning',
			    'Opening %i %s may take a while.' % (len(rows), sdafad21sd),
			    QtGui.QMessageBox.Ok)
			return

		if len(entities)==0:
			QtGui.QMessageBox.warning(self.widget,
			                          'Error', 'Nothing selected',
			                          QtGui.QMessageBox.Ok)
			return

		for entity in entities:
			thing = Path([entity['path_root'], entity['path_movie']][what=='movie'])
			if not thing:
				self._mainWindow.showError(
					'No %s has been registered for this project' % what
				)
				return
			thing = Path(qtp.join_rootdir(entity['path_root'], thing))

			if what=='movie' and '#' in thing or thing.endswith('.rv'):
				if '#' not in thing:
					if thing_exists(thing):
						return self.cmd_play_rv(thing)
				else:
					# imseq path with #, so just check for existence of parentdir
					if thing_exists(thing.parent):
						return self.cmd_play_rv(thing)

			elif what=='movie':
				if not thing_exists(thing):
					return
				if self.toolBar.checkBox_vlc.isChecked():
					import qshot.actions.run_script as acrun
					acrun.play_in_vlc(thing, fullscreen=self.toolBar.checkBox_fullscreen.isChecked())

			elif thing_exists(thing):
				Path(thing).startfile()

	def cmd_play_rv(self, thing):
		self._log.debug('')
		import qshot.config.environment as qenv
		import subprocess
		rv = qenv.get_rv()
		process = subprocess.Popen('{rv} "{thing}"'.format(**locals()))

	def cmd_play(self, *x):
		self._log.debug('')
		self.widget.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(500, lambda: self.widget.setCursor(Qt.ArrowCursor))
		self._cmd_open_thing('movie')
		self.widget.setCursor(Qt.ArrowCursor)

	def cmd_open_folder(self):
		self._log.debug('')
		self._cmd_open_thing('root folder')

	def showEditProject(self, mode='edit'):
		if not self.selectedEntities():
			self.showAppMessage('warn', '', 'Nothing Selected')
			return

		from qshot.apps.qproject.dialog import dialog_factory
		app, dialog = dialog_factory(self.widget, mode=mode)

		if mode=='edit':
			dialog.createdProject.connect(
				lambda prj: self.entitiesCreated([prj])
			)
			project = self.selectedEntities()[0]
		elif mode=='duplicate':
			project = self.selectedEntities()[0].copy()
			project.update({
				'id': None,
				'tb': None,
				'code': project['code'] + '_DUPLICATE',
				'name': project['name'] + ' DUPLICATE'
			})
		else:
			raise Exception('Da fok wat')

		dialog.setProject(project, updateForm=True)
		self.projectDialog = dialog
		return dialog

	def _on_hotkey_pressed(self, hotkey):
		if hotkey == 'Ctrl+N':
			self._command_delegator('showCreateProject', {})
		elif hotkey == 'Ctrl+E':
			self.showEditProject()
		elif hotkey == 'Ctrl+O':
			self.cmd_open_folder()
		else:
			super(Page, self)._on_hotkey_pressed(hotkey)

	def _qtTest(self):
		box = self.sidebar.boxes['status']
		box.listWidget.selectByValue(1, 'Active', emitSignals=True)
		QtGui.QApplication.processEvents()
		self._qtTest_createButton()

def pretty_number(n):
	"""
	Converts a number to a nicely formatted string. For example: 6874 => '6,874'."""
	l = []
	for i, x in enumerate(str(n)[::-1]):
		if i % 3==0 and i != 0:
			l += ','
		l += x
	return "".join(l[::-1])

def __on_grid_selection_changed(self, view, rows):
	super(Page, self)._on_grid_selection_changed(view, rows)
	if rows:
		self._log.debug('emit signal_go_to_project')
		self.widget.signal_go_to_project.emit(rows[0]['sourcedata'], False)



if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.project(
		has_sidebar = True,
		has_right_sidebar = True,
	    has_movie = False,
	    auto_load = False,
	    has_subtabs = False
	)

"""

class ProjectWindow(QtGui.QMainWindow):
	def __init__(self):
		super(ProjectWindow, self).__init__()
		self._dialog = qshot.application.EntityWindow.project(
			has_sidebar = True,
			has_right_sidebar = True,
			has_movie = False,
			auto_load = True,
			has_subtabs = True,
			exec_ = False
		)
		self.setCentralWidget(self._dialog.page.widget)
		self._dialog.page.buildPage()
		self._dialog.hide()


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	import qshot.application
	gugge = ProjectWindow()
	gugge.show()
	qapp.exec_()
"""
