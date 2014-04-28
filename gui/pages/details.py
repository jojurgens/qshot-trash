# -*- coding: utf-8-*-

import datetime as dt
from qshot.qt import QtCore, QtGui
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot.sql.model as m
import qshot.gui.datatypes.thumbnail2 as thumbnail2
import qshot.gui.pages.details_scratch as scratch
_LOGNAME = 'qshot.entities.project.page.project_details'


# ------------------------------------------------------------------------------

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
	QtGui.QComboBox.showPopup(self)





# ------------------------------------------------------------------------------


class Details(QtCore.QObject):
	type = 'Project'
	_scratch = scratch
	detailpage_saved_new = QtCore.pyqtSignal(list)
	detailpage_saved_updates = QtCore.pyqtSignal(list)
	show_info_popup = QtCore.pyqtSignal(list)

	__debug = qshot.loggers.register_logger(_LOGNAME).debug


	def __init__(self, parent, gui):
		self.__debug('')
		self.DICT = self.__dict__
		super(Details, self).__init__(parent)

		self.gui = gui
		self.dirty = False
		self.initial_values = {}
		self.multi_selected = False
		self.setting_initial_values = False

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

		fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
		              if name.startswith('f_'))

		for name, widget in fields.items():
			if 'thumbnail' not in name:
				if isinstance(widget, QtGui.QComboBox):
					widget.currentIndexChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
				if isinstance(widget, QtGui.QLineEdit):
					widget.textChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
				if isinstance(widget, QtGui.QDateEdit):
					widget.dateChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
				if isinstance(widget, QtGui.QSpinBox):
					widget.valueChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

		self.gui.button_save.clicked.connect(lambda: self.save())
		self.gui.button_revert.clicked.connect(lambda: self.restore())
		self.gui.button_new.clicked.connect(lambda: self.clear())

		self.gui.thumbnail_placeholder.hide()
		self.thumbnail = Thumbnail(None, self.type)
		self.thumbnail.received_drop.connect(
	        self._on_received_thumbnail)
		self.thumbnail.setMaximumSize(290, 166)

		self.setup_thumbnail_menu()

		self.gui.verticalLayout_8.insertWidget(1, self.thumbnail)


		#('Ctrl+S',     self.sidebar.save, 'Save Changes (Solan shots only)'),
		action = QtGui.QAction(self.gui.tabWidget)
		action.setShortcut('Ctrl+S')
		action.triggered.connect(self.save)
		self.gui.tabWidget.addAction(action)

	def setup_thumbnail_menu(self):
		self.thumbnail_menu = QtGui.QMenu()

		def view_image():
			img = self.current_entity['path_thumbnail_source']
			Path(img).startfile()

		def fit_image(what):
			source = self.current_entity['path_thumbnail_source']
			target = self.current_entity['path_thumbnail'].split('|')[0]
			reload(scratch)
			scratch.convert_thumbnail(self, source, target % 320, fit=what)
			self.thumbnail.setImage(target % 320)

		def locate_source():
			img = self.current_entity['path_thumbnail_source']
			Path(img).parent.startfile()

		def clear_thumbnail():
			data = self.current_entity
			self.gui.f_path_thumbnail_source.setText('')
			self.gui.f_path_thumbnail.setText('')
			scratch.save_thumbnail(self, self.type, self.current_entity['id'], None)
			self.set_thumbnail(self.initial_values)

		qth.makeAction(self.thumbnail_menu, 'View image...', view_image)
		qth.makeAction(self.thumbnail_menu, 'Locate original', locate_source)
		qth.makeAction(self.thumbnail_menu, 'Crop thumbnail...', enabled=False)
		qth.makeAction(self.thumbnail_menu, 'Fit width', lambda: fit_image('width'))
		qth.makeAction(self.thumbnail_menu, 'Fit height', lambda: fit_image('height'))
		qth.makeAction(self.thumbnail_menu, 'Clear thumbnail', clear_thumbnail)

		def contextmenu(event):
			self.thumbnail_menu.exec_(self.thumbnail.mapToGlobal(event.pos()))

		self.thumbnail.contextMenuEvent = contextmenu


	@property
	def current_entity(self):
		'''Returns *first* loaded entity'''
		if not self.initial_values:
			return None
		return self.initial_values[0]


	def _on_received_thumbnail(self, path):
		reload(scratch)
		data = self.current_entity
		if not data:
			QtGui.QMessageBox.critical(self.gui.tabWidget, u'Error',
		                           ('Cannot add thumbnails to a new project until it has been saved.'),
	                               QtGui.QMessageBox.Ok)
			return

		thumb = scratch.save_thumbnail(self, self.type, data['id'], path)
		if not thumb:
			return
		self.gui.f_path_thumbnail_source.setText(path)
		self.gui.f_path_thumbnail.setText(thumb)
		self.initial_values[0]['path_thumbnail'] = thumb
		self.initial_values[0]['path_thumbnail_source'] = path


	def save(self, values=None):
		self.__debug('')
		values = values or self.get_values()
		reload(scratch)
		changes = scratch.save(self, values)
		if changes:
			self.detailpage_saved_updates.emit(changes)
		self.set_dirty(False, 'save')

	def restore(self):
		self.set_values(self.initial_values)
		self.set_dirty(False, 'restore')

	def check_for_unsaved_changes(self):
		self.__debug('dirty: %s'%self.dirty)
		if self.dirty:
			#projectss = ['project','projects'][
			message = ('You have made changes to the previously selected item(s).\n'
				       'Do you want to save them first?')
			#self.__debug(message)
			reply = QtGui.QMessageBox.question(self.gui.tabWidget,
				                    'Unsaved changes', message,
				                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                    QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.save()

	def clear(self):
		self.check_for_unsaved_changes()

		self.setting_initial_values = True # cancels set_dirty() while setting values
		reload(scratch)
		scratch.clear(self)
		self.set_dirty(False, 'clear')
		self.set_thumbnail(None)
		self.gui.button_revert.setEnabled(False)
		self.setting_initial_values = False


	def set_dirty(self, dirty=True, caller=''):
		if self.setting_initial_values:
			return
		self.__debug('set_dirty %s %s' % (dirty, caller))
		self.dirty = dirty
		self.gui.button_save.setEnabled(dirty)
		if self.initial_values:
			self.gui.button_revert.setEnabled(dirty)
		else:
			self.gui.button_revert.setEnabled(False)


	def set_values(self, rows):
		self.__debug('')
		self.check_for_unsaved_changes()
		self.set_dirty(False, 'set_values')
		self.setting_initial_values = True # dont signal set_dirty while setting values

		reload(scratch)

		scratch.set_values(self, rows)
		self.set_thumbnail(rows)

		self.setting_initial_values = False

	def set_thumbnail(self, rows):
		if not rows or len(rows) != 1:
			thumb = thumbnail2.thumbnail_path('',None, placeholder='gray')
		elif rows[0]['path_thumbnail']:
			path, sizes  = rows[0]['path_thumbnail'].split('|')
			thumb = path % 320
		else:
			thumbdir, image, sizes = thumbnail2.thumbnail_path('',None, placeholder='drop_image')
			thumb = thumbdir + image % sizes[0]
		self.thumbnail.setImage(thumb)


	def get_values(self):
		self.__debug('')
		reload(scratch)
		return scratch.get_values(self)

	def set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			if self.multi_selected:
				self.gui.title_label.setText('%i Items selected'%len(rows))
			else:
				name = rows[0].get('code', rows[0].get('name', 'lalala'))
				self.gui.title_label.setText(self.code)




class Thumbnail(QtGui.QLabel):
	received_drop  = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None, entity_type=''):
		super(Thumbnail, self).__init__(parent)
		self.entity_type = entity_type
		self.id = -666
		self.source_file = None

		self.setMinimumHeight(163)
		self.setMinimumWidth(290)
		self.setAcceptDrops(True)

	def setImage(self, path):
		self.setPixmap(QtGui.QPixmap(path))
		QtGui.QApplication.processEvents()
		#self.setIconSize(290, 163)

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.received_drop.emit(l[0])
		#self.setImage(l[0])