from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.lib.helpers as h
from qshot.qt.mediaviewer.vlc import PlayerWidget
#import qshot.qt.mediaviewer.vlc.quickplay_scratch as scratch
import qshot.projectpaths.version_path as vp


_SHOW_TOOLBAR = True

class PopupPlayer(QtGui.QMainWindow):
	"""A simple Media Player using VLC and Qt
	"""
	closed =  QtCore.Signal()

	position = None
	maximized = False
	_windowTitle = 'QuickPlayer'

	def __init__(self, parent, app):
		super(PopupPlayer, self).__init__(parent)
		self.centralWidget = qtw.Widget(self, margins = 0)
		self.setCentralWidget(self.centralWidget)
		self.settings = app.preferences2018.quickplay
		self.curentlyPlaying = ''
		self.setWindowTitle('QuickPlay')

		with qtw.VBoxLayout(self) as self.mainLayout:
			self.centralWidget.setLayout(self.mainLayout)
			if _SHOW_TOOLBAR:
				self.toolbar = QuickPlayToolBar(self, self.settings)
				self.toolbar.settingChanged.connect(self.updateSettings)
				self.toolbar.entitySelected.connect(self.setMovieFromCombo)
			#self.mainLayout.addWidget(toolbar)
			widget = PlayerWidget(self, app)
			self.mainLayout.addWidget(widget)
			self.player = widget

		self.resize(*self.settings['dialog_size'])
		if self.position:
			self.move(self.position.x(), self.position.y())
		if self.maximized:
			self.showMaximized()

	def updateSettings(self, data):
		self.settings.update(data)
		self.setEntities(self.entities, self.selectedEntities)

	def setEntities(self, entities, slected, force=False):
		if not self.settings.get('auto_load') and not force:
			return
		#reload(scratch)
		self.entities = entities
		self.selectedEntities = slected
		#scratch.setMovie(self, slected[0])
		self.setMovie(slected[0])

		built = self.player.mediaPlayer is not None
		if not built:
			self.player.mediaPlayer.audio_set_volume(self.settings['audio_volume'])
			self.player.gui.volumeSlider.setValue(self.audioVolume)
		if _SHOW_TOOLBAR:
			self.toolbar.populateCombo(entities, slected)

	def setMovieFromCombo(self, name):
		entity = [x for x in self.entities if x['code']==name]
		#scratch.setMovie(self, entity[0])
		self.setMovie(entity[0])

	def setMovie(self, entity):
		try:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False)
		except:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False,
												forceHack=True)

		if self.curentlyPlaying != moviepath:
			self.player.openFile(moviepath)

		if entity['entity_type']=='Shot':
			newest = entity['Version>newest']
		elif entity['entity_type']=='PlayItem':
			newest = entity['version']['newest']
		else:
			newest = entity['newest']

		self.setWindowTitle('{title} {filename} - {date} ({ago})'
							.format(title=self._windowTitle,
									filename = Path(moviepath).name,
									date = newest.strftime('%b %d, %Y, %H:%M'),
									ago = h.time_ago(newest)))

	# Attempting to get playlist to work. This will have to wait
	##def setPlaylist(self, entities, entity):
	##	paths = []
	##	for ent in self.entities:
	##		try:
	##			moviepath = vp._mov_path_for_entity(entity, check_exists=False)
	##		except:
	##			moviepath = vp._mov_path_for_entity(entity, check_exists=False,
	##												forceHack=True)
	##		paths.append(moviepath)
	##	self.player.openPlaylist(paths)

	def _parentSelectionChanged(self, args):
		if getattr(self, '_DESTROYED', None):
			return
		self.setEntities(args['page'].ENTITY_LIST2,
						 args['selectedRowsData'])

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			self.close()
		elif event.key() == Qt.Key_Q:
			self.close()
		super(PopupPlayer, self).keyPressEvent(event)

	def destroyPlayer(self):
		self.player.destroyInstance()
		self.settings['dialog_size'] = (self.width(), self.height())
		self.settings['audio_volume'] = self.player.audioVolume
		self.__class__.position = self.pos()
		self._DESTROYED = True
		self.closed.emit()

	def closeEvent(self, e):
		self.__class__.maximized = self.isMaximized()
		if self.maximized:
			self.showNormal()
		self.destroyPlayer()
		super(PopupPlayer, self).closeEvent(e)


class QuickPlayToolBar(qtw.Widget):
	settingChanged = QtCore.Signal(dict)
	entitySelected = QtCore.Signal(str)

	def __init__(self, parent, settings):
		super(QuickPlayToolBar, self).__init__(parent)
		with qtw.HBoxLayout(self, margins=0) as lay:
			self.mainLayout = lay
			self.setLayout(lay)
			self.setMaximumHeight(30)

			#qtw.RadioButton(self, text='Play First Selected',
			#			 checked=settings['play_what']=='selected',
			#			 clicked=lambda x: self.settingChanged.emit('play_what', 'selected'))
			#qtw.RadioButton(self, text='Play All Selected',
			#			 checked=settings['play_what']=='all',
			#			 clicked=lambda x: self.settingChanged.emit('play_what', 'all'))

			qtw.PushButton(self, '<', clicked=lambda *x: setCombo('<'), width=40)
			qtw.PushButton(self, '>', clicked=lambda *x: setCombo('>'), width=40)

			self.combo = qtw.Combo(self)
			self.combo.currentIndexChanged.connect(
				lambda x: self.entitySelected.emit(self.combo.currentText()))

			def setCombo(direction):
				currIdx = self.combo.currentIndex()
				if direction=='>':
					if currIdx >= self.combo.model().rowCount()-1:
						nextIdx = 0
					else:
						nextIdx = currIdx + 1
				else:
					if currIdx==0:
						nextIdx = self.combo.model().rowCount()-1
					else:
						nextIdx = currIdx - 1
				currIdx = self.combo.setCurrentIndex(nextIdx)

			qtw.CheckBox(self, text='Auto Load Selection',
						 checked=settings['auto_load'],
						 clicked=lambda x: self.settingChanged.emit({'auto_load': x}))
			qtw.SpacerItem(expandWidth=True)

	def populateCombo(self, entities, selected):
		self.combo.blockSignals(True)
		self.combo.clear()
		for e in entities:
			self.combo.addItem(e['code'])
		firstSelected = selected[0]['code']
		qth.setValue2(self.combo, firstSelected)
		self.combo.blockSignals(False)

