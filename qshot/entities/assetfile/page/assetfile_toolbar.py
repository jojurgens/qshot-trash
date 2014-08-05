from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.icons2 as qicons2
import qshot.gui.widgetss.statusCombo as cbCombo
import qshot.lib.helpers as h
import qshot.gui.widgets as widgets
import qshot.gui.toolbar3 as tb3
import qshot.config_tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_types as assetfile_types
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)



class ToolBar(tb3.ToolBar):
	page_type = 'Shot'
	signal_assetfile_filters_changed = QtCore.pyqtSignal()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items(self):
		self.__debug('')
		#try:
		# haha, what a joke
##		try:
##			is_shot = self.parent().parent().parent().config_page['page_type'] == 'Shot'
##		except:
##			is_shot = False
		if not self.config_page['is_subtab']:
			self.link_type = QtGui.QComboBox(self)
			self.link_type.addItem('Project')
			self.link_type.addItem('Asset')
			self.link_type.addItem('Sequence')
			self.link_type.addItem('Shot')
			self.link_type.addItem('All')
			self.link_type.setCurrentIndex(1)
			self.link_type.currentIndexChanged.connect(self._emit_filters_changed)
			self.mainLayout.addWidget(self.link_type)
			self.mainLayout.addWidget(QtGui.QLabel('   '))

		self.screenGrab = widgets.FlatHoverButt(self, width = 20,
		            icon = qicons2.shotgun.tank_camera.getQIcon(),
		            tip = 'Create Gallery item from screengrab')
		self.screenGrab.clicked.connect(lambda *x:
		    self.signal_command.emit('gallery_screengrab', {}))

		self.mainLayout.addWidget(self.screenGrab)

		self.mainLayout.addWidget(QtGui.QLabel('  Type:  '))
		self.filter_type = assetfile_types.TypeCombo(self)
		self.filter_type.setMinimumWidth(100)
		self.filter_type.view().setMinimumWidth(100)
		self.filter_type.view().setMinimumHeight(100)
		self.filter_type.signal_combo_changed.connect(self._emit_filters_changed)
		self.mainLayout.addWidget(self.filter_type)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

##		seqs = SequenceCache.sequences(self.config_page['project']['id'])
##		self.sequence_combo = QtGui.QComboBox()
##		self.sequence_combo.addItem('')
##		for seq in seqs:
##			if seq['title']:
##				self.sequence_combo.addItem('%s - %s' % (seq['code'],seq['title']))
##			else:
##				self.sequence_combo.addItem(seq['code'])
##		self.mainLayout.addWidget(QtGui.QLabel('  Sequence:  '))
##		self.mainLayout.addWidget(self.sequence_combo)
##		self.mainLayout.addWidget(QtGui.QLabel('   '))


		self._build_entity_combo('Sequence')
		self._build_entity_combo('Shot')

##		if is_shot:
##			self.mainLayout.addWidget(QtGui.QLabel('  Version:  '))
##			self.filter_version = assetfile_types.VersionCombo(self)
##			self.filter_version.setMinimumWidth(140)
##			self.filter_version.view().setMinimumWidth(100)
##			self.filter_version.view().setMinimumHeight(100)
##			self.filter_version.signal_combo_changed.connect(self._emit_filters_changed)
##			self.mainLayout.addWidget(self.filter_version)
##			self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.status_combo = widgets.EntityCombo2(self,
		                                config_tasks.GALLERY_STATUSES.statuses())
		self.status_combo.signal_combo_changed.connect(self._emit_filters_changed)
		self.status_combo.setMaximumWidth(40)
		self.status_combo.view().setMinimumWidth(100)
		self.status_combo.view().setMinimumHeight(100)

		self.mainLayout.addWidget(QtGui.QLabel('  Status:  '))
		self.mainLayout.addWidget(self.status_combo)
		self.mainLayout.addWidget(QtGui.QLabel('   '))

		self.date_added_checkbox = QtGui.QCheckBox('')
		self.date_added_edit = DateEdit(self, self.date_added_checkbox)
		self.date_added_checkbox.clicked.connect(self._emit_filters_changed)
		self.date_added_edit.dateChanged.connect(self._emit_filters_changed)
		self.date_added_checkbox.setToolTip('Date Added')
		self.date_added_checkbox.setStatusTip('Date Added')
		self.date_added_edit.setToolTip('Date Added')
		self.date_added_edit.setStatusTip('Date Added')


		from qshot.gui.widgetss.searchField import SearchField
		self.text_search_path = SearchField(self)
		self.text_search_path.textEditedDelayed.connect(self._emit_filters_changed)
		self.text_search_path.setDelay(0.5)
		self.text_search_path.setMaximumWidth(150)
		self.text_search_path.setEnabled(True) # huh?
		self.text_search_path.setPlaceholderText('Path')
