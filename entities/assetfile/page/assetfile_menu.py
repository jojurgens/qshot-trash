from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
from qshot import Path

#from qshot.qt
def add_items(self):

	submenu = QtGui.QMenu(self)
	submenu.setTitle('Set Type')
	self.addMenu(submenu)
	for typ in ('Concept', 'Design', 'Turnaround', 'Test Render', 'Reference'):
		qth.makeAction(submenu, typ, lambda x, t=typ: set_type(self, t))

	self.addSeparator()

	self.makeAction('View', lambda x: view(self))
	self.makeAction("Open Original File's Folder", lambda x: open_sourcefile_parent(self))
	self.makeAction("Open Original File in default Application", lambda x: open_sourcefile(self))
	self.makeAction("Remove from qShot", lambda x: remove_entry(self))

	self.addSeparator()


def open_sourcefile_parent(self):
	for row in self.selected:
		path = Path(row.sourcedata['path'])
		if path.exists():
			path.parent.startfile()

def open_sourcefile(self):
	for row in self.selected:
		path = Path(row.sourcedata['path'])
		if path.exists():
			path.startfile()


def view(self):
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
	from qshot.sql.model import Assetfile
	ids = [row.sourcedata['id'] for row in self.selected]
	entities = Assetfile.find(Assetfile.id.in_(ids))
	return entities

def remove_entry(self):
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
	entities = get_db_entities_from_selection(self)
	for ent in entities:
		ent.type = typ
	ent.commit()
	self.signal__reload_data.emit()
