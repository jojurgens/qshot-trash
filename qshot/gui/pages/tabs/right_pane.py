from __future__ import division
import time

import qshot
import qshot.entities.note.widgets.text
from qshot.qt import QtGui, Qt, QtCore
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot.configg import gui as GUI_CONFIG
import qshot.projectpaths as prp
from qshot.qt.widgets.stateful import _SplitterWithCustomHandle
from qshot.entities.movie.page.movie_widgets import MoviePanel
from qshot.entities.note.note_application import NoteGuiApp
import qshot.entities.note.note_sidepanel__refactor as note
import qshot.entities.movie.page.movie_widgets as movie_widgets
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

SHOW_DEBUG_LOG_WIDGET = False

class RightPane(QtGui.QWidget):
	log = loggers.register_logger(_LOGNAME+'.RightPane')

	def __init__(self, parent, page, app18, objectName, paneConfig):
		super(RightPane, self).__init__(parent)
		assert parent is not None
		self.DICT = self.__dict__
		tm = time.time()
		self.setObjectName(objectName)

		self.page = page
		self.app18 = qshot.connect_to_app(self, app18)
		self.context = None

		self._vlcHeight = self.settings().get('vlcHeight', 200)
		self._shown = False
		self._paneConfig = paneConfig

		if SHOW_DEBUG_LOG_WIDGET:
			self.logWidget = _LogWidget(self)

		if page.page_type in ('Candidate', 'Render'):
			self.mediaPanel = None
			self.activityPanel = None
			self.notePanel = None
			self.noteApp18 = None
		else:
			self._buildNotePanel(page)
			self.activityPanel = InfoPanel(self, self.noteApp18)
			if self._paneConfig.hasMedia:
				self.mediaPanel = self.buildMediapanel()
			else:
				self.mediaPanel = None

		self.tabWidget = self._buildTabWidget()
		self.tabWidget.currentChanged.connect(
		    lambda *x: self.setContext(self.context))

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.titleWidget = TitleWidget(self, page)

		self.splitter = _SplitterWithCustomHandle(self)
		self.splitter.setOrientation(Qt.Vertical)

		self.mainLayout.addWidget(self.titleWidget)
		self.mainLayout.addWidget(self.splitter)

		#TAB.currentChanged.connect(self._onSwitchTabsRight)

		if paneConfig.hasMedia:
			self.splitter.addWidget(self.mediaPanel)
			self.mediaPanel.setContentsMargins(0, 0, 0, 5)# ltrb
		self.splitter.addWidget(self.tabWidget)

		self.setContentsMargins(10, 0, 5, 0)
		self.mainLayout.setContentsMargins(0, 0, 0, 0)
		if self.notePanel:
			self.notePanel.setContentsMargins(0, 5, 0, 0)# ltrb
		print 'BUILT RIGHT PANE IN', round(time.time()-tm, 3)

		if SHOW_DEBUG_LOG_WIDGET:
			self.splitter.addWidget(self.logWidget)


	def setContext(self, context, force=False):
		self.log.debug('')

		if context is None:
			return
		try:
			entity = context.entity
		except:
			entity = context
		if hasattr(self, 'renderInfoPanel'):
			self.renderInfoPanel.load(entity)
			return
		if not self.noteApp18:
			return
		if not entity:
			self.noteApp18.clear_context()
			#self.notePanel.box.clearNoteEdit()
			self.activityPanel.clear()
			self.setTitle(None)
			self.context = None
		else:
			visiblePanels = self.visiblePanels()
			refreshGui = 'Note' in visiblePanels or force
			ctx = self.noteApp18.set_context(entity, refresh_gui=refreshGui)
			self.context = ctx
			notes = ctx.notes

			if 'Activity' in visiblePanels or force:
				# Hack @40923: Pass page so we can do all the statistics/info stuff
				self.activityPanel.loadInfoPanel(entity, notes, self.page)

			if self._paneConfig.hasMedia and ('Media' in visiblePanels or force):
				movie = self.getMovie(entity)
				if self.mediaPanel.vlcInstance:
					self.mediaPanel.openFile(movie)
				else:
					# Vlc widget not built yet - just store the path to the movie
					# so that it will be loaded if the widget is built
					self.mediaPanel.setDeferredMovie(movie)

				if entity['entity_type']=='Version':
					self.mediaPanel.gui.filmStripWidget.setThumbnail(entity)
				elif entity['entity_type']=='Shot':
					if entity['version_latest']=="deferred_load":
						self.mediaPanel.gui.filmStripWidget.setThumbnail(None)
					else:
						self.mediaPanel.gui.filmStripWidget.setThumbnail(entity['version_latest'])
				else:
					# Seems this may get called when clicking a Gallery item.
					# Perhaps we do want to load the item in the sidebar, but
					# we'll deal with that later
					self.setTitle(entity)
					return
				self.mediaPanel.gui.filmStripWidget.repaint()
				setVlcStyleSheet(self.mediaPanel)
			self.setTitle(entity)

	def _ensureNotepanelVisible(self):
		self.log.debug('')
		if self.width() < 50:
			splitter = self.parent().parent()
			sizes = splitter.sizes()
			splitter.setSizes([splitter.width()-300, 300])
			if self.context:
				self.setContext(self.context)
		if 'Note' not in self.visiblePanels():
			self.tabWidget.setCurrentIndex(0)

	def _buildNotePanel(self, page):
		self.log.debug('')
		noteApp = NoteGuiApp(config_page = page.config_page,
	                         parent_app = self.app18,
	                         parent_widget = self,
	                         projectname = page.projectname)
		self.noteApp18 = qshot.connect_to_app(self, noteApp)
		self.notePanel = self.noteApp18.build(self)
		self.notePanel.headerWidget.hide()

		if page.page_type=='Note':
			# This is redundant - the grid is hidden on note page. But let's not risk any side effects
			def _onNoteUpdated(page, action, data):
				# Bugfix #3427
				page.notePanel.GRID.injectRows([x.extract() for x in data])
			self.noteApp18.signals.note_updated.connect(
			    lambda *x: _onNoteUpdated(self, *x))

	def _buildTabWidget(self):
		self.log.debug('')
		tabw = SidebarRightTabs(self,
		                        self.objectName()+'/tabs',
		                        paintTearoffButton=False)
		tabw.setTabPosition(QtGui.QTabWidget.East)
		tabw.setDocumentMode(GUI_CONFIG.look['documentMode'])
		tabw.addTab(self.notePanel, qicons.qshot.Note.QIcon, 'Notes')
		tabw.addTab(self.activityPanel, qicons.qshot.info.QIcon, 'Info')
		return tabw

	def buildMediapanel(self):
		self.log.debug('')
		import qshot.qt.mediaviewer.vlc as vlc
		mediaPanel = vlc.PlayerWithFilmstrip(self, self.app18, embedded=True)
		if hasattr(self, 'splitter'):
			self.splitter.insertWidget(0, self.mediaPanel)
		if SHOW_DEBUG_LOG_WIDGET and self.logWidget:
			mediaPanel.somethingHappened.connect(self.logWidget.update)
		return mediaPanel

	def showEvent(self, event):
		self.log.debug('')
		if self._paneConfig.hasMedia:
			if qshot.config.DESTROY_VLC:
				if self.mediaPanel is None:
					self.mediaPanel = self.buildMediapanel()
			elif self.mediaPanel not in self.splitter.children():
				self.splitter.insertWidget(0, self.mediaPanel)

			if not self._shown:
				height = self.height()
				if self._vlcHeight > height:
					self._vlcHeight = height - 150
				self.splitter.setSizes([self._vlcHeight,
			                            height-self._vlcHeight])
		super(RightPane, self).showEvent(event)

	def hideEvent(self, event):
		self.log.debug('')
		if self._paneConfig.hasMedia:
			self._vlcHeight = self.mediaPanel.height()
			if qshot.config.DESTROY_VLC and self.mediaPanel:
				# Delete the Vlc widget when parent widget is hidden. The VLC player
				# messes with the preview when hovering over the Qshot icon in Windows TaskBar,
				# so we're trying this, but it doesn't appear to help much
				self.destroyVlcWidget()
			elif self.mediaPanel in self.splitter.children():
				self.mediaPanel.openFile('')
		super(RightPane, self).hideEvent(event)

	def destroyVlcWidget(self):
		"""
		Delete the Vlc widget. We do this each time the parent widget is
		hidden, since it messes with the preview when hovering over the Qshot
		icon in Windows TaskBar"""
		# Oh lordie Lord, I hope this works...
		self.log.info('')
		self.mediaPanel.destroyInstance()
