import qshot
from qshot.qt import QtGui, Qt, QtCore
if __name__=='__main__':
	# Must construct a QApplication before a QPaintDevice
	qapp = QtGui.QApplication([])
import qshot.ui.shotcollection_ui as ui
import qshot.qt.omnibar.omnibar_shots as omshots
import qshot.api.shotgroup as api_sgroup
from qshot.sql.helpers import execute
from qshot.loggers import register_logger, get_logname
import qshot.config as CONFIG
_LOGNAME = get_logname(__file__)
if qshot.QGRID1:
	import qshot.qgrid.controller as qgrid_controller
	import qshot.qgrid.delegates as qgrid_delegates
else:
	import qshot.qgrid2.controller as qgrid_controller
	import qshot.qgrid2.delegates as qgrid_delegates

class ShotShitDelegate(qgrid_delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		if 'qshot-dev' in __file__:
			text = (u'<b style="font-size: 14px">{code}</b> - {cut_duration} f<br>'
			        u'{title} (group id: {shotgroup_id})').format(**data._rowSourceData)
		else:
			text = (u'<b style="font-size: 14px">{code}</b> - '
			        '{cut_duration} f<br> {title}').format(**data._rowSourceData)
		super(ShotShitDelegate, self).paintText(painter, option, index, fontColor, data, text)


class ShotGroupDialogController(object):
	__debug = register_logger(_LOGNAME+'.ShotGroupDialogController').debug

	def __init__(self, widget, projectname, detailsFormCheapHack):
		self.__debug('')
		self.currentGroup = None
		self.widget = widget
		self.detailsFormCheapHack = detailsFormCheapHack

		# signal_createCollection - Emitted by ShotGroupDialog.button_create; calls self.createCollection()
		self.widget.signal_createCollection.connect(  lambda *x: self.createCollection(*x))

		self.widget.signal_entity_selected.connect(       lambda *x: self.addEntity(*x))
		self.widget.signal_find_group_w_entity.connect(lambda *x: self.findGroupWithEntity(*x))
		self.widget.signal_collection_selected.connect(   lambda *x: self._onGroupSelected(*x))
		self.widget.signal_remove_entity.connect(         lambda *x: self._removeEntity(*x))
		self.widget.signal_gui_show.connect(              lambda *x: self._afterGuiShow(*x))
		self.widget._signal_add_current_entity.connect(   lambda *x: self._addCurrentEntity(*x))


	def _afterGuiShow(self):
		"""Signalled by ShotGroupDialog.showEvent; fills the combo"""
		self.__debug('')
		self._fillCombo()
##		if self.widget.preSelectCollection:
##			self.selectGroup(self.widget.preSelectCollection)
##		#if self.widget.preSelectShot:
##			self.selectGroup(self.widget.preSelectCollection)
##		#if not isinstance(collection_id, (int,long)):
##		#	raise TypeError('collection_id')


	def createCollection(self, *x):
		"""Called through ``signal_createCollection``, which is emitted by
		``ShotGroupDialog.button_create.clicked``"""
		self.__debug('')
		from qshot.api._base import resolve
		shot = self.detailsFormCheapHack.DADDY.current_entity

		from qshot.sql.model import Shotgroup
		coll = Shotgroup(code='[Empty Group]',# % (shot.projectname, shot.code),
		                       name = '[Empty Group]',
		                       project_id = shot['project_id'],
		                       projectname = shot['projectname'],
		                       #shots=[shot]
		                       )
		coll.add_to_session()
		coll.commit()
		self._fillCombo(coll.extract())


	def _fillCombo(self, selectGroup=None):
		"""Fills the combo - called by createCollection(), _removeEntity(), addEntity()
		findGroupWithEntity() - maybe use """
		self.__debug('')
		project_id = self.detailsFormCheapHack.DADDY.config_page['project']['id']

		self.collections = _find_entitygroup('Shot', project_id)
		combo = self.widget.combo_group
		combo.blockSignals(True)
		combo.clear()
		combo.addItem('')
		#slect_num = None
		for i, c in enumerate(self.collections):
			combo.addItem(c['name'])
		combo.blockSignals(False)
		if selectGroup:
			self.selectGroup(selectGroup)


	def selectGroup(self, group, blockSignals=False):
		self.__debug('')
		index = 0
		for i, c in enumerate(self.collections):
			if c['id'] == group['id']:
				index = i+1
				break
		self.widget.combo_group.setCurrentIndex(index)


	def _onGroupSelected(self, num):
		self.__debug(str(num))
		if num==0:
			self.currentGroup = None
			self.signal_collection_selected.emit('')
		else:
			self.currentGroup = self.collections[num-1]

			from qshot.sql.model import Shotgroup
			coll = Shotgroup.find_one(Shotgroup.id==self.currentGroup['id'])
			shots = [s.extract() for s in coll.shots]
			shots = sorted(shots, key=lambda s: s['code']) # @3922 order_by doesnt work
			self.widget.grid.updateView(shots)

		self.widget.spinBox.setValue(self.currentGroup['id'])


	def addEntity(self, shot):
		self.__debug('')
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
##		self.__debug('')
##		shot = self.detailsFormCheapHack.DADDY.current_entity
##		self.addEntity(shot)

	def _addCurrentEntity(self, *x):
		self.__debug('')
		v = self.detailsFormCheapHack.DADDY.GRID.view()
		selected = v.getSelectedItems()
		for sel in selected:
			self.addEntity(sel._sourceData_)


	def _removeEntity(self, *x):
		self.__debug('')
		from qshot.api._base import resolve
		shots = [s['sourcedata'] for s in self.widget.grid.viewManager.getSelected()]
		collection = api_sgroup.remove_entities(self.currentGroup, shots)
		self.widget.signal_entity_removed.emit()

		self.widget.signal_collection_name_changed.emit(collection.name)
		self._fillCombo(collection)


	def findGroupWithEntity(self, shot):
		self.__debug(str(shot))
		if not shot:
			# qhsot hack
			shot = self.detailsFormCheapHack.DADDY.current_entity
		try:
			collection = api_sgroup.find_one(shot)
		except:
			collection = None
		if collection:
			collection = collection.extract()
			for i, col in enumerate(self.collections):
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


def _find_entitygroup(entity_type, project_id):
	entity_type = entity_type.capitalize()
	return execute(("SELECT id,code,name FROM %sgroup "
	                "WHERE project_id='%i' AND retired = 0 "
	                "ORDER BY name") % (entity_type, project_id),
	               scoped_session=True,
	               inject = [['entity_type', entity_type+'group']])


class ShotGroupDialog(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'ShotGroupDialog']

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

	__debug = register_logger(_LOGNAME+'.ShotGroupDialogController').debug

	def __init__(self, parent,
	             projectname='solan2',
	             closeOnEscape=False,
	             detailsFormCheapHack = None,
	             #preSelectCollection=None,
	             #preSelectShot=''):
	             ):
		super(ShotGroupDialog, self).__init__(parent)
		self.__debug('init')

		self.controller = ShotGroupDialogController(self, projectname, detailsFormCheapHack)
		#self.preSelectCollection = preSelectCollection
		#self.preSelectShot = preSelectShot
		self.closeOnEscape = closeOnEscape

		self.setupUi(self)

		self.setWindowTitle("Shot Groups")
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

		self.loader2 = omshots.DataLoader(projectname=projectname)
		self.f_select_shot = omshots.ShotOmnibar(self, self.loader2, autoClose=False)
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
		CONFIG._set_tooltip(self, 'shot_widget.ShotGroupDialog')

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
		self.__debug('')
		columns = [{
		        'code': 'thumbnail',
		        'nicename': 'Thumbnail',
		        'width': 80,
		        'datatype': 'filmstrip'
		    },{
		        'code': 'code',
		        'nicename': 'Shot',
		        'width': 80,
		        'cellDelegateClass': ShotShitDelegate
		    }]

		self.grid = qgrid_controller.Controller(self,
		                                              lazy = False,
		                                              name = 'ShotGroupDialog',
		                                              app_id = self._app_id,
		                                              thumbnailRatio = 1.77777,
		                                              columnConfig = columns)

	def showEvent(self, event):
		self.__debug('showEvent > emit signal_gui_show')
		super(ShotGroupDialog, self).showEvent(event)
		self.signal_gui_show.emit()

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		self.__debug('')
		if e.key() == QtCore.Qt.Key_Escape and self.closeOnEscape:
			self.close()



def main(parent=None, standalone=False, projectname='', detailsFormCheapHack=None):
	##         preSelectCollection=None, preSelectShot=''):
	if standalone:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qapp.dark = True

	gui = ShotGroupDialog(parent,
	                      projectname=projectname,
	                      detailsFormCheapHack=detailsFormCheapHack)
##	                           preSelectCollection=preSelectCollection)
	if standalone:
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(gui)

	#gui.resize(400, 900)
	gui.show()
	QtGui.QApplication.processEvents()

	if standalone:
		qapp.exec_()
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
##		collections = execute(("SELECT id, code, name FROM Shotgroup "
##		                       "WHERE retired=0 and id=%i") % self.shot['shotgroup_id'])
##		if collections:
##			self.signal_got_result.emit(collections[0]['name'])
##		else:
##			self.signal_got_result.emit('')
##
##
##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
##	widget = QtGui.QLineEdit()
##	loadThread = CollectionLoaderThread(widget, {'id': 18335, 'shotgroup_id':3}))
##
##	widget.show()
##	qapp.exec_()