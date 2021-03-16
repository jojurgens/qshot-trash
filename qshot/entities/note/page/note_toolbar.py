from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.gui.toolbar3
import qshot.config as CONFIG
import qshot.gui.pages.playback as playback
import qshot.entities.shot.page.shot_toolbar as shot_toolbar

class ToolBar(shot_toolbar.ToolBar):
	__name__ = 'NoteToolbar'
	page_type = 'Note'

	sig_note_filters_changed = QtCore.pyqtSignal() # deprecate this
	signal_mark_notes_as_read = QtCore.pyqtSignal()# deprecate this

	def _addToolBarItems(self):
		self.add_play_selected_button(None, self.mainLayout, label='')
		self.addPlaybackOptionsButton()
		self.button_mark_as_read = QtGui.QPushButton(self)
		self.button_mark_as_read.setText('  Mark All as Read  ')

		self.button_mark_as_read.clicked.connect(self.markAsRead)
		self.mainLayout.addWidget(self.button_mark_as_read)

	def markAsRead(self):
		self.app18.window.gui.noteCountLabel.markAsRead()