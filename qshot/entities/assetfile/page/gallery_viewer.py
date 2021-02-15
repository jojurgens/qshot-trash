import os
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt, isdeleted
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
import qshot.qt.mediaviewer as mediaviewer
import qshot.config.tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu

import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)
LOG = _loggers.getLogger(_LOGNAME)

class GalleryViewer(mediaviewer.MediaViewer):
	# Use __log, not _log - to have logger separate from MediaViewer
	__log = _loggers.getLogger(_LOGNAME+'.GalleryViewer')
	_parentWindow = None
	signal_command = QtCore.Signal(str, object)

	def __init__(self, *args, **kwargs):
		self.__log.debug('')
		self._separateWindow = kwargs.pop('separateWindow', False)
		mediaviewer.MediaViewer.__init__(self, *args, **kwargs) # super
		self._statusChanged = []

	def _addToolBar(self):
		tb = ToolBar(self, self._imageViewer, self,
		             separateWindow=self._separateWindow)
		tb.toggleFullscreen.connect(self.toggleFullscreen)
		tb.signal_command.connect(self.signal_command)
		return tb

	def hideEvent(self, event):
		self.__log.debug('')
		super(GalleryViewer, self).hideEvent(event)
		if self._statusChanged:
			statusdata = [{'id':id, 'status': value['code']}
			              for id,value in self._statusChanged]
			self.currentParentHack.pageGrid.inject_update_records('status', statusdata)
		self._statusChanged = []

	def openFile(self, rv=False):
		self.__log.debug('')
		self._debug_info()
		import qshot.scratch
		launch, path = qshot.scratch.openFileComand2016(self.currentEntity, rv=rv,
		                                                force_external_app=True)
		if launch=='missing':
			import qshot.gui.widgets.filepath_widgets as filepath_widgets
			filepath_widgets.show_missing_file_warning(self, path,
			                                           self.currentEntity['format'],
			                                           showing_cache=False)

	def _debug_info(self):
		errlog = super(GalleryViewer, self)._debug_info()
		if all(['ID' in x for x in self.mediaItems]):
			errlog['#mediaItems'] = [x['ID'] for x in self.mediaItems]
			if self.currentImage > len(self.mediaItems)-1:
				errlog['#self.currentImage OUT OF RANGE'] = True
			else:
				errlog['#currentItem'] = self.mediaItems[self.currentImage]['ID']
		else:
			errlog['#message'] = 'ID key not in entity'
			try:
				errlog['#mediaItems'] = [(x['id'],x['code']) for x in self.mediaItems]
			except:
				pass
		return errlog


##	def settingChanged(self, data):
##		separate_window = data.get(c.mediaviewer_separate_window)
##		reuse_window = data.get(c.mediaviewer_reuse_window)
##
##		if separate_window is True:
##			self._attachToMainWindow
##			self._parentWindow = QtGui.QMainWindow(self.parent())
##			self._parentWindow.setCentralWidget(self)
##			self._parentWindow.show()
##			self._restoreMainWindow()
##		elif separate_window is False:
##			self._attachToMainWindow()
##			if self._parentWindow:
##				self._parentWindow.close()
##				self._parentWindow.deleteLater()



