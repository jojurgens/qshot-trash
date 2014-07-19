from qshot.qt import QtGui, Qt, QtCore
import qshot.qgrid.controller
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.ui.shotcollection_ui as ui
reload(ui)
import qshot.qt.omnibar.omnibar_shots as omshots
import qshot.qgrid.delegates
import qshot.api.shot_collection as api_scoll
from qshot.sql.helpers import execute

class ShotShitDelegate(qshot.qgrid.delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		text = ('<b style="font-size: 14px">{code}</b> - {cut_duration} f<br>'
		        '{title} - {shot_collection_id}').format(**data._rowSourceData)
		super(ShotShitDelegate, self).paintText(painter, option, index, fontColor, data, text)

class CollectionController(object):
	def __init__(self, widget, CHEAP_UGLY_HACK):
		self.current_collection = None
		self.widget = widget
		self.CHEAP_UGLY_HACK = CHEAP_UGLY_HACK

		self.widget.signal_create_collection.connect(self.__create_collection)
		self.widget.signal_shot_selected.connect(self.add_shot)
		self.widget.signal_find_coll_w_shot.connect(self.find_collection_w_shot)
		self.widget.signal_collection_selected.connect(self.on_collection_selected)
		self.widget.signal_remove_shot.connect(self.remove_shot)
		self.widget.signal_shown.connect(self.after_gui_shown)
		self.widget._signal_add_current_shot.connect(self.__add_current_shot)


	def after_gui_shown(self):
		self.load_collections()
##		if self.widget.preSelectCollection:
##			self.select_collection(self.widget.preSelectCollection)
##		#if self.widget.preSelectShot:
##			self.select_collection(self.widget.preSelectCollection)
##
##		#if not isinstance(collection_id, (int,long)):
##		#	raise TypeError('collection_id')


	def __create_collection(self, *x):
		print 'create_collection'
		from qshot.api._base import resolve
		shot = self.CHEAP_UGLY_HACK.DADDY.current_entity
		#project = resolve('Shot', shot)
		from qshot.sql.model import Shot_collection
		coll = Shot_collection(code='[Empty Collection]',# % (shot.projectname, shot.code),
		                       name = '[Empty Collection]',
		                       project_id = shot['project_id'],
		                       projectname = shot['projectname'],
		                       #shots=[shot]
		                       )
		coll.add_to_session()
		coll.commit()
		self.load_collections(coll.extract())

	def __add_current_shot(self, *x):
		from qshot.api._base import resolve
		shot = self.CHEAP_UGLY_HACK.DADDY.current_entity
		#shot = resolve('Shot', shot)
		self.add_shot(shot)

	def remove_shot(self, *x):
		from qshot.api._base import resolve
		shots = [s['sourcedata'] for s in self.widget.grid.viewManager.getSelected()]
		#for s in shots:
		reload(api_scoll)
		collection = api_scoll.remove_shots(self.current_collection, shots)
		self.widget.signal_shot_removed.emit()

		self.widget.signal_collection_name_changed.emit(collection.name)
		self.load_collections(collection)


	def add_shot(self, shot):
		#print 'add_shot', x
		if self.current_collection:
			collection = self.current_collection
			api_scoll.add_shot(self.current_collection, shot)
		else:
			#shots_current_collection
			QtGui.QMessageBox.information(self.widget,
			            'Error',
			            'No collection selected. Please select one or create a new one',
			            QtGui.QMessageBox.Ok)
			return
			#collection = api_scoll.create(shot)

		self.widget.signal_collection_name_changed.emit(collection['name'])
		self.load_collections(collection)
		self.widget.signal_shot_added_to_collection.emit(collection, shot)


	def load_collections(self, slect_collection=None):
		self.collections = execute("SELECT id,code,name FROM Shot_collection "
		                           "WHERE projectname='solan2' ORDER BY name",
		                           scoped_session=True,
		                           inject = [['entity_type', 'Shot_collection']])
		combo = self.widget.combo_collection
		combo.blockSignals(True)
		combo.clear()
		combo.addItem('')
		#slect_num = None
		for i, c in enumerate(self.collections):
			combo.addItem(c['name'])
			#if slect_collection and c['id'] == slect_collection['id']:
			#	slect_num = i
		combo.blockSignals(False)
		if slect_collection:
			self.select_collection(slect_collection)

		#self.widget.set_minimum_combo_size()


	def select_collection(self, collection):
		for i, c in enumerate(self.collections):
			if c['id'] == collection['id']:
				self.widget.combo_collection.setCurrentIndex(i+1)
				break
		else:
			self.widget.combo_collection.setCurrentIndex(0)


	def find_collection_w_shot(self, shot):
		if not shot:
			# qhsot hack
			shot = self.CHEAP_UGLY_HACK.DADDY.current_entity
		try:
			collection = api_scoll.find_one(shot)
		except:
			collection = None
		if collection:
			collection = collection.extract()
			for i, col in enumerate(self.collections):
				if col['id'] == collection['id']:
					self.widget.combo_collection.setCurrentIndex(i+1)
					break
			else:
				self.load_collections(collection)
		else:
			QtGui.QMessageBox.information(self.widget, 'Error',
			                              shot['code'] + ' is not linked to any collection',
			                              QtGui.QMessageBox.Ok)


	def __load_shotlist(): pass

	def on_collection_selected(self, num):
		if num==0:
			self.current_collection = None
			self.signal_collection_selected.emit('')
		else:
			self.current_collection = self.collections[num-1]

			from qshot.sql.model import Shot_collection
			coll = Shot_collection.find_one(Shot_collection.id==self.current_collection['id'])
			shots = [s.extract() for s in coll.shots]
			shots = sorted(shots, key=lambda s: s['code']) # @3922 order_by doesnt work

			self.widget.grid.updateView(shots)

		print 'on_collection_selected', num, self.current_collection




class CollectionListWidget(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'shotCollectionListWidget']

	signal_create_collection    = QtCore.pyqtSignal()
	signal_collection_selected  = QtCore.pyqtSignal(int)
	signal_shot_selected        = QtCore.pyqtSignal(object)
	signal_shot_added_to_collection = QtCore.pyqtSignal(object, object)
	signal_shot_removed         = QtCore.pyqtSignal()
	signal_find_coll_w_shot     = QtCore.pyqtSignal(object)
	signal_remove_shot          = QtCore.pyqtSignal()
	signal_shown                = QtCore.pyqtSignal()
	_signal_add_current_shot     = QtCore.pyqtSignal()

	signal_collection_name_changed  = QtCore.pyqtSignal(str)

	def __init__(self, parent,
	             projectname='solan2',
	             closeOnEscape=False,
	             CHEAP_UGLY_HACK = None,
	             #preSelectCollection=None,
	             #preSelectShot=''):
	             ):
		super(CollectionListWidget, self).__init__(parent)

		self.controller = CollectionController(self, CHEAP_UGLY_HACK)
		#self.preSelectCollection = preSelectCollection
		#self.preSelectShot = preSelectShot
		self.closeOnEscape = closeOnEscape

		self.setupUi(self)

		self.setWindowTitle("Shot Collections")
		import qshot.icons2 as qicons2
		self.setWindowIcon(qicons2.qshot_logo.getQIcon())

		self._add_grid()
		self.layout().insertWidget(3, self.grid.gridView)

		#self.f_search.autoClose = False
		#self.f_select_shot.autoClose = False

##		self.loader1 = omshots.DataLoader()
##		self.f_search = omshots.ShotOmnibar(self, self.loader1,
##		                                    autoClose=False, showSearchButton=True)
##		self.horizontalLayout_3.addWidget(self.f_search)

		#self.label_3.hide()
		self.f_search_placeholder.hide()
##		self.f_select_shot_placeholder.hide()

		self.loader2 = omshots.DataLoader()
		self.f_select_shot = omshots.ShotOmnibar(self, self.loader2,
		                                    autoClose=False, showSearchButton=True)
		self.horizontalLayout_5.addWidget(self.f_select_shot)

		self.combo_collection.currentIndexChanged.connect(
		    self.signal_collection_selected)

		self.button_create.clicked[bool].connect(
			lambda x: self.signal_create_collection.emit())

		self.button_find_collection.clicked[bool].connect(
			lambda x: self.signal_find_coll_w_shot.emit(None))

		self.button_add_current_shot.clicked[bool].connect(
			lambda x: self._signal_add_current_shot.emit())


		self.button_remove_shot.clicked[bool].connect(
			lambda x: self.signal_remove_shot.emit())

##		self.f_search.somethingSelected.connect(
##		    self.signal_find_coll_w_shot)

		self.f_select_shot.somethingSelected.connect(
		    self.signal_shot_selected)

		#self.f_search.setFocus()
		#self.grid.setFocus()

		#self.combo_collection.view().setSizeAdjustPolicy(QtGui.QComboBox.AdjustToContents)
		#self.combo_collection.view().setMinimumWidth(333)
		self.combo_collection.view().setSizePolicy(
		    QtGui.QSizePolicy.MinimumExpanding, QtGui.QSizePolicy.MinimumExpanding)
		#self.combo_collection.view().setHorizontalPolicy(Qt.QSizePolicy.MinimumExpanding)

##	def set_minimum_combo_size(self, *x):
##		return
##		comboSize = self.combo_collection.minimumSizeHint()
##		if comboSize.width() > self.combo_collection.width():
##			self.combo_collection.setMinimumWidth(self.combo_collection.width())
##		else:
##			if comboSize.width() > 666:
##				self.combo_collection.setMinimumWidth(666)
##			else:
##				self.combo_collection.setMinimumWidth(comboSize.width())
##		if comboSize.height() > 888:
##			self.combo_collection.setMinimumHeight(888)
##		else:
##			self.combo_collection.setMinimumHeight(comboSize.height())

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



def main(parent=None, standalone=False, projectname='', CHEAP_UGLY_HACK=None):
	##         preSelectCollection=None, preSelectShot=''):
	if standalone:
		app = QtGui.QApplication([])
		app.dark = True

	gui = CollectionListWidget(parent,
	                           projectname=projectname,
	                           CHEAP_UGLY_HACK=CHEAP_UGLY_HACK)
##	                           preSelectCollection=preSelectCollection)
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
	main(None, True)


##class CollectionLoaderThread(QtCore.QThread):
##	signal_got_result = QtGui.QLineEdit(dict)
##	def __init__(self, shot):
##		self.shot = shot
##
##	def run(self):
##		collections = execute(("SELECT id, code, name FROM Shot_collection "
##		                       "WHERE retired!=1 and id=%i") % self.shot['shot_collection_id'])
##		if collections:
##			self.signal_got_result.emit(collections[0]['name'])
##		else:
##			self.signal_got_result.emit('')
##
##
##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = QtGui.QLineEdit()
##	loadThread = CollectionLoaderThread(widget, {'id': 18335, 'shot_collection_id':3}))
##
##	widget.show()
##	app.exec_()