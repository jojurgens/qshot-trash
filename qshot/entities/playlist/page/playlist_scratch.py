from qshot.qt import QtGui, QtCore, Qt
from qshot.qsix import range2
question = QtGui.QMessageBox.question
import qshot.gui.pages.entity_page as entity_page
from qshot.sql.model import PlayItem, Playlist, Shot, Version


#box.content.selectedEntities()
def pageReceivedDrop(self, view, rowData, dropped):
	# type(entity_page.EntityPage, qshot.qgrid.view.TreeView, dict, dict) -> list[PlayItem]
	isinstance(self, entity_page.EntityPage)
	box = self.sidebar.sideBarWidget.boxes['sbrev_playlists']
	selectedPlayList = box.content.selectedEntities()

	if not selectedPlayList:
		QtGui.QMessageBox.warning(self.widget, 'Warny warning', 'No playlist selected')
		return
	selectedPlayList = selectedPlayList[0]

	playlist = Playlist.find_one(Playlist.id==selectedPlayList['id'])
	items = []
	start_count = len(playlist.play_items)+1

	for i, drop in enumerate(dropped['droppedEntities']):
		if drop['entity_type']=='Shot':
			if not drop['Version>id']:
				raise qshot.exc.SchemaError('Missing version id from dropped item')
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
						duration = shot.cut_duration,
						)
		item.add_to_session()
		items.append(item)

	if not items:
		self.showAppMessage('warning', 'No fun', 'None of the dropped data appear to be Qshot versions or shots')
	else:
		item.commit()
		self.reloadGridFromPage()#include_ids=[it.id for it in items])
	return items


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

			item = QtGui.QListWidgetItem(ent['Version.code'])
			item.setData(Qt.UserRole, (ent['code'], ent['Version.code'], ent['id']))

			thumb = qshot.thumbnail.extract_thumbnail(ent['_thumbnail'])
			if thumb:
				thumb = thumb['thumbnail_path'] % 128
			else:
				thumb = qshot.Path(qshot.environment.storage(what='placeholders'),
								   "gray_290.png")
			item.setIcon(qicons.Icon(thumb).QIcon)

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
		for i in range2(w.count()):
			items.append(w.item(i).data(Qt.UserRole))
		ids = [it[2] for it in items]
		playitems = PlayItem.find(PlayItem.id.in_(ids))
		playitems = {pl.id: pl for pl in playitems}

		for i, (code, v, id) in enumerate(items):
			playitems[id].code = '%05d' % (i+1)
		PlayItem.commit()
		self.updatedOrder.emit()
		self.close()

def removeFromPlaylist(page, items):
	s = ('s' if len(items)>1 else '')
	reply = question(page.widget,
					 'Remove Item%s from Playlist' % s,
					 "Are you sure you want to remove %i item%s from this playlist?" % (len(items), s),
					 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
					 QtGui.QMessageBox.Yes)
	if reply==QtGui.QMessageBox.Yes:
		for it in items:
			it = PlayItem.find_one(PlayItem.id==it['id'])
			retire_playitem(it)
		page.reloadGridFromPage()

def renamePlaylist(page):
	slected = page.sidebar.boxes['sbrev_playlists'].content.selectedEntities()
	if not slected:
		QtGui.QMessageBox.warning(page.widget, 'Warny Warn', 'Nothing Selected')
		return
	playlist = Playlist.find_one(Playlist.id==slected[0]['id'])
	text, ok = QtGui.QInputDialog.getText(page.widget, 'Rename Playlist',
										'Enter name:', QtGui.QLineEdit.Normal,
										playlist.code)
	if ok:
		playlist.code = text
		playlist.commit()

		sb = page.sidebar
		box = sb.sideBarWidget.boxes['sbrev_playlists']
		box.content.reload()
		box.content.selectSequences([{'id': playlist.id, 'code': playlist.code}])

def deletePlaylist(page):
	slected = page.sidebar.boxes['sbrev_playlists'].content.selectedEntities()
	if not slected:
		QtGui.QMessageBox.warning(page.widget, 'Warny Warn', 'Nothing Selected')
		return
	playlist = Playlist.find_one(Playlist.id==slected[0]['id'])
	reply = QtGui.QMessageBox.question(page.widget, 'Delete Playlist',
									   "Are you sure you want to delete the playlist '<b>%s</b>'?" % playlist.code,
									   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
									   QtGui.QMessageBox.Yes)
	if reply==QtGui.QMessageBox.Yes:
		for it in playlist.play_items:
			retire_playitem(it, commit=False)
	playlist.retired = True
	for col in playlist.columns(True, False).keys():
		try:
			setattr(playlist, col, None)
		except TypeError:
			setattr(playlist, col, [])
	playlist.commit()
	reloadSidebar(page)

def retire_playitem(it, commit=True):
	for col in it.columns(relationships=True, columns=False).keys():
		setattr(it, col, None)
	it.retired = True
	if commit:
		it.commit()

def reloadSidebar(page):
	sb = page.sidebar
	box = sb.sideBarWidget.boxes['sbrev_playlists']
	box.content.reload()

def createPlaylist(page):
	from  datetime import datetime
	from qshot.sql.model import Project, Playlist
	project = Project.find_one(Project.id==page.project['id'])
	playlist = Playlist(
		code = datetime.now().strftime('%A, %b %d - %H:%M'),
		project = project
	)
	playlist.add_to_session(True)
	playlist_id = playlist.id
	sb = page.sidebar
	box = sb.sideBarWidget.boxes['sbrev_playlists']
	box.content.reload()
	box.content.selectSequences([playlist_id], blockSignals=False) # doesnt work


def setDefaultLayout(page):
	page.pageGrid.setGroupingNEW('seqname')
	page.pageGrid.view3().sort('name') # fails when not number!

"""
def setTaskStatus(
	page, args
	#currentTask, # type: bool
	#tasks, # type: list[dict],
	#column, # type: str # usually `status` or `user`
	#value, # type: str
	#**swallow
):
	from qshot.gui.pages.entity_grid_save_refactor import saveTask2018
	tasks = saveTask2018(page, args)

	# Just reload page and be done with it!
	page.reloadGridFromPage()
# Totally failed attempt at injecting updated tasks into grid
# Just WAAAAAAY tooo much hassle, oh noes
	tasks
	# Now the tasks have been saved and the step-specific TaskSUmmary columns have been updated.
	# We also need to update the Current Task column where applicable
##	from qshot import api
##	api.set_column_value(
##		entity_type = 'Task',
##		column = 'status',
##		value = value,
##		ids = [t['id'] for t in tasks]
##	)


	taskIds = [t['id'] for t in tasks]

	# Update currentTask status
	updateRowsWhereCurrentTaskMatchStep = [
		ent['id'] for ent in page.selectedEntities() if ent['Task.id'] in taskIds
	]
	page.pageGrid._gridUpdateRows(
		rowData=[
			{'id': id, 'Task.status': args['values']['status']}
			for id in updateRowsWhereCurrentTaskMatchStep
		],
		#highlight=len(entities) > 1,
		caller='playlist_page._command_delegator',
	)

	# Update individual tasks
	bobbyBooger = {}
	for ent in page.selectedEntities():
		ent

	# Update any matching task columns
##	from qshot.entities.note.create_task_status_notes import showNoteDialog
##	showNoteDialog(self, self.selectedEntities())
"""