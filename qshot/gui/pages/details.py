# -*- coding: utf-8-*-

import os
import datetime as dt
from qshot.qt import QtCore, QtGui, Qt, QtWebKit
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.qt.delayedSignalProxy
import qshot.gui.pages.details_widgets as details_widgets
import qshot.gui.pages.details_moviepanel as details_moviepanel
from qshot.gui.pages.details_config import getPageConfig
import qshot.gui.pages.details_scratch as scratch
import qshot.entities.shot.page.shot_actions as shat
import qshot.ui.sm.shot_form_ui as shot_form_ui


from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

RELOAD = CONFIG.debug['reload_details_scratch']
AUTO_SAVE = True
DETAILS_CONFIG_DEFAULTS = {
    'has_webview': True,
    'has_taskbox': False
}
COPY_SOLAN_DATA_BUTTON = False

UI2 = not CONFIG.SOLAN_REDESIGN
UI3 = CONFIG.SOLAN_REDESIGN
USERNAME = os.getenv('USERNAME',os.getenv('USER')).lower()

class Details(QtGui.QWidget):
	page_type = None
	_scratch = scratch
	_thumbnail_format = '16:9'
	_sig_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_detailpage_save_updates = QtCore.pyqtSignal(list)
	_sig_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_hide_info_popup = QtCore.pyqtSignal()

	__critical = register_logger(_LOGNAME+'.Details').critical
	__debug = register_logger(_LOGNAME+'.Details').debug
	__debug2 = register_logger(_LOGNAME+'.Details').warn

	_details_config_overides = {}
	_resized  = QtCore.pyqtSignal()


	def __init__(self, parent, page_type, projectname, DADDY, ui=None,
	             standalone=False, junior=False):
		self.__debug('')
		self.DICT = self.__dict__
		super(Details, self).__init__(parent)
		self.page_type = page_type
		self.projectname = projectname
		self.SIDEBAR = False
		self._standalone = standalone
		self.DADDY = DADDY
		self.config_page = self.DADDY.config_page
		#self.__CURRENT_ENTITY = None
		self.current_entity = None
		self._current_quicktime = None
		self._webView_current_size = [0,0]
		self._is_showing_webview = False
		self._thumbnail_current_size = [0,0]
		self._junior = junior
		self._junior = False # was a stupid idea
		self.pconfig = getPageConfig(projectname)
		self._pasteBuffer = {'assets':[]}

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		self.form = Form(self, self.pconfig)

		self.dirty = False
		self.initial_values = {}
		self.setting_initial_values = True

		# build gui stuff on form. This all should  probably be moved down to form class
		# Note: Details.gui and Form.gui are the same (hacky)
		self.gui = self._setupUi()
		self.form.gui = self.gui

		self.setting_initial_values = False
		self.form._setupUi()
		self.form._connect_slots()
		self.form._setup_completers()
		self.form._fill_combos()
		self._signalProxy_resized = \
	        qshot.qt.delayedSignalProxy.SignalProxy(self._resized,
		                                         delay=0.2,
		                                         slot=self._delayed_resizeEvent)

		if qshot.__version__.startswith('2'):
			self.GRID.LOADER = self.GRID # compatibility hack
			self.DADDY.GRID.LOADER = self.DADDY.GRID # compatibility hack
		self._load_shot_grid(self.DADDY.ENTITY_LIST2,
		                     self.DADDY.GRID.LOADER._current_filters)

		print self

	def __repr__(self):
		rpr = super(Details, self).__repr__()
		try:
			rpr += self._entityStr()
		except:
			pass
		return rpr


	def _entityStr(self):
		if self.current_entity:
			try:
				return ' (%s/%s)' % (self.current_entity['projectname'],
				                     self.current_entity['code'])
			except:
				pass
		return ' (%s/None)' % self.projectname

	def __build():pass


	def _setupUi(self):
		# Note: Details.gui and Form.gui are the same (hacky)
		self.__debug('Details._setupUi')

		self.gui = shot_form_ui.Ui_Form()
		self.gui.setupUi(self)

		self.gui.quicktimeMenu = \
		    details_moviepanel.QuicktimeSettingsMenu(self, self.DADDY.config_global)
		self.gui.quicktimeSettingsButton.setMenu(self.gui.quicktimeMenu)

		self.gui.webView.linkToFormHack(self)

		def change_size_bababa(size):
			details_moviepanel.setThumbHeight(self.gui.thumbSucker23,
			                        self.gui.scrollArea,
			                        size)

		self.gui.quicktimeMenu.change_preview_size.connect(change_size_bababa)

