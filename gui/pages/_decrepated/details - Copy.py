# -*- coding: utf-8-*-

import datetime as dt
from qshot.qt import QtCore, QtGui, Qt, QtWebKit
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.sql.model as m
import qtlib.delayedSignalProxy
import qshot.gui.thumbnail as thumbnail

import qshot.gui.datatypes.thumbnail as thumbnail2
import qshot.gui.pages.details_scratch as scratch

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

RELOAD = CONFIG.debug['reload_details_scratch']

DETAILS_CONFIG_DEFAULTS = {
    'has_webview': False,
    'has_taskbox': False
}


class Details(QtGui.QWidget):
	page_type = None
	_scratch = scratch
	_thumbnail_format = '16:9'
	_sig_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_detailpage_save_updates = QtCore.pyqtSignal(list)
	_sig_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_hide_info_popup = QtCore.pyqtSignal()

	__critical = register_logger(_LOGNAME).critical
	__debug = register_logger(_LOGNAME).debug
	__debug2 = register_logger(_LOGNAME).warn

	_details_config_overides = {}
	_resized  = QtCore.pyqtSignal()


	def __init__(self, parent, page_type, projectname, DADDY, ui=None, standalone=False):
		self.__debug('')
		self.DICT = self.__dict__
		super(Details, self).__init__(parent)
		self.page_type = page_type
		self.projectname = projectname
		self.SIDEBAR = False
		self._standalone = standalone
		self.DADDY = DADDY
		self.config_page = self.DADDY.config_page
		self.__CURRENT_ENTITY = None

		self._signalProxy_resized = \
	        qtlib.delayedSignalProxy.SignalProxy(self._resized,
		                                         delay=0.2,
		                                         slot=self._delayed_resizeEvent)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		if not ui:
			if self.projectname=='solan':
				import qshot.ui.shot_form_solan1_ui as ui
			elif self.projectname=='solan2':
				import qshot.ui.shot_form_solan2_ui as ui
			else:
				raise Exception('Unsupported project')

		self.gui = self.setupGui(ui)

		self.dirty = False
		self.initial_values = {}
		self.multi_selected = False # sb
		self.setting_initial_values = True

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

		if hasattr(self.gui, 'button_save'):
			self.gui.button_save.clicked[bool].connect(self.save)
			self.gui.button_revert.clicked[bool].connect(self.restore)
		if hasattr(self.gui, 'button_new'):
			self.gui.button_new.clicked[bool].connect(self.clear)
			self.gui.button_duplicate.clicked[bool].connect(self.duplicate)

		if hasattr(self.gui, 'thumbnail_placeholder'):
			self.gui.thumbnail_placeholder.hide()
		self.thumbnail = Thumbnail(None, self.page_type)
		self.thumbnail.received_drop.connect(
	        self._on_received_thumbnail)
		#self.thumbnail.setMaximumSize(290, 166)

		self._setup_thumbnail_menu()

		if self.SIDEBAR:
			self.gui.verticalLayout_8.insertWidget(1, self.thumbnail)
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
			self._connect_slots_to_parents()
		self.setting_initial_values = False

	def widgets(self):
		return dict((name[2:], widget) \
		            for name, widget in self.gui.__dict__.items() \
		            if name.startswith('f_') or name.startswith('rb_'))


	# shot specific
	def setupGui(self, ui):
		self.__debug('Details.setupGui')

		self.gui = ui.Ui_Form()
		self.gui.setupUi(self)

		if self.CONFIG['has_taskbox']:
			self.task_box = taskfilters.TaskFilters(self, self.page_type, None, self.projectname,
	                                        useBoringCombo=True)
			self.task_box.signal_something_changed2.connect(self.on_taskbox_something_changed)

			height = len(self.task_box.rows)*25
			if height < 60:
				height = 60
			if hasattr(self.gui, 'tasksContainer'):
				self.gui.tasksContainer.setMinimumHeight(height+40)
				self.gui.tasksContainer.setMaximumHeight(height+40)
				layout = self.gui.tasksContainer.layout()
				if not layout:
					layout = QtGui.QHBoxLayout(self.gui.tasksContainer)
				self.gui.tasksContainer.setLayout(layout)
				#layout.addWidget(QtGui.QPushButton('FAEN'))
				layout.addWidget(self.task_box)
			if hasattr(self.gui, 'tasksContainerPlaceholder'):
				self.gui.tasksContainerPlaceholder.hide()

		try:
			#self.gui.solan_demoFrame.hide()
			self.gui.tearOff.setIcon(qicons.gui.open_in_new_window.getQIcon())
			self.gui.tearOff.hide()
		except:
			pass

		if hasattr(self.gui, 'button_revert'):
			self.gui.button_revert.hide()

		if hasattr(self.gui, 'webView'):
			self.gui.webView.setUrl(QtCore.QUrl(''))
			self.gui.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
			self.gui.webView.setMinimumSize(QtCore.QSize(615, 400))
			self.gui.webView.hide()

		if hasattr(self.gui, 'thumbSucker23'):
			self.gui.thumbSucker23.clicked.connect(self.show_webview)

		if hasattr(self.gui, 'gridContainer'):
			import qshot.gui.pages.entity_tabs as entity_tabs
			self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'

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

			import qshot.gui.pages.entity_grid as entity_grid
			args = dict(DADDY = self,
		            page_type      = self.config_page['page_type'],
		            projectname    = self.config_page['projectname'],
		            name           = self.config_page['page_type']+'/DetailsTab',
		            app_id         = self.config_page['app_id'],
		            parent_widget  = self,
		            classes        = self.config_page['classes2'],
		            gridConfig     = {'enableDragXXX': False,
		                              'acceptDropXXX': True,
		                              'thumbnailRatio': 1.7777777,
		                              'initialView': 'boxView'},
		            auto_load      = True
		            )
			self.GRID = entity_grid.Grid(**args)
			self.GRID.add_view()
			self.gui.grid_mainLayout = self.GRID.views().setupLayout(self)
			self.gui.gridContainer.setLayout(self.gui.grid_mainLayout)
			self.GRID.views().setLayout('boxView')
			self.GRID.CONTROLLER.signal_afterSelectionChanged.connect(
			    self._on_grid_selection_changed)
			self.GRID.CONTROLLER.signal_selectionChanged.connect(
			    self._on_grid_selection_changed2)
			#self.gui.grid_mainLayout.show()

		return self.gui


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


	def __crud():pass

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


	def save(self, values=None):
		self.__debug('')
		values = values or self.get_values()
		if RELOAD: reload(scratch)
		if self.page_type=='Shot':
			changes = scratch.save_shot(self, values)
		else:
			changes = scratch.save(self, values)
		if changes:
			self._sig_detailpage_save_updates.emit(changes)
		self.set_dirty(False, 'save')


	def _before_save(self, values):
		return values


	def _before_save_new(self, ENTITY):
		return ENTITY


	def _after_save(self, values, changed):
		return changed


	def _after_save_new(self, entities):
		e = entities[0]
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

	# --------------------------------------------------------------------------

	def __load(): pass


	def set_entity(self, entity):
		self.__critical(str(entity))
		# Todo: Some loads go directly to set_values, not through here
		self.set_values([entity])

		if hasattr(self.gui, 'gridCombo') and not self._standalone:
			self.__debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])

		if hasattr(self.gui, 'thumbSucker23') and entity['thumbnail']:
			self.__debug('set fimstrip/thunbnail')
			self.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
			                                 entity['thumbnail']['filmstrip'],
			                                 entity['thumbnail'].get('movie'))


	def set_values(self, rows, check_for_unsaved_changes=True):
		self.setCursor(Qt.BusyCursor)
		self.__debug('')
		if check_for_unsaved_changes:
			self.check_for_unsaved_changes()
		self.set_dirty(False, 'set_values')
		self._sig_hide_info_popup.emit()
		self.setting_initial_values = True # dont signal set_dirty while setting values

		# shot page
		if not rows:
			self.clear()
			return
		rows = [rows[0]]
		self.__CURRENT_ENTITY = rows[0]['id'] # huh, why only id?


		if RELOAD: reload(scratch)

		self._set_thumbnail(rows)
		self.show_filmstrip() # always hide webview when loading new entity
		scratch.set_values(self, rows)

		if self.CONFIG['has_taskbox']:
			self.set_taskbox_values(rows)

		self.setting_initial_values = False

	def set_taskbox_values(self, rows):
		self.__debug('DetailsTab.set_taskbox_values')
		reload(details_scratch)
		details_scratch.set_taskbox_values(self, rows[0])


	def show_webview(self):
		self.__debug('DetailsTab.show_webview')
		w = self.gui.webView.width()
		h = self.gui.thumbSucker23.height()
		self.gui.webView.resize(QtCore.QSize(w,h))
		self.gui.webView.setMinimumHeight(h)
		self.gui.webView.setMaximumHeight(h)
		self.gui.thumbSucker23.hide()
		self.gui.webView.setHtml('')
		self.gui.webView.show()
		QtGui.QApplication.processEvents()

		import qshot.gui.pages.details_scratch as scratch
