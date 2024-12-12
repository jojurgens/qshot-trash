import qshot
import qshot.icons2 as qicons
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.style as qtstyle
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.config.tasks as config_tasks
import qshot.gui.widgets.statusCombo as statusCombo
import qshot.config.dbconfig as dbconfig
from qshot import loggers

PLAYBUTTONS = True
_BUTTON_CSS = """
    QPushButton {border: 1px solid rgb(54,54,54);
                 border-radius: 6px;
                 background-color: rgb(77,77,77);}
     QPushButton:hover {background-color: rgb(99,99,99);}
     QPushButton:pressed {background-color: rgb(99,99,99));}"""


class ToolBar(tb3.ToolbarWithFilters, playback.PlaybackButtons):
	_filterColumns = ['step']

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()

	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		super(ToolBar, self)._addToolBarItems()

		if self.config_page['is_subtab']:
			self.addWidget(QtGui.QLabel(' '))
			self.skipPurged = QtGui.QCheckBox('Hide Purged')
			self.skipPurged.setChecked(True)
			self.skipPurged.clicked.connect(lambda *x: self.filtersChanged.emit({}))
			self.addWidget(self.skipPurged)

		elif self.project['code']=='all_versions':
			for label, dateRange, color in (
				(' This Month ', 'this_month', 'grey'),
				(' This Week ', 'this_week', 'grey'),
				(' Today ', 'today', 'grey'),):
				qtw.PushButton(self, label,
							   parentLayout = self.mainLayout,
							   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS[color],
							   clicked=lambda dateRange: \
							   self.runCommandSignal.emit('allVersionsToolbar',
														  {'what': dateRange}))
				qth.createSpacer(self.mainLayout, 10, 1, False)
			qth.createSpacer(self.mainLayout, 10, 1, False)

		self.addPlayButton(None, self.mainLayout, label='')
		self.addPlaySelectedButton(None, self.mainLayout, label='')
		self.addQuickPlayButton(None, self.mainLayout, label='')
		self.addPlaybackOptionsButton()