##			if QtGui.qt5:
##				# this is just too much trouble - screw it
##				from qshot.gui.widgetss import qt5_videowidget
##				self.videoWidget = qt5_videowidget.VideoPlayer(self)
##				self.gui.verticalLayout_21.addWidget(self.videoWidget)
##				self.videoWidget.setMinimumHeight(200)
##				self.videoWidget.hide()

		if hasattr(self.gui, 'tearOff'):
			self.gui.tearOff.setIcon(qicons2.gui.open_in_new_window.getQIcon())
			self.gui.tearOff.hide()

		if hasattr(self.gui, 'button_revert'):
			self.gui.button_revert.hide()

		if hasattr(self.gui, 'thumbSucker23'):
			self.gui.thumbSucker23.clicked.connect(lambda *x: self.show_webview())
			self.gui.thumbSucker23.config_page = self.config_page

		self._build_entity_subpage()

		self.gui.f_id.setVisible(CONFIG.IS_DEV)
		self.gui.f_sm_breakdown_status.setVisible(CONFIG.IS_DEV)
		self.gui.f_id.setMinimumWidth(80)
		self.gui.puppet_combo.view().setMinimumWidth(120)

		self.thumbController = details_moviepanel.ThumbnailController(self)

		import qshot.gui.misc
		fontMenu = qshot.gui.misc.FontSizeMenu(self)
		fontMenu.signal_setFontSize.connect(lambda x: scratch.setFontSize(self, x))
		self.gui.fontSizeButton.setMenu(fontMenu)


		# why this not workie
		def editWidgetPalette(w):
			palette = w.palette()
			palette = QtGui.QPalette()
			brush = QtGui.QBrush(QtGui.QColor(1, 170, 0))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Light, brush)
			brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, brush)
			brush = QtGui.QBrush(QtGui.QColor(170, 170, 0))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Light, brush)
			brush = QtGui.QBrush(QtGui.QColor(62, 62, 62))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, brush)
			brush = QtGui.QBrush(QtGui.QColor(170, 170, 0))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Light, brush)
			brush = QtGui.QBrush(QtGui.QColor(240, 240, 240))
			brush.setStyle(QtCore.Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Base, brush)
			w.setPalette(palette)
			print 'SET PALETTE', palette
		editWidgetPalette(self.gui.f_sm_moco)
		editWidgetPalette(self.gui.f_sm_puppet)
		return self.gui


	def _build_entity_subpage(self):
		import qshot.gui.pages.entity_tabs as entity_tabs
		self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'

		import qshot.entities.shot.page.shot_page as shot_page

		config_page = self.config_page.copy()
		config_page.update({
		    'gridConfig': {
		        'columnWidth_overrideShitbang': {'thumbnail': 30},
		        'alwaysHideColumns': ['task:layout','task:block', 'screenplay', 'movie_date',
		                              'task:anim', 'task:cleanup',
		                              'task:comp', 'task:light', 'frames',
		                              'version_latest','version_latest'],
		    },
		    'has_details': False,
		    'name':  self.config_page['page_type']+'/DetailsPage',
		    'has_notes': False,
		    'has_sidebar': False,
		    'has_subtabs': False,
		    'main_area_tabs_for_fucks_sake': False
		})

		args = dict(
	            projectname    = self.config_page['projectname'],
		        project        = self.config_page['project'],
	            app_id         = self.config_page['app_id'],
	            config_global  = self.config_page['config_global'],
	            config_page    = config_page,
		        parentPage     = self.DADDY,
		        pageObjectName = self.config_page['projectname']+'/ShotForm-ShotSubPage'
	            )

		self.entity_page = shot_page.Page(self, **args)
		self.entity_page.PARENT_DETAILS_PAGE = self
		self.entity_page.build()
		self.GRID = self.entity_page.GRID
		self.GRID.CONTROLLER.signal_command.connect(self._command_delegator)

		self.DADDY.GRID.CONTROLLER.signal_injectedColumn.connect(
		    self._on_parent_grid_injected_column)
		self.DADDY.GRID.CONTROLLER.signal_delayedLoad.connect(
		    self._on_parentGrid_delayedLoad)

		views = self.GRID.CONTROLLER.views

		self.GRID.STEPSTEPSTEP = 'animatic2'

		layout = self.gui.debugLabel.parent().layout()
		self.gui.placeholder_shot_tab.hide()
		self.gui.debugLabel.hide()

		self.gui.grid_mainLayout = self.GRID.views().setupLayout(self)
		if UI2:
			layout.addWidget(self.entity_page.toolBar)
			layout.addLayout(self.gui.grid_mainLayout)
		else:
			#self.DADDY.sidebar.mainLayout.insertWidget(1, self.entity_page.GRID.CONTROLLER.VIEW)
			self.DADDY.sidebar.mainLayout.insertWidget(2, self.entity_page.GRID.CONTROLLER.VIEW)
			self.DADDY.sidebar.mainLayout.setContentsMargins(20,10,0,0)# ltrb
			self.DADDY.sidebar.mainLayout.setSpacing(10)
			self.DADDY.sidebar.accordion_widget.hide()
			self.entity_page.GRID.CONTROLLER.VIEW.header().hide()

		tb = self.entity_page.toolBar
		tb.playback_menu_button.setText('Rv Settings')

##		self.GRID.CONTROLLER.signal_afterSelectionChanged.connect(
##	        self._after_grid_selection_changed)

		self.GRID.CONTROLLER.signal_command.connect(self._receive_command_from_view)


##	def _initial_grid_load(self):
##		if not self.DADDY.ENTITY_LIST2:
##			self.clear()
##
##		self._load_shot_grid(self.DADDY.ENTITY_LIST2)
##		selected_in_daddy_grid = self.DADDY.get_selected_entities(quiet=True)
##		if selected_in_daddy_grid:
##			self.GRID.select_rows_by_id([x['id'] for x in selected_in_daddy_grid])
##		else:
##			# select first row in main page; this will fire events so grid here is selected as well
##			self.GRID._views.selectRows(0, blockSignals=False)
##		"""
##		self.window = QtGui.QMainWindow()
##		self.window.setCentralWidget(self.gui.gridCombo)
##		self.window.setWindowTitle(self.config_page['projectname'])
##		self.window.show()
##		"""


	def showEvent(self, event):
		super(Details, self).showEvent(event)
		if UI2:
			if self.DADDY.config_global['playback']['quicktime']['auto_load']:
				details_moviepanel._resize_thumb_webview(self,
				                                         self.get_preview_area_size())
			else:
				details_moviepanel.setThumbHeight(self.gui.thumbSucker23, self.gui.scrollArea,
					                    self.get_preview_area_size())
		#QtGui.QApplication.processEvents()
		#self.resizeEvent()

	def __load(): pass

##	@property
##	def current_entity(self):
##		'''Returns *first* loaded entity'''
##		if not self.initial_values:
##			return None
##		return self.initial_values[0]
##		# 3983983838


	def set_entity(self, entity, force=False):
		if force:	
			force # debug breakpoint
		if not force:
			if self.current_entity and self.current_entity['id'] == entity['id']:
				return
			if UI2 and not self.gui.widget.isVisible():
				return
		self.__debug('SET ENTITY')
		self.current_entity = entity
		#if self.__CURRENT_ENTITY == entity['id']:
		#	return
		#print 'set_entity', entity['code']
		self.__critical('set_entity: '+entity['code'])

		# Todo: Some loads go directly to self.form.load, not through here
		if UI2 and hasattr(self.gui, 'thumbSucker23') and entity['thumbnail']:
			self.setThumbnail(entity)
			details_moviepanel.setThumbHeight(self.gui.thumbSucker23,
			                        self.gui.scrollArea,
			                        self.get_preview_area_size())

		#self._load_shot_grid([entity], 'set_entity', force=False)
		self.form.load([entity])

		if UI2 and hasattr(self.gui, 'gridCombo') and not self._standalone:
			self.__debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])


	def show_webview(self, rows=None):
		if UI2:
			self.__debug('DetailsTab.show_webview')
			rows = rows or self.initial_values
			self.gui.webView.load(rows)
	##		w = self.gui.webView.width()
	##		h = self.gui.thumbSucker23.height()
	##		self.gui.webView.resize(QtCore.QSize(w,h))
	##		self.gui.webView.setMinimumHeight(h)
	##		self.gui.webView.setMaximumHeight(h)
	##		self.gui.thumbSucker23.hide()
	##		self.gui.webView.setHtml('')
	##		self.gui.webView.show()
	##		QtGui.QApplication.processEvents()

