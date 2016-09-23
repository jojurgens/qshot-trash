import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.imageviewer as imageviewer
import qshot.config_tasks as config_tasks

class MainWindow(imageviewer.MainWindow):

	def _addToolBar(self):
		self.toolbar = ToolBar(self, self._imageViewer, self)

class ToolBar(imageviewer.ToolBar):
	signal_setStatus = QtCore.Signal(str, int)
	def build(self):
		self.setMaximumHeight(30)
		if self._mainWindow:
			self._addQshotButton()
		self._addNavButtons()
		self._addQshotButtons()

	def _addQshotButtons(self):
		statuses = config_tasks.GALLERY_STATUSES
		spacer = QtGui.QWidget(self)
		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,
		                     QtGui.QSizePolicy.Expanding)
		self.addWidget(spacer)
		self._statusActions = {}
		for status, shortcut in (('ign','i'), ('rev','t'),('view','v'),
		                         ('vwd','d'),('apr','a')):
			status = statuses[status]
			tooltip = status.name + ' (Alt+%s)' % shortcut.capitalize()
			self._statusActions[status.code] = \
			    qth.makeAction(self, status.name,
			                   lambda st=status: self.setStatus(status),
			                   status.icon, tooltip=tooltip, checkable=True)
		self._statusActions['rev'].setChecked(True)
		self._actionGroup = QtGui.QActionGroup(self)
		for st in self._statusActions.values():
			self._actionGroup.addAction(st)
		self.setStyleSheet("""
		QToolButton:checked {background-color:rgb(100,100,100)}""")

	def setStatus(self, status):
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.setGalleryStatus(self, status)






if imageviewer.PARENT_TO_MAIN_WINDOW:
	def load(parent, owner, images, startAt, closeOnEscapePressed=True, launchNewOnDoubleClick=False):
		app = qshot._get_app_from_parent(parent)
		window = app.window
		if not hasattr(window, '_imageViewer'):
			imageViewer = MainWindow(window, images, startAt,
			                         mainWindow = window,
			                         closeOnEscapePressed=closeOnEscapePressed,
			                         launchNewOnDoubleClick=launchNewOnDoubleClick)
			imageViewer._attachToMainWindow()
			window._imageViewer = imageViewer
		else:
			imageViewer = window._imageViewer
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