class ToolBar(mediaviewer.ToolBar):
	signal_setStatus = QtCore.Signal(str, int)
	signal_viewerSetTaskStatus = QtCore.Signal(dict)
	signal_command = QtCore.Signal(str, dict)
	__log = _loggers.getLogger(_LOGNAME+'.ToolBar')

	def build(self, separateWindow=False):
		##self.__log.nag('')
		self.setMaximumHeight(30)
		separateWindow = ((separateWindow or
		                   self.app18.global_config.mediaviewer.get(c.mediaviewer_separate_window)))
		if not separateWindow:
			self._returnToParentButton()
		self._addNavButtons()
		self.addWidget(QtGui.QLabel(' '))

		self._statusButtons()
		self._addZoomButtons()

		if c.mediaviewer_enableStuff:
			butt = QtGui.QPushButton('Settings')
			butt.setFlat(False)
			self.addWidget(butt)
			self.settingsMenu = ToolbarSettingsMenu(butt, self.app18)
			butt.setMenu(self.settingsMenu)
		self.setStyleSheet("QToolButton:checked {background-color:rgb(100,100,100)}")

	def _returnToParentButton(self):
		"""Use when viewer is shown full size inside a parent gui"""
		butt = QtGui.QPushButton('Return to Qshot (esc) ')
		butt.setIcon(qicons.Icon(mediaviewer.ICONDIR+'return.png').QIcon)
		butt.clicked.connect(lambda: self.parent()._restoreMainWindow())
		self.app18.gui.set_widget_stylesheet('blueButton', butt)
		self.addWidget(butt)

	def _statusButtons(self):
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
		self._taskMenu.signal_viewerSetTaskStatus.connect(
		    lambda x: self.signal_command.emit(c.GALLERY_SET_TASK_STATUS, x))
		self._taskButton.setMenu(self._taskMenu)
		self.addWidget(self._taskButton)

		spacer = QtGui.QWidget(self)
		spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		self.addWidget(spacer)

		qth.makeAction(self, 'Open', lambda *x: self._parentWindow.openFile(),
		               icon=None, tooltip='Open in default Application. Shortcut: V', shortcut='v')
		qth.makeAction(self, 'Rv', lambda *x: self._parentWindow.openFile(rv=True),
		               icon=None, tooltip='Open in Rv. Shortcut: R', shortcut='r')

	def setCheckedStatusButton(self, status):
		self.__log.debug('')
		if not status:
			for ac in self._statusActions.values():
				ac.setChecked(False)
		else:
			if not isinstance(status, basestring):
				status = status['code']
			self._statusActions[status].setChecked(True)

	def setStatus(self, status):
		self.__log.debug('')
		# hacky shit - store what statuses have been changed, so that
		# Gallery grid can be updated when Viewer is hidden
		self.setCheckedStatusButton(status)

		parent = self.parent()
		currentEntity = parent.currentEntity
		currentEntity['status'] = str(status)
		import qshot.sql.model as m
		record = m.Assetfile.find_one(m.Assetfile.id==parent.currentEntity['id'])
		record.status = status.code
		self.signal_setStatus.emit(status.code, 0)
		self.signal_command.emit(c.MEDIAVIEWER_STATUSCHANGED,
		                         {'entities': [currentEntity],
		                          'status': status})


class TaskStatusMenu(assetfile_menu.TaskStatusMenu):
	def showEvent(self, event):
		window = self.parent().parent()
		self._selected = window.currentEntity
		super(TaskStatusMenu, self).showEvent(event)


def showFloaters(parent, mediaItems):
	if not hasattr(parent, 'floaterWindow'):
		viewer = mediaviewer.FloatersWindow(None, fuckLayout=False)
		viewer._parent = parent
		viewer.setAttribute(Qt.WA_TranslucentBackground, True);
		viewer.setWindowFlags(QtCore.Qt.CustomizeWindowHint)
		viewer.setWindowFlags(QtCore.Qt.FramelessWindowHint)
		parent.floaterWindow = viewer
	else:
		viewer = parent.floaterWindow
		# Hack to make new image show up, jkust close the FloaterWindow,
		# then show it again after loading
		viewer.close(deleteViewers=False)

	for item in mediaItems:
		viewer.addImage(item['path'])
	parent.floaterWindow.show()
	parent.floaterWindow.raise_()
	return parent.floaterWindow

##def loadStandaloneFloaters(mediaItems):
##	images = [x['path'] for x in mediaItems]
##	command = '{python} "{pyw}" "{images}"'\
##	    .format(python=qshot._PYTHONW,
##	            pyw = qshot.ROOT+'/qt/mediaviewer/floaters.pyw',
##	            images = '" "'.join(images))
##	from qshot.lib.helpers import subprocess
##	subprocess(command)
##	print command