##	def _set_title(self, rows):
##		#if self.multi_selected:self.gui.title_label.setText('%i Items selected'%len(rows))
##		if hasattr(self, 'title_label'):
##			name = rows[0].get('code', rows[0].get('name', 'lalala'))
##			self.gui.title_label.setText(self.code)


	def showThumbnail(self):
		self.thumbController.show()
##			self.__debug('DetailsTab.show_webview')
##			#h = self.gui.webView.height()
##			self.gui.webView.hide()
##			#self.gui.thumbSucker23.resize(QtCore.QSize(self.gui.thumbSucker23.width(),
##			#                                           self.gui.webView.height()))
##			#self.gui.thumbSucker23.setMinimumHeight(h)
##			#if self.initial_values:
##			#	self.setThumbnail(self.initial_values[0])
##			#if hasattr(self.gui, 'thumbSucker23'):
##			self.gui.thumbnailContainer.show()
##			if hasattr(self.gui.thumbSucker23, 'initialShowHack'):
##				self.gui.thumbSucker23.fitHeight()
##			else:
##				QtGui.QApplication.processEvents()
##				self.gui.thumbSucker23.fitHeight()
##
##			self.gui.thumbSucker23.initialShowHack = True
##	##		if self.initial_values:
##	##			self.setThumbnail(self.initial_values[0])
##	##		else:
##	##			print 'no showThumbnail'
##			self.gui.webView.setHtml('')



	def setThumbnail(self, entity):
		self.thumbController.setThumbnail(entity)
##		if UI2:
##			self.__debug('')
##			entity = entity or self.current_entity
##			#if hasattr(self.gui, 'thumbSucker'):
##			if entity['_thumbnail']:
##				#self.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
##				#                               entity['thumbnail']['filmstrip'])
##				if entity['thumbnail'] in ('deferred',{},None):
##					# this shouldnt happen here, thats a bug, sir
##					import qshot.sql.base as sql
##					entity['thumbnail'] = sql.extract_thumbnail(entity['_thumbnail'])
##
##				if entity['thumbnail'] and entity['thumbnail']['thumbnail']:
##					self.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
##					                                 entity['thumbnail']['filmstrip'],
##					                                 entity['thumbnail'].get('movie'))
##			else:
##				self.gui.thumbSucker23.setSource(None,None,None)


##	def load_shotgroup(self):
##		if RELOAD: reload(scratch)
##		scratch.Form__load_shotgroup(self)


	def clear(self): # from messy home version. test this!
		self.__debug('DetailsTab.clear_form')
		#super(DetailsTab, self).clear()

		self.__debug('DetailsTab.clear clear webview')
		if hasattr(self.gui, 'webView'):
			self.gui.webView.setHtml('')
			self._current_quicktime = None
		self.current_entity = None
		self.form.clear()

	def reloadPanels(self, reloadGrid=False, caller=''):
		caller += 'Details.reloadPanels >'
		if reloadGrid and self.current_entity:
			self.GRID.reload(select_rows=[self.current_entity['id']],
			                 caller=caller)

		# Clear current_entity, so that when set_entity() is called, it will
		# reload the gui for current entity
		self.current_entity = None

		# Make the grid emit selectionChanged, which will force reloading entity in gui everywhere
		self.controller().viewManager.currentView._emit_ALL_selectionChanged()

	# --------------------------------------------------------------------------

	def __set_values(): pass

	# load secondary grid with same as primary grid.
	# this needs major refactor
	def _load_shot_grid(self, currentRows, daddyGrid_currentFilters,
	                    caller='', force=True):
		"""Called from EntityPage._onDataLoaded (when Controller emits
		``signal_dataLoaded``. Copies the data in mainTab's grid and applies it to
		entityForm's grid"""
		self.__critical('LOAD ENTITYFORM\'S GRID')
		main_grid_data = [x['id'] for x in self.DADDY.GRID.CONTROLLER.sourceData()]
		this_grid_data = [x['id'] for x in self.GRID.CONTROLLER.sourceData()]
		if not force and main_grid_data == this_grid_data:
			# so, do we need this, yes we do. gotta fix reload though?
			return

		self.gui.thumbSucker23.setSource(None,None,None)
		self.gui.webView.setHtml('')

		sourcedata = self.DADDY.GRID.CONTROLLER.sourceData()
		#self.GRID.CONTROLLER.updateView(sourcedata)
		self.GRID._on_data_loaded(sourcedata)
		self.GRID.LOADER._current_filters = daddyGrid_currentFilters
		self.select_rows_like_daddy()
		# scroll to row
		"""
		view = self.GRID.views().boxView
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			id = item.get('id')['value']
			if id == currentRows[0]['id']:
				#view.selectRows([index], blockSignals=True)
				view.setCurrentIndex(index)
				view.visualRect(index).y()
				#if index not in view.visibleIndexes():
				#view.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
				view.setAutoScroll(True)
				view.scrollTo(index, QtGui.QAbstractItemView.EnsureVisible)
		"""
##		if self.gui.tabWidget.currentIndex()==1:
##			self.gui.tab_takes.load(sourcedata)
##			return


	def select_rows_like_daddy(self):
		selected_in_daddy_grid = self.DADDY.get_selected_entities(quiet=True)
		if selected_in_daddy_grid:
			self.GRID.select_rows_by_id([x['id'] for x in selected_in_daddy_grid])
			self.set_entity(selected_in_daddy_grid[0])
		else:
			#self.GRID.CONTROLLER.viewManager.selectRows([0])
			self.GRID._views.selectRows(0, blockSignals=False)
			try:
				self.set_entity(self.DADDY.ENTITY_LIST2[0], force=True)
			except:
				pass


	def on_taskbox_something_changed(self, what, step, data):
		self.__debug('')
		if RELOAD: reload(details_scratch)
		details_scratch.on_taskbox_something_changed(self, what, step, data)

