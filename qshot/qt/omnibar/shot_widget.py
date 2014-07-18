from qshot.qt import QtGui, Qt, QtCore
import qshot.qgrid.controller
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.ui.shotcollection_ui as ui
import qshot.qt.omnibar.omnibar_shots as omshots
import qshot.qgrid.delegates


class ShotShitDelegate(qshot.qgrid.delegates.BaseDelegate):
	pass


class ShotWidgetController(object):
	def __init__(self, widget):
		self.current_collection = None
		self.widget = widget

		self.widget.signal_create_collection.connect(self.create_collection)
		self.widget.signal_shot_selected.connect(self.add_shot)
		self.widget.signal_remove_shot.connect(self.remove_shot)

	def create_collection(self, *x):
		print 'create_collection'

	def add_shot(self, *x):
		print 'add_shot', x

	def remove_shot(self, *x):
		print 'remove_shot'

	def load_collections(self):


class DataLoader(loader.LoaderThread):
	"""Thread to populate the initial file list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		from qshot.sql.helpers import execute
		shots = execute(("SELECT id, code, cut_duration, title, _thumbnail "
		                 "FROM Shot WHERE projectname='solan2' and retired!=1"),
		                scoped_session=True)
		for s in shots:
			thumbnail = ''
			if s['_thumbnail']:
				try:
					s['thumbnail'] = eval(s['_thumbnail'])['thumbnail_path'] % 128
				except:
					s['thumbnail'] = 'error'

##			shortname = s['code'].replace('q00','q').replace('q0','q')\
##			    .replace('s00','s').replace('s0','s').replace('.0','').replace('_','')
			item = QtGui.QStandardItem(s['code'])
			#item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(s['code'], constants.FILTER_ROLE)
			item.setData(s, constants.LONG_NAME_ROLE)

			self._model.appendRow(item)
		#print 'got %i in %s' % (len(assets), time.time()-tm)


class ShotWidget(QtGui.QDialog, ui.Ui_Dialog):
	signal_create_collection    = QtCore.pyqtSignal()
	signal_collection_selected  = QtCore.pyqtSignal(int)
	signal_shot_selected        = QtCore.pyqtSignal(object)
	signal_remove_shot          = QtCore.pyqtSignal(object)

	def __init__(self, parent, projectname='solan2'):
		super(ShotWidget, self).__init__(parent)
		self.controller = ShotWidgetController(self)

		self.setupUi(self)

		self._add_grid()
		self.layout().addWidget(self.grid.gridView)

		#self.f_search.autoClose = False
		#self.f_select_shot.autoClose = False

		#self.loader1 = omshots.DataLoader()
		#self.f_search.setupCompletion(self.loader1)

		self.label_3.hide()
		self.f_search_placeholder.hide()
		self.f_select_shot_placeholder.hide()

		self.loader2 = omshots.DataLoader()
		self.f_select_shot = omshots.ShotOmnibar(self, self.loader2, autoClose=False)
		self.horizontalLayout_3.addWidget(self.f_select_shot)

		self.combo_collection.currentIndexChanged.connect(
		    self.signal_collection_selected)

		self.button_create.clicked[bool].connect(
			lambda x: self.signal_create_collection.emit())

		self.button_remove_shot.clicked[bool].connect(
			lambda x: self.signal_remove_shot.emit())

		self.f_select_shot.somethingSelected.connect(
		    self.signal_shot_selected)


	def _add_grid(self):
		columns = [
		    FilmStripColumn(width=128),
		    {
		        'code': 'shitBang',
		        'nicename': 'Shot',
		        'width': 185,
		        'cellDelegateClass': ShotShitDelegate
		    }]

		self.grid = qshot.qgrid.controller.Controller(self,
		                                              lazy = False,
		                                              name = 'shotWidget',
		                                              app_id = ['qshot', 'shotWidget'],
		                                              columnConfig = columns)



def main(standalone=False, projectname=''):
	if standalone:
		app = QtGui.QApplication([])
		app.dark = True

	gui = ShotWidget(None, projectname=projectname)
	if standalone:
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(gui)

	gui.resize(400, 900)
	gui.show()
	QtGui.QApplication.processEvents()

	if standalone:
		app.exec_()
	else:
		return gui


if __name__=='__main__':
	main(True)