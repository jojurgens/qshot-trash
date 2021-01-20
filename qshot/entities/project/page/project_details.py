# -*- coding: utf-8-*-

import datetime as dt
import warnings

from qshot import Path
import qshot.application
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.sql.model as m
from qshot.qt.delayedSignalProxy import SignalProxy
import qshot.thumbnail
import project_details_scratch as scratch
import ui.project_details_ui

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)

RELOAD = CONFIG.debug['reload_details_scratch']

DETAILS_CONFIG_DEFAULTS = {
    'has_webview': False
}

class ProjectDetails(QtGui.QWidget):
	page_type = None
	_scratch = scratch
	_thumbnail_format = '16:9'
	_sig_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_detailpage_save_updates = QtCore.pyqtSignal(list)
	_resized  = QtCore.pyqtSignal()

	__debug = getLogger(_LOGNAME).debug
	__debug2 = getLogger(_LOGNAME).warn

	_details_config_overides = {}


	def __init__(self, parent, APPX, config_page=None, sidebar=True, standalone=False, **swallow):
		self.__debug('')
		self.DICT = self.__dict__
		super(ProjectDetails, self).__init__(parent)
		self.SIDEBAR = sidebar
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ProjectDetails')
		isinstance(self.appx, qshot.application.QshotApp)
		self._standalone = standalone

		self._signalProxy_resized = SignalProxy(self, self._resized,
		                                        delay=0.2,
		                                        slot=self._delayed_resizeEvent)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		self.gui = self.setupGui()
		if hasattr(self.gui, 'groupBox_dates'):
			self.gui.groupBox_dates.hide()

		self.dirty = False
		self.initial_values = {}
		self.multi_selected = False # sb
		self.setting_initial_values = True

		if self.SIDEBAR:
			self.single_save_widgets = [] # hacky
			for w in self.gui.__dict__.values():
				if isinstance(w, QtGui.QWidget):
					if w.whatsThis()=='single_entity_save':
						self.single_save_widgets.append(w)

					elif isinstance(w, QtGui.QComboBox):
						w._QCombo_setMultiValue = _QCombo_setMultiValue
						w.showPopup = lambda w=w: _QCombo_showPopup(w)

					elif isinstance(w, QtGui.QLineEdit):
						#if not isinstance(w, QtGui.QDateEdit):
						w.setText       = lambda x, w=w: _QLineEdit_setText(w, x)
						w.set_grey      = lambda x, w=w: _QLineEdit_set_grey(w, x)
						w.focusInEvent  = lambda x, w=w: _QLineEdit_focusInEvent(w, x)
						w.focusOutEvent = lambda x, w=w: _QLineEdit_focusOutEvent(w, x)

		fields = self.widgets()

		self.__debug('Connect edited signals on widgets to self.set_dirty')
		# todo: make a single helper function for all this
		for name, widget in fields.items():
			if 'thumbnail' in name:
				continue
			if isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
				if widget.lineEdit():
					widget.lineEdit().textChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, QtGui.QLineEdit):
				widget.textChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, QtGui.QPlainTextEdit):
				widget.textChanged.connect(lambda w=widget: self.set_dirty(True, w))

			elif isinstance(widget, QtGui.QDateEdit):
				widget.dateChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, QtGui.QSpinBox):
				widget.valueChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, (QtGui.QCheckBox)):
				widget.clicked[bool].connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, (QtGui.QRadioButton)):
				widget.toggled[bool].connect(lambda x, w=widget: self.set_dirty(True, w))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
				                % (name, str(widget)))

		"""
		def on_path_root_changed(*x):
			import qshot.entities.project.page.project_details_scratch as scratch
			scratch.on_path_root_changed(self)

		self._signalProxy_rootChanged = \
	        qshot.qt.delayedSignalProxy.Signal Proxy(fields['path_root'].textChanged,
		                                            0.2, on_path_root_changed)
		def on_path_root_changed(self):
			path_root    = self.gui.f_path_root.text()
			path_offline = self.gui.f_path_offline.text()
			path_movie   = self.gui.f_path_root.text()
			path_online  = self.gui.f_path_root.text()
			path_online
			#qth.setValue(self.gui.f_path_offline, path_offline.replace(

		"""


		if hasattr(self.gui, 'button_save'):
			self.gui.button_save.clicked[bool].connect(self.save)
			self.gui.button_revert.clicked[bool].connect(self.restore)
		if hasattr(self.gui, 'button_new'):
			self.gui.button_new.clicked[bool].connect(self.clear)
			self.gui.button_duplicate.clicked[bool].connect(self.duplicate)

		if hasattr(self.gui, 'thumbnail_placeholder'):
			self.gui.thumbnail_placeholder.hide()
		self.thumbnail = Thumbnail(self, self.page_type)
		self.thumbnail.received_drop.connect(
	        self._on_received_thumbnail)
		#self.thumbnail.setMaximumSize(290, 166)

		self._setup_thumbnail_menu()

		if self.SIDEBAR:
			try:
				self.gui.verticalLayout_8.insertWidget(1, self.thumbnail)
			except:
				print 'thumbnail insert failed'
		else:
			#if hasattr(self.gui, 'thumbnailContainer'):
			layout = self.gui.thumbnailContainer.layout()
			if not layout:
				layout = QtGui.QHBoxLayout(self.gui.thumbnailContainer)
			layout.addWidget(self.thumbnail)
			self.thumbnail.hide()

			self.thumbnail.setMinimumWidth(400)
			self.thumbnail.setMinimumHeight(400)
			self.thumbnail.setMaximumHeight(400)
			self.thumbnail.setMaximumWidth(400)
			self.thumbnail.setIconSize(QtCore.QSize(400, 400))

		if hasattr(self.gui, 'details_tabWidget'):
			action = QtGui.QAction(self.gui.details_tabWidget)
			action.setShortcut('Ctrl+S')
			action.triggered.connect(self.save)
			self.gui.details_tabWidget.addAction(action)

		if self.SIDEBAR:
			try:
				self._connect_slots_to_parents()
			except:
				self.appx.gui.showPopupThing('ProjectDetails._connect_slots_to_parents failed')
		else:
			warnings.warn('ProjectDetails._connect_slots_to_parents not called')
		self.setting_initial_values = False

	def widgets(self):
		return dict((name[2:], widget) \
		            for name, widget in self.gui.__dict__.items() \
		            if name.startswith('f_') or name.startswith('rb_'))


	def setupGui(self):
		self.__debug('ProjectDetails.setupGui')
		try:
			gui = ui.project_details_ui.Ui_Form()
			gui.setupUi(self)
		except:
			widget = QtGui.QWidget(self)
			gui = ui.project_details_ui.Ui_Form()
			gui.setupUi(widget)
			#gui.ScrollArea = ScrollArea
		dateCombo = gui.f_year
		dateCombo.clear()
		years = [str(y) for y in range(1993, dt.datetime.now().year+2)]
		years.reverse()
		dateCombo.addItem('')
		for y in years:
			dateCombo.addItem(y)

		import qshot
		if qshot.DEBUGMODE:
			import qshot.lib.debug
			bar = qshot.lib.debug.build_debugbar(self, None)
			gui.verticalLayout_3.addWidget(bar)
		return gui


	def _connect_slots_to_parents(self):
		# Removed ancient old save signals. These go way back to Qshot 1.6,
		# and will have to be reimplemented later
		warnings.warn('Save signals from ProjectPage totally deprecated')
