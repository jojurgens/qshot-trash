import time

import qshot
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot.configg import gui as GUI_CONFIG
from qshot.qt.widgets.stateful import _SplitterWithCustomHandle
from qshot.entities.movie.page.movie_widgets import MoviePanel, GigaPanel
from qshot.entities.note.note_application import NoteGuiApp

class Panels(object):
	def __init__(self, page):
		pass

class SidebarRight(QtGui.QWidget):
	def __init__(self, parent, page, app18, objectName='MoviePanel'):
		super(SidebarRight, self).__init__(parent)
		assert parent is not None
		self.DICT = self.__dict__
		tm = time.time()
		self.setObjectName(objectName)

		self.page = page
		self.app18 = qshot.connect_to_app(self, app18)
		self._vlcHeight = self.settings().get('vlcHeight', 200)
		self._shown = False

		self._buildNotePanel(page)
		self.infoPanel = GigaPanel(self, self.noteApp18)
		self.mediaPanel = app18.vlc_widget(self)
		self.mediaPanel.setContentsMargins(0, 0, 0, 0)
		self._buildTabWidget()

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.setContentsMargins(0, 0, 0, 0)
		self.mainLayout.setContentsMargins(0, 0, 0, 0)

		self.titleWidget = TitleWidget(self, page)

		self.splitter = _SplitterWithCustomHandle(self)
		self.splitter.setOrientation(Qt.Vertical)

		self.mainLayout.addWidget(self.titleWidget)
		self.mainLayout.addWidget(self.splitter)

		#TAB.currentChanged.connect(self._onSwitchTabsRight)

		self.splitter.addWidget(self.mediaPanel)
		self.splitter.addWidget(self.tabWidget)
		print 'BUILT RIGHT PANE IN', round(time.time()-tm, 3)

##	def setContext(self, entity):
##		if not entity:
##			self.noteApp18.clear_context()
##			self.activityPanel.clear()
##			self.setTitle(None)



	def _onSwitchTabsRight(self, tabnum):
		activeTab = self.sidebar_right_tabwidget.currentWidget()
		selected = self.get_selected_entities(quiet=True)
		className = activeTab.__class__.__name__
		if className == 'NoteWidget':
			if selected:
				# stupid ugly hack shit
				self._loadManager.loadNotes(selected[0])
			else:
				self.noteApp.clear_context()
				self.notePanel.box.clearNoteEdit() # breakpoint 2017-04-16
		elif className=='MoviePanel':
			if selected:
				self._loadManager.loadMoviePanel(selected[0])
			else:
				activeTab.clear()
		elif activeTab.__class__.__name__=='DetailsForm':
			self
		else:
			if 'project_details_form' in str(activeTab):
				warnings.warn('project_details_form.DetailsForm has no load method')
				return
			activeTab.load(selected)
			try:
				self.notePanel.headerWidget.titleLabel.setText('\n'+selected[0]['code'])
			except:
				pass


	def _ensureNotepanelVisible(self):
		if (self.sidebar_right_tabwidget\
		   and 'qshot.entities.note' not in str(self.sidebar_right_tabwidget.currentWidget()))\
		   or (not self.notePanel \
			   or self.notePanel.width() < 50):
			# Ensure that panel is showing
			splitter = self.notePanel.parent().parent().parent().parent().parent()
			sizes = splitter.sizes()
			splitter.setSizes([sizes[0]-300, 300])
			self.sidebar_right_tabwidget.setCurrentWidget(self.notePanel)
			self.noteApp.set_context(self.selectedEntities()[0])
			#self.notePanel._on_hotkey_pressed(hotkey)
			#QtGui.QApplication.processEvents()

	def _buildNotePanel(self, page):
		noteApp = NoteGuiApp(config_page = page.config_page,
	                         parent_app = self.app18,
	                         parent_widget = self,
	                         projectname = page.projectname)
		self.noteApp18 = qshot.connect_to_app(self, noteApp)
		self.notePanel = self.noteApp18.build(self)
		self.notePanel.headerWidget.hide()

		if page.page_type=='Note':
			def _onNoteUpdated(page, action, data):
				page.GRID.injectRows([x.extract() for x in data])
			self.self.noteApp18.signals.note_updated.connect(
			    lambda *x: _onNoteUpdated(self, *x))

	def _buildTabWidget(self):
		self.tabWidget = SidebarRightTabs(self,
		                                  self.objectName()+'/tabs',
		                                  paintTearoffButton=False)
		self.tabWidget.setTabPosition(QtGui.QTabWidget.East)
		self.tabWidget.setDocumentMode(GUI_CONFIG.look['documentMode'])
		self.tabWidget.addTab(self.notePanel, 'Notes')
		self.tabWidget.addTab(self.infoPanel, 'Info')

	#def buildNotePane(self):

	def showEvent(self, event):
		if self.app18._destroy_vlc:
			if self.mediaPanel is None:
				self.mediaPanel = self.app18.vlc_widget(self)
				self.splitter.insertWidget(0, self.mediaPanel)
		elif self.mediaPanel not in self.splitter.children():
			self.splitter.insertWidget(0, self.mediaPanel)

		if not self._shown:
			height = self.height()
			if self._vlcHeight > height:
				self._vlcHeight = height - 150
			self.splitter.setSizes([self._vlcHeight,
			                        height-self._vlcHeight])
		super(SidebarRight, self).showEvent(event)

	def hideEvent(self, event):
		self._vlcHeight = self.mediaPanel.height()
		if self.app18._destroy_vlc and self.mediaPanel:
			self.destroyVlcWidget()
		elif self.mediaPanel in self.splitter.children():
			self.mediaPanel.openFile('')
			self.mediaPanel.hide()
		super(SidebarRight, self).hideEvent(event)

	def destroyVlcWidget(self):
		"""
		Delete the Vlc widget. We do this each time the parent widget is
		hidden, since it messes with the preview when hovering over the Qshot
		icon in Windows TaskBar"""
		# Oh lordie Lord, I hope this works...
		print 'DESTROYED', self.mediaPanel.mediaPlayer
		self.mediaPanel.hide()
		self.mediaPanel.mediaPlayer.release()
		self.mediaPanel.deleteLater()
		self.mediaPanel =  None

	def setTitle(self, entity, notes=None):
		if entity and isinstance(entity, (list,tuple)):
			entity = entity[0]
		if entity:
			self.titleWidget.setText(entity['code'])
		else:
			self.titleWidget.setText('')

	def clear(self):
		if self.mediaPanel:
			self.mediaPanel.openFile('')
		self.noteApp18.clear_context(refresh_gui=False)

	def getMovie(self, entity):
		if entity['entity_type']=='Movie':
			return entity['path_base']
		elif entity['entity_type']=='Shot':
			ppaths = prp.ProjectPaths(entity['projectname'],
			                          entity['code'][:6],
			                          entity['code'][:13], # ok
			                          step=entity['version_latest']['step'])
			return ppaths.movie_shot

	def save_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		if self.mediaPanel:
			self._vlcHeight = self.mediaPanel.height()
		data = {'vlcHeight': self._vlcHeight}
		qsettings.setValue('widgets///'+self.objectName(), data)
		return qsettings, data

	def settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self.objectName(), {})

	def visiblePanels(self):
		panels = []
		if self.notePanel.isVisible() and self.notePanel.width() > 10:
			panels.append('Note')
		if self.infoPanel.isVisible() and self.infoPanel.width() > 10:
			panels.append('Info')
		if self.mediaPanel.isVisible() and self.mediaPanel.height() > 10:
			panels.append('Media')
		return panels


