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
AUTO_SAVE = True
DETAILS_CONFIG_DEFAULTS = {
    'has_webview': False,
    'has_taskbox': False
}


class EditWidget(object):
	pass


class PlainTextEdit(QtGui.QPlainTextEdit):
	valueChanged = QtCore.pyqtSignal(object, unicode)
	looseFocus = QtCore.pyqtSignal(object, unicode)

	def __init__(self, parent):
		super(PlainTextEdit, self).__init__(parent)
		self._defaultValue = ''
		self.textChanged.connect(self._onTextChanged)

##	def leaveEvent(self, event):
##		super(self.__class__, self).leaveEvent(event)
##		print 'leaveEvent', self.objectName()
##		self.valueChanged.emit(self, self.toPlainText())

	def focusOutEvent(self, event):
		super(self.__class__, self).focusOutEvent(event)
		print 'focusOutEvent', self.objectName()
		self.looseFocus.emit(self, self.toPlainText())

	def _onTextChanged(self, *x):
		self.valueChanged.emit(self, self.toPlainText())

	def setPlainText(self, text):
		self._defaultValue = text
		self.blockSignals(True)
		super(PlainTextEdit, self).setPlainText(text)
		self.blockSignals(False)


##class LineEdit(QtGui.QLineEdit, EditWidget):
##	valueChanged = QtCore.pyqtSignal(object, unicode)
##
##	def leaveEvent(self, event):
##		super(self.__class__, self).leaveEvent(event)
##		self.valueChanged.emit(self, self.text())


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
		self._current_quicktime = None
		self._webView_current_size = [0,0]
		self._thumbnail_current_size = [0,0]
		self._popup_messages = []
		self._popup_messages_showing = False

		self._signalProxy_resized = \
	        qtlib.delayedSignalProxy.SignalProxy(self._resized,
		                                         delay=0.2,
		                                         slot=self._delayed_resizeEvent)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		import qshot.ui.shot_form_solan2_ui as ui
		self.gui = self.setupGui(ui)

		self.dirty = False
		self.initial_values = {}
		self.setting_initial_values = True
		# 39398383

# 34893978387
		self.setting_initial_values = False
		self._connect_editwidgets()

	def _connect_editwidgets(self):
		fields = self.widgets()

		action = QtGui.QAction(self)
		action.setShortcut('F1')
		def show_help(*x):
			scratch.show_help(self, not self._popup_messages_showing)
		action.triggered[bool].connect(show_help)
		self.addAction(action)

		self.gui.helpButton.clicked.connect(lambda *x: scratch.show_help(self))

		self.__debug('Connect edited signals on widgets to self.set_dirty')
		# todo: make a single helper function for all this
		for name, widget in fields.items():
			if 'thumbnail' in name:
				continue

			if '(' in str(qth.getValue(widget)):
				hotkey = qth.getValue(widget).split('(')[1].split(')')[0]
			else:
				hotkey = widget.whatsThis()
			if hotkey:
				def focusBunny(widget):
					widget.setFocus()
				action = QtGui.QAction(self)
				action.setShortcut(hotkey)
				action.triggered[bool].connect(lambda x, w=widget: focusBunny(w))
				self.addAction(action)


			if isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
				#widget.currentIndexChanged.connect(lambda x, w=widget: self._on_value_changed(w))

				if widget.lineEdit():
					widget.lineEdit().textChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

##			elif isinstance(widget, QtGui.QLineEdit):
##				pass
##				#raise NotImplementedError('QtGui.QLineEdit')
##				#widget.textChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
##
			elif isinstance(widget, (QtGui.QPlainTextEdit, QtGui.QTextEdit)):
				widget.valueChanged.connect(lambda w=widget: self.set_dirty(True, w))
				widget.looseFocus.connect(self._on_widget_lost_focus)
				#widget.valueChanged.connect(self._on_value_changed)
##
##			elif isinstance(widget, QtGui.QDateEdit):
##				raise NotImplementedError('QtGui.QDateEdit')
##				#widget.dateChanged.connect(lambda x, w=widget: self.set_dirty(True, w))
##
##			elif isinstance(widget, QtGui.QSpinBox):
##				raise NotImplementedError('QtGui.QSpinBox')
				#widget.valueChanged.connect(lambda x, w=widget: self.set_dirty(True, w))

			elif isinstance(widget, (QtGui.QCheckBox)):
				widget.clicked[bool].connect(lambda x, w=widget: self.set_dirty(True, w))
				widget.clicked[bool].connect(lambda x, w=widget: self._on_value_changed(w))

			elif isinstance(widget, (QtGui.QRadioButton)):
				raise NotImplementedError('QtGui.QSpinBox')
				widget.toggled[bool].connect(lambda x, w=widget: self.set_dirty(True, w))
				widget.toggled[bool].connect(lambda x, w=widget: self._on_value_changed(w))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
				                % (name, str(widget)))
	def widgets(self):
		return dict((name[2:], widget) \
		            for name, widget in self.gui.__dict__.items() \
		            if name.startswith('f_') or name.startswith('rb_'))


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
			page_args = {'app_id': ('qScripts', 'qShot_2.2'),
			 'config_page': {'gridConfig': {'columnWidth_overrideShitbang': {'thumbnail': 50},
			                                'groupBy': '',
			                                'sortBy': ''},
			                 'has_details': False,
			                 'has_notes': False,
			                 'has_sidebar': False,
			                 'has_subtabs': False,
			                 'main_area_tabs': False},
			 'initialView': 'boxView',
			 'is_subtab': True,
			 'project': None,
			 'projectname': u'knutsen_animatic',
			 'widget_name': u'knutsen_animatic-Sequence/SubTabs/LinkedShotsTab/page'}

			import qshot.entities.shot.page.shot_page as shot_page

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

			self.tab_shots = shot_page.Page(self, **args)
			self.gui.gridContainer.layout().addWidget(self.gui.grid_mainLayout)