##	def _after_grid_selection_changed(self, view, rows):
##		self.__debug('')
##		if not rows:
##			print '_after_grid_selection_changed called with no rows'
##			return
##		ent = rows[-1].sourcedata
##		#if ent['id'] != self.gui.f_id
##		self.set_entity(ent)
##		self


##	def _on_grid_selection_changed2(self, view, rows):
##		pass

	def _on_parent_grid_injected_column(self, colname, data):
		self.GRID.inject_column(colname, data)

	def _on_parentGrid_delayedLoad(self, colname, data):
		currentEntityAssets = data.get(self.current_entity['id'], [])
		scratch.setValue_assetBoxes(self, currentEntityAssets)


	def __save():pass


	def save(self, widget, value):
		self.__debug('')
		if self.setting_initial_values:
			return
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


	def __gui_misc(): pass

	def _receive_command_from_view(self, what, kwargs):
		if what=='save_multiple':
			if RELOAD: reload(scratch)
			scratch.save_MULTI_SHITBANG(self, **kwargs)
		elif what=='show_qtake':
			self.DADDY.widget.signal_command.emit('show_qtake', kwargs)
		else:
			self

	def controller(self):
		return self.GRID.CONTROLLER

	def wheelEvent(self, event):
		return scratch.wheelEvent(self, event)

	def get_preview_area_size(self):
		size = self.config_page['config_global'].playback['quicktime']
		if size.get('size_tiny')==True:
			return 'tiny'
		elif size.get('size_small')==True:
			return 'tiny'
		return 'auto'

	def resizeEvent(self, event):
		super(Details, self).resizeEvent(event)
		if UI2:
			self._resized.emit()
			if hasattr(self.gui, 'thumbSucker23'):
				details_moviepanel.setThumbHeight(self.gui.thumbSucker23,
					                    self.gui.scrollArea,
					                    self.get_preview_area_size())

	def _delayed_resizeEvent(self):
		if hasattr(self.gui, 'webView'):
			if self.gui.webView.isVisible():
				self.gui.webView.set_webview(resize_only=True,
				                             size=self.get_preview_area_size())
			#self.gui.webView.show()

	def _command_delegator(self, what, args):
		if what=='save_multiple':
			if RELOAD: reload(scratch)
			scratch.save_MULTI_SHITBANG(self, **args)
		else:
			#def pass_on_command(what, args):
			#	print 'gloriously hacky'
			# kick all signals upstairs, except qtake, which somehow goes another way
			self.DADDY.widget.signal_command.emit(what, args)

DetailsTab = Details


class _FormBase(object):
	__critical = register_logger(_LOGNAME+'._FormBase').critical
	__debug = register_logger(_LOGNAME+'._FormBase').debug
	__debug2 = register_logger(_LOGNAME+'._FormBase').warn

	def __init__(self, daddy, pconfig):
		self.__debug('_FormBase.__init__')
		self.form = self
		self.DADDY = daddy
		self.pconfig = pconfig
		self._popup_messages = []
		self._popup_messages_showing = False
		self._saved_popupmessage = None

	def __repr__(self):
		rpr = super(_FormBase, self).__repr__()
		try:
			rpr += self.DADDY._entityStr()
		except:
			pass
		return rpr

	def widgets(self):
		return dict((name[2:], widget) \
		            for name, widget in self.gui.__dict__.items() \
		            if name.startswith('f_') or name.startswith('rb_'))


	def load(self, sourcedata):
		self.__debug('_FormBase.load')
		self.__debug('set values on %i sourcedata'%len(sourcedata))

		self.set_dirty(False, '_load_form')
		self.DADDY._sig_hide_info_popup.emit()
		self.DADDY.setting_initial_values = True # dont signal set_dirty while setting values

		# shot page
		if not sourcedata:
			self.DADDY.clear_form()
			return

		self.DADDY.setCursor(Qt.BusyCursor)
		sourcedata = [sourcedata[0]]
		editWidgets = self.widgets()

		for name, widget in editWidgets.items():
			self.set_widget_value(name, widget, sourcedata)

		scratch.setValue_assetBoxes(self, sourcedata[0].get('assets',[]))

		#self.DADDY.__CURRENT_ENTITY = sourcedata[0]['id'] # huh, why only id?
		#self.DADDY.current_entity = sourcedata[0]['id'] # huh, why only id?

		if self.DADDY.DADDY.config_global['playback']['quicktime']['auto_load']:
			self.DADDY.show_webview(sourcedata)
		else:
			self.DADDY.showThumbnail() # always hide webview when loading new entity

		self.DADDY.multi_selected = len(sourcedata)>1 # deprecate
		self.DADDY.initial_values = sourcedata


	def set_widget_value(self, name, widget, rows):
		if name in ('task_shoot_start','_dialogueYes', '_dialogueNo',
		            '_dialogueUnknown','sm_breakdown_status',
		            'sm_puppet', 'sm_prop_anim', 'location'):
			return

		value = rows[0][name]
		multiple_values = False
		# 98989
		# 3938938

		if isinstance(widget, basestring):
			widget = getattr(self.gui, 'f_'+widget)

		if isinstance(widget, QtGui.QLabel):
			if name=='code':
				prent2('w0', rows[0]['code'], widget)
				widget.setText(rows[0]['code'])
			return
		if isinstance(widget, QtGui.QRadioButton):
			return
		try:
			self.__debug('set_widget_value %s %s' % (widget.objectName(), value))
		except UnicodeDecodeError:
			self.__debug('set_widget_value %s %s' % (widget.objectName(), 'UNICODE'))

		if details_widgets.SET_STYLESHEET:
			widget.setStyleSheet('')

		if hasattr(widget, 'setValue'):# \
