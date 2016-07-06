from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.gui.toolbar3
import qshot.config as CONFIG
import qshot.gui.pages.playback as playback
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class ToolBar(shot_toolbar.ToolBar):
	__name__ = 'NoteToolbar'
	page_type = 'Note'

	sig_note_filters_changed = QtCore.pyqtSignal()
	signal_mark_notes_as_read = QtCore.pyqtSignal()

	__debug  = register_logger(_LOGNAME+'.ToolBar').debug
##
##
##
	def add_items(self):
		self.__debug('')
		#self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')
		self.addPlaybackOptionsButton()

		STYLESHIT = """
		QPushButton {
			padding: 4px;
			background: rgb(80,80,80);
			color: #FFF;
			border: 1px solid rgb(40,40,40);
			border-radius: 4px;
		 }
		QPushButton::clicked {
			background: #4479BA;
			color: white;
		}
		QPushButton::hover {
			background: orange;
			color: black;
		 }"""
		self.button_mark_as_read = QtGui.QPushButton(self)
		self.button_mark_as_read.setText('  Mark All as Read  ')

		self.button_mark_as_read.clicked.connect(
		    lambda *x: self.topLevelWidget().gui.mark_notes_as_read()
		)

		self.mainLayout.addWidget(self.button_mark_as_read)

		#self.topLevelWidget._markNotesAsRead()
		#self.button_create.clicked[bool].connect(lambda: self.sig_project_toolbar_play.emit())

##		#self.button_create.setEnabled(False)
##		self.button_create.setMaximumSize(QtCore.QSize(61, 16777215))
##		self.button_create.setIcon(qicons.actions.new.getQIcon())
##		self.button_create.setIconSize(QtCore.QSize(16, 16))
##		#self.button_create.setFlat(True)
##		self.mainLayout.addWidget(self.button_create)
##
####		self.f_closed     = QtGui.QCheckBox('Show closed notes    ')
####		self.f_show_all   = QtGui.QRadioButton('Show All ')
####		self.f_filter     = QtGui.QRadioButton('Restrict to notes:')
####
####		self.f_author     = QtGui.QCheckBox('Written by me  ')
####		self.f_recipient  = QtGui.QCheckBox('Adressed to me  ')
####		self.f_tasks      = QtGui.QCheckBox('On my tasks     ')
####		self.f_active_projects = QtGui.QCheckBox('Active projects only  ')
####		#self.f_replied_to = QtGui.QCheckBox('Notes I\'ve replied to  ')
####
####		for f in (self.f_show_all, self.f_filter, self.f_author, self.f_recipient,
####		          self.f_tasks, self.f_closed, self.f_active_projects):
####			self.mainLayout.addWidget(f)
####			#f.setEnabled(False)
####			f.clicked[bool].connect(lambda: self.sig_note_filters_changed.emit())
####
####		for f in (self.f_filter, self.f_author, self.f_recipient, self.f_tasks, self.f_active_projects):
####			f.setChecked(True)
####		self.f_recipient.setDisabled(True)
##
####	def get_fi lters(self):
####		return P{
####		if self.f_show_all.isChecked():
####			return {
####			    'author': False,
####			    #'recipient': False,
####			    'tasks': False,
####			    'closed': self.f_closed.isChecked()}
####		else:
####			return {
####			    'author': self.f_author.isChecked(),
####			    #'recipient': self.f_recipient.isChecked(),
####			    'tasks': self.f_tasks.isChecked(),
####			    'closed': self.f_closed.isChecked()}