##			self.GRID = self.tab_shots.GRID#entity_grid.Grid(**args)
##			#self.GRID.add_view()
##			#self.gui.grid_mainLayout = self.GRID.views().setupLayout(self)
##			#self.gui.gridContainer.setLayout(self.gui.grid_mainLayout)
##			#self.GRID.views().setLayout('boxView')
##			self.GRID.CONTROLLER.signal_afterSelectionChanged.connect(
##			    self._on_grid_selection_changed)
##			self.GRID.CONTROLLER.signal_selectionChanged.connect(
##			    self._on_grid_selection_changed2)
##			#self.gui.grid_mainLayout.show()

		return self.gui
		# 393989383

	def showEvent(self, event):
		super(Details, self).showEvent(event)
		scratch.ssetTHumbHEigHt(self.gui.thumbSucker23, self.gui.scrollArea)

	@property
	def current_entity(self):
		'''Returns *first* loaded entity'''
		if not self.initial_values:
			return None
		return self.initial_values[0]
		# 3983983838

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

	def wheelEvent(self, event):
		import qshot.gui.pages.details_scratch as scratch
		reload(scratch)
		return scratch.wheelEvent(self, event)

	# --------------------------------------------------------------------------

	def __load(): pass


	def set_entity(self, entity):
		self.__critical(str(entity))

		# Todo: Some loads go directly to set_values, not through here
		if hasattr(self.gui, 'thumbSucker23') and entity['thumbnail']:
			self.set_filmstrip(entity)

		self.set_values([entity])

		if hasattr(self.gui, 'gridCombo') and not self._standalone:
			self.__debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])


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

		self.show_filmstrip() # always hide webview when loading new entity
		scratch.set_values(self, rows)
		self.setting_initial_values = False
		# 545454231


	def show_webview(self):
		self.__debug('DetailsTab.show_webview')
##		w = self.gui.webView.width()
##		h = self.gui.thumbSucker23.height()
##		self.gui.webView.resize(QtCore.QSize(w,h))
##		self.gui.webView.setMinimumHeight(h)
##		self.gui.webView.setMaximumHeight(h)
##		self.gui.thumbSucker23.hide()
##		self.gui.webView.setHtml('')
##		self.gui.webView.show()
##		QtGui.QApplication.processEvents()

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
		#if self.initial_values:
		#	self.set_filmstrip(self.initial_values[0])
		#if hasattr(self.gui, 'thumbSucker23'):
		self.gui.thumbnailContainer.show()
		self.gui.thumbSucker23.fitHeight()
##		if self.initial_values:
##			self.set_filmstrip(self.initial_values[0])
##		else:
##			print 'no filmstrip'
		self.gui.webView.setHtml('')


	def set_filmstrip(self, entity):
		self.__debug('')
		#if hasattr(self.gui, 'thumbSucker'):
		if entity['thumbnail']:
			#self.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
			#                               entity['thumbnail']['filmstrip'])
			self.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
		                                    entity['thumbnail']['filmstrip'],
		                                    entity['thumbnail'].get('movie'))


	def clear(self): # from messy home version. test this!
		self.__debug('DetailsTab.clear')
		super(DetailsTab, self).clear()

		self.__debug('DetailsTab.clear clear webview')
		if hasattr(self.gui, 'webView'):
			self.gui.webView.setHtml('')
			self._current_quicktime = None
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



	def check_for_unsaved_changes(self):
		self.__debug2('dirty: %s'%self.dirty)
		self.gui.dirty.hide()
		if not AUTO_SAVE and self.dirty:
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
		#self._set_thumbnail(None)
		if self.SIDEBAR:
			self.gui.button_revert.setEnabled(False)
		self.setting_initial_values = False


	def is_dirty(self, widgets):
		reload(scratch)
		return scratch.is_dirty(self)

	def _on_widget_lost_focus(self, widget, value):
		reload(scratch)
		return scratch._on_widget_lost_focus(self, widget, value)


	def set_dirty(self, dirty=None, caller=''):
		if dirty is None:
			dirty = self.is_dirty()

		self.__debug2('set_dirty %s %s' % (dirty, caller))
		self.dirty = dirty
		if dirty:
			self.gui.dirty.show()
			self.gui.looseFocus.setText('')
		else:
			self.gui.dirty.hide()


##		if hasattr(self.gui, 'button_save'):
##			self.gui.button_save.setEnabled(dirty)
##			if self.SIDEBAR:
##				if self.initial_values:
##					self.gui.button_revert.setEnabled(dirty)
##				else:
##					self.gui.button_revert.setEnabled(False)
##			else:
##				self.gui.button_revert.setEnabled(False)
		if dirty:
			self._sig_hide_info_popup.emit()



	def __gui_misc(): pass

	def show_help(self, *x):
		reload(scratch)
		scratch.show_help(self)



	def resizeEvent(self, event):
		super(Details, self).resizeEvent(event)
		self._resized.emit()
		if hasattr(self.gui, 'thumbSucker23'):
			#reload(scratch)
			scratch.ssetTHumbHEigHt(self.gui.thumbSucker23, self.gui.scrollArea)
			#self.gui.thumbSucker23.fitHeight()

	def _delayed_resizeEvent(self):
		if hasattr(self.gui, 'webView'):
			if self.gui.webView.isVisible():
				scratch.set_webview(self, self, resize_only=True)

	def set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			#if self.multi_selected:self.gui.title_label.setText('%i %ss selected' % (len(rows), self.page_type))
			self.gui.title_label.setText(rows[0].get('name', rows[0].get('code')))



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




