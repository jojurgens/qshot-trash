from __future__ import print_function
import qshot
import qshot.api as api
from qshot.qt import QtGui, Qt, QtCore, set_windows_app_id
import qshot.icons2 as qicons
import qshot.lib.helpers as h

if __name__=='__main__':
	# Must construct a QApplication before a QPaintDevice
	qapp = QtGui.QApplication([])
	set_windows_app_id('PlayListEditor')


import qshot.ui.shotGroupEditor_ui as ui
import qshot.qt.omnibar.entitybar as entity_bar
import qshot.api.shotgroup as api_sgroup
import qshot.sql.model as m
import qshot.config as CONFIG

from qshot import loggers

import qshot.qgrid.controller as qgrid_controller
import qshot.qgrid.delegates as qgrid_delegates

class SummaryDelegate(qgrid_delegates.HtmlDelegate):
	def paintText(self, painter, option, index, fontColor, data, text):
		self.columnSingle['html'] = True
		if qshot.DEV:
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
		self.log.debug('')

		name, ok = QtGui.QInputDialog.getText(self.widget, 'Playlist Name', 'Enter playlist name')
		if not ok:
			return
		code = h.str_safe(name)

		existing = api._fnd('Playlist', code=code, project_id=self.project['id'])
		if existing:
			QtGui.QMessageBox.warning(self.widget, 'No no',
			                          u"A playlist named %s already exists" % name)
			return


		coll = m.Playlist(code=code, name=name,
		                 project = api.resolve('Project', self.project))
		coll.add_to_session()
		coll.commit()
		self._fillCombo()
		self.selectGroup(coll.id)

	def addEntities(self, shots):
		if not isinstance(shots, (list, tuple)):
			shots = [shots]
		self.log.info('Add %i shots' % len(shots))
		if not self.currentGroup:
			QtGui.QMessageBox.information(self.widget,
			            'Add this to WHAT?',
			            'No playlist selected',
			            QtGui.QMessageBox.Ok)
			return
		playlist = api.resolve('Playlist', self.currentGroup)
		#shots = api.resolve('Shot', shots)

		items = []
		for i, shotdata in enumerate(shots): # shotdata = shots[0]
			shot = api.resolve('Shot', shotdata, precommit=qshot.constants.precommit_false)
			version = api.resolve('Version', shotdata['Version>id'], # blarggh
			                  precommit=qshot.constants.precommit_false)

			data = dict(code       = version.code,
			            project    = shot.project,
			            shot       = shot,
			            sequence   = shot.sequence,
			            version    = version,
			            link_type  = 'Version',
			            _thumbnail = version._thumbnail,
			            #cut_order  = len(playlist.pla)(i+1)*100,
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
			item = m.PlayItem(**data)
			items.append(item)
			print('%s - %s/%s' % (item, item.shot.code, item.version.code))
		playlist.play_items.extend(items)
		playlist.commit()

		#self.widget.signal_collection_name_changed.emit(collection['name'])
		#self._fillCombo(collection)
		self.loadGrid(playlist.id)
		self.widget.signal_entity_added.emit(playlist, items)

	def showDialog(self):
		"""Signalled by Dialog.showEvent; fills the combo"""
		self.log.debug('')
		self.widget = Dialog(self.parent, self.app, self.project, self.daddy)

		self.app.window = self.widget
		self.app.gui.apply_dark_scheme()
		self.widget.show()

		# signal_createCollection - Emitted by Dialog.button_create; calls self.createCollection()
		self.widget.signal_createCollection.connect(  lambda *x: self.createCollection(*x))

		self.widget.signal_entity_selected.connect(       lambda *x: self.addEntities(*x))
		self.widget.signal_find_group_w_entity.connect(   lambda *x: self.findGroupWithEntity(*x))
		self.widget.signal_collection_selected.connect(   lambda *x: self._onGroupSelected(*x))
		self.widget.signal_remove_entity.connect(         lambda *x: self._removeEntity(*x))
		self.widget._signal_add_current_entity.connect(   lambda *x: self._addCurrentEntity(*x))
		self.widget.signal_receivedDrop.connect(          lambda *x: self._receivedDrop(*x))

		self._fillCombo(initialLoad=True)
		return self.widget

	def _fillCombo(self, initialLoad=False):
		"""Fills the combo - called by createCollection(), _removeEntity(), addEntities()
		findGroupWithEntity() - maybe use """
		#self.log.debug('')
		#project_id = self.project['id']

		self.listsOfThings = _fetchListOfThings('Playlist', self.project['id'])
		if self.listsOfThings:
			self.widget.fillCombo(self.listsOfThings)
			if initialLoad:
				self.selectGroup(self.listsOfThings[0]['id'])

	def selectGroup(self, groupId, blockSignals=False):
		self.log.debug('')
		index = 0
		for i, c in enumerate(self.listsOfThings):
			if c['id'] == groupId:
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

	def loadGrid(self, playlist_id):
		from qshot.api import find
		items = find('PlayItem', playlist_id=playlist_id)
		items = sorted(items, key=lambda s: s['code']) # @3922 order_by doesnt work
		self.widget.grid._loadGrid(items)

	def _receivedDrop(self, view, dataUnderCursor, dropData):
		self.addEntities(dropData['droppedEntities'])

	def _addCurrentEntity(self, *x):
		self.log.debug('')
		v = self.daddy.formGrid.view3()
		selected = v.getSelectedItems()
		for sel in selected:
			self.addEntities(sel.itemRowSourceData)

	def _removeEntity(self, *x):
		self.log.debug('')
		shots = [s['sourcedata'] for s in self.widget.grid.viewManager._vm_getSelected()]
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
	return api.execute_query(("SELECT id,code,name FROM %s "
	                          "WHERE project_id='%i' AND retired = 0 "
	                          "ORDER BY name") % (entity_type, project_id),
	                         scoped_session=True,
	                         inject = [['entity_type', entity_type]])


class Dialog(QtGui.QDialog, ui.Ui_Dialog):
	_app_id = ['qshot', 'Dialog']

	signal_createCollection    = QtCore.Signal()
	signal_collection_selected = QtCore.Signal(int)
	signal_entity_selected     = QtCore.Signal(object)
	signal_entity_added        = QtCore.Signal(object, list)
	signal_entity_removed      = QtCore.Signal()
	signal_find_group_w_entity= QtCore.Signal(object)
	signal_remove_entity       = QtCore.Signal()
	signal_gui_show            = QtCore.Signal()
	_signal_add_current_entity = QtCore.Signal()
	signal_receivedDrop        = QtCore.Signal(object, object, dict)
	signal_collection_name_changed = QtCore.Signal(str)

	log = loggers.getLogger(__name__+'.Dialog')

	def __init__(self, parent, app, project,
	             closeOnEscape=False,
	             hideOnClose = False,
	             daddy = None):
		super(Dialog, self).__init__(parent)
		self.log.debug('init')

		self.app18 = qshot.connect_app2018(self, app=app)
		self.project = project
		#self.preSelectCollection = preSelectCollection
		#self.preSelectShot = preSelectShot
		self._closeOnEscape = closeOnEscape
		self._hideOnClose = hideOnClose

		self.setupUi(self)

		self.setWindowTitle("%s PlayList Editor" % project['code'].capitalize())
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
		self.grid.page_type = 'Playlist'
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
		if e.key() == QtCore.Qt.Key_Escape and self._closeOnEscape:
			self.close()

	def close(self):
		if self._hideOnClose:
			self.hide()
		else:
			super(Dialog, self).close()




def _demo():
	from qshot.core import Application

	class App(Application):
		id_2018 = (qshot.__id2__, 'PlaylistDialogDemo')
		_gui_settings = {'multi_select': True,
		                 'sidebar_show_debug_buttons': qshot.DEV,
		                 'sidebar_show_workspace_combo': False}
	app = App()

	editor = Controller(None,
	                    project={'code': 'sabeltann', 'id': 1003},
	                    daddy=False,
	                    app = app)
	gui = editor.showDialog()
	qapp.exec_()

if __name__=='__main__':
	_demo()