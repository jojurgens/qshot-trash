from qshot.qt import QtGui, Qt, QtCore
import qshot.qgrid.controller
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.ui.shotcollection_ui as ui
import qshot.qt.omnibar.omnibar_shots as omshots
import qshot.qgrid.delegates
import qshot.api.shot_collection as api_scoll
from qshot.sql.helpers import execute

class ShotShitDelegate(qshot.qgrid.delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		text = ('<b style="font-size: 14px">{code}</b> - {cut_duration} f<br>'
		        '{title}</td>').format(**data._rowSourceData)
		super(ShotShitDelegate, self).paintText(painter, option, index, fontColor, data, text)

class CollectionController(object):
	def __init__(self, widget):
		self.current_collection = None
		self.widget = widget

		self.widget.signal_create_collection.connect(self.create_collection)
		self.widget.signal_shot_selected.connect(self.add_shot)
		self.widget.signal_find_coll_w_shot.connect(self.find_collection_w_shot)
		self.widget.signal_collection_selected.connect(self.on_collection_selected)
		self.widget.signal_remove_shot.connect(self.remove_shot)
		self.widget.signal_shown.connect(self.after_gui_shown)


	def after_gui_shown(self):
		self.load_collections()

	def create_collection(self, *x):
		print 'create_collection'
		combo = self.widget.combo_collection
		self.current_collection = None
		combo.blockSignals(True)
		combo.setCurrentIndex(0)
		combo.blockSignals(False)
		self.widget.grid.clear()

	def add_shot(self, shot):
		#print 'add_shot', x
		if self.current_collection:
			collection = self.current_collection
			api_scoll.add_shot(self.current_collection, shot)
		else:
			collection = api_scoll.create(shot)

		self.widget.signal_collection_name_changed.emit(collection['name'])
		self.load_collections(collection)

	def remove_shot(self, *x):
		print 'remove_shot'

	def load_collections(self, slect_collection=None):
		self.collections = execute("SELECT id,code,name FROM Shot_collection "
		                           "WHERE projectname='solan2' ORDER BY name",
		                           scoped_session=True,
		                           inject = [['entity_type', 'Shot_collection']])
		combo = self.widget.combo_collection
		combo.blockSignals(True)
		combo.clear()
		combo.addItem('')
		slect_num = None
		for i, c in enumerate(self.collections):
			combo.addItem(c['name'])
			if slect_collection and c['id'] == slect_collection['id']:
				slect_num = i
		combo.blockSignals(False)
		if slect_num is not None:
			combo.setCurrentIndex(slect_num+1)


	def find_collection_w_shot(self, shot):
		collection = api_scoll.find_one(shot)
		collection = collection.extract()
		if collection:
			for i, col in enumerate(self.collections):
				if col['id'] == collection['id']:
					self.widget.combo_collection.setCurrentIndex(i+1)
					break
			else:
				self.load_collections(collection)


	def on_collection_selected(self, num):
		if num==0:
			self.current_collection = None
			self.signal_collection_selected.emit('')
		else:
			self.current_collection = self.collections[num-1]

			from qshot.sql.model import Shot_collection
			coll = Shot_collection.find_one(Shot_collection.id==self.current_collection['id'])
			shots = [s.extract() for s in coll.shots]

			self.widget.grid.updateView(shots)

		print 'on_collection_selected', num, self.current_collection




class CollectionListWidget(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'shotCollectionListWidget']

	signal_create_collection    = QtCore.pyqtSignal()
	signal_collection_selected  = QtCore.pyqtSignal(int)
	signal_shot_selected        = QtCore.pyqtSignal(object)
	signal_find_coll_w_shot     = QtCore.pyqtSignal(object)
	signal_remove_shot          = QtCore.pyqtSignal(object)
	signal_shown                = QtCore.pyqtSignal()

	signal_collection_name_changed  = QtCore.pyqtSignal(str)

	def __init__(self, parent, projectname='solan2', closeOnEscape=False):
		super(CollectionListWidget, self).__init__(parent)
		self.controller = CollectionController(self)
		self.closeOnEscape = closeOnEscape

		self.setupUi(self)

		self._add_grid()
		self.layout().insertWidget(3, self.grid.gridView)

		#self.f_search.autoClose = False
		#self.f_select_shot.autoClose = False

		self.loader1 = omshots.DataLoader()
		self.f_search = omshots.ShotOmnibar(self, self.loader1,
		                                    autoClose=False, showSearchButton=True)
		self.horizontalLayout_3.addWidget(self.f_search)

		#self.label_3.hide()
		self.f_search_placeholder.hide()
		self.f_select_shot_placeholder.hide()

		self.loader2 = omshots.DataLoader()
		self.f_select_shot = omshots.ShotOmnibar(self, self.loader2,
		                                    autoClose=False, showSearchButton=True)
		self.horizontalLayout_2.addWidget(self.f_select_shot)

		self.combo_collection.currentIndexChanged.connect(
		    self.signal_collection_selected)

		self.button_create.clicked[bool].connect(
			lambda x: self.signal_create_collection.emit())

		self.button_remove_shot.clicked[bool].connect(
			lambda x: self.signal_remove_shot.emit())

		self.f_search.somethingSelected.connect(
		    self.signal_find_coll_w_shot)

		self.f_select_shot.somethingSelected.connect(
		    self.signal_shot_selected)


	def _add_grid(self):
		columns = [
		    FilmStripColumn(width=80),
		    {
		        'code': 'code',
		        'nicename': 'Shot',
		        'width': 80,
		        'cellDelegateClass': ShotShitDelegate
		    }]

		self.grid = qshot.qgrid.controller.Controller(self,
		                                              lazy = False,
		                                              name = 'CollectionListWidget',
		                                              app_id = self._app_id,
		                                              thumbnailRatio = 1.77777,
		                                              columnConfig = columns)

	def showEvent(self, event):
		super(CollectionListWidget, self).showEvent(event)
		self.signal_shown.emit()

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		if e.key() == QtCore.Qt.Key_Escape and self.closeOnEscape:
			self.close()



def main(standalone=False, projectname=''):
	if standalone:
		app = QtGui.QApplication([])
		app.dark = True

	gui = CollectionListWidget(None, projectname=projectname)
	if standalone:
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(gui)

	#gui.resize(400, 900)
	gui.show()
	QtGui.QApplication.processEvents()

	if standalone:
		app.exec_()
	else:
		return gui


if __name__=='__main__':
	main(True)