def load(parent, mediaItems, startAt=0,
         closeOnEscapePressed=True, newWindow=False,
         floatingImages = True, showGalleryStatusWidgets=True):
	"""Run Floaters in a separate process"""
	args = locals().copy()
	LOG.notice('GalleryViewer: load %i items, start at %s' % (len(mediaItems), startAt))

	app = qshot.core.get_app_from_parent(parent)
	if app: # rvbug
		conf = app.global_config.mediaviewer
		separate_window = newWindow or conf.get('separate_window')
	else:
		separate_window = newWindow

	if separate_window:
		return loadSeparateWindow(app=app, **args)

	mainWindow = app.window
	assert parent.objectName()
	LOG.nag('GalleryViewer parent is %s (%s)' % (parent.objectName(), parent))
	viewers = mainWindow._dialogs['imageViewers']
	if not viewers['gallery']:
		LOG.info('Build GalleryViewer')
		viewer = GalleryViewer(mainWindow, app=app,
		                       mediaItems=[],
	                           startAt = startAt,
	                           parentWindow = mainWindow,
	                           closeOnEscapePressed=closeOnEscapePressed,
		                       objectname2018 = parent.objectName()+'/GalleryViewer')
		viewer._attachToMainWindow()
		viewers['gallery'] = viewer
		viewer.toolbar._taskMenu.signal_viewerSetTaskStatus.connect(
	        lambda x: parent.setTaskStatus(**x))
		# Command to reparent viewer immediately when user changes preferences. Too much hassle
		##if c.mediaviewer_enableStuff:
		##	viewer.toolbar.settingsMenu.settingChanged.connect(viewer.settingChanged)
		LOG.debug('Add %i items, start at %i' % (len(mediaItems), startAt))
		viewer.addMedia(mediaItems, startAt)
	else:
		LOG.debug('Reuse existing GalleryViewer')
		viewer = viewers['gallery']
		viewer._showInMainWindow()

		viewer._firstShow = False # hack to ensure image fits to window
		LOG.debug('Add %i items, start at %i' % (len(mediaItems), startAt))
		viewer.addMedia(mediaItems, startAt)
		viewer.currentParentHack = parent
	return viewer

def loadSeparateWindow(parent, mediaItems, startAt=0, app=None, newWindow=None,
                       closeOnEscapePressed=False, launchNewOnDoubleClick=False,
                       floatingImages = True, showGalleryStatusWidgets=True):
	LOG.debug('Load viewer in separate window')
	if not app:
		app = qshot.core.get_app_from_parent(parent)
	mainWindow = app.window

	allViewers = mainWindow._dialogs['imageViewers']
	if allViewers['gallery_windows'] is None:
		allViewers['gallery_windows'] = WindowList()

	conf = app.global_config.mediaviewer

	reuse_window = conf.get(c.mediaviewer_reuse_window, True)
	separate_window = conf.get(c.mediaviewer_separate_window, True)

	visibleWindows = allViewers['gallery_windows'].getVisibleWidgets()

	if not reuse_window or not visibleWindows or newWindow:
		name = '%s/GalleryViewer/%i' % (parent.objectName(), allViewers['gallery_windows'].count)
		viewer = GalleryWindow(mainWindow, app=app,
		                       mediaItems=[''],
	                           startAt = 0,
	                           parentWindow = mainWindow,
	                           closeOnEscapePressed = closeOnEscapePressed,
		                       separateWindow = True,
		                       objectname2018 = name)
		allViewers['gallery_windows'].add(viewer)
		viewer.resize(950, 650)
	else:
		viewer = visibleWindows[-1]
		viewer._firstShow = False # hack to ensure image fits to window

	LOG.debug('Add %i items, start at %i' % (len(mediaItems), startAt))
	viewer._viewer.addMedia(mediaItems, startAt)
	viewer.show()
	return viewer

