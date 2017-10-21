import os
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
import qshot.qt.imageviewer as imageviewer
import qshot.config_tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu

class MediaViewer(imageviewer.MediaViewer):
	def __init__(self, *args, **kwargs):
		super(MediaViewer, self).__init__(*args, **kwargs)
		self._STATUS_CHANGED = []
		#self.setMedia(kwargs['startAt'])

	def _addToolBar(self):
		return ToolBar(self, self._imageViewer, self)

	def imagePath(self, num):
		img = self.images[num]
		if isinstance(img, basestring):
			return img
		return img['path']

	def hideEvent(self, event):
		super(MediaViewer, self).hideEvent(event)
		if self._mainWindow:
			self._mainWindow.setWindowTitle(self._mainWindow._windowTitle)
			page = qshot._get_app_from_parent(self).page()
			if self._STATUS_CHANGED:
				page.reloadGrid()
			grid = page.content.GRID if page.page_type=='Overview' else page.GRID
			grid.select_rows_by_id([self.currentEntity['id']],
			                       emit_selection_changed=True)
			self._STATUS_CHANGED = []

	def openFile(self, rv=False):
		import qshot.scratch
		reload(qshot.scratch)
		launch, path = qshot.scratch.openFileComand2016(self.currentEntity, rv=rv,
		                                                force_external_app=True)
		if launch=='missing':
			import qshot.gui.widgets.filepath_widgets as filepath_widgets
			filepath_widgets.show_missing_file_warning(self, path,
			                                           self.currentEntity['format'],
			                                           showing_cache=False)


class ToolBar(imageviewer.ToolBar):
	signal_setStatus = QtCore.Signal(str, int)
	signal_set_task_value = QtCore.Signal(dict)

	def build(self):
		self.setMaximumHeight(30)
		self._addQshotButton()
		self._addNavButtons()
		self.addSeparator()
		self._addQshotButtons()
		self._addZoomButtons()
#		self.setStyleSheet("QToolButton:checked {background-color:rgb(200,100,100);"
#		                   "                     border: 1px solid rgb:33,33,33)}")
		self.setStyleSheet("QToolButton:checked {background-color:rgb(100,100,100)}")

	def _addQshotButtons(self):
		statuses = config_tasks.GALLERY_STATUSES
		self._statusActions = {}
		for status, shortcut in (('ign','i'), ('rev','t'),('view','v'),
		                         ('vwd','d'),('rej','x'), ('apr','a')):
			status = statuses[status]
			tooltip = status.name
			#tooltip = status.name + ' (Alt+%s)' % shortcut.capitalize()
			self._statusActions[status.code] = \
			    qth.makeAction(self, status.name,
			                   lambda x, st=status: self.setStatus(st),
			                   status.icon,
			                   tooltip=tooltip,
			                   checkable=True,
			                   shortcut = 'Alt+%s' % shortcut)
		self._statusActions['rev'].setChecked(True)

		self._actionGroup = QtGui.QActionGroup(self)
		for st in self._statusActions.values():
			self._actionGroup.addAction(st)

		self._taskButton = qtw.PushButton(self, 'Set Task Status  ',
		                            icon=qicons.shotgun.Task.getQIcon())
		self._taskMenu = TaskStatusMenu(self, None)
		self._taskButton.setMenu(self._taskMenu)
		self.addWidget(self._taskButton)


		spacer = QtGui.QWidget(self)
		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		self.addWidget(spacer)

		qth.makeAction(self, 'Open', lambda *x: self._mainWindow.openFile(),
		               icon=None, tooltip='Open in default Application. Shortcut: V', shortcut='v')
		qth.makeAction(self, 'Rv', lambda *x: self._mainWindow.openFile(rv=True),
		               icon=None, tooltip='Open in Rv. Shortcut: R', shortcut='r')

	def setCheckedStatusButton(self, status):
		if not status:
			for ac in self._statusActions.values():
				ac.setChecked(False)
		else:
			if not isinstance(status, basestring):
				status = status['code']
			self._statusActions[status].setChecked(True)

	def setStatus(self, status):
		import qshot.scratch
		reload(qshot.scratch)
		self.setCheckedStatusButton(status)
		qshot.scratch.setGalleryStatus(self, status)


class TaskStatusMenu(assetfile_menu.TaskStatusMenu):
	def showEvent(self, event):
		window = self.parent().parent()
		self._selected = window.currentEntity
		super(TaskStatusMenu, self).showEvent(event)



def load(parent, images, startAt, closeOnEscapePressed=True, launchNewOnDoubleClick=False):
	app = qshot._get_app_from_parent(parent)
	mainWindow = app.window
	mainWindow._imageViewers['gallery'] = None

	if not mainWindow._imageViewers['gallery']:
		imageViewer = MediaViewer(mainWindow, images,
		                          startAt = startAt,
		                          mainWindow = mainWindow,
		                          closeOnEscapePressed=closeOnEscapePressed,
		                          launchNewOnDoubleClick=launchNewOnDoubleClick)
		imageViewer._attachToMainWindow()
		mainWindow._imageViewers['gallery'] = imageViewer
		imageViewer.toolbar._taskMenu.signal_set_task_value.connect(
	        lambda x: parent.setTaskStatus(**x))
	else:
		imageViewer = mainWindow._imageViewers['gallery']
		#self.imageViewer.jumpTo(startAt)
		imageViewer.images = images
		imageViewer.startAt = startAt
		imageViewer.jumpTo(startAt)
		imageViewer.raise_()
		imageViewer._imageViewer.fitToWindow(force=True)
		imageViewer._showInMainWindow()

	return imageViewer


if __name__ == '__main__':
	from qshot import Path
	from qshot.qt.launch import launch
	launch(MediaViewer, parent=None,
		   images=[r"G:\hakkebakke\footage\q022.0\shots\q022.0_s004.0\output_comp\Cappelen\q022.0_s004.0_comp_v001_5k_for_print.0021.jpg"],
		   dark=True)