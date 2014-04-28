# -*- coding: utf-8-*-

import datetime as dt
from qshot.qt import QtCore, QtGui, Qt, QtWebKit
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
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
		self._saved_popupmessage = None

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


	def __build():pass

	def _connect_editwidgets(self):
		fields = self.widgets()

		action = QtGui.QAction(self)
		action.setShortcut('F1')
		def show_help(*x):
			scratch.show_help(self, not self._popup_messages_showing)
		action.triggered[bool].connect(show_help)
		self.addAction(action)

		self.gui.helpButton.clicked.connect(lambda *x: scratch.show_help(self))

		self.gui.f_sm_notes.focusPrevious.connect(lambda: self.gui.f_sm_anim.setFocus())
		self.gui.f_sm_notes.focusNext.connect(lambda: self.gui.f_sm_set.setFocus())
		self.gui.f_sm_puppet.focusPrevious.connect(lambda: self.gui.f_time_of_day.setFocus())
		self.gui.f_sm_puppet.focusNext.connect(lambda: self.gui.f_sm_rig.setFocus())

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
				#widget.clicked[bool].connect(lambda x, w=widget: self.set_dirty(True, w))
				#widget.clicked[bool].connect(lambda x, w=widget: self._on_value_changed(w))
				#widget.blockSignals(True)
				widget.toggled[bool].connect(lambda x, w=widget: self.save(w, x))
				#widget.blockSignals(False)

			elif isinstance(widget, (QtGui.QRadioButton)):
				#raise NotImplementedError('QtGui.QSpinBox')
				widget.toggled[bool].connect(lambda x, w=widget: self.save(w, x))
				#widget.toggled[bool].connect(lambda x, w=widget: self._on_value_changed(w))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
				                % (name, str(widget)))

		def add_puppet(widget):
			reload(scratch)
			scratch.add_puppet(self, widget)

		for name, widget in self.gui.__dict__.items():
			if name.startswith('add_puppet_'):
				widget.clicked[bool].connect(lambda x, w=widget: add_puppet(w))

	def widgets(self):
		return dict((name[2:], widget) \
		            for name, widget in self.gui.__dict__.items() \
		            if name.startswith('f_') or name.startswith('rb_'))


	def setupGui(self, ui):
		self.__debug('Details.setupGui')

		self.gui = ui.Ui_Form()
		self.gui.setupUi(self)

		self.gui.quicktimeMenu = QuicktimeSettingsMenu(self,
		                                               self.DADDY.config_global)
		self.gui.quicktimeSettingsButton.setMenu(self.gui.quicktimeMenu)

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

		#self._add_grid()
		self._build_entity_subpage()

		import qshot.gui.pages.completion_textedit as cmpl
		puppet_names = []
		for pu in cmpl.PUPPET:
			puppet_names.extend(pu.split(' '))
		self.gui.f_sm_notes.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.NOTE+puppet_names+cmpl.PROP))

		self.gui.f_sm_prop_anim.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.PROP))
		self.gui.f_sm_prop_special.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.PROP))
		self.gui.f_sm_puppet.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.PUPPET))
		self.gui.f_sm_moco.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.MOCO))
		self.gui.f_sm_rig.setCompleter(
		              cmpl.DictionaryCompleter(self, cmpl.PUPPET+cmpl.PROP))

		return self.gui
		# 393989383


	def _build_entity_subpage(self):
		import qshot.gui.pages.entity_tabs as entity_tabs
		self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'

		import qshot.entities.shot.page.shot_page as shot_page

		args = dict(DADDY = self,
	            page_type      = self.config_page['page_type'],
	            projectname    = self.config_page['projectname'],
	            name           = self.config_page['page_type']+'/ShitbangPage',
	            app_id         = self.config_page['app_id'],
	            parent_widget  = self,
	            classes        = self.config_page['classes2'],
	            config_global  = self.config_page['config_global'],
	            config_page    = {
	                    'gridConfig': {
		                    'columnWidth_overrideShitbang': {'thumbnail': 50},
	                               'groupBy': '', 'sortBy': ''},
	                    'has_details': False,
	                    'has_notes': False,
	                    'has_sidebar': False,
	                    'has_subtabs': False,
	                    'main_area_tabs': False},
	            gridConfig     = {'enableDragXXX': False,
	                              'acceptDropXXX': True,
	                              'thumbnailRatio': 1.7777777,
	                              'initialView': 'boxView'},
	            auto_load      = True
	            )

		self.entity_page = shot_page.Page(self, **args)
		self.entity_page.build()
		self.GRID = self.entity_page.GRID
		views = self.GRID.CONTROLLER.views
		views.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
		self.GRID.STEPSTEPSTEP = 'animatic2'

		layout = self.gui.verticalLayout_20
		self.gui.placeholder_shot_tab.hide()

		self.gui.grid_mainLayout = self.GRID.views().setupLayout(self)
		layout.addWidget(self.entity_page.toolBar)
		layout.addLayout(self.gui.grid_mainLayout)

		tb = self.entity_page.toolBar
		#tb.stepCombo.setDisabled(True)
		#tb.play_button.setDisabled(True)
		tb.playback_menu_button.setText('Rv Settings')

		self.GRID.CONTROLLER.signal_afterSelectionChanged.connect(
	        self._after_grid_selection_changed)
		self.GRID.CONTROLLER.signal_selectionChanged.connect(
	        self._on_grid_selection_changed2)



	def showEvent(self, event):
		super(Details, self).showEvent(event)
		if self.DADDY.config_global['playback']['quicktime']['auto_load']:
			scratch.resize_thumb_webview(self, self)
		else:
			scratch.ssetTHumbHEigHt(self.gui.thumbSucker23, self.gui.scrollArea)

	def __data(): pass

	@property
	def current_entity(self):
		'''Returns *first* loaded entity'''
		if not self.initial_values:
			return None
		return self.initial_values[0]
		# 3983983838



	# --------------------------------------------------------------------------

	def __load(): pass


	def set_entity(self, entity):
		if self.__CURRENT_ENTITY == entity['id']:
			return
		print 'set_entity', entity['code']
		self.__critical('set_entity: '+entity['code'])

		# Todo: Some loads go directly to set_values, not through here
		if hasattr(self.gui, 'thumbSucker23') and entity['thumbnail']:
			self._set_filmstrip(entity)

		self.set_values([entity])

		if hasattr(self.gui, 'gridCombo') and not self._standalone:
			self.__debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])


	def set_values(self, rows, check_for_unsaved_changes=True):
		if RELOAD: reload(scratch)
		scratch.set_values(self, rows)
		self.setting_initial_values = False
		# 545454231


	def show_webview(self, rows):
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
		scratch.set_webviewBABY(self, rows or self.initial_values)