##		   and not isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
			prent2('w1', value, widget)
			widget.setValue(value)
		elif isinstance(widget, QtGui.QComboBox):
			if value is None:
				value = '' # set to empty (first) combo item
			prent2('w1', value, widget)
			qth.setValue(widget, value, True)#._QCombo_setMultiCock(widget, False)

		elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))\
	         and value is None:
			prent2('w2', value, widget)
			qth.setValue(widget, -1, True)

		elif isinstance(widget, QtGui.QDateEdit)\
	         and value is None:
			prent2('w4', value, widget)
			widget.setDate(QtCore.QDate.currentDate())

		elif isinstance(widget, QtGui.QCheckBox):
			prent2('w5', value, widget)
			widget.setTristate(False)
			#widget.setText(widget.text().split(' (multiple values)')[0])
			#widget.setStyleSheet('')
			widget.setChecked(value or False)
			widget.setEnabled(True)

		else:
			prent2('w6', value, widget)
			qth.setValue(widget, value, True)


	def set_widget_value_qtake(self, widget, value, prnt=False):
		"""Used by Qtake"""
		def prent(x):
			if prnt:
				print x
		def prent2(x, value, widget):
			if prnt:
				print '%s: %s - %s (%s)' % (x, value, widget.objectName(),
				                            str(widget).split('.')[-1].split(' ')[0])

		if isinstance(widget, basestring):
			widget = getattr(self.gui, 'f_'+widget)
		if isinstance(widget, QtGui.QRadioButton):
			return
		try:
			self.__debug('set_widget_value_qtake %s %s' % (widget.objectName(), value))
		except UnicodeDecodeError:
			self.__debug('set_widget_value_qtake %s %s' % (widget.objectName(), 'UNICODE'))

		if details_widgets.SET_STYLESHEET:
			widget.setStyleSheet('')

		if hasattr(widget, 'setValue') \
		   and not isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
			prent2('w1', value, widget)
			widget.setValue(value)

		elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox))\
	         and value is None:
			prent2('w2', value, widget)
			qth.setValue(widget, -1, True)

		elif isinstance(widget, QtGui.QComboBox):
			if value is None:
				value = '' # set to empty (first) combo item
			prent2('w3', value, widget)
			qth.setValue(widget, value, True)#._QCombo_setMultiCock(widget, False)

		elif isinstance(widget, QtGui.QDateEdit)\
	         and value is None:
			prent2('w4', value, widget)
			widget.setDate(QtCore.QDate.currentDate())

		elif isinstance(widget, QtGui.QCheckBox):
			prent2('w5', value, widget)
			widget.setTristate(False)
			#widget.setText(widget.text().split(' (multiple values)')[0])
			#widget.setStyleSheet('')
			widget.setChecked(value or False)
			widget.setEnabled(True)

		else:
			prent2('w6', value, widget)
			qth.setValue(widget, value, True)


	def clear(self, save=False):
		self.__debug('')
		self.check_for_unsaved_changes()
		# 'setting_initial_values' cancels set_dirty() while setting values
		# Make sure you also set this in clear() methods on child classes

		self.DADDY.setting_initial_values = True

		fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

		for name, widget in fields.items():
			if isinstance(widget, details_widgets.LineEdit):
				widget.setValue('')
			elif isinstance(widget, details_widgets.CompletionTextEdit):
				widget.setValue('')
			elif isinstance(widget, QtGui.QLineEdit):
				qth.setValue(widget, '')
			elif isinstance(widget, QtGui.QComboBox):
				qth.setValue(widget, 0)
			elif isinstance(widget, QtGui.QSpinBox):
				qth.setValue(widget, -1)
			elif isinstance(widget, QtGui.QLabel):
				widget.setText('')
		self.set_dirty(False, 'clear')
		self.DADDY.setting_initial_values = False

		for name,widget in self.widgets().items():
			if hasattr(widget, 'setDirty'):
				widget.setDirty(False)

	def is_dirty(self, widgets=None):
		self.__debug('')
		#LOG('')
		if self.DADDY.setting_initial_values:
			return
		if widget and not isinstance(widgets, (list, tuple)):
			widgets = [widgets]
		elif not widgets:
			widgets = self.widgets()

		for w in widgets:
			if hasattr(w, '_defaultValue'):
				if w._defaultValue != qth.getValue(w):
					return True
		return False

	def isDirty(self, widgets=None):
		self.__debug('')
		if self.DADDY.setting_initial_values:
			return

		for w in self.widgets():
			if hasattr(w, '_defaultValue'):
				if w._defaultValue != qth.getValue(w):
					return True
			else:
				print 'no default value:',w
		return False


	def set_dirty(self, dirty=None, caller=''):
		self.__debug('')
		if dirty is None:
			dirty = self.is_dirty()

		self.__debug2('set_dirty %s %s' % (dirty, caller))
		if dirty:
			self.DADDY._sig_hide_info_popup.emit()


	def check_for_unsaved_changes(self):
		self.__debug('')
		#self.__debug2('dirty: %s'%self.dirty)
		#self.gui.dirty.hide()
		if not AUTO_SAVE and self.dirty:
			#projectss = ['project','projects'][
			message = ('You have made changes to the previously selected item(s).\n'
				       'Do you want to save them first?')
			#self.__debug(message)
			reply = QtGui.QMessageBox.question(self.DADDY.parent(),
				                    'Unsaved changes', message,
				                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                    QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.DADDY.save()


	def show_message(self, lines, timeout=1000, force=False):
		if 'qshot-dev' not in __file__:
			return
		# DEPRECATE OR MOVE
		from qshot.qt.gpl.message import PopupMessageWidget
		#if not hasattr(self.DADDY, '_saved_popupmessage'):
		#	return
		if self._saved_popupmessage:
			self._saved_popupmessage.hide()
		w = self.gui.widget
		self._saved_popupmessage = PopupMessageWidget(w)
		self._saved_popupmessage.showMessage('<br>'.join(lines), timeout=timeout)
		self._saved_popupmessage.updatePosition(QtCore.QPoint((w.x()+w.width()/2),0))


	def show_help(self, force):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget

		HELP = {}
		if force or self.gui.helpButton.isChecked():
			self._popup_messages_showing = True
			for name, widget in self.gui.__dict__.items():
				config = self.pconfig.CONFIG.get(name, {})
				hotkey = config.get('hotkey')
				help   = config.get('help')

				if hotkey and help:
					help = '<b>%s</b><br>%s' % (hotkey, help)
				elif hotkey:
					help = '<b>%s</b>' %hotkey
				elif not help:
					continue

	##			if name in self.pconfig.CONFIG and
	##			try:
	##				#print name, widget.statusTip()
	##				text = widget.statusTip()
	##				if text:
				containerWidget = self.gui.widget
				rect = widget.rect()
				x = rect.x() + 5 + config.get('offset_x', 0)
				y = rect.y() + 5 + config.get('offset_y', 0)
				point = widget.mapToGlobal(QtCore.QPoint(x,y))
				point = containerWidget.mapFromGlobal(point)

				popup = PopupMessageWidget(containerWidget)
				popup.showMessage(help.replace('-','<br>'),
					              timeout=600000, point=point)
				self._popup_messages.append(popup)
	##			except:
	##				pass
		else:
			self._popup_messages_showing = False
			for pop in self._popup_messages:
				pop.hide()

class Form(_FormBase):
	__critical = register_logger(_LOGNAME+'.Form').critical
	__debug = register_logger(_LOGNAME+'.Form').debug
	__debug2 = register_logger(_LOGNAME+'.Form').warn

	def _setupUi(self):
		# Note: Details.gui and Form.gui are the same (hacky)
		#self.gui.button_copy_anm2.setVisible(False)
##		if self.DADDY.config_page['project']['code'] in ('solan2_animatic35','solan2_animatic4'):
##			for thing in ('clear','same','reject','missing','copy'):
##				getattr(self.gui, 'breakdown_'+thing).setVisible(True)
##			if COPY_SOLAN_DATA_BUTTON:
##				self.gui.breakdown_copy.clicked[bool].connect(self._copy_solan_data)
##			self.gui.breakdown_copy.setVisible(COPY_SOLAN_DATA_BUTTON)
##			self.gui.breakdown_clear.clicked[bool].connect(self.clearForm)
##			self.gui.button_create_take.setVisible(False)
##
##			for thing in ('same','reject','missing'):
##				getattr(self.gui, 'breakdown_'+thing).clicked[bool].connect(
##				    lambda x, xx=thing: self._save_breakdown_status(xx))
##
##		else:
		for thing in ('clear','same','reject','missing','copy'):
			getattr(self.gui, 'breakdown_'+thing).setVisible(False)
			#self.gui.button_create_take.setVisible(True)

		self.gui.f_title.setFocus()
		self.clear()

		if self.DADDY.config_page['projectname'] == 'solan2'\
		   and USERNAME in ('carl'):
			self.copyButton = details_widgets.DragDataBitch(None, DADDY_PANEL=self.DADDY)
			self.gui.titleHeader_frame.layout().insertWidget(1, QtGui.QLabel('  '))
			self.gui.titleHeader_frame.layout().insertWidget(2, self.copyButton)
		if self.DADDY.config_page['projectname']=='solan2'\
		   and USERNAME in ('carl',):
			self.dropButton = details_widgets.DroppableButt(None, DADDY_FORM=self)
			self.gui.horizontalLayout_11.insertWidget(5, self.dropButton)

		def override_wheelEvent(event):
			if event.modifiers() == Qt.ControlModifier:
				return
			QtGui.QScrollArea.wheelEvent(self.gui.left_scrollArea, event)
		if UI2:
			self.gui.left_scrollArea.wheelEvent = override_wheelEvent

		font = self.gui.f_shortname.font()
		font.setLetterSpacing(font.AbsoluteSpacing, 2.0)
		font.setBold(True)
		self.gui.f_shortname.setFont(font)

		import qshot.configg.gui as config_gui
		if config_gui.SCHEME == 'light':
			self.gui.f_code.setStyleSheet('color: rgb(22, 22, 22);')
			palette = self.DADDY.palette()
			self.gui.f_title.setPalette(palette)
			self.gui.f_title.setStyleSheet('color: rgb(22, 22, 22);')

		self.gui.button_cameraAttachment.hide()
		self.gui.quicktimeSettingsButton.setIcon(qicons2.apps.quicktime_grey.getQIcon())

		if UI3:
			self.gui.shitScroll.hide()

		self.shotGroup = details_widgets.ShotGroupController(self)


		self.gui.button_create_take.clicked[bool].connect(self.create_take)

		if hasattr(self.gui, 'button_edit'):
			self.editMenu = details_widgets.EditMenu(self.DADDY)
			self.gui.button_edit.setMenu(self.editMenu)

		if hasattr(self.gui, 'button_shot'):
			self.shotMenu = details_widgets.EditMenu(self.DADDY)
			self.gui.button_shot.setMenu(self.editMenu)


	def _fill_combos(self):
		def fillCombo(combo, data):
			combo.blockSignals(True)
			combo.clear()
			combo.addItem('')
			for x in data:
				combo.addItem(x)
			combo.blockSignals(False)

		fillCombo(self.gui.f_location, self.pconfig.SETS)
		fillCombo(self.gui.puppet_combo, self.pconfig.PUPPETS)

		self.gui.f_time_of_day.fill(self.pconfig.TIME_OF_DAY, firstEmpty=True)
		self.gui.f_sm_mattepaint.fill(self.pconfig.MATTEPAINT, firstEmpty=True)


	def create_take(self, *x):
		# The take page is child of the Shot > Take subtab page, so it's the same
		# when CreateTake is launched from Details ta, from the Take subtab or when
		# right clicking a shot
		#take_subtab_page = self.DADDY.DADDY.sub_tabs.tabs['Take'].content
		#take_subtab_page.show_create_gui2(self.DADDY.current_entity)
		self.DADDY.DADDY.widget.signal_command.emit('show_qtake',
		                            {'shot_record': self.DADDY.current_entity,
		                             'hello': '2303je309',
		                             'called_from': 'details.Form'})

	def __events(): pass

	def _on_take_edited(self, *x):
		if CONFIG.reload_dragon:
			reload(scr)#
		scr.on_take_created(self, *x)


	def _connect_slots(self):
		DADDY = self.DADDY

		self._connect_help(DADDY)
		self._connect_tabbing()
		self._connect_editSignal_to_setDirty(DADDY)
		self._connect_copyPasteButtons()
		self._connect_puppet_widgets()

		self.gui.button_showShotGroup.clicked.connect(
		    lambda: self.shotGroup.showDialog())

		self.gui.button_loadShotGroup.clicked.connect(
		    lambda: self.shotGroup.loadGroupInGrid())


	def _connect_help(self, DADDY):
		action = QtGui.QAction(DADDY)
		action.setShortcut('F1')
		def show_help(*x):
			self.show_help(not self._popup_messages_showing)
		action.triggered[bool].connect(show_help)
		DADDY.addAction(action)

		self.gui.helpButton.clicked.connect(lambda *x: show_help(DADDY))


	def _connect_tabbing(self):
		return
		for previous, current, next in [
	        [self.gui.f_title, self.gui.f_sm_passes, self.gui.f_sm_anim],
	        [self.gui.f_sm_set, self.gui.f_sm_prop_anim, self.gui.f_sm_camera],
	        [self.gui.f_sm_anim, self.gui.f_sm_notes, self.gui.f_sm_set],
	        [self.gui.f_time_of_day, self.gui.f_sm_moco, self.gui.f_sm_puppet],
	        [self.gui.f_sm_moco, self.gui.f_sm_puppet, self.gui.f_sm_rig],
	        [self.gui.f_sm_puppet, self.gui.f_sm_rig, self.gui.f_sm_vfx]
	        ]:
			current.focusPrevious.connect(previous.setFocus)
			current.focusNext.connect(next.setFocus)


	def _connect_copyPasteButtons(self):
		contr = self.DADDY.controller()
		self.gui.prop_copy.clicked.connect(
		    lambda *x: shat.copyPasteAssets(self.DADDY, contr, 'copy_assets'))
		self.gui.prop_paste.clicked.connect(
		    lambda *x: shat.copyPasteAssets(self.DADDY, contr, 'paste_prop'))

		self.gui.puppet_copy.clicked.connect(
		    lambda *x: shat.copyPasteAssets(self.DADDY, contr, 'copy_assets'))
		self.gui.puppet_paste.clicked.connect(
		    lambda *x: shat.copyPasteAssets(self.DADDY, contr, 'paste_char'))



	def _connect_editSignal_to_setDirty(self, DADDY):
		self.__debug('Connect edited signals on widgets to self.set_dirty')
		for name, widget in self.widgets().items():
			if 'thumbnail' in name:
				continue
			hotkey = self.pconfig.CONFIG.get(name,self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')

			if hotkey:
				def focusBunny(widget):
					widget.setFocus()
				action = QtGui.QAction(DADDY)
				action.setShortcut(hotkey)
				action.triggered[bool].connect(lambda x, w=widget: focusBunny(w))
				DADDY.addAction(action)

			if isinstance(widget, details_widgets.ComboBox):
				# The ComboBox custom widgets emits signals for changes to lineEdit as well.
				# Use this for all editable combos
				# do we need editFinished or does it emit currentIndexChanged
				widget.valueChanged.connect(
			        lambda combo, value, key=name: scratch.save(DADDY, combo, key, value))

			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged[str].connect(
			        lambda value, n=name, w=widget: scratch.save(DADDY, w, n, value))

			elif isinstance(widget, (details_widgets.CompletionTextEdit,
			                         details_widgets.LineEdit)):
				widget.valueChanged.connect(lambda w=widget: self.set_dirty(True, w))
				widget.looseFocus.connect(lambda *x: self._on_widget_lost_focus(*x))

			elif isinstance(widget, (QtGui.QCheckBox)):
				widget.toggled[bool].connect(lambda x, w=widget: DADDY.save(w, x))

			elif isinstance(widget, details_widgets.TagWidget):
				widget.valueChanged.connect(lambda *x: self._on_widget_lost_focus(*x))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
			                    % (name, str(widget)))

		for rb, value in [(self.gui.rb_dialogueUnknown, None),
	                  (self.gui.rb_dialogueNo, False),
	                  (self.gui.rb_dialogueYes, True)]:
			rb.clicked.connect(lambda w=rb, v=value, *x:
		                           scratch.save(DADDY, w, 'has_dialogue', v))


	def _connect_puppet_widgets(self):
		for name, widget in self.gui.__dict__.items():
			if name.startswith('add_puppet_'):
				widget.clicked[bool].connect(lambda x, w=widget: self.add_puppet(w))

		self.gui.puppet_combo.currentIndexChanged.connect(
	        lambda *x: self.add_puppet(self.gui.puppet_combo))

	def _setup_completers(self, refresh=False, caller='Details._setup_completers'):
		if refresh:
			# hack diddle diddle
			self.pconfig = getPageConfig(self.DADDY.projectname, True)
			self.DADDY.pconfig = self.pconfig
		puppet_names = []
		for pu in self.pconfig.PUPPETS:
			puppet_names.extend(pu.split(' '))

##		self.gui.f_sm_notes.setCompleter(self.pconfig.NOTE+puppet_names+self.pconfig.PROPS, self.DADDY)
##		#              details_widgets.DictionaryCompleter(self.pconfig.NOTE+puppet_names+self.pconfig.PROPS, self.DADDY))
##		self.gui.f_sm_passes.setCompleter(self.pconfig.PASSES
##	                  details_widgets.DictionaryCompleter(self.pconfig.PASSES, self.DADDY))
##		self.gui.f_sm_prop_anim.setCompleter(
##	                  details_widgets.DictionaryCompleter(self.pconfig.PROPS, self.DADDY))
		self.gui.f_sm_prop_anim.setCompleter(self.pconfig.PROPS,
		                                     self.DADDY, minimumWidth=200,
		                                     caller=caller)
		self.gui.f_sm_puppet.setCompleter(self.pconfig.PUPPETS,
		                                  self.DADDY, minimumWidth=70,
		                                  caller=caller)
##	                  details_widgets.DictionaryCompleter(self.pconfig.PUPPETS, self.DADDY))
##		self.gui.f_sm_moco.setCompleter(
##	                  details_widgets.DictionaryCompleter(self.pconfig.MOCO, self.DADDY))
##		self.gui.f_sm_rig.setCompleter(
##	                  details_widgets.DictionaryCompleter(self.pconfig.PUPPETS+self.pconfig.PROPS, self.DADDY))

		self.gui.f_tagstr.setCompleter(None,  'Shot', caller=caller)



	def _on_widget_lost_focus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		key = widget.objectName()[2:]
		self.__debug(key)
		if key in ('sm_puppet', 'sm_prop_anim'):
			print 'FOCUS LOST ON TAG WIDGET'

		if widget._defaultValue in (None, '') and value in (None,''):
			return
		if widget._defaultValue != value:
			self.DADDY.save(widget, value)
		elif key == 'sm_prop_anim' and (widget._defaultValue or value):
			print 'SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value)


	def __load(): pass

	def load(self, sourcedata):
		super(Form, self).load(sourcedata)

		# 393983897
		## self.DADDY._set_title(sourcedata)
		ent = sourcedata[0]
		if sourcedata[0].get('cut_duration'):# is not None and ent['cut_out'] is not None:
			self.gui.label_length.show()
			self.gui.label_length.setText(
				'{cut_duration} frames / {seconds}'.format(**sourcedata[0]))
		else:
			self.gui.label_length.hide()

		self.gui.f_id.setText(str(ent['id']))
		self._set_shortname_label(ent)

		# Refresh gui and end busyCursor before loading webView.
		# It feels faster
		self.DADDY.setCursor(Qt.ArrowCursor)

		if self.DADDY.DADDY.config_global['playback']['quicktime']['auto_load']:
			self.DADDY.show_webview(sourcedata)
		else:
			self.DADDY.showThumbnail() # always hide webview when loading new entity

		# dialogue radioButtons
		dialogue = sourcedata[0]['has_dialogue']
		if dialogue is None:
			self.gui.rb_dialogueUnknown.setChecked(True)
		elif dialogue:
			self.gui.rb_dialogueYes.setChecked(True)
		else:
			self.gui.rb_dialogueNo.setChecked(True)

		self.shotGroup.setText(sourcedata[0])
		self.DADDY.setting_initial_values = None


	def _set_shortname_label(self, ent):
		self.gui.f_shortname.setText(ent['shortname'])
		color = ent['_color']
		if color:
			COLORS = COLORS = {
		        'red':  [(1,1,1), (255,57,57)],
		        'green': [(1,1,1), (59,167,0)],
		        'pink': [(1,1,1), (255,90,241)],
		        'orange': [(255,198,0), (255,156,0)],
		        'brown': [(190,85,0), (184,108,0)],
		        'turquoise': [(0,234,255), (0,176,189)],
		        'blue': [(112,159,255),    (0,96,255)],
		        'fuchsia': [(201, 137, 255), (172,32,207)]
		        }
			rgb = COLORS[color][0]
			if rgb==(1,1,1):
				rgb = COLORS[color][1]
			self.gui.f_shortname.setStyleSheet('color: rgb(%i,%i,%i)' % rgb)


	def clear(self, save=False):
		super(Form, self).clear(save)
		self.gui.thumbSucker23._thumbnail = None
		self.gui.thumbSucker23.repaint()
		self.gui.webView.setHtml('')


	def _set_breakdown_status_buttons(self, same, reject, missing):
		values = [e.sourcedata['sm_breakdown_status']\
		          for e in self.DADDY.GRID.views().getSelected()]
		if len(set(values))>1:
			same,reject,missing = False, False, False
		for name, value in [('same',same),('reject',reject), ('missing',missing)]:
			butt = getattr(self.gui, 'breakdown_'+name)
			butt.blockSignals(True)
			butt.setChecked(value)
			butt.blockSignals(False)

	def _save_breakdown_status(self, what):
		self.set_widget_value('sm_breakdown_status',
	                          self.gui.f_sm_breakdown_status,
	                          [{'sm_breakdown_status': what}])
		self._set_breakdown_status_buttons(reject=what=='reject',
		                                   missing=what=='missing',
		                                   same=what=='same')
		if RELOAD: reload(scratch)
		ids = [e.sourcedata['id'] for e in self.DADDY.GRID.views().getSelected()]
		scratch.save_MULTI_SHITBANG(self.DADDY, 'sm_breakdown_status', ids, what)


	def add_puppet(self, widget):
		'''Insert puppet names when user clicks the tiny *Re, So, Lu* etc buttons'''
		if isinstance(widget, QtGui.QComboBox):
			name = qth.getValue(widget)
			widget.blockSignals(True)
			widget.setCurrentIndex(0)
			widget.blockSignals(False)
		else:
			name = widget.whatsThis()

		self.gui.f_sm_puppet.addTag(name)

	if COPY_SOLAN_DATA_BUTTON:
		def _copy_solan_data(self, *x):
			if RELOAD: reload(scratch)
			scratch.Form_copy_solan_data(self)


	def clearForm(self, *x): # carl only
		for ent in self.DADDY.GRID.views().getSelected():
			ent = ent.sourcedata
			id   = ent['id']
			code = ent['code']
			from qshot.sql.model import Shot
			this = Shot.find_one(Shot.id==id)
			#other = Shot.find(Shot.projectname=='solan2', Shot.code==code)

			for key in this.columns():
				if key in ('sm_match', 'sm_anm_cuts'):
					continue
				if key.startswith('sm_'):
					this[key] = ''
				elif key.startswith('vfx_'):
					this[key] = False

			this.title = ''
			this.time_of_day = ''
			this.location = ''
			this.has_dialogue = None

		Shot.commit()

		self.clear()
		self.DADDY.current_entity = None
		self.DADDY.entity_page.GRID.reload(_caller='copy_solan_data', busyCursor=True)
		self.DADDY.entity_page.GRID.select_rows_by_id([this.id],
			                                          emit_selection_changed=True)
		current_entity = [e for e in self.DADDY.entity_page.GRID.ENTITY_LIST2 \
			              if e['id']==this.id][0]
		self.DADDY.set_entity(current_entity, force=True)
		self.gui.f_title.setFocus()

		self.form._set_breakdown_status_buttons(False, False, False)

PRINT_SET_VALUE = False
def prent2(x, value, widget):
	if PRINT_SET_VALUE:
		print '%s: %s - %s (%s)' % (x, value, widget.objectName(),
	                                str(widget).split('.')[-1].split(' ')[0])