def initNoteApp(self):
	import qshot.entities.note.note_application as note_application
	# hacky - when on note page, pass the main app, in order to do reload and stuff
	# maybe apps should just be QObject and pass signals. Nooo
	#parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
	noteApp = note_application.NoteGuiApp(config_page = self.config_page,
                                          parent_app = self.APP,
                                          parent_widget = self.widget,
                                          projectname = self.projectname)
	return noteApp

def buildNotePanel(self):
	# TOTAL GODDAMN REFACTOR 2016-09-14
	tm = time.time()
	if not hasattr(self, 'noteApp'):
		self.noteApp = initNoteApp(self)
	self.note_widget = self.noteApp.build(self.widget)
	loggers.time_build(tm, 'note widget')

	if self.page_type=='Note':
		def _onNoteUpdated(self, action, data):
			self.GRID.injectRows([x.extract() for x in data])
		self.noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))
	return self.note_widget


def SidebarRightTabs(*args, **kwargs):
	from qshot.gui.pages.entity_tabs import TearOffableTabWidget # Avoid circular
	class SidebarRightTabs(TearOffableTabWidget):
		def __init__(self, parent, *args, **kwargs):
			super(SidebarRightTabs, self).__init__(parent, *args, **kwargs)
	return SidebarRightTabs(*args, **kwargs)


import qshot.entities.note.note_widgets as note_widgets

class TitleWidget(QtGui.QWidget):
	#_log = register_logger(_LOGNAME+'.EllideLabel')
	def __init__(self, parent, page):
		super(TitleWidget, self).__init__(parent)
		self.setObjectName(page.objectName()+'/TitleWidget')
		self.page = page

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.titleLabel = note_widgets.EllideLabel(self)
		self.titleLabel.setText('')
		self.titleLabel.setFixedHeight(33)
		self.titleLabel.setAlignment(Qt.AlignCenter)

		self.titleLabel.setStyleSheet('font-size:15px;font-weight:bold')

		self.tearoffButton = QtGui.QPushButton('')
		self.tearoffButton.setFixedSize(QtCore.QSize(20,20))
		self.tearoffButton.setFlat(True)
		self.tearoffButton.setIcon(qicons.gui.open_in_new_window.QIcon)

		layout.addWidget(self.titleLabel)
		layout.addWidget(self.tearoffButton)

		self.tearOffMenu = QtGui.QMenu(self)
		qth.makeAction(self.tearOffMenu, 'Tear Off Media Viewer', icon=qicons.gui.open_in_new_window.QIcon)
		qth.makeAction(self.tearOffMenu, 'Tear Off Notes Panel', icon=qicons.gui.open_in_new_window.QIcon)
		qth.makeAction(self.tearOffMenu, 'Tear Off Info Panel', icon=qicons.gui.open_in_new_window.QIcon)
		self.tearOffMenu.addSeparator()
		def showOldPanelhack(*x):
			self.page.sidebar_right_tabwidget.show()
		qth.makeAction(self.tearOffMenu, 'Debug', showOldPanelhack)
		self.tearoffButton.setMenu(self.tearOffMenu)
		self.tearoffButton.setStyleSheet(GUI_CONFIG.look['stylesheets']['buttonMenu_noIndicator'])

	def setText(self, text):
		self.titleLabel.setText(text)