##	def _set_title(self, rows):
##		#if self.multi_selected:self.gui.title_label.setText('%i Items selected'%len(rows))
##		if hasattr(self, 'title_label'):
##			name = rows[0].get('code', rows[0].get('name', 'lalala'))
##			self.gui.title_label.setText(self.code)


	def _show_filmstrip(self):
		self.__debug('DetailsTab.show_webview')
		h = self.gui.webView.height()
		self.gui.webView.hide()
		#self.gui.thumbSucker23.resize(QtCore.QSize(self.gui.thumbSucker23.width(),
		#                                           self.gui.webView.height()))
		#self.gui.thumbSucker23.setMinimumHeight(h)
		#if self.initial_values:
		#	self._set_filmstrip(self.initial_values[0])
		#if hasattr(self.gui, 'thumbSucker23'):
		self.gui.thumbnailContainer.show()
		self.gui.thumbSucker23.fitHeight()
##		if self.initial_values:
##			self._set_filmstrip(self.initial_values[0])
##		else:
##			print 'no filmstrip'
		self.gui.webView.setHtml('')


	def _set_filmstrip(self, entity):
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

	def _after_grid_selection_changed(self, view, rows):
		self.__debug('')
		if not rows:
			print '_on_grid_selection_changed2 called withno rows'
			return
		ent = rows[-1].sourcedata
		#if ent['id'] != self.gui.f_id
		self.set_entity(ent)

	def _on_grid_selection_changed2(self, view, rows):
		self.__debug('')
##		if not rows:
##			print '_on_grid_selection_changed2 called withno rows'
##			return
##		ent = rows[-1].sourcedata
##		#if ent['id'] != self.gui.f_id
##		self.set_entity(ent)

	def __edit():pass


	def get_values(self):
		self.__debug('')
		if RELOAD: reload(scratch)
		return scratch.get_values(self)


	def save(self, widget, value):
		self.__debug('')
		if RELOAD: reload(scratch)
		scratch.save(self, widget, widget.objectName().replace('f_',''), value)
##		if self.page_type=='Shot':
##			changes = scratch.save_shot(self, values)
##		else:
##			changes = scratch.save(self, values)
##		if changes:
##			self._sig_detailpage_save_updates.emit(changes)
##		self.set_dirty(False, 'save')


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
##		self.dirty = dirty
##		if dirty:
##			#self.gui.dirty.show()
##			self.gui.looseFocus.setText('')
##		else:
##			self.gui.dirty.hide()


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


	def wheelEvent(self, event):
		import qshot.gui.pages.details_scratch as scratch
		reload(scratch)
		return scratch.wheelEvent(self, event)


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
				reload(scratch)
				scratch.set_webview(self, self, resize_only=True)




class QuicktimeSettingsMenu(QtGui.QMenu):
	def __init__(self, parent, config_global):
		super(QuicktimeSettingsMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self._config = config_global['playback'].get('quicktime', {})
		actionGroup = QtGui.QActionGroup(self)
		actionGroup.setExclusive(True)

		self._add_action('Play in Rv',            'play_with_rv', actionGroup)
		self._add_action('Play Quicktime movies', 'play_with_quicktime', actionGroup)
		self.addSeparator()
		self._add_action('Auto Load Quicktimes',  'auto_load')
		self._add_action('Auto Play Quicktimes',  'auto_play')
		self._add_action('Loop Playback',         'loop')

	def _add_action(self, label, key, action_group=None):
		def set_value(key, value):
			self._config[key] = value
			print self._config

		action = qth.makeAction(self, label,
		                        lambda x: set_value(key, x),
		                        checkable=True,
		                        checked=self._config.get(key, False))
		#self.actions[rv_options_key] = action
		if action_group:
			action_group.addAction(action)
		self.addAction(action)


##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	butt = QtGui.QPushButton('pikk')
##	menu = QuicktimeSettingsMenu(None, {'playback':{'quicktime': {
##			    'play_with_rv': False,
##			    'play_with_quicktime': True,
##			    'auto_load': False,
##			    'auto_play': False,
##			    'loop': False
##		}}})
##	butt.setMenu(menu)
##	butt.show()
##	app.exec_()