##		if 'jj' in __file__:
##			print 'reload', scratch
##			reload(scratch)
		scratch.set_webviewBABY(self, self.initial_values)


	def show_filmstrip(self):
		self.__debug('DetailsTab.show_webview')
		h = self.gui.webView.height()
		self.gui.webView.hide()
		#self.gui.thumbSucker23.resize(QtCore.QSize(self.gui.thumbSucker23.width(),
		#                                           self.gui.webView.height()))
		#self.gui.thumbSucker23.setMinimumHeight(h)
		if hasattr(self.gui, 'thumbSucker23'):
			self.gui.thumbSucker23.show()
			self.gui.thumbSucker23.fitHeight()
		if self.initial_values:
			self.set_filmstrip(self.initial_values[0])
		else:
			print 'no filmstrip'
		self.gui.webView.setHtml('')


	def set_filmstrip(self, entity):
		self.__debug('')
		if hasattr(self.gui, 'thumbSucker'):
			if entity['thumbnail']:
				self.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
			                                   entity['thumbnail']['filmstrip'])
				self.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
			                                    entity['thumbnail']['filmstrip'],
			                                    entity['thumbnail'].get('movie'))


	def clear(self): # from messy home version. test this!
		self.__debug('DetailsTab.clear')
		super(DetailsTab, self).clear()

		self.__debug('DetailsTab.clear clear webview')
		if hasattr(self.gui, 'webView'):
			self.gui.webView.setHtml('')
			self.current_quicktime = None
		self.__CURRENT_ENTITY = None


	def on_taskbox_something_changed(self, what, step, data):
		self.__debug('')
		reload(details_scratch)
		details_scratch.on_taskbox_something_changed(self, what, step, data)

	def _on_grid_selection_changed(self, view, rows):
		self.__debug('')
		self.set_entity(rows[-1])

	def _on_grid_selection_changed2(self, view, rows):
		self.__debug('')
		ent = rows[-1].sourcedata
		#if ent['id'] != self.gui.f_id
		self.set_entity(ent)

	def __edit():pass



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
			self._sig_hide_info_popup.emit()



	def __gui_misc(); pass


	def resizeEvent(self, event):
		super(Details, self).resizeEvent(event)
		self._resized.emit()

	def _delayed_resizeEvent(self):
		if hasattr(self.gui, 'webView'):
			if self.gui.webView.isVisible():
				scratch.set_webview(self, -666, self)
			if hasattr(self.gui, 'thumbSucker23'):
				self.gui.thumbSucker23.fitHeight()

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

	def set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			if self.multi_selected:
				self.gui.title_label.setText('%i %ss selected' % (len(rows), self.page_type))
			else:
				self.gui.title_label.setText(rows[0].get('name', rows[0].get('code')))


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