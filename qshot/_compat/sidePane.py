"""
Attempting to gather up all the UNBELIEVABLY crappy code written over the
last 4 or 5 years, that is used to create the right side pane, in one place
so that we can refactor this shit
"""
import time

import qshot
from qshot import loggers as loggers, icons2 as qicons
from qshot.config import projects as config_projects
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.configg.gui as GUI_CONFIG

def _hacky_sidebar_right_pane(self, pg):
	"""Make NoteWidget tearoffable"""

	def SidebarRightTabs(*args, **kwargs):
		from qshot.gui.pages.entity_tabs import TearOffableTabWidget # Avoid circular
		class SidebarRightTabs(TearOffableTabWidget):
			def __init__(self, parent, *args, **kwargs):
				super(SidebarRightTabs, self).__init__(parent, *args, **kwargs)
		return SidebarRightTabs(*args, **kwargs)

	sillyHackFrame = QtGui.QWidget(self.widget)
	pg._layout_right.addWidget(sillyHackFrame)
	layout = QtGui.QVBoxLayout(sillyHackFrame)
	sillyHackFrame.setContentsMargins(0,0,0,0)
	layout.setContentsMargins(0,0,0,0)
	pg._layout_right.setContentsMargins(5,0,0,0) # ltrb

	TAB = SidebarRightTabs(self.widget,
                           self.objectName()+'/rightSidebar',
                           paintTearoffButton=False)
	TAB.setTabPosition(QtGui.QTabWidget.East)
	TAB.setDocumentMode(GUI_CONFIG.look['documentMode'])
	TAB.currentChanged.connect(self._onSwitchTabsRight)
	CONFIG._set_tooltip(TAB, 'right side QTabWidget 023302')
	layout.addWidget(TAB)
	#try:
	width = self.widget.width()
	if width < 100:
		width = 800
	self.page_layout.splitter_main_vertical.setSizes([width-400, 400])
	#except:
	#	warnings.warn('failed to set right sidebar splitter width')
	def restoreNoteWidget(*x):
		layout.addWidget(TAB)
		self.page_layout._widget_right.show()
	TAB.signal_window_torn_off.connect(lambda: self.page_layout._widget_right.hide())
	TAB.signal_restore_panel.connect(restoreNoteWidget)

	return layout, TAB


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


def  buildFunkyMoviePanel(self, TAB):
	if not hasattr(self, 'HACKSHIT_EntityTab'):
		if config_projects.show_movie_panel(self.page_type,
                                            self.config_page['project']['id']):
			# Needs testing: Each page has a NoteApp belonging to the Notepanel
			# This is used by the InfoPanel as well. We also have a NoteApp
			# on the main App
			if not hasattr(self, 'noteApp'):
				self.noteApp = initNoteApp(self)

			from qshot.entities.movie.page.movie_widgets import MoviePanel
			panel = MoviePanel(self.widget, self.APP, self.noteApp,
                               self.objectName()+'/MoviePanel')
			TAB.addTab(panel, qicons.apps.quicktime_grey.getQIcon(), 'Info')
			return panel


def page_buildCandidatePanel(self, TAB):
	import qshot.entities.candidate.form.candidate_form as form
	self.form = form.Form(self.widget, self.APP)
	self.form.widget.formSaved.connect(lambda x: self.GRID._on_data_edited(**x))
	TAB.addTab(self.form.widget,
               qicons.shotgun.User.getQIcon(),
               'Details')


def page_buildNotePanel(self, TAB, layout):
	import qshot.gui.pages.entity_tabs as entity_tabs
	notewidget = buildNotePanel(self)
	notewidget.setContentsMargins(5, 0, 5, 5)  # ltrb
	layout.insertWidget(0, notewidget.headerWidget)
	notewidget.setContentsMargins(0, 0, 10, 0)
	notewidget.headerWidget.setContentsMargins(10, 0, 35, 0)
	TAB.addTab(notewidget, qicons.qshot.Note.getQIcon(), 'Notes')
	notewidget.headerWidget.tearoffButton.clicked.connect(TAB.tearOff)