##		self.mediaPanel.hide()
##		if self.mediaPanel.mediaPlayer:
##			self.mediaPanel.mediaPlayer.release()
##		self.mediaPanel.deleteLater()
##		self.mediaPanel =  None

	def setTitle(self, entity):
		if entity and isinstance(entity, (list,tuple)):
			entity = entity[0]
		if entity:
			self.titleWidget.setText(entity['code'])
		else:
			self.titleWidget.setText('')

	def clear(self):
		self.log.debug('')
		if self.mediaPanel:
			self.mediaPanel.openFile('')
		self.noteApp18.clear_context(refresh_gui=False)

	def getMovie(self, entity):
		if not entity:
			return None
		if entity['entity_type']=='Movie':
			return entity['path_base']
		elif entity['entity_type']=='Shot':
			if entity['version_latest'] in ('deferred_load', '', None):
				return None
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
		if self.activityPanel.isVisible() and self.activityPanel.width() > 10:
			panels.append('Activity')
		if self.mediaPanel and self.mediaPanel.isVisible() and self.mediaPanel.height() > 10:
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


def SidebarRightTabs(*args, **kwargs):
	from qshot.gui.pages.entity_tabs import TearOffableTabWidget # Avoid circular
	class SidebarRightTabs(TearOffableTabWidget):
		def __init__(self, parent, *args, **kwargs):
			super(SidebarRightTabs, self).__init__(parent, *args, **kwargs)
	return SidebarRightTabs(*args, **kwargs)