##		self.text_search_path.setVisible(not is_shot)

		self.text_search_code = SearchField(self)
		self.text_search_code.textEditedDelayed.connect(self._emit_filters_changed)
		self.text_search_code.setDelay(0.5)
		self.text_search_code.setMaximumWidth(150)
		self.text_search_code.setEnabled(True) # huh?
		self.text_search_code.setPlaceholderText('Comment')

		self.mainLayout.addWidget(self.date_added_checkbox)
		self.mainLayout.addWidget(self.date_added_edit)
		self.mainLayout.addWidget(QtGui.QLabel('   '))
		self.mainLayout.addWidget(self.text_search_path)
		self.mainLayout.addWidget(QtGui.QLabel('   '))
		self.mainLayout.addWidget(self.text_search_code)

	def _build_entity_combo(self, entity_type):
		combo = QtGui.QComboBox()
		combo.addItem('')
		self.mainLayout.addWidget(QtGui.QLabel('  %s:  ' % entity_type))
		self.mainLayout.addWidget(combo)
		self.mainLayout.addWidget(QtGui.QLabel('   '))

		import qshot.api.cache as api_cache
		def fill_combo(entities):
			for i, e in enumerate(shots):
				combo.addItem(e['code'])
		thread = api_cache.ApiCacheThread(self, entity_type,
	                                      self.config_page['project']['id'])
		thread.found_entities.connect(fill_combo)
		thread.start()


	def _emit_filters_changed(self):
		self.__debug('')
		self.signal_assetfile_filters_changed.emit()


class DateEdit(QtGui.QDateEdit):
	clicked = QtCore.pyqtSignal()

	def __init__(self, parent, checkBox):
		super(DateEdit, self).__init__(parent)
		self.setMinimumSize(QtCore.QSize(88, 0))
		self.setMaximumSize(QtCore.QSize(88, 16777215))
		self.setCalendarPopup(True)
		self.setDate(h.days_in_week(offset=-1)[0])
		self.checkBox = checkBox
		self.setDisabled(True)
		self.checkBox.clicked.connect(self.onCheckBoxCheck)
		self.checkBox.setChecked(False)
		#self.dateChanged.connect(lambda *x: self.load())
		#self.setStyleSheet('color:grey')

	def onCheckBoxCheck(self, *x):
		self.setEnabled(self.checkBox.isChecked())
		if self.checkBox.isChecked():
			self.dateChanged.emit(self.date())

		#self.lineEdit().clicked.connect(lambda: self.setEnabled(True))

##	def mousePressEvent(self, event):
##		super(DateEdit, self).mousePressEvent(event)
##		self.setStyleSheet('')
##		self.setEnabled(True)
##
##	def setEnabled(self, state):
##		self.checkBox.setChecked(state)
##		self.checkBox.setChecked(state)
##		self.setStyleSheet(['color:grey',''][state])


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = ToolBar(None, page_type='Assetfile', project='knutsen', config_page=config_page)
##	widget = QtGui.QWidget()
##	lay = QtGui.QVBoxLayout(widget)
##	checkBox = QtGui.QCheckBox('Enable')
##	dateedit = DateEdit(widget, checkBox)
##	def onChange(*x):
##		print x, dateedit.date().toPyDate()
##	dateedit.dateChanged.connect(onChange)
##	lay.addWidget(checkBox)
##	lay.addWidget(dateedit)
	widget.show()
	app.exec_()