##		# walk all the way up to daddy
##		def daddy_signal(widget, name):
##			parent = self.parent()
##			for i in range(10):
##				if hasattr(parent, name):
##					return getattr(parent, name)
##				parent = parent.parent()
##			raise Exception('Still looking for daddy')
##
##		receiver1 = daddy_signal(self.parent(), '_sig_recv_detailpage_save_new')
##		self._sig_detailpage_save_new.connect(lambda x: receiver1.emit(x))
##
##		receiver2 = daddy_signal(self.parent(), '_sig_recv_detailpage_updated')
##		self._sig_detailpage_save_updates.connect(lambda x: receiver2.emit(x))
##
####		receiver3 = daddy_signal(self.parent(), '_sig_rcv_show_info_popup')
####		self._sig_show_info_popup.connect(lambda x, y: receiver3.emit(x, y))


	def _setup_thumbnail_menu(self):
		self.thumbnail_menu = QtGui.QMenu()

		def view_image():
			img = self.current_entity['path_thumbnail_source']
			Path(img).startfile()

		def fit_image(what):
			source = self.current_entity['path_thumbnail_source']
			target = self.current_entity['path_thumbnail'].split('|')[0]
			qshot.RAISE_HELL("thumbnail.convert_thumbnail(self, source, target % 320, fit=what)")
			self.thumbnail.setImage(target % 320)

		def locate_source():
			img = self.current_entity['thumbnail']['thumbnail_source']
			if not Path(img).exists():
				img = self.current_entity['thumbnail']['thumbnail_path']
			try:
				Path(img).selectfile()
			except Exception as err:
				QtGui.QMessageBox.information(self, 'Error', repr(err),
				                              QtGui.QMessageBox.Ok)

		def clear_thumbnail():
			data = self.current_entity
			qshot.RAISE_HELL("thumbnail.save_thumbnail(self, self.page_type, self.current_entity['id'], None)")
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

	@property
	def current_entity(self):
		'''Returns *first* loaded entity'''
		if not self.initial_values:
			return None
		return self.initial_values[0]

	def _on_received_thumbnail(self, path):
		if RELOAD: reload(thumbnail)
		data = self.current_entity
		if not data:
			QtGui.QMessageBox.critical(self, u'Error',
		                           ('Cannot add thumbnails to a new project until it has been saved.'),
	                               QtGui.QMessageBox.Ok)
			return

		QtGui.QMessageBox.critical(self, u'Error',
		                           ('Drag and drop thumbnails into the main grid.'),
	                               QtGui.QMessageBox.Ok)
		return

		qshot.RAISE_HELL("thumb = thumbnail.save_thumbnail(self, self.page_type, data['id'], path, fit=self._thumbnail_format)")
		if not thumb:
			return

		self.thumbnail.setImage(thumb['thumbnail_path'])
		self.initial_values[0]['path_thumbnail'] = thumb
		self.initial_values[0]['path_thumbnail_source'] = path

	def duplicate(self):
		if not self.gui.f_id.text():
			QtGui.QMessageBox.critical(self,
			        'No can\'t do',
			        "Nothing selected, or current project hasn\'t been saved yet",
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
		self.gui.f_name.setText(self.gui.f_name.text()+' (copy)')
		self.initial_values = {}
		self.save()
		self.gui.button_duplicate.setEnabled(True)

	def save(self, values=None):
		self.__debug('')
		values = values or self.get_values()
		if RELOAD: reload(scratch)
		changes = scratch.save(self, values)
		if changes:
			# hack
			page = self.appx.page()
			page.reloadGridFromPage()
			self.set_dirty(False, 'save')

	def _after_save_new(self, entities):
		"""Dont think this is in use"""
		e = entities[0] # breakpoint 2015-09-09
		e._set_id() # todo: do this in post insert event
		result_text = [(u'Saved new item: <b>%s</b>' % e)]

		for k, v in e.extract().items():
			if k == 'ID':
				continue
			if v is None:
				continue
			result_text.append('<i>%s</i> = %s' % (k,v))
		self._sig_show_info_popup.emit(result_text, 6000)
		self._sig_detailpage_save_new.emit([e.extract() for e in entities])

		# hack
		page = self.appx.page()
		page.reloadGridFromPage()

	def restore(self):
		self.setting_initial_values = True
		self.set_values(self.initial_values, check_for_unsaved_changes=False)
		self.setting_initial_values = False
		self.set_dirty(False, 'restore')

	def check_for_unsaved_changes(self):
		self.__debug2('dirty: %s'%self.dirty)
		if self.dirty:
			#projectss = ['project','projects'][
			message = ('You have made changes to the previously selected item(s).\n'
				       'Do you want to save them first?')
			#self.__debug(message)
			reply = QtGui.QMessageBox.question(self.parent(),
				                    'Unsaved changes', message,
				                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                    QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.save()

	def clear(self):
		self.check_for_unsaved_changes()
		# 'setting_initial_values' cancels set_dirty() while setting values
		# MAke sure you also set this in clear() methods on child classes
		self.setting_initial_values = True
		if RELOAD: reload(scratch)
		scratch.clear(self)
		self.set_dirty(False, 'clear')
		self._set_thumbnail(None)
		if self.SIDEBAR:
			self.gui.button_revert.setEnabled(False)
		self.setting_initial_values = False

	def set_dirty(self, dirty=True, caller=''):
		if self.setting_initial_values:
			return
		if dirty:
			self
		self.__debug2('set_dirty %s %s' % (dirty, caller))
		self.dirty = dirty
		if hasattr(self.gui, 'button_save'):
			self.gui.button_save.setEnabled(dirty)
			if self.SIDEBAR:
				if self.initial_values:
					self.gui.button_revert.setEnabled(dirty)
				else:
					self.gui.button_revert.setEnabled(False)
			else:
				self.gui.button_revert.setEnabled(False)
		if dirty:
			self.appx.gui.hidePopupThing()

	def loadForm(self, rows, check_for_unsaved_changes=True, **swallow):
		self.setCursor(Qt.BusyCursor)
		self.__debug('')

		if sorted([x['id'] for x in self.initial_values]) \
		   == sorted([x['id'] for x in rows]):
			return # already loaded - this was probably called from resizeEvent


		if check_for_unsaved_changes:
			self.check_for_unsaved_changes()
		self.set_dirty(False, 'load')
		self.appx.gui.hidePopupThing()
		self.setting_initial_values = True # dont signal set_dirty while setting values

		self._set_thumbnail(rows)
		self.initial_values = rows
		scratch.load(self, rows, blockSignals=True)

		self.setting_initial_values = False

	# deprecate
	def resizeEvent(self, event):
		super(ProjectDetails, self).resizeEvent(event)
		self._resized.emit()

	# deprecate
	def _delayed_resizeEvent(self):
		if hasattr(self.gui, 'webView'):
			if self.gui.webView.isVisible():
				scratch.set_webview(self, -666, self)
			if hasattr(self.gui, 'thumbSucker23'):
				self.gui.thumbSucker23.fitHeight()

##	def mousePressEvent(self, event):
##		super(ProjectDetails, self).mousePressEvent(event)
##		##scratch.set_webview(self, -666, self)
##		self._sizeBeforeMousePress = self.width(),self.height()
##
##	def mouseReleaseEvent(self, event):
##		super(ProjectDetails, self).mouseReleaseEvent(event)
##		##scratch.set_webview(self, -666, self)
##		if hasattr(self.gui,'title_label') \
##		   and self._sizeBeforeMousePress != (self.width(),self.height()):
##			scratch.set_webview(self, -666, self)
##		del(self._sizeBeforeMousePress)

	def set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			if self.multi_selected:
				self.gui.title_label.setText('%i %ss selected' % (len(rows), self.page_type))
			else:
				self.gui.title_label.setText(rows[0].get('name', rows[0].get('code')))

	def _set_thumbnail(self, rows):
		if not rows or len(rows) > 1:
			self.thumbnail.setImage(None)
		elif rows[0]['_thumbnail']:
			thumbnail = qshot.thumbnail.extract_thumbnail(rows[0])
			if '%' in thumbnail['thumbnail_path']:
				thumbpath =  thumbnail['thumbnail_path'] \
				    % thumbnail['thumbnail_sizes'][0][0]
			else:
				thumbpath =  thumbnail['thumbnail_path']
			self.thumbnail.setImage(thumbpath)

	def get_values(self):
		self.__debug('')
		if RELOAD: reload(scratch)
		return scratch.get_values(self)

	def _set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			if self.multi_selected:
				self.gui.title_label.setText('%i Items selected'%len(rows))
			else:
				name = rows[0].get('code', rows[0].get('name', 'lalala'))
				self.gui.title_label.setText(self.code)





class Thumbnail(QtGui.QPushButton):
	received_drop  = QtCore.pyqtSignal(unicode)
	__debug = getLogger(_LOGNAME).debug
	def __init__(self, parent, entity_type=''):
		assert parent is not None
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
		print 'processEvents 84878'
		QtGui.QApplication.processEvents()
		print 'processEvents 84878 done'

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

		self.received_drop.emit(l[0]) # @30i90edi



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


def _QCombo_setMultiValue(self, onOff):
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


class Demo(QtGui.QDialog):
	_app_id = ('x', 'y')
	def __init__(self, parent):
		super(Demo, self).__init__(parent)
		self.setWindowTitle("Create Project")
		self.resize(270, 1000)
		lay = QtGui.QVBoxLayout(self)
		widget = QtGui.QWidget()
		lay.addWidget(widget)

		import qshot.entities.project.page.ui.project_details_ui as ui
		gui = ui.Ui_Form()
		gui.setupUi(widget)


		def on_save(x):
			import pprint
			text.setHtml('<pre>%s</pre>'%pprint.pformat(x))

		#gui.button_save.clicked.disconnect(gui.save)
		gui.button_save.clicked[bool].connect(on_save)


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = Demo(None)
	widget.show()
	qapp.exec_()
