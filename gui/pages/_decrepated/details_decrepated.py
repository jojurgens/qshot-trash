# 39398383

		""" MULTISAVE
		if 1 or self.SIDEBAR:
			self.single_save_widgets = [] # hacky
			for w in self.gui.__dict__.values():
				if isinstance(w, QtGui.QWidget):
					if w.whatsThis()=='single_entity_save':
						self.single_save_widgets.append(w)

					elif isinstance(w, QtGui.QComboBox):
						w._QCombo_setMultiCock = _QCombo_setMultiCock
						w.showPopup = lambda w=w: _QCombo_showPopup(w)

					elif isinstance(w, QtGui.QLineEdit):
						#if not isinstance(w, QtGui.QDateEdit):
						w.setText       = lambda x, w=w: _QLineEdit_setText(w, x)
						w.set_grey      = lambda x, w=w: _QLineEdit_set_grey(w, x)
						w.focusInEvent  = lambda x, w=w: _QLineEdit_focusInEvent(w, x)
						w.focusOutEvent = lambda x, w=w: _QLineEdit_focusOutEvent(w, x)
		"""

##			class ShotBox(entity_tabs.EntityTab):
##				_widget_namex = 'ShotBox'
##
##				def __init__(self, parent, config_page):
##					self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotBox'
##					super(ShotBox, self).__init__(parent, 'Shot', config_page)
##					self.content.link_type = 'Shot'
##
##				def load(self, shit):
##					self.content.load(shit)
##
##			tab = ShotBox(self, self.config_page)
##			layout = QtGui.QVBoxLayout()
##			layout.addWidget(tab)
##			self.gui.gridContainer.setLayout(layout)
# 393989383
	""" SIDEBAR
	def _connect_slots_to_parents(self):
		# walk all the way up to daddy
		def daddy_signal(widget, name):
			parent = self.parent()
			for i in range(10):
				if hasattr(parent, name):
					return getattr(parent, name)
				parent = parent.parent()
			raise Exception('Still looking for daddy')

		receiver1 = daddy_signal(self.parent(), '_sig_recv_detailpage_save_new')
		self._sig_detailpage_save_new.connect(lambda x: receiver1.emit(x))

		receiver2 = daddy_signal(self.parent(), '_sig_recv_detailpage_updated')
		self._sig_detailpage_save_updates.connect(lambda x: receiver2.emit(x))

		receiver3 = daddy_signal(self.parent(), '_sig_rcv_show_info_popup')
		self._sig_show_info_popup.connect(lambda x, y: receiver3.emit(x, y))

		receiver4 = daddy_signal(self.parent(), '_sig_rcv_hide_info_popup')
		self._sig_hide_info_popup.connect(lambda: receiver4.emit())
	"""
	""" THUMBNAIL

	def _setup_thumbnail_menu(self):
		self.thumbnail_menu = QtGui.QMenu()

		def view_image():
			img = self.current_entity['path_thumbnail_source']
			Path(img).startfile()

		def fit_image(what):
			source = self.current_entity['path_thumbnail_source']
			target = self.current_entity['path_thumbnail'].split('|')[0]
			if RELOAD: reload(scratch)
			thumbnail.convert_thumbnail(self, source, target % 320, fit=what)
			self.thumbnail.setImage(target % 320)

		def locate_source():
			img = self.current_entity['path_thumbnail_source']
			Path(img).parent.startfile()

		def clear_thumbnail():
			data = self.current_entity
			self.gui.f_path_thumbnail_source.setText('')
			self.gui.f_path_thumbnail.setText('')
			thumbnail.save_thumbnail(self, self.page_type, self.current_entity['id'], None)
			self._set_thumbnail(self.initial_values)

		qth.makeAction(self.thumbnail_menu, 'View image...', view_image)
		qth.makeAction(self.thumbnail_menu, 'Locate original', locate_source)
		qth.makeAction(self.thumbnail_menu, 'Crop thumbnail...', enabled=False)
		qth.makeAction(self.thumbnail_menu, 'Fit width', lambda: fit_image('width'))
		qth.makeAction(self.thumbnail_menu, 'Fit height', lambda: fit_image('height'))
		qth.makeAction(self.thumbnail_menu, 'Clear thumbnail', clear_thumbnail)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2341')

		def contextmenu(event):
			self.thumbnail_menu.exec_(self.thumbnail.mapToGlobal(event.pos()))

		self.thumbnail.contextMenuEvent = contextmenu
	"""
	""" THUMBNAIL
	def _on_received_thumbnail(self, path):
		if RELOAD: reload(thumbnail)
		data = self.current_entity
		if not data:
			QtGui.QMessageBox.critical(self.gui.tabWidget, u'Error',
		                           ('Cannot add thumbnails to a new project until it has been saved.'),
	                               QtGui.QMessageBox.Ok)
			return

		QtGui.QMessageBox.critical(self.gui.tabWidget, u'Error',
		                           ('Drag and drop thumnbnails into the main grid.'),
	                               QtGui.QMessageBox.Ok)
		return

		thumb = thumbnail.save_thumbnail(self, self.page_type, data['id'], path, fit=self._thumbnail_format)
		if not thumb:
			return

		self.thumbnail.setImage(thumb['thumbnail_path'])
		self.gui.f_path_thumbnail_source.setText(thumb['thumbnail_origin'])
		self.gui.f_path_thumbnail.setText(thumb['thumbnail_path'])
		self.initial_values[0]['path_thumbnail'] = thumb
		self.initial_values[0]['path_thumbnail_source'] = path


	def duplicate(self):
		if not self.gui.f_id.text():
			QtGui.QMessageBox.critical(self.gui.tabWidget,
			        'No can\'t do',
			        "Nothing selected, or current %s hasn\'t been saved yet" % self.page_type.lower(),
			        QtGui.QMessageBox.Yes)
			return
		self.gui.button_duplicate.setDisabled(True)
		self.gui.f_id.setText('')
		if self.page_type=='Project':
			self.gui.f_project_id.setValue(-1)
			self.gui.f_path_movie.setText('')
			self.gui.f_name.setText(self.gui.f_name.text()+' (copy)')
		elif self.page_type=='Asset':
			1
		self.gui.f_code.setText(self.gui.f_code.text()+' (copy)')
		self.gui.f_path_thumbnail.setText('')
		self.gui.f_path_thumbnail_source.setText('')
		self.save()
		self.gui.button_duplicate.setEnabled(True)
	"""


	""" SIDEBAR
	def restore(self):
		self.setting_initial_values = True
		self.set_values(self.initial_values, check_for_unsaved_changes=False)
		self.setting_initial_values = False
		self.set_dirty(False, 'restore')
	"""

