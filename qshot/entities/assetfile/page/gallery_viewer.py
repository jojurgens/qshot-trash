import os
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
import qshot.qt.imageviewer as imageviewer
import qshot.config_tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu

class MainWindow(imageviewer.MainWindow):
	def __init__(self, *args, **kwargs):
		super(MainWindow, self).__init__(*args, **kwargs)
		self._STATUS_CHANGED = []
		self._doSetImage_2016(kwargs['startAt'])

	def _buildImageViewer(self, startAt):
		self._imageViewer = imageviewer.ImageViewer(self, '', "View 1",
		                                            parentedToMainWindow=True)

	def _addToolBar(self):
		return ToolBar(self, self._imageViewer, self)
#		self.toolbar.signal_set_task_value.connect(
#	   	 	lambda x: self.signal_command.emit('set_task_value', x))

	def imagePath(self, num):
		img = self.images[num]
		if isinstance(img, basestring):
			return img
		return img['path']

	def switchImage(self, direction):
		num = 0
		if direction==0:
			num = self.currentImage - 1
		else:
			num = self.currentImage + 1

		if num > -1 and num < len(self.images):
			#self._imageViewer.deleteLater()
			self._doSetImage_2016(num)

	def jumpTo(self, num):
		if num > -1 and num < len(self.images):
			self._doSetImage_2016(num)

	def _doSetImage_2016(self, num):
		self.currentImage = num
		self.currentEntity = self.images[num]

		imageFormats = map(str, QtGui.QImageReader.supportedImageFormats())
		path = self.imagePath(num)
		ext = os.path.splitext(path)[-1][1:]
		if ext.lower() not in imageFormats or self.currentEntity['format']=='imseq':
			import qshot.qt.vlc
			if ext.lower() in qshot.qt.vlc.VLC_FORMATS:
				self.tabWidget.setCurrentIndex(1)
				self.vlcPlayer.openFile(path)
			else:
				pix1 = QtGui.QPixmap("S:\pipeline\qshot_storage2\misc\placeholders\gallery_fileformat.jpg")
				thumbnail = self.currentEntity['thumbnail']
				if thumbnail:
					pix2 = QtGui.QPixmap(thumbnail['thumbnail_path'])
					painter = QtGui.QPainter(pix1)
					scale = 1.5
					painter.drawPixmap(30, 30,
						               (pix2.width() * scale) +30,
						               (pix2.height() * scale) +30,
						               pix2)
					painter.end()
				self._imageViewer.pixmap = pix1
		else:
			self._imageViewer.pixmap = QtGui.QPixmap(path)
		#prinxt(num, self.imagePath(num))
		self.toolbar.setCheckedStatusButton(self.currentEntity['status'])
		name = os.path.basename(self.imagePath(num))
		if self.currentEntity['link_code']:
			name = u'%s: %s' % (self.currentEntity['link_code'], name)

		#self.setWindowTitle(name)
		if self._qshotWindow:
			self._qshotWindow.setStatusTip(name)
			self._qshotWindow.setWindowTitle(name)
		#print(self.currentEntity['ID'])

	def hideEvent(self, event):
		super(MainWindow, self).hideEvent(event)
		if self._qshotWindow:
			self._qshotWindow.setWindowTitle(self._qshotWindow._windowTitle)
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

		qth.makeAction(self, 'Open', lambda *x: self._qshotWindow.openFile(),
		               icon=None, tooltip='Open in default Application. Shortcut: V', shortcut='v')
		qth.makeAction(self, 'Rv', lambda *x: self._qshotWindow.openFile(rv=True),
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



if imageviewer.PARENT_TO_MAIN_WINDOW:
	def load(parent, images, startAt, closeOnEscapePressed=True, launchNewOnDoubleClick=False):
		app = qshot._get_app_from_parent(parent)
		qshotWindow = app.window
		import time;tm = time.time()
		print('make new ImageViewer')


		qshotWindow._imageViewers['gallery'] = None



		if not qshotWindow._imageViewers['gallery']:
			imageViewer = MainWindow(qshotWindow, images,
			                         startAt = startAt,
			                         qshotWindow = qshotWindow,
			                         closeOnEscapePressed=closeOnEscapePressed,
			                         launchNewOnDoubleClick=launchNewOnDoubleClick)
			imageViewer._attachToMainWindow()
			qshotWindow._imageViewers['gallery'] = imageViewer
			imageViewer.toolbar._taskMenu.signal_set_task_value.connect(
			    lambda x: parent.setTaskStatus(**x))

			print('------------------------IMAGEVIEWER', round(time.time()-tm, 3))
		else:
			imageViewer = qshotWindow._imageViewers['gallery']
			#self.imageViewer.jumpTo(startAt)
			imageViewer.images = images
			imageViewer.startAt = startAt
			imageViewer.jumpTo(startAt)
			imageViewer.raise_()
			imageViewer._imageViewer.fitToWindow(force=True)
			imageViewer._showInMainWindow()

		return imageViewer
##else:
##	def load(parent, owner, images, startAt, closeOnEscapePressed=True, launchNewOnDoubleClick=False):
##		if not owner.imageViewer:
##			#import qshot.qt.imageviewer as imageviewer
##
##			owner.imageViewer = MainWindow(None, images, startAt,
##			                               closeOnEscapePressed=closeOnEscapePressed,
##			                               launchNewOnDoubleClick=launchNewOnDoubleClick)
##			owner.imageViewer.resize(1000, 800)
##			owner.imageViewer.show()
##		else:
##			#self.imageViewer.jumpTo(startAt)
##			owner.imageViewer.images = images
##			owner.imageViewer.startAt = startAt
##			owner.imageViewer.jumpTo(startAt)
##			owner.imageViewer.raise_()
##			owner.imageViewer._imageViewer.fitToWindow(force=True)
##			owner.imageViewer.show()
##		return owner.imageViewer


if __name__ == '__main__':
	from qshot import Path
	from qshot.qt.launch import launch
	launch(MainWindow, parent=None,
		   images=[r"G:\hakkebakke\footage\q022.0\shots\q022.0_s004.0\output_comp\Cappelen\q022.0_s004.0_comp_v001_5k_for_print.0021.jpg"],
		   dark=True)