class GalleryWindow(QtGui.QDialog):
	signal_command = QtCore.Signal(str, dict)
	def __init__(self, parent, **kwargs):
		super(GalleryWindow, self).__init__(parent)
		#self.setWindowFlags(Qt.WindowMaximizeButtonHint|Qt.WindowMinimizeButtonHint)
		self._viewer = GalleryViewer(self, **kwargs)
		self._viewer.mediaChanged.connect(self.setWindowTitle)
		self._viewer.signal_command.connect(self.signal_command)
		if isinstance(self, QtGui.QMainWindow):
			self.setCentralWidget(self._viewer)
		else:
			self._mainLayout = QtGui.QHBoxLayout(self)
			self.setLayout(self._mainLayout)
			self._mainLayout.addWidget(self._viewer)
		self._preserve = True

	def closeEvent(self, event):
		self._viewer.destroyPlayer()
		self.hide()
		if self._preserve:
			event.ignore()
		else:
			super(GalleryWindow, self).closeEvent(event)

	def reject(self):
		self._viewer.destroyPlayer()
		super(GalleryWindow, self).reject()

	def setWindowTitle(self, path):
		name = os.path.basename(path)
		try:
			# Assetfile hack
			if self._viewer.currentEntity.get('link_code'):
				name = u'%s: %s' % (self.currentEntity['link_code'], name)
		except TypeError:
			pass
		super(GalleryWindow, self).setWindowTitle(name)


class WindowList(object):
	def __init__(self):
		self.members = []
		self.count = 0

	def cleanup(self):
		existing = [v for v in self.members if not isdeleted(v)]
		hidden = [w for w in self.members if not w.isVisible()]
		for w in hidden[:-1]:
			#QtGui.QMainWindow(w.__class__, w).close()
			w._preserve = False
			w.close()
			self.members.pop(self.members.index(w))

	def add(self, widget):
		self.count += 1
		self.members.append(widget)

	def getVisibleWidgets(self):
		self.cleanup()
		visible = [w for w in self.members if w.isVisible()]
		if not visible and self.members:
			return self.members
		return visible

import qshot.gui.main_config as main_config
class ToolbarSettingsMenu(main_config.SettingsMenu):
	_what = 'mediaviewer'
	def __init__(self, parent, app):
		qshot.constants.app_check_need
		super(ToolbarSettingsMenu, self).__init__(parent, app, None)
		self.app18 = qshot.connect_app2018(self, app) # app_check_need

	def build(self):
		settings = self.settings()
		self_actions = {}
		self.createAction('Show in Separate Window',
		                  key = c.mediaviewer_separate_window, actionGroup=None)
		self.createAction('Use Same Window',
		                  key = c.mediaviewer_reuse_window, actionGroup=None)

		self.createAction('Knug og Knus', key='KnugOgKnus')

	def updateSettingsMenu(self):
		main_config.SettingsMenu.updateSettingsMenu(self) # super
		separateWindow = self._actions[c.mediaviewer_separate_window].isChecked()
		reuse = self._actions[c.mediaviewer_reuse_window]
		reuse.setEnabled(separateWindow)

class SettingsContextMenu(QtGui.QMenu):
	def __init__(self, parent, app):
		super(SettingsContextMenu, self).__init__(parent)
		self.setTitle("Viewer Settings")
		self.app18 = app # Don't connect menu to app; it is recreated every time it is shown
		if hasattr(self.app18.global_config, 'mediaviewer'):
			conf = self.app18.global_config.mediaviewer
			qth.makeAction(self, 'Show in Separate Window',
				           callback = lambda x: self.setValue(c.mediaviewer_separate_window, x),
				           checkable = True,
				           checked = conf.get(c.mediaviewer_separate_window))
			qth.makeAction(self, 'Reuse Same Window',
				           callback = lambda x: self.setValue(c.mediaviewer_reuse_window, x),
				           checkable = True,
				           checked = conf.get(c.mediaviewer_reuse_window),
				           enabled = conf.get(c.mediaviewer_separate_window))
		else:
			qth.makeAction(self, 'ERROR j48s')

	def setValue(self, key, value):
		self.app18.global_config.mediaviewer[key] = value


if __name__ == '__main__':
	from qshot import Path
	from qshot.qt.launch import launch
	launch(GalleryViewer, parent=None,
		   mediaItems=[r'D:\E\PYTHON\gillian\4o4G1N8.jpg',
	               r'C:\qvisten_pipeline\qshot-dev\qshot\qt\vlc\q038.0_s007.0_layout_v001.mov',
	               r"E:\1920 1920s - A Journey To Mars (CCCP).jpg"],
		   dark=True)