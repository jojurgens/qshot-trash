import time
from qshot import api
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.widgets as widgets
import qshot.gui.tooltips
import qshot.lib.helpers as h
TRIPLETEX_LABEL = False


class ToolBar(tb3.ToolBar, playback.PlaybackButtons):
	play_selected = QtCore.pyqtSignal()

	def _addToolBarItems(self):
		self.add_play_selected_button(self, self.mainLayout)
		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('  '))

		if hasattr(self, 'createButton'):
			self.createButton.setToolTip(qshot.gui.tooltips.create_custom_task)
			self.createButton.setDisabled(True)
			self.createButton.setStatusTip(('Create custom tasks that are NOT linked '
			                                'to a specific shot or asset'))

		self.play_selected_button.setDisabled(True)
		self.playback_menu_button.setDisabled(True)
		self._addTaskStatusButton()

		if TRIPLETEX_LABEL:
			self.tripLabel = __TripleTexLabel(self)
			self.addWidget(self.tripLabel)

	def refresh(self, sourceRows, selectedRows=None):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
##			ac = actions._show_task_status_action(
		self.playback_menu_button.setDisabled(isAsset)
	_refreshAfterGridLoaded = refresh

	def gridSelectionChanged(self, sourceRows):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
		self.playback_menu_button.setDisabled(isAsset)

if TRIPLETEX_LABEL:
	class __TripleTexLabel(QtGui.QPushButton):
		class TripletexThread(QtCore.QThread):
			got_date = QtCore.Signal(str, unicode)
			def run(self):
				while 1:
					trip = api.execute_query("SELECT * FROM Activity"
											 " WHERE `code` LIKE 'tripletex_update_task%'"
											 " ORDER BY id DESC LIMIT 1",
											 scoped_session=True)
					if not trip:
						return
					import cPickle
					data = cPickle.loads(trip[0]['data'])
					changes = []
					for line in data['changes']:
						splat = line.split(':')
						changes.append('<b>%s:</b> %s' % (splat[0],splat[1]))
					text = ('%s<br>Saved %s<br><br>Last changes imported from Tripletex:<br>%s' \
							% (data['source'], data['source_date'], '<br>'.join(changes)))
					date = h.time_ago(trip[0]['created_at'], show_hours_today=True)

					self.got_date.emit('Synced '+date, text)
					time.sleep(600)

		def __init__(self, parent):
			super(TripleTexLabel, self).__init__(parent)
			self.setText('')
			self.setFixedHeight(20)
			self.setFlat(True)

			self.thread = self.TripletexThread(self)
			self.thread.start()
			self.thread.got_date.connect(lambda *x: self.update(*x))

		def update(self, title, tooltip):
			self.setIcon(qicons.logos.tripletex_16.QIcon)
			self.setText(title)
			self.setToolTip(tooltip)