import qshot.entities.note.widgets as note_widgets

class TitleWidget(QtGui.QWidget):
	#_log = register_logger(_LOGNAME+'.EllideLabel')
	def __init__(self, parent, page):
		super(TitleWidget, self).__init__(parent)
		self.setObjectName(page.objectName()+'/TitleWidget')
		self.page = page

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)

		self.titleLabel = qshot.entities.note.widgets.text.EllideLabel(self)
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
		self.tearoffButton.hide() # doesnt work yet

	def setText(self, text):
		self.titleLabel.setText(text)




class InfoPanel(QtGui.QWidget):
	log = loggers.register_logger(_LOGNAME+'.InfoPanel')

	def __init__(self, parent, noteApp18):
		super(InfoPanel, self).__init__(parent)
		self.noteApp18 = qshot.connect_to_app(self, noteApp18)

		# Pass the NoteApp to NewNoteBox, NOT the main app18!
		self.newNoteWidget = note.NewNoteBox2(self, noteApp18, None, None)
		#self.newNoteWidget.setStyleSheet('background:pink')
		self.newNoteWidget.enterKeyPressed.connect(self.saveNote)
		self.newNoteWidget.saveBitch.connect(self.saveNote)
		#self.newNoteWidget._defaultHeight = None

		self.webView = movie_widgets.MovieView(self)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.addWidget(self.newNoteWidget)
		self.mainLayout.addWidget(self.webView)

	def loadInfoPanel(self, entity, notes=None, page=None):
		self.log.debug('')
		self._current = (entity, notes)
		self.newNoteWidget.reset()
		self.newNoteWidget.fillStepCombo(entity)
		tm = time.time()
		self._currentPageHack = page
		self.webView.loadInfoPanel(page, notes) # Hack @40923: Pass page so we can do all the statistics/info stuff
		print 'Load panel:', round(time.time()-tm, 3)

	def clear(self):
		self.log.debug('')
		self._current = None
		self.webView.setHtml('')
		self.newNoteWidget.reset()

	def saveNote(self):
		self.log.debug('')
		data = {'author':    qshot.LoggedInUser.name.capitalize(),
		        'link_type': self.noteApp18.context.entity_type,
		        'link_ids':  self.noteApp18.context['id'],
		        'subject':   self.newNoteWidget.f_subject.text(),
		        'content':   self.newNoteWidget.f_content.toPlainText(),
		        'step':      self.newNoteWidget.nb2_stepCombo.get_value()
		        }
		self.noteApp18.SAVE(**data)
		self.loadInfoPanel(self._current[0], self.noteApp18.context.notes,
		                   self._currentPageHack)

