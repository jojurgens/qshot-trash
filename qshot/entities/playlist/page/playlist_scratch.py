from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.gui.pages.entity_page as entity_page
from qshot.sql.model import PlayItem, Playlist, Shot, Version



def pageReceivedDrop(self, view, rowData, dropped):
	isinstance(self, entity_page.EntityPage)
	box = self.sidebar.sideBarWidget.boxes['sbrev_playlists']
	slectedPlaylist = box.content.selectedEntities()[0]

	playlist = Playlist.find_one(Playlist.id==slectedPlaylist['id'])
	items = []
	start_count = len(playlist.play_items)+1

	for i, drop in enumerate(dropped['droppedEntities']):
		if drop['entity_type']=='Shot':
			shot = Shot.find_one(Shot.id==drop['id'])
			version = Version.find_one(Version.id==drop['Version>id'])
		else:
			version = Version.find_one(Version.id==drop['id'])
			shot = Shot.find_one(Shot.id==version.shot_id)

		item = PlayItem(project  = version.project,
						playlist = playlist,
						sequence = shot.sequence,
						code = '%05d' % (start_count + i),
						version_id = version['id'],
						version    = version,
						link_type  = 'Version',
						_thumbnail = version._thumbnail,
						#cut_order  = (i+1)*100,
						cut_in     = shot.cut_in,
						cut_out    = shot.cut_out,
						edit_in    = shot.edit_in,
						edit_out   = shot.edit_out,
						source_in  = version.source_in,
						source_out = version.source_out,
						audio      = shot.audio,
						audio_offset = shot.audio_offset,
						cut_duration = shot.cut_duration,
						)
		item.add_to_session()
	item.commit()
	self.reloadGridFromPage()



import qshot.thumbnail
import qshot.icons2 as qicons
class DragDropWidget(QtGui.QDialog):
	updatedOrder = QtCore.Signal()
	def __init__(self, parent, entities):
		QtGui.QWidget.__init__(self, parent)

		lay = QtGui.QVBoxLayout()
		self.setLayout(lay)

		self.listWidget = QtGui.QListWidget()
		self.listWidget.setIconSize(QtCore.QSize(96, 40))
		for ent in entities:
			thumb = qshot.thumbnail.extract_thumbnail(ent['_thumbnail'])
			thumb = thumb['thumbnail_path'] % 128

			item = QtGui.QListWidgetItem(ent['Version.code'])
			item.setIcon(qicons.Icon(thumb).QIcon, )
			item.setData(Qt.UserRole, (ent['code'], ent['Version.code'], ent['id']))
			self.listWidget.addItem(item)

		# Enable drag & drop ordering of items.
		self.listWidget.setDragDropMode(QtGui.QAbstractItemView.InternalMove)
		self.listWidget.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		height = (len(entities) * 40) + 100
		if height > 1000:
			height = 1000

		lay.addWidget(self.listWidget)

		bbox = QtGui.QDialogButtonBox(QtGui.QDialogButtonBox.Ok
									  |QtGui.QDialogButtonBox.Cancel)
		bbox.accepted.connect(self.accept)
		bbox.rejected.connect(self.close)
		lay.addWidget(bbox)
		self.resize(300, height)
		self.show()

	def accept(self):
		items = []
		w = self.listWidget
		for i in range(w.count()):
			items.append(w.item(i).data(Qt.UserRole))
		ids = [it[2] for it in items]
		playitems = PlayItem.find(PlayItem.id.in_(ids))
		playitems = {pl.id: pl for pl in playitems}

		for i, (code, v, id) in enumerate(items):
			playitems[id].code = '%05d' % (i+1)
		PlayItem.commit()
		self.updatedOrder.emit()
		self.close()