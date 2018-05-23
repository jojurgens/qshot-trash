import os
from functools import partial
from qshot import C
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.write as write
import qshot.qt.spyder.icon_manager as ima
import qshot.entities.assetfile.page.assetfile_types as assetfile_types
import qshot.entities.assetfile.page.assetfile_actions as actions
from qshot import Path

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
debug = register_logger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug
	showInNewWindow = QtCore.Signal(object)

	def add_items_first(self):
		filetype = Path(self.first.sourcedata['path']).filetype

		qth.makeAction(self, 'Show in New Window',
		               lambda: self.showInNewWindow.emit(self.selectedEntities()),
		               icon = ima.icon('newwindow'))

		self.makeAction("Floaters (beta)",
		                lambda x: showFloaters(self),
		                icon = qicons.icons.gallery_grey,
		                enabled = filetype=='image')
		super(ViewContextMenu, self).add_items_first()

	def add_items(self):
		self.__debug('')
		self.addSeparator()
		filetype = Path(self.first.sourcedata['path']).filetype
		firstSelected = self.selectedEntities()[0]
		entities = self.selectedEntities()

		self.status_menu = QtGui.QMenu(self)
		self.status_menu.setTitle('Set Image Status')
		self.status_menu.setIcon(qicons.shotgun.apr.getQIcon())
		self.addMenu(self.status_menu)

		statuses = [x[0] for x in config_tasks.GALLERY_STATUSES._statuses]
		for status in statuses:
			status = config_tasks.STATUSES[status]
			qth.makeAction(self.status_menu, status.name,
				           lambda x, t=status: saveAndUpdate(self, 'status', t),
				           status.icon)
        # ---------------------------------------------------------------------

		self.taskStatus_menu = TaskStatusMenu(self, self.first.sourcedata)
		self.taskStatus_menu.signal_set_task_value.connect(
		    lambda args: self.signal_command.emit('set_task_value', args))
		self.taskStatus_menu.setTitle('Set Task Status')
		self.taskStatus_menu.setIcon(qicons.shotgun.Task.getQIcon())
		self.addMenu(self.taskStatus_menu)
        # ---------------------------------------------------------------------

		self.step_menu = assetfile_types.GalleryStepMenu(self, entities)
		self.step_menu.signal_entitymenu_changed.connect(
		                                lambda v: saveAndUpdate(self, 'step', v))

		self.step_menu.setTitle('Set Task Step')
		self.step_menu.setIcon(qicons.shotgun.Task.getQIcon())
		self.addMenu(self.step_menu)
        # ---------------------------------------------------------------------

		self.type_menu = assetfile_types.TypeMenu(self,
		                                    firstSelected['project']['code'])
		self.type_menu.signal_typemenu_set_type.connect(
		                                lambda v: saveAndUpdate(self, 'type', v))

		self.type_menu.setTitle('Set Type')
		self.type_menu.setIcon(qicons.view.category.getQIcon())
		self.addMenu(self.type_menu)
        # ---------------------------------------------------------------------
		self.addSeparator()

		if not all([x['format'] =='movie' for x in entities]):
			if not all([x['format'] in ('imseq','movie') for x in entities]):
				self.makeAction("Show as Image Sequence",
					        lambda x: self.setFormat('imseq'),
					        icon = qicons.apps.rv)
			if not all([x['format'] in ('image','movie') for x in entities]):
				self.makeAction("Show as Image",
				                lambda x: self.setFormat('image'),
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

##		qth.makeAction(self, 'Search/Replace Paths (beta)',
##		               self.fixPaths,
##		               icon = qicons.filetypes.folder)
		self.addSeparator()

		page = self.APP.page().page_type
		callback = self.signal_set_dirty.emit
		if firstSelected['show_in_project_gallery']:
			self.makeAction("Remove From Project Gallery",
				            lambda: self.add_remove_project_gallery(False),
			                enabled=len(entities)==1)
		elif page != 'Overview':
			self.makeAction("Add to Main Project Gallery",
				            lambda: self.add_remove_project_gallery(False))

		self.makeAction("Remove from Qshot", lambda x: remove_entry(self))
		self.addSeparator()

		from qshot.entities.assetfile.page.gallery_viewer import SettingsContextMenu # avoid circular
		self.settingsMenu = SettingsContextMenu(self, self.APP)
		self.addMenu(self.settingsMenu)
		self.addSeparator()

		if CONFIG.debug['show_menu_labels']:
			self.makeAction('m-45789')

	# make view emit its doubleClick signal, in order to run whichever command
	# that action is mapped to.
	# This should be moved to qgrid.menus.BaseMenu, but fix that later
	sig_emitDoubleClicked = QtCore.pyqtSignal(object)

	def _emit_doubleClicked(self):
		#self.__debug('')
		index = self.parent().getSelectedIndexes('gallery ViewContextMenu _emit_doubleClicked')[0]
		self.sig_emitDoubleClicked.emit(index)

	def fixPaths(self):
		from qshot.gui.widgets.filepath_widgets import fixPaths_guiCommand
		fixPaths_guiCommand(self, 'Assetfile', self.selectedEntities())

	def setPreferenceValue(self, what, value):
		self

	def add_remove_project_gallery(self, state):
		# Updating and/or reloading grid is crappy - user must reload the
		# grid each time to see changes. Also, signal_set_dirty is broken.
		# Not worth the hassle at this point
		page = self.APP.page().page_type
		entities = self.selectedEntities()
		qshot.write.set_value(entities, 'show_in_project_gallery', state)

		if page=='Overview':
			self.signal__reload_data.emit()
		else:
			self.signal_set_dirty.emit({'page_type': 'Overview',
			                            'projectname': entities[0]['projectname']})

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

	def setFormat(self, format):
		reload(actions)
		actions.set_format(self.selectedEntities(), format)
		self.signal__reload_data.emit()


def showFloaters(self):
	entities = self.selectedEntities()
	import qshot.entities.assetfile.page.gallery_viewer as gallery_viewer
	gallery_viewer.showFloaters(self.APP.window, entities)
	self.signal__reload_data.emit()


class TaskStatusMenu(QtGui.QMenu):
	signal_set_task_value = QtCore.Signal(dict)

	def __init__(self, parent, selected):
		super(TaskStatusMenu, self).__init__(parent)
		self._selected = selected
		self.subMenus = []

	def showEvent(self, event):
		#[self.removeAction(x) for x in self.actions()]
		for c in self.subMenus:
			if not qshot.qt.isdeleted(c):
				c.deleteLater()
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
		self.signal_set_task_value.emit({'step': step,
		                                 'status': status,
		                                 'entity': self._selected})

def view(self):
	debug('')
	#self.__signal('%i/%i' % (index.row(),index.column()))
	sourcedata = self.parent().CONTROLLER.getSourceData()
	current_selection = self.first.sourcedata['path']

	images, startAt = [], 0
	for i, row in enumerate(sourcedata):
		img = row['path']
		if img==current_selection:
			startAt = i
		images.append(img)

	import qshot.entities.assetfile.page.gallery_viewer as imageviewer
	self.imageViewer = imageviewer.MainWindow(self, images, startAt,
	                                          closeOnEscapePressed=True)
	self.imageViewer.show()


def get_db_entities_from_selection(self):
	debug('')
	from qshot.sql.model import Assetfile
	ids = [row.sourcedata['id'] for row in self.selected]
	entities = Assetfile.find(Assetfile.id.in_(ids))
	return entities


def remove_entry(self):
	debug('')
	view = self.parent()
	ids = [row.sourcedata['id'] for row in self.selected]
	sss = ('','s')[len(ids)>1]
	reply = QtGui.QMessageBox.question(view,
	                                   'Remove %i file%s' % (len(ids), sss),
		                        ('Do you want to remove the selected file%s from Qshot?\n'
	                             'The original file%s will not be affected' % (sss, sss)),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)

	if reply==QtGui.QMessageBox.Yes:
		write.assetfile_remove_entries(self.selected)
		self.signal__reload_data.emit()


def saveAndUpdate(self, columnName, value):
	debug('Set %s to %s' % (columnName, value))
	entities = get_db_entities_from_selection(self)
	if entities:
		for ent in entities:
			ent[columnName] = value
		ent.commit()

		entities = [x.extract() for x in entities] # not here
		self.signal_command.emit(C.MEDIAVIEWER_INJECT_VALUE,
			                     {'entities': entities,
			                      'columnName': columnName})