class _LogWidget(QtGui.QPlainTextEdit):
	def update(self, text):
		import datetime as dt
		text = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')+' '+text
		self.setPlainText(self.toPlainText()+'\n'+text)
		textCursor = self.textCursor()
		textCursor.movePosition(QtGui.QTextCursor.End);
		self.setTextCursor(textCursor);

def setVlcStyleSheet(widget):
	return
	widget.setStyleSheet('background:rgb(35,35,35)')
	widget.gui.timeSlider.setStyleSheet("""
QSlider::groove:horizontal {
    height: 6px; /* the groove expands to the size of the slider by default. by giving it a height, it has a fixed size */
    background: rgb(20,20,20);
    margin: 2px 0;
}

QSlider::handle:horizontal {
    background: rgb(180,180,180);
     height: 10px;
    width: 10px;
    margin: -1px 0; /* handle is placed by default on the contents rect of the groove. Expand outside the groove */
}
QSlider::groove:vertical {
    background: red;
    position: absolute; /* absolutely position 4px from the left and right of the widget. setting margins on the widget should work too... */
    left: 4px; right: 4px;
}

QSlider::handle:vertical {
    height: 10px;
    background: green;
    margin: 0 -4px; /* expand outside the groove */
}

QSlider::add-page:vertical {
    background: white;
}

QSlider::sub-page:vertical {
    background: pink;
}""")

if __name__=='__main__':
	_thumbnail = """{'filmstrip_sizes': '320', 'f-rev': '2.6.10g',
	                 'thumbnail_sizes': '64,128,240,320,512,720',
	                 'thumbnail_created_at': datetime.datetime(2017, 12, 28, 13, 0, 20, 891000),
	                 'filmstrip_framenums': [1501, 1504, 1507, 1510, 1513, 1516, 1519, 1522, 1525, 1528, 1531, 1534, 1537, 1540, 1543, 1546],
	                 'filmstrip_created_at': datetime.datetime(2017, 12, 28, 13, 0, 20, 891000),
	                 'thumbnail_path': (u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/83009/q032.0_s003.0_thumbnail_%i.jpg'),
	                 'source_out': 1546L, 't-rev': '2.6.10g', 'filmstrip_path': (u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/83009/q032.0_s003.0_filmstrip_%i.jpg'),
	                 'source_in': 1501L, 'thumbnail_sourceframe': 1525, 'source': (u'N:/kutoppen/footage/q032.0/shots/q032.0_s003.0/output_comp/v001/q032.0_s003.0_comp_v001.%04d.jpg'),
	                 'ext': u'jpg', 'filmstrip_gapsize': 3L, 'filmstrip_frames': 16}"""

	app = QtGui.QApplication([])
	widget = MediaPanel(None)
	widget.resize(480, 300)
	widget.show()
	widget.setThumbnail({'_thumbnail':_thumbnail})
	#widget.filmStrip.setStyleSheet('border:1px solid rgb(80,80,80);')
	app.exec_()
