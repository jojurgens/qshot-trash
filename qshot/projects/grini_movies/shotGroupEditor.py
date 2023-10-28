"""
ShotGroups were used a lot on the Grini movies, for the 'same as' fucntionality.
They were superseded by slates on Kardemommeby.
ShotGroups are exclusive groups of shots, where each shot can only belong to a single
group - with som half assed gui support, automatic naming of groups, and so on.
They will probably be deprecated, or refactored into something more generic,
like `ExclusiveGroup`.
"""
import qshot
from qshot import api
from qshot import qgrid
from qshot.qt import QtGui, Qt, QtCore, set_windows_app_id
import qshot.icons2 as qicons
from qshot.qsix import long

if __name__=='__main__':
	# Must construct a QApplication before a QPaintDevice
	qapp = QtGui.QApplication([])
	set_windows_app_id('ShotGroupEditor')

import qshot.gui.ui.shotGroupEditor_ui as ui
import qshot.qt.omnibar.entitybar as entity_bar
from qshot.sql.helpers import execute
import qshot.config as CONFIG
import qshot.projects.grini_movies.shotgroups as api_sgroup


from qshot import loggers

import qshot.qgrid.controller as qgrid_controller
import qshot.qgrid.delegates as qgrid_delegates

class SummaryDelegate(qgrid.delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		if qshot.DEBUGMODE:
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

	def createCollection(self, *x):
		"""Called through ``signal_createCollection``, which is emitted by
		``Dialog.button_create.clicked``"""
		self.log.info('')
		# First see if there are any empty groups already. If so, reuse it
		#from qshot.api import shotgroup
		#group = shotgroup.find_empty_groups(self.project, one=True)


		from qshot.sql.model import Shotgroup
		coll = Shotgroup(code='[Empty Group]',
		                 name = '[Empty Group]',
		                 project_id = self.project['id'],
		                 projectname = self.project['code'])
		coll.add_to_session()
		coll.commit()
		self._fillCombo(coll.id)

	def addEntities(self, shots):
		self.log.debug('')
		if self.currentGroup:
			collection = self.currentGroup
			for shot in shots:
				api_sgroup.add_entity(self.currentGroup, shot)
		else:
			QtGui.QMessageBox.information(self.widget,
			            'Error',
			            'No collection selected. Please select one or create a new one',
			            QtGui.QMessageBox.Ok)
			return

		#self.widget.signal_collection_name_changed.emit(collection['name'])
		self._fillCombo(collection['id'])
		self.loadGrid(collection['id']) # Load may happen twice if we get signalled from parent gui
		self.widget.signal_entity_added.emit(collection, shot)

	def showDialog(self):
		"""Signalled by Dialog.showEvent; fills the combo"""
		self.log.debug('')
		self.widget = Dialog(self.parent, self.app, self.project, self.daddy)

		#self.app.window = self.widget # FUCK no!
		#self.app.gui.apply_dark_scheme()
		self.widget.show()
		# signal_createCollection - Emitted by Dialog.button_create; calls self.createCollection()
		self.widget.signal_createCollection.connect(  lambda *x: self.createCollection(*x))

		self.widget.signal_entity_selected.connect(       lambda *x: self.addEntities(*x))
		self.widget.signal_find_group_w_entity.connect(lambda *x: self.findGroupWithEntity(*x))
		self.widget.signal_collection_selected.connect(   lambda *x: self._onGroupSelected(*x))
		self.widget.signal_remove_entity.connect(         lambda *x: self._removeEntity(*x))
		self.widget._signal_add_current_entity.connect(   lambda *x: self._addCurrentEntity(*x))
		self.widget.signal_receivedDrop.connect(          lambda *x: self._receivedDrop(*x))

		self._fillCombo(None)
		return self.widget

	def _fillCombo(self, selectGroup):
		"""Fills the combo - called by createCollection(), _removeEntity(), addEntities()
		findGroupWithEntity() - maybe use """
		self.log.debug('')
		if selectGroup:
			assert isinstance(selectGroup, (int, long)), Typee

		self.groups = _getGroups('ShotGroup', self.project['id']) # silly name for easy diffing of playlist/shotgroup editors
		self.widget.fillCombo(self.groups)
		if selectGroup:
			self.selectGroup(selectGroup)

	def selectGroup(self, groupId, blockSignals=False):
		self.log.debug('')
		index = 0
		for i, c in enumerate(self.groups):
			if c['id'] == groupId:
				index = i+1
				break
		self.widget.combo_group.setCurrentIndex(index)

	def _onGroupSelected(self, num):
		self.log.debug(str(num))
		if num==0:
			self.currentGroup = None
			#self.signal_collection_selected.emit('')
			self.loadGrid(None)
		else:
			self.currentGroup = self.groups[num-1]
			self.loadGrid(self.currentGroup['id'])
			if self.currentGroup:
				self.widget.spinBox.setValue(self.currentGroup['id'])

	def loadGrid(self, playlist_id):
		self.log.debug(str(playlist_id))
		if playlist_id is None:
			self.widget.grid._clearGrid()
		else:
			from qshot.sql.model import Shotgroup
			coll = Shotgroup.find_one(Shotgroup.id==self.currentGroup['id'])
			shots = [s.extract() for s in coll.shots]
			shots = sorted(shots, key=lambda s: s['code']) # @3922 order_by doesnt work
			self.widget.grid._loadGrid(shots)

	def _receivedDrop(self, view, dataUnderCursor, dropData):
		self.addEntities(dropData['droppedEntities'])

	def _addCurrentEntity(self, *x):
		self.log.debug('')
		v = self.daddy.formGrid.view3()
		selected = v.getSelectedItems()
		self.addEntities([sel.itemRowSourceData for sel in selected])

	def _removeEntity(self, *x):
		self.log.debug('')
		shots = [s['sourcedata'] for s in self.widget.grid.viewManager._vm_getSelected()]
		group = api_sgroup.remove_entities(self.currentGroup, shots)
		self.widget.signal_entity_removed.emit()

		#self.widget.signal_collection_name_changed.emit(group.name)
		self._fillCombo(self.currentGroup['id'])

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
			for i, col in enumerate(self.groups):
				if col['id'] == collection['id']:
					self.widget.combo_group.setCurrentIndex(i+1)
					break
			else:
				# why refilling combo. Maybe if new collections have been created in the meantime?
				# breakpoint 2015-09-10
				self._fillCombo(collection['id'])
		else:
			QtGui.QMessageBox.information(self.widget, 'Error',
			                              shot['code'] + ' is not linked to any collection',
			                              QtGui.QMessageBox.Ok)


def _getGroups(entity_type, project_id):
	entity_type = entity_type.capitalize()
	return api.execute_query(("SELECT id,name FROM %s "
	                          "WHERE project_id='%i' AND retired = 0 "
	                          "ORDER BY name") % (entity_type, project_id),
	                         scoped_session=True,
	                         inject = [['entity_type', entity_type]])


class Dialog(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'Dialog']

	signal_createCollection    = QtCore.Signal()
	signal_collection_selected = QtCore.Signal(int)
	signal_entity_selected     = QtCore.Signal(object)
	signal_entity_added        = QtCore.Signal(object, object)
	signal_entity_removed      = QtCore.Signal()
	signal_find_group_w_entity = QtCore.Signal(object)
	signal_remove_entity       = QtCore.Signal()
	signal_gui_show            = QtCore.Signal()
	_signal_add_current_entity = QtCore.Signal()
	signal_receivedDrop        = QtCore.Signal(object, object, dict)
	#signal_collection_name_changed = QtCore.Signal(str)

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
##		self.f_search_placeholder.hide()
##		self.f_select_shot_placeholder.hide()

		# OmniBar
		##self.loader2 = entity_bar.ShotLoader(project=self.project['code'])
		##self.f_select_shot = entity_bar.ShotBar(self, self.loader2, autoClose=False)
		###, showSearchButton=True)
		##self.horizontalLayout_5.addWidget(self.f_select_shot)
		##self.f_select_shot.somethingSelected.connect(
		##    self.signal_entity_selected)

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

		self.grid = qgrid.controller.Controller(self,
		                                        APPX = self.app18,
		                                        lazy = False,
		                                        acceptDropXXX = True,
		                                        objectName2018 = self.project['code']+'/Dialog/grid',
		                                        thumbnailRatio = 1.77777,
		                                        columnConfig = columns)
		self.grid.page_type = 'ShotGroup'
		self.grid.viewManager.gridView.receivedDropShit.connect(self.signal_receivedDrop)
		self.grid.viewManager.boxView.receivedDropShit.connect(self.signal_receivedDrop)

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
	from qshot.core import DemoApplication

	class App(DemoApplication):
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




class ShotGroupHackParty(object): # ShotGroupController
	"""

	ShotGroups were used a lot on the Grini movies, for the 'same as' fucntionality.
	They're exclusive groups of shots, where each sho0t can only belong to a single
	group - with som half assed gui support, automatic naming of groups, and so on.
	They will probably be deprecated, or refactored into something more generic,
	like `ExclusiveGroup`.

	This is a hacky and much too deeply coupled manager of both the ShotGroup
	 dialog and callbacks to main Shot Details form.

	``self.form`` is the Shot details panel

	``self.lineEdit`` is the shot_group lineEdit that show the name of shotgroup
	selected shot belongs to (if any)

	The ShotGroup dialog is opened when user clicks form.gui.button_showShotGroup.
	The form calls ``self.showDialog()``, which then calls ``qshot.gui.widgets.shotGroupEditor``.
	"""
	_log = loggers.getLogger(__name__+'.ComboBox')

	def __init__(self, form):
		self._log.nag('init')
		self.form = form
		self.gui = form.gui
		self.lineEdit = form.gui.shot_group
		self.button_loadShotGroup = self.gui.button_loadShotGroup
		self.button_showShotGroup = self.gui.button_showShotGroup
		self.dialog = None

	def setText(self, shot):
		"""Set the text in the shotgroup field. Fires an SQL query"""
		# TODO 2015-09-08: Put this in a thread?
		self._log.debug('%s - shotgroup_id: %s' % (shot['code'],shot['shotgroup_id']))
		if shot['shotgroup_id']:
			name = api_sgroup.get_name(shot['shotgroup_id'])
			if name:
				self.lineEdit.setText(name)
		else:
			self.lineEdit.setText('')

	def loadGroupInGrid(self):
		"""Loads members of current group in parent's shot grid"""
		self._log.debug('')
		form = self.form
		if hasattr(form.gui.button_loadShotGroup, 'CLEAR_SEARCH_hackhackhack')\
		   and form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack:

			form.gui.button_loadShotGroup.setIcon(qicons2.arrow.thin_right_8.getQIcon())
			form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = False

			sidebar = form.daddy.mainPage.sidebar
			sidebar.customSearch.checkBox.setVisible(False)
			sidebar.gui.customSearch.setText('')
			sidebar.customSearch.checkBox.setChecked(False)
			sidebar.accordion_widget.setEnabled(True)
			qth.setValue(self.lineEdit, '', True)
			sidebar._emit_filters_changed()

		else:
			form.gui.button_loadShotGroup.setIcon(qicons2.actions.clear_small.getQIcon())
			form.gui.button_loadShotGroup.CLEAR_SEARCH_hackhackhack = True

			#current_entity__shotgroup_id = form.DADDY.current_entity
			#if current_entity__shotgroup_id:
			current_entity__shotgroup_id = form.daddy.current_entity.get('shotgroup_id')

			if current_entity__shotgroup_id:
				sidebar = form.daddy.mainPage.sidebar
				sidebar.customSearch.checkBox.setVisible(True)
				sidebar.customSearch.lineEdit.setText('shotgroup_id:%s' % current_entity__shotgroup_id)
				sidebar.customSearch.checkBox.setChecked(True)
				sidebar.accordion_widget.setEnabled(False)
				sidebar._emit_filters_changed()
			else:
				form.DADDY.DADDY.widget.signal_command.emit('popupMessage',
				                                            {'message':  'Current shot does not belong to any ShotGroup',
				                                             'timeout': 800,
				                                             'underMouse':True})
	def showDialog(self):
		self._log.debug('')
		form = self.form
		if self.dialog:
			if self.dialog.isVisible():
				return

		self.editor = Controller(form.gui.scrollArea,
										form.app18,
		                                project = self.form.daddy.project,
		                                daddy = form.daddy)
		self.dialog = self.editor.showDialog()

		self.dialog.signal_entity_added.connect(
		    lambda: self._on_shot_added_to_collection())

		self.dialog.signal_entity_removed.connect(
		    lambda: self._on_shot_added_to_collection())

	def _on_shot_added_to_collection(self):
		"""Reload grid and force set *same* entity so that shotgroup shows in form
		and details grid. This is clumsy - should just inject"""
		self._log.debug('')
		form = self.form
		form.daddy.reloadPanels(reloadGrid=True)


if __name__=='__main__':
	#from qshot.api import shotgroup
	#for prj in ('hakkebakke','knerten4','solan2','solan2_animatic35','solan3','kardemommeby'):
	#	groups = shotgroup.find_empty_groups(prj, one=False)
	#	for gr in groups:
	#		gr.session.delete(gr)
	_demo()