##	def mousePressEvent(self, event):
##		super(Details, self).mousePressEvent(event)
##		##scratch.set_webview(self, -666, self)
##		self._sizeBeforeMousePress = self.width(),self.height()
##
##	def mouseReleaseEvent(self, event):
##		super(Details, self).mouseReleaseEvent(event)
##		##scratch.set_webview(self, -666, self)
##		if hasattr(self.gui,'title_label') \
##		   and self._sizeBeforeMousePress != (self.width(),self.height()):
##			scratch.set_webview(self, -666, self)
##		del(self._sizeBeforeMousePress)


	""" SIDEBAR
	def _set_thumbnail(self, rows):
		try:
			if not rows or len(rows) != 1:
				thumb = thumbnail2.thumbnail_path('',None, placeholder='gray')
			elif rows[0]['path_thumbnail']:
				path, sizes  = rows[0]['path_thumbnail'].split('|')
				thumb = path % 320
			else:
				thumbdir, image, sizes = thumbnail2.thumbnail_path('',None, placeholder='drop_image')
				thumb = thumbdir + image % sizes[0]
			self.thumbnail.setImage(thumb)
		except:
			print 'Details.set_thumbnail failed'
	"""
""" SIDEBAR
class Thumbnail(QtGui.QPushButton):
	received_drop  = QtCore.pyqtSignal(unicode)
	__debug = register_logger(_LOGNAME).debug
	def __init__(self, parent=None, entity_type=''):
		super(Thumbnail, self).__init__(parent)
		self.__debug('')
		self.entity_type = entity_type
		self.id = -666
		self.source_file = None

		self.setMinimumWidth(292)
		self.setMinimumHeight(165)
		self.setMaximumHeight(292)
		self.setMaximumWidth(165)
		self.setAcceptDrops(True)
		self.setIconSize(QtCore.QSize(290, 163))

	def setImage(self, path):
		self.__debug('')
		#image = QtGui.QImage(QtGui.QPixmap(path))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(path))
		self.setIcon(icon1)
		QtGui.QApplication.processEvents()

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		self.__debug('')
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.received_drop.emit(l[0])
		#self.setImage(l[0])




"""MULTISAVE
# Very hacky: glue extra methods to QLineEdit and QCombo instances
# Gonna change to using QTDesigner plugins in due time

def _QLineEdit_setText(self, text):
	QtGui.QLineEdit.setText(self, text)
	if text == 'multiple values':
		self.setStyleSheet('color: rgb(120,120,120)')
	else:
		self.setStyleSheet('')

def _QLineEdit_set_grey(self, on_off):
	color = ('', 'color: rgb(128,128,128)')[on_off]
	self.setStyleSheet(color)

def _QLineEdit_focusInEvent(self, event):
	self.setStyleSheet('')
	QtGui.QLineEdit.focusInEvent(self, event)

def _QLineEdit_focusOutEvent(self, event):
	self.set_grey(qth.getValue(self)=='multiple values')
	QtGui.QLineEdit.focusOutEvent(self, event)


def _QCombo_setMultiCock(self, onOff):
	items = [self.itemText(i) for i in range(self.count())]
	if onOff:
		if 'multiple values' not in items:
			self.addItem('multiple values')
			self.blockSignals(True)
		self.setCurrentIndex(self.count()-1)
		self.blockSignals(False)
		self.setStyleSheet('color: rgb(120,120,120)')
	else:
		if 'multiple values' in items:
			self.removeItem(self.count())
		self.setStyleSheet('')

	#self.setEditable(True)
	#self.lineEdit().setText('multiple values')
	#self.lineEdit().setStyleSheet('color: rgb(120,120,120)')



def _QCombo_showPopup(self, *x):
	self.setStyleSheet('')
	QtGui.QComboBox.showPopup(self)"""

# ------------------------------------------------------------------------------