import os
from functools import partial
from qshot import constants as c
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_actions as actions
import qshot.entities.assetfile.page.assetfile_types as assetfile_types
import qshot.entities.assetfile.page.assetfile_actions as assetfile_actions
from qshot import Path

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
debug = register_logger(_LOGNAME).debug

# todo 2017-12-30: Check retiring - __remove_entry()

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug
	showInNewWindow = QtCore.Signal(object)

	def add_items_first(self):
		filetype = Path(self.first.sourcedata['path']).filetype

		qth.makeAction(self, 'Show in New Window',
		               lambda: self.showInNewWindow.emit(self.selectedEntities()),
		               icon = ima.icon('newwindow'))

		self.makeAction("Floaters (beta)", self.showFloaters,
		                icon = qicons.icons.gallery_grey,
		                enabled = filetype=='image')
		super(ViewContextMenu, self).add_items_first()

	def add_items(self):
		self.__debug('')
		self.addSeparator()
		filetype = Path(self.first.sourcedata['path']).filetype
		entities = self.selectedEntities()

		self.status_menu = QtGui.QMenu(self)
		self.status_menu.setTitle('Set Image Status')
		self.status_menu.setIcon(qicons.shotgun.apr.getQIcon())
		self.addMenu(self.status_menu)

		statuses = [x[0] for x in config_tasks.GALLERY_STATUSES._statuses]
		for status in statuses:
			status = config_tasks.STATUSES[status]
			qth.makeAction(self.status_menu, status.name,
				           lambda x, t=status: self.setValue('status', t),
				           status.icon)
		# ---------------------------------------------------------------------

		self.taskStatus_menu = TaskStatusMenu(self, self.first.sourcedata)
		self.taskStatus_menu.signal_viewerSetTaskStatus.connect(
		    lambda args: self.signal_command.emit(c.GALLERY_SET_TASK_STATUS, args))
		self.taskStatus_menu.setTitle('Set Task Status')
		self.taskStatus_menu.setIcon(qicons.shotgun.Task.getQIcon())
		self.addMenu(self.taskStatus_menu)
		# ---------------------------------------------------------------------

		self.step_menu = assetfile_types.GalleryStepMenu(self, entities)
		self.step_menu.signal_entitymenu_changed.connect(
		                                lambda v: self.setValue('step', v))

		self.step_menu.setTitle('Set Task Step')
		self.step_menu.setIcon(qicons.shotgun.Task.getQIcon())
		self.addMenu(self.step_menu)

		# ---------------------------------------------------------------------

		self.type_menu = assetfile_types.TypeMenu(self, entities[0]['projectname'])

		self.type_menu.signal_typemenu_set_type.connect(
		                                lambda v: self.setValue('type', v))


		self.type_menu.setTitle('Set Type')
		self.type_menu.setIcon(qicons.view.category.getQIcon())
		self.addMenu(self.type_menu)
		# ---------------------------------------------------------------------
		self.addSeparator()

		if (any([qshot.USERNAME.startswith(x) for x in ('jo', 'carl', 'are', 'martin')])
		    or os.path.exists(r"C:\Program Files (x86)\Common Files\Adobe\CEP\extensions"
		                      r"\com.qvisten.qshotphotoshop\js\main.js")):
			self.makeAction('Create Photoshop Note (beta)',
				            callback=self.editInPhotoshop,
				            icon=qicons.apps.photoshop.QIcon)
			self.addSeparator()

		if not all([x['format'] =='movie' for x in entities]):
			if not all([x['format'] in ('imseq','movie') for x in entities]):
				self.makeAction("Show as Image Sequence",
					        lambda x: self.setValue('format', 'imseq'),
					        icon = qicons.apps.rv)
			if not all([x['format'] in ('image','movie') for x in entities]):
				self.makeAction("Show as Image",
					        lambda x: self.setValue('format', 'image'),
				                icon = qicons.fileicons.image)

		if any([s.sourcedata['format'] == 'imseq' for s in self.selected]):
			self.makeAction("Export Quicktime",
			                lambda x: actions.export_quicktime(self, self.selected),
			                icon = qicons.apps.quicktime)

		self._addThumbnailMenu()
		self.addSeparator()

		self.makeAction("Open Parent Folder", self.openParentFolder,
		                icon=qicons.filetypes.folder)

		self.makeAction("Open Original File", self.openSourceFile,
		                icon=qicons.fileicons.image)

		self.makeAction("Open Cache Folder", self.openCacheDir,
		                icon=qicons.filetypes.folder)

