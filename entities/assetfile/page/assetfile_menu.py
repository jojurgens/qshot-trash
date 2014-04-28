from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.qt.icons as qicons
import qshot.config_tasks as config_tasks
from qshot import Path

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
debug = register_logger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	def add_items(self):
		reload(assetfile_menu)
		assetfile_menu.add_items(self)


	# make view emit its doubleClick signal, in order to run whichever command
	# that action is mapped to.
	# This should be moved to qgrid.menus.BaseMenu, but fix that later
	sig_emitDoubleClicked = QtCore.pyqtSignal(object)


	def _emit_doubleClicked(self):
		#self.__debug('')
		index = self.parent().getSelectedIndexes()[0]
		self.sig_emitDoubleClicked.emit(index)


#from qshot.qt
def add_items(self):
	debug('')

	submenu = QtGui.QMenu(self)
	submenu.setTitle('Set Type')
	submenu.setIcon(qicons.icons.category.getQIcon())
	self.addMenu(submenu)
	#ac = qth.makeAction(self, 'Type:', enabled=1)

	for typ in ('Concept', 'Design', 'Turnaround', 'RenderTest', 'Reference'):
		qth.makeAction(submenu, typ, lambda x, t=typ: set_type(self, t))
		#              qicons.icons.category)
	#self.addSeparator()

	submenu = QtGui.QMenu(self)
	submenu.setTitle('Set Status')
	submenu.setIcon(qicons.shotgun.Task.getQIcon())
	self.addMenu(submenu)

	statuses = ('rev', 'apr', 'rej')
	for status in statuses:
		status = config_tasks.STATUSES[status]
		qth.makeAction(submenu, status.name,
		               lambda x, t=status: set_status(self, t),
		               status.icon)


##	#submenu.setTitle('Set Status')
##	#self.addMenu(submenu)
##	for typ in ('Concept', 'Design', 'Turnaround', 'RenderTest', 'Reference'):
##		qth.makeAction(submenu, typ, lambda x, t=typ: set_type(self, t))

	self.addSeparator()

	self.makeAction('View', lambda x: view(self))
	self.makeAction("Open Parent Folder", lambda x: open_sourcefile_parent(self))
	self.makeAction("Edit Original File", lambda x: open_sourcefile(self))
	self.addSeparator()

	self.makeAction("Remove from qShot", lambda x: remove_entry(self))
	self.addSeparator()


def open_sourcefile_parent(self):
	debug('')
	for row in self.selected:
		path = Path(row.sourcedata['path'])
		if path.exists():
			path.parent.startfile()

def open_sourcefile(self):
	debug('')
	for row in self.selected:
		path = Path(row.sourcedata['path'])
		if path.exists():
			path.startfile()


def view(self):
	debug('')
	#self.__signal('%i/%i' % (index.row(),index.column()))
	import qshot.entities.note.note_sidepanel_scratch as note_scratch
	reload(note_scratch)
	sourcedata = self.parent().CONTROLLER.getSourceData()
	current_selection = self.first.sourcedata['path']

	images, startAt = [], 0
	for i, row in enumerate(sourcedata):
		img = row['path']
		if img==current_selection:
			startAt = i
		images.append(img)

	import qshot.qt.imageviewer as imageviewer
	self.imageViewer = imageviewer.MainWindow(None, images, startAt,
	                                     closeOnEscapePressed=True)
	self.imageViewer.show()


def get_db_entities_from_selection(self):
	debug('')
	from qshot.sql.model import Assetfile
	ids = [row.sourcedata['id'] for row in self.selected]
	entities = Assetfile.find(Assetfile.id.in_(ids))
	return entities


def remove_entry(self):
	debug('')
	view = self.parent()
	ids = [row.sourcedata['id'] for row in self.selected]
	sss = ('','s')[len(ids)>1]
	reply = QtGui.QMessageBox.question(view,
	                                   'Remove %i file%s' % (len(ids), sss),
		                        ('Do you want to remove the selected file%s from qShot?\n'
	                             'The original file%s will not be affected' % (sss, sss)),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)

	if reply==QtGui.QMessageBox.Yes:
		print 'DIE MUTHAFUCKA'
		entities = get_db_entities_from_selection(self)
		for ent in entities:
			ent.retired = True
		ent.commit()
		self.signal__reload_data.emit()


def set_type(self, typ):
	debug(typ)
	entities = get_db_entities_from_selection(self)
	for ent in entities:
		ent.type = typ
	ent.commit()
	self.signal__reload_data.emit()

def set_status(self, status):
	debug(status)
	entities = get_db_entities_from_selection(self)
	for ent in entities:
		ent.status = status.code
	ent.commit()
	self.signal__reload_data.emit()
