import qshot
from qshot.api._base import resolve
from qshot.qt import QtGui, Qt, QtCore, set_windows_app_id
import qshot.icons2 as qicons

if __name__=='__main__':
	# Must construct a QApplication before a QPaintDevice
	qapp = QtGui.QApplication([])
	set_windows_app_id('ShotGroupEditor')

import qshot.ui.shotGroupEditor_ui as ui
import qshot.qt.omnibar.entitybar as entity_bar
import qshot.api.shotgroup as api_sgroup
from qshot.sql.helpers import execute
import qshot.config as CONFIG

import qshot.loggers2 as loggers

import qshot.qgrid2.controller as qgrid_controller
import qshot.qgrid2.delegates as qgrid_delegates

class SummaryDelegate(qgrid_delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		if 'qshot-dev' in __file__:
			text = (u'<b style="font-size: 14px">{code}</b> - {cut_duration} f<br>'
			        u'{title} (group id: {shotgroup_id})').format(**data._rowSourceData18)
		else:
			text = (u'<b style="font-size: 14px">{code}</b> - '
			        '{cut_duration} f<br> {title}').format(**data._rowSourceData18)
		super(SummaryDelegate, self).paintText(painter, option, index, fontColor, data, text)


class Controller(object):
	log = loggers.getLogger(__name__+'.Controller')

	def __init__(self, parent, app, project, daddy):
		self.log.debug('')
		self.currentGroup = None
		self.app = app
		self.parent = parent
		self.project = project
		self.daddy = daddy

	def showDialog(self):
		"""Signalled by Dialog.showEvent; fills the combo"""
		self.log.debug('')
		self.widget = Dialog(self.parent, self.app, self.project, self.daddy)

		self.app.window = self.widget
		self.app.gui.apply_dark_scheme()
		self.widget.show()
		# signal_createCollection - Emitted by Dialog.button_create; calls self.createCollection()
		self.widget.signal_createCollection.connect(  lambda *x: self.createCollection(*x))

		self.widget.signal_entity_selected.connect(       lambda *x: self.addEntity(*x))
		self.widget.signal_find_group_w_entity.connect(lambda *x: self.findGroupWithEntity(*x))
		self.widget.signal_collection_selected.connect(   lambda *x: self._onGroupSelected(*x))
		self.widget.signal_remove_entity.connect(         lambda *x: self._removeEntity(*x))
		self.widget._signal_add_current_entity.connect(   lambda *x: self._addCurrentEntity(*x))

		self._fillCombo(initialLoad=True)
		return self.widget
##		if self.widget.preSelectCollection:
##			self.selectGroup(self.widget.preSelectCollection)
##		#if self.widget.preSelectShot:
##			self.selectGroup(self.widget.preSelectCollection)
##		#if not isinstance(collection_id, (int,long)):
##		#	raise TypeError('collection_id')

	def createCollection(self, *x):
		"""Called through ``signal_createCollection``, which is emitted by
		``Dialog.button_create.clicked``"""
		self.log.debug('')
		shot = self.daddy.current_entity

		from qshot.sql.model import Shotgroup
		coll = Shotgroup(code='[Empty Group]',
		                 name = '[Empty Group]',
		                 project_id = shot['project_id'],
		                 projectname = shot['projectname'])
		coll.add_to_session()
		coll.commit()
		self._fillCombo(coll.extract())

	def _fillCombo(self, initialLoad=False):
		"""Fills the combo - called by createCollection(), _removeEntity(), addEntities()
		findGroupWithEntity() - maybe use """
		self.log.debug('')

		self.listsOfThings = _fetchListOfThings('ShotGroup', self.project['id']) # silly name for easy diffing of playlist/shotgroup editors

		if self.listsOfThings:
			self.widget.fillCombo(self.listsOfThings)
			if initialLoad:
				self.selectGroup(self.listsOfThings[0])

	def selectGroup(self, group, blockSignals=False):
		self.log.debug('')
		index = 0
		for i, c in enumerate(self.listsOfThings):
			if c['id'] == group['id']:
				index = i+1
				break
		self.widget.combo_group.setCurrentIndex(index)

	def _onGroupSelected(self, num):
		self.log.debug(str(num))
		if num==0:
			self.currentGroup = None
			self.signal_collection_selected.emit('')
		else:
			self.currentGroup = self.listsOfThings[num-1]

		self.loadGrid(self.currentGroup['id'])
		self.widget.spinBox.setValue(self.currentGroup['id'])

	def addEntity(self, shot):
		self.log.debug('')
		if self.currentGroup:
			collection = self.currentGroup
			api_sgroup.add_entity(self.currentGroup, shot)
		else:
			QtGui.QMessageBox.information(self.widget,
			            'Error',
			            'No collection selected. Please select one or create a new one',
			            QtGui.QMessageBox.Ok)
			return

		self.widget.signal_collection_name_changed.emit(collection['name'])
		self._fillCombo(collection)
		self.widget.signal_entity_added.emit(collection, shot)

##	def _addCurrentEntity(self, *x):
##		self.log.debug('')
##		shot = self.daddy.current_entity
##		self.addEntity(shot)
	def loadGrid(self, playlist_id):
		from qshot.sql.model import Shotgroup
		coll = Shotgroup.find_one(Shotgroup.id==self.currentGroup['id'])
		shots = [s.extract() for s in coll.shots]
		shots = sorted(shots, key=lambda s: s['code']) # @3922 order_by doesnt work
		self.widget.grid.load(shots)
	def _receivedDrop(self, view, dataUnderCursor, dropData):
		self.addEntities(dropData['droppedEntities'])

	def _addCurrentEntity(self, *x):
		self.log.debug('')
		v = self.daddy.formGrid.view3()
		selected = v.getSelectedItems()
		for sel in selected:
			self.addEntity(sel.itemRowSourceData)

	def _removeEntity(self, *x):
		self.log.debug('')
		from qshot.api._base import resolve
		shots = [s['sourcedata'] for s in self.widget.grid.viewManager.getSelected()]
		collection = api_sgroup.remove_entities(self.currentGroup, shots)
		self.widget.signal_entity_removed.emit()

		self.widget.signal_collection_name_changed.emit(collection.name)
		self._fillCombo(collection)

	def findGroupWithEntity(self, shot):
		self.log.debug(str(shot))
		if not shot:
			# qhsot hack
			shot = self.daddy.current_entity
		try:
			collection = api_sgroup.find_one(shot)
		except:
			collection = None
		if collection:
			collection = collection.extract()
			for i, col in enumerate(self.listsOfThings):
				if col['id'] == collection['id']:
					self.widget.combo_group.setCurrentIndex(i+1)
					break
			else:
				# why refilling combo. Maybe if new collections have been created in the meantime?
				# breakpoint 2015-09-10
				self._fillCombo(collection)
		else:
			QtGui.QMessageBox.information(self.widget, 'Error',
			                              shot['code'] + ' is not linked to any collection',
			                              QtGui.QMessageBox.Ok)


def _fetchListOfThings(entity_type, project_id):
	entity_type = entity_type.capitalize()
	return execute(("SELECT id,code,name FROM %s "
	                "WHERE project_id='%i' AND retired = 0 "
	                "ORDER BY name") % (entity_type, project_id),
	               scoped_session=True, precommit = False,
	               inject = [['entity_type', entity_type]])


class Dialog(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'Dialog']

	signal_createCollection    = QtCore.pyqtSignal()
	signal_collection_selected = QtCore.pyqtSignal(int)
	signal_entity_selected     = QtCore.pyqtSignal(object)
	signal_entity_added        = QtCore.pyqtSignal(object, object)
	signal_entity_removed      = QtCore.pyqtSignal()
	signal_find_group_w_entity= QtCore.pyqtSignal(object)
	signal_remove_entity       = QtCore.pyqtSignal()
	signal_gui_show            = QtCore.pyqtSignal()
	_signal_add_current_entity = QtCore.pyqtSignal()

	signal_collection_name_changed  = QtCore.pyqtSignal(str)
	signal_receivedDrop        = QtCore.pyqtSignal(object, object, dict)

	log = loggers.getLogger(__name__+'.Dialog')

	def __init__(self, parent, app, project,
	             closeOnEscape=False,
	             daddy = None):
		super(Dialog, self).__init__(parent)
		self.log.debug('init')

		self.app18 = qshot.connect_app2018(self, app=app)
		self.project = project
		#self.preSelectCollection = preSelectCollection
		#self.preSelectShot = preSelectShot
		self.closeOnEscape = closeOnEscape

		self.setupUi(self)

		self.setWindowTitle("Shot Groups")
		self.setWindowIcon(qicons.shotgun.MocapSetup.getQIcon())

		self._add_grid()
		self.layout().insertWidget(3, self.grid.gridView)

		#self.f_search.autoClose = False
		#self.f_select_shot.autoClose = False

##		self.loader1 = entity_bar.DataLoader()
##		self.f_search = entity_bar.ShotOmnibar(self, self.loader1,
##		                                    autoClose=False, showSearchButton=True)
##		self.horizontalLayout_3.addWidget(self.f_search)

		#self.label_3.hide()
		self.f_search_placeholder.hide()
##		self.f_select_shot_placeholder.hide()

		self.loader2 = entity_bar.ShotLoader(project=self.project['code'])
		self.f_select_shot = entity_bar.ShotBar(self, self.loader2, autoClose=False)
		#, showSearchButton=True)
		self.horizontalLayout_5.addWidget(self.f_select_shot)

		self.combo_group.currentIndexChanged.connect(
		    self.signal_collection_selected)

		self.button_create.clicked[bool].connect(
			lambda x: self.signal_createCollection.emit())

		self.button_find_group.clicked[bool].connect(
			lambda x: self.signal_find_group_w_entity.emit(None))

		self.button_add_current_shot.clicked[bool].connect(
			lambda x: self._signal_add_current_entity.emit())

		self.button_remove_shot.clicked[bool].connect(
			lambda x: self.signal_remove_entity.emit())

##		self.f_search.somethingSelected.connect(
##		    self.signal_find_group_w_entity)

		self.f_select_shot.somethingSelected.connect(
		    self.signal_entity_selected)

		#self.f_search.setFocus()
		#self.grid.setFocus()

		#self.combo_group.view().setSizeAdjustPolicy(QtGui.QComboBox.AdjustToContents)
		#self.combo_group.view().setMinimumWidth(333)
		self.combo_group.view().setSizePolicy(
		    QtGui.QSizePolicy.MinimumExpanding, QtGui.QSizePolicy.MinimumExpanding)

		for k,v in self.__dict__.items():
			if isinstance(v, QtGui.QWidget):
				CONFIG._set_tooltip(v, 'shot_widget/'+k)
		CONFIG._set_tooltip(self, 'shot_widget.Dialog')

		#self.combo_group.view().setHorizontalPolicy(Qt.QSizePolicy.MinimumExpanding)

##	def set_minimum_combo_size(self, *x):
##		return
##		comboSize = self.combo_group.minimumSizeHint()
##		if comboSize.width() > self.combo_group.width():
##			self.combo_group.setMinimumWidth(self.combo_group.width())
##		else:
##			if comboSize.width() > 666:
##				self.combo_group.setMinimumWidth(666)
##			else:
##				self.combo_group.setMinimumWidth(comboSize.width())
##		if comboSize.height() > 888:
##			self.combo_group.setMinimumHeight(888)
##		else:
##			self.combo_group.setMinimumHeight(comboSize.height())

	def _add_grid(self):
		self.log.debug('')
		columns = [{
		        'code': 'thumbnail',
		        'nicename': 'Thumbnail',
		        'width': 80,
		        'datatype': 'filmstrip'
		    },{
		        'code': 'code',
		        'nicename': 'Shot',
		        'width': 80,
		        'cellDelegateClass': SummaryDelegate
		    }]

		self.grid = qgrid_controller.Controller(self,
		                                        APPX = self.app18,
		                                        lazy = False,
		                                        acceptDropXXX = True,
		                                        objectName2018 = self.project['code']+'/Dialog/grid',
		                                        thumbnailRatio = 1.77777,
		                                        columnConfig = columns)
		self.grid.page_type = 'ShotGroup'
		self.grid.views.gridView.receivedDropShit.connect(self.signal_receivedDrop)
		self.grid.views.boxView.receivedDropShit.connect(self.signal_receivedDrop)
	def fillCombo(self, listsOfThings):
		combo = self.combo_group
		combo.blockSignals(True)
		combo.clear()
		combo.addItem('')
		#slect_num = None
		for i, c in enumerate(listsOfThings):
			combo.addItem(c['name'])
		combo.blockSignals(False)

	def showEvent(self, event):
		self.log.debug('showEvent > emit signal_gui_show')
		super(Dialog, self).showEvent(event)
		self.signal_gui_show.emit()

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		self.log.debug('')
		if e.key() == QtCore.Qt.Key_Escape and self.closeOnEscape:
			self.close()

def _demo():
	from qshot.core import Application

	class App(Application):
		id_2018 = (qshot.__id2__, 'ShotGroupDialogDemo')
		_gui_settings = {'multi_select': True,
		                 'sidebar_show_debug_buttons': qshot.DEV,
		                 'sidebar_show_workspace_combo': False}
	app = App()

	editor = Controller(None,
	                    project={'code': 'solan3', 'id': 1000},
	                    daddy=False,
	                    app = app)
	gui = editor.showDialog()
	qapp.exec_()

if __name__=='__main__':
	_demo()