##		qth.makeAction(self, 'Search/Replace Paths',
##		               self.fixPaths,
##		               icon = qicons.filetypes.folder)

		self.addSeparator()

		page = self.APP_HACK.page().page_type
		# this disappeared in 3.0:
		##callback = self.signal_set_dirty.emit
		if any([x['show_in_project_gallery'] for x in entities]):
			self.makeAction("Remove From Project Gallery",
				            lambda: self.add_remove_project_gallery(False))
		elif page != 'Overview':
			self.makeAction("Add to Main Project Gallery",
				            lambda: self.add_remove_project_gallery(True))

		self.makeAction("Remove from Qshot", self.retire)
		self.addSeparator()

		from qshot.entities.assetfile.page.gallery_viewer import SettingsContextMenu # avoid circular
		self.settingsMenu = SettingsContextMenu(self, self.APP_HACK)
		self.addMenu(self.settingsMenu)
		self.addSeparator()

		if CONFIG.debug['show_menu_labels']:
			self.makeAction('m-45789')

	# Make View emit its doubleClick signal, in order to run whichever command
	# that action is mapped to.
	# This should be moved to qgrid.menus.BaseMenu, but fix that later
	sig_emitDoubleClicked = QtCore.pyqtSignal(object)

	def _emit_doubleClicked(self):
		#self.__debug('')
		index = self.parent().getSelectedIndexes('gallery ViewContextMenu _emit_doubleClicked')[0]
		self.sig_emitDoubleClicked.emit(index)

	def __fixPaths(self):
		from qshot.gui.widgets.filepath_widgets import fixPaths_guiCommand
		fixPaths_guiCommand(self, 'Assetfile', self.selectedEntities())

	def add_remove_project_gallery(self, state):
		entities = self.selectedEntities()
		actions.set_value(entities, 'show_in_project_gallery', state)

		if self.APP_HACK.page().page_type=='Overview':
			self.signal__reload_data.emit()
		else:
			self.signal_command.emit(c.MEDIAVIEWER_INJECT_VALUE, # this no workie
			                         {'entities': entities,
			                          'columnName': 'show_in_project_gallery'})
			# This disappeared in 3.0
			##self.signal_set_dirty.emit({'page_type': 'Overview',
			##                            'projectname': entities[0]['projectname']})
			# This is broken:
			self.signal_command.emit('setDirtyPage',
		                               {'page_type': 'Overview',
		                                'projectname': entities[0]['projectname']})

	##def __project_gallery_add_remove(widget, entities, operation, uuid): # 3.0
	##	entities = entities or widget.selectedEntities()
	##	updates = [{'id': x['id'],
	##                'show_in_project_gallery': operation=='add'} for x in entities]
	##
	##	db.batch_update(qshot.constants.GALLERY, updates)
	####	['project_gallery-%s'%operation, uuid, entities])
	##
	##	if widget:
	##		widget.signal_command.emit('setDirtyPage',
	##	                               {'page_type': 'Overview',
	##	                                'projectname': entities[0]['projectname']})

	def openSourceFile(self):
		reload(actions)
		actions.open_sourcefile(widget=self,
		                                  entities=self.selectedEntities())

	def openParentFolder(self):
		reload(actions)
		actions.open_sourcefile(widget=self,
		                                  entities=self.selectedEntities(),
		                                  parentdir=True)
	def openCacheDir(self):
		reload(actions)
		actions.open_cachedir(widget=self,
		                      entities=self.selectedEntities())

	def setValue(self, columnName, value):
		reload(actions)
		entities = actions.set_value(self.selectedEntities(), columnName, value)
		if entities:
			self.signal_command.emit(c.MEDIAVIEWER_INJECT_VALUE,
			                         {'entities': entities,
			                          'columnName': columnName})

	def retire(self):
		reload(actions)
		result = actions.retire(self.selectedEntities(), self)
		if result:
			self.signal__reload_data.emit()

	def showFloaters(self):
		entities = self.selectedEntities()
		import qshot.entities.assetfile.page.gallery_viewer as gallery_viewer
		gallery_viewer.showFloaters(self.APP_HACK.window, entities)
		self.signal__reload_data.emit()

	def editInPhotoshop(self):
		import qshot.entities.assetfile.page.assetfile_actions as ac
		ac.edit_in_photoshop(self.selectedEntities()[0], self)



class TaskStatusMenu(QtGui.QMenu):
	signal_viewerSetTaskStatus = QtCore.Signal(dict)

	def __init__(self, parent, selected):
		super(TaskStatusMenu, self).__init__(parent)
		self._selected = selected
		self.subMenus = []

	def showEvent(self, event):
		#[self.removeAction(x) for x in self.actions()]
		for x in self.subMenus:
			if not qshot.qt.isdeleted(x):
				x.deleteLater()
		self.subMenus = []
		ent = self._selected
		steps = config_tasks.get_steps3(ent['link_type'], ent['projectname'])
		for step in steps:
			men = QtGui.QMenu(self)
			men.setTitle(step.name.capitalize())
			men.setIcon(step.icon.QIcon)
			self.addMenu(men)
			self.subMenus.append(men)

			statuses = config_tasks.get_statuses('Task', ent['projectname'], step.code)
			for status in statuses:
				qth.makeAction(men, status.name,
				               #lambda x, status=status: self.setStatus(st),
				               partial(self.setStatus, step=step, status=status),
				               icon = status.icon.QIcon)

	def setStatus(self, step, status):
		ent = self._selected
		self.signal_viewerSetTaskStatus.emit({'step': step,
		                                 'status': status,
		                                 'entity': self._selected})
