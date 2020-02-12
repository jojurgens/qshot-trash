# -*- coding: utf-8-*-
"""This is still in use, but it's old shitcode that should be completely rewritten"""

__all__ = ['Details', 'Form', 'prent2']

import os
import datetime as dt
import warnings
from  functools import partial

from qshot.qt import QtCore, QtGui, Qt, QtWebKit
import qshot.qgrid2.constants as qgconst
import qshot.application
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.qt.delayedSignalProxy
import qshot.sm.gui.shotform_widgets as details_widgets
import qshot.gui.tagEditor2 as tagEditor2
import qshot.sm.gui.shotform_moviepanel as shotform_moviepanel
import qshot.sm.gui.shotform_assetboxes as shotform_assetboxes
from qshot.sm.gui.shotform_config import getPageConfig
import qshot.sm.gui.shotform_scratch as scratch
import qshot.entities.shot.page.shot_actions as shat

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

RELOAD = CONFIG.debug['reload_details_scratch']
AUTO_SAVE = True
DETAILS_CONFIG_DEFAULTS = {
    'has_webview': True,
    'has_taskbox': False
}

UI2 = not CONFIG.SOLAN_REDESIGN
UI3 = CONFIG.SOLAN_REDESIGN
NEW_SABEL_UI=('sabeltann', 'qshot_test_project', 'knutsen2', 'reven', 'kutoppen2')

import _shotform_base
class Details(_shotform_base.Details):
	page_type = None
	_scratch = scratch
	_thumbnail_format = '16:9'
	signal_detailsPageLoaded = QtCore.Signal(list) # 3i93jd QuickScrub

	_log = loggers.getLogger(_LOGNAME+'.Details')

	_details_config_overides = {}
	_resized  = QtCore.pyqtSignal()

	def __init__(self, parent, APPX, project, mainPage, standalone=False):
		self._log.debug('')
		self.DICT = self.__dict__
		super(Details, self).__init__(parent) # reload fail
		self.project = project
		self.projectname = project['code']
		self._standalone = standalone

		import qshot.core
		import qshot.gui.pages.entity_page as entity_page
		assert isinstance(APPX, qshot.core.Application)
		assert isinstance(mainPage, entity_page.EntityPage)

		self.mainPage = mainPage

		# Resuse same object as on main page, for getting to all the different
		# panels and grid on both mainpage and this page, and so on. There's a
		# lot of trash code all over the place that attempts to get hold of
		# various panels, grids and widgets, that can all be accessed much more
		# easily by using this class instead
		self.PANELS = mainPage.PANELS

		self.app18 = qshot.core.connect_to_app2(self, APPX, 'Details')
		isinstance(self.app18, qshot.application.QshotApp)

		self.config_page = self.mainPage.config_page
		self.current_entity = None
		self._current_quicktime = None
##		self._webView_current_size = [0,0]
		self.pconfig = getPageConfig(self.projectname)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		self.form = Form(self, self.app18, self.pconfig)

		self.dirty = False
		self.initial_values = {}
		self.setting_initial_values = True

		# Build gui stuff on form. This all should  probably be moved down to form class
		self.gui = self._setupUi()
		self.form.gui = self.gui

		qshot.core.connect_to_app2(self.gui.f_tagstr, self.app18, 'TagEditor2')

		self.setting_initial_values = False
		self.form.main()
##		self._signalProxy_resized = \
##	        qshot.qt.delayedSignalProxy.Signal Proxy(self._resized,
##		                                         delay=0.2,
##		                                         slot=self._delayed_resizeEvent)

##		if qshot.__version__.startswith('2'):
##			self.formGrid.LOADER = self.formGrid # compatibility hack
##			self.mainPageGrid.LOADER = self.mainPageGrid # compatibility hack
		self._load_shot_grid(self.mainPage.ENTITY_LIST2,
		                     self.mainPageGrid.LOADER._current_filters)

		if qshot.DEV:
			usdButton = QtGui.QPushButton('USD')
			usdButton.clicked.connect(lambda *x: showUsd(self, 0, self.gui.verticalLayout_12, usdButton))
			self.gui.verticalLayout_12.insertWidget(0, usdButton)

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
		"""Ugly hack - all ui stuff should be moved to Form"""
		# Note: Details.gui and Form.gui are the same (hacky)

		self._log.debug('Details._setupUi')
		if self.projectname == 'knerten4':
			import qshot.sm.gui.ui.shot_form_knerten4_ui as shot_form_ui
		elif self.projectname in ('knutsen2', 'kutoppen2'):
			import qshot.sm.gui.ui.shot_form_knutstoppen2_ui as shot_form_ui
		elif self.projectname in NEW_SABEL_UI:
			import qshot.sm.gui.ui.shot_form_sabeltann_ui as shot_form_ui
		elif self.projectname in 'kutoppen':
			import qshot.sm.gui.ui.shot_form_kutoppen_ui as shot_form_ui
		elif self.projectname == 'odd':
			import qshot.sm.gui.ui.shot_form_odd2_ui as shot_form_ui
			import qshot.sm.gui.ui.shot_form_odd_ui as shot_form_ui
		else:
			import qshot.sm.gui.ui.shot_form_ui as shot_form_ui

		self.gui = shot_form_ui.Ui_Form()
		self.gui.setupUi(self)
		if self.projectname in NEW_SABEL_UI:
			self.gui.TOP_SHITBANG.hide()
			self.gui.f_location.hide()
			self.gui.f_sm_set.hide()
			self.gui.hideMe.hide()

		# set objectName AFTER loading ui, so we override default from ui file
		self.setObjectName(self.mainPage.objectName()+'/details')

		if hasattr(self.gui, 'cockSucker'):
			self.gui.cockSucker.hide()

		self._setupSplitters()

		# deprecate:
		if hasattr(self.gui, 'quicktimeMenu'):
			self.gui.quicktimeMenu = \
				shotform_moviepanel.QuicktimeSettingsMenu(self, self.mainPage.config_global)
			self.gui.quicktimeSettingsButton.setMenu(self.gui.quicktimeMenu)
			self.gui.quicktimeSettingsButton.setIcon(qicons2.apps.quicktime_grey.getQIcon())

		self.gui.webView.linkToFormHack(self)

##			if QtGui.qt5:
##				# this is just too much trouble - screw it
##				from qshot.gui.widgets import qt5_videowidget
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
			self.gui.thumbSucker23.clicked.connect(lambda *x: self.showWebView())
			self.gui.thumbSucker23.config_page = self.config_page

		self._build_entity_subpage()

		self.gui.f_id.setVisible(False)# qshot.DEV)
		if hasattr(self.gui, 'f_sm_breakdown_status'):
			self.gui.f_sm_breakdown_status.setVisible(qshot.DEV)
		self.gui.f_id.setMinimumWidth(80)
		self.gui.puppet_combo.view().setMinimumWidth(120)

		self.thumbController = shotform_moviepanel.ThumbnailController(self)

		import qshot.gui.misc
		fontMenu = qshot.gui.misc.FontSizeMenu(self)
		fontMenu.signal_setFontSize.connect(lambda x: scratch.setFontSize(self, x))
		self.gui.fontSizeButton.setMenu(fontMenu)

		# hide stupid stuff as indicated in ui file
		# Of course this is incompetent, but I dont have time to refactkr the code so that
		# it checks whether widgets exist or not
		# THIS DOESNT WORK
		for k,widget in self.gui.__dict__.items():
			print k, widget
			if getattr(widget, 'whatsThis', None) == 'HIDE':
				print 'DETAILS HIDE WIDGET', k
				widget.hide()
		if self.projectname=='knerten4':
			self.gui.frame_2_set_prop_camera_puppet_vfx.hide()

		if hasattr(self.gui, 'button_loadShotGroup'):
			self.gui.button_loadShotGroup.setIcon(qicons2.arrow.thin_right_8.getQIcon())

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

		if hasattr(self.gui, 'f_sm_moco'):
			editWidgetPalette(self.gui.f_sm_moco)
		if hasattr(self.gui, 'f_sm_puppet'):
			editWidgetPalette(self.gui.f_sm_puppet)

		for w in self.gui.__dict__.values():
			if isinstance(w, QtGui.QWidget):
				w.wheelEvent = lambda e: self._onChildWheelEvent(e, w)
			if hasattr(w, 'styleSheet') and w.styleSheet()=='background-color: rgb(70, 70, 70);':
				w.setStyleSheet('background-color: rgb(60, 60, 60);')

		import qshot.config._stupid_gui_config
		if qshot.config._stupid_gui_config.SCHEME == 'light':
			for w in self.gui.__dict__.values():
				if isinstance(w, QtGui.QWidget):
					styleSheet = w.styleSheet()
					if 'rgb(70, 70, 70)' in styleSheet:
						w.setStyleSheet(
							styleSheet.replace('rgb(70, 70, 70)', 'rgb(245, 245, 245);'))
					if 'rgb(57, 57, 57);' in styleSheet:
						w.setStyleSheet(
							styleSheet.replace('rgb(57, 57, 57)', 'rgb(250, 250, 250);'))
		else:
			for w in self.gui.__dict__.values():
				if hasattr(w, 'styleSheet'):
					if 'rgb(70, 70, 70)' in w.styleSheet():
						w.setStyleSheet('background-color: rgb(60, 60, 60);')
					if 'rgb(57, 57, 57)' in w.styleSheet():
						w.setStyleSheet('background-color: rgb(50, 50, 50);')

		if self.projectname=='kutoppen':
			self.gui.demoWarningLabel = QtGui.QLabel(self)
			self.gui.demoWarningLabel.setText("This is just a demo. Please don't change anything here")
			self.gui.demoWarningLabel.setStyleSheet('color:yellow')
			self.gui.verticalLayout_23.addWidget(self.gui.demoWarningLabel)

		return self.gui

	def _setupSplitters(self):
		self.gui.TOP_SHITBANG._setup(self, self.gui.previewSplitter)

		if hasattr(self.gui, 'previewSplitter'):
			previewSplitter = self.gui.previewSplitter
			previewSplitter._setWidgetName(self.objectName()+'/previewSplitter')
			if not previewSplitter.hasState():
				# no saved state exists for widget, so assume this is the first
				# time it's shown. Force setting initial size of widget
				if self.projectname=='hakkebakke':
					self.gui.TOP_SHITBANG.setDefaultSize(None,250)
				else:
					self.gui.TOP_SHITBANG.setDefaultSize(None,350)
			applySavedSettings = previewSplitter.applySettings()

		if hasattr(self.gui, 'formSplitter'):
			formSplitter = self.gui.formSplitter
			formSplitter._setWidgetName(self.objectName()+'/splitter2')
			applySavedSettings = formSplitter.applySettings()


	def _build_entity_subpage(self):
		self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'
		try:
			# @import_error_wtf 2019-10-10
			# Importing page class here suddenly started failing, then the problem was (mostly) gone after machine restart!
			import qshot.entities.shot.page.shot_page as page
		except AttributeError:
			qshot.report_exception()
			page = qshot.core.support.get_page_module('shot', self.projectname, 'page', None, None)

		args = dict(
		        project       = self.config_page['project'],
		        parentPage    = self.mainPage,
		        subTab        = True,
		        gridConfig    = {
		            'columnOverrides': {'widthOverride': {'thumbnail': 30},
		                                'privateOverride': ['screenplay', 'movie_date',
		                                                    'task:layout','task:block',
		                                                    'task:anim', 'task:cleanup',
		                                                    'task:comp', 'task:light', 'frames',
		                                                    'version_latest','version_latest']},
		            },
		        objectName2018 = self.config_page['projectname']+'/ShotForm-ShotSubPage-o23b'
	            )

		self.entity_page = page.Page(self, self.app18, **args)
		self.entity_page.PARENT_DETAILS_PAGE = self
		self.entity_page.buildPage()
		self.formGrid = self.entity_page.pageGrid
		self.formGrid.signal_command_view.connect(self._command_delegator)

		self.mainPageGrid = self.mainPage.pageGrid
		self.mainPageGrid.signal_injectedColumn.connect(
		    self._on_parent_grid_injected_column)
		self.mainPageGrid.signal_delayedLoad.connect(
		    self._on_parentGrid_delayedLoad)

		views = self.formGrid.views

		self.formGrid.STEPSTEPSTEP = 'animatic2'

		layout = self.gui.placeholder_shot_tab.parent().layout()
		self.gui.placeholder_shot_tab.hide()

		self.gui.grid_mainLayout = self.formGrid.views.setupLayout(self)
		if UI2:
			layout.addWidget(self.entity_page.toolBar)
			layout.addLayout(self.gui.grid_mainLayout)
		else:
			self.mainPage.sidebar.mainLayout.insertWidget(2, self.formGrid.VIEW)
			self.mainPage.sidebar.mainLayout.setContentsMargins(20,10,0,0)# ltrb
			self.mainPage.sidebar.mainLayout.setSpacing(10)
			self.mainPage.sidebar.accordion_widget.hide()
			self.formGrid.VIEW.header().hide()

		tb = self.entity_page.toolBar
		tb.playback_menu_button.setText('Rv Settings')

		self.formGrid.signal_afterGridSelectionChanged.connect(
	        self._formGridSelectionChanged)

		self.formGrid.signal_command_view.connect(
		    lambda *x: self._receive_command_from_view(*x))

	@property
	def grid(self):
		return self.formGrid

	def __load(): pass

	def disable(self, state=True):
		if state:
			1

	def _formGridSelectionChanged(self, data):
		if data[qgconst.SL_ROWDATA]:
			self.load(data[qgconst.SL_ROWDATA][0])


	def load(self, entity, force=False):
		self._log.debug('DetailsTab.load')
		# 3i93jd QuickScrub
		"""Normally, this method is called through
		       Controller.signal_afterGridSelectionChanged >
		          EntityPage._after_grid_selection_changed_DATA

		But we just disregard whatever entity is passed to here and get it directly
		from the grid. This avoid a major problem with entities being loaded out
		of order when the user is switching selected row in grid very quickly,
		like when using Control + mouse wheel
		"""
		entity = self.formGrid.selectedData()
		if not entity:
			self.clear()
			return
		else:
			entity = entity[0]
##		sg = entity['code'],entity['shotgroup_id']
##		controlKeyDown =  QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier
##		if force:
##			controlKeyDown = False
		if not force:
##			if controlKeyDown:
##				print 'CONTROL KEY IS DOWN; ABORT'
			if self.current_entity and self.current_entity['id'] == entity['id']:
				return
##				# Angel's ShotGroup bug:
##				# Ok, there's definitively a bug here. Seems the controller is emitting
##				# afterSelectionChanged too early, so we can't be sure we get the data
##				# that was just fetched. At least this happens when adding shots to a
##				# shotgroup. This one is probably gonna be real hard to figure out, so
##				# just have a hack for it now
##				if entity['shotgroup_id'] and not self.current_entity['shotgroup_id']:
##					print "Angel's bug ShotGroup bug!"
##				else:
##					return
			if UI2 and not self.gui.widget.isVisible():
				return # breakpoint 2015-09-08

		self.current_entity = entity
		if entity:
			self._log.info('load entity in Shot Form: '+entity['code'])
		else:
			self._log.info('No entity to load in Shot Form')

		if UI2 and hasattr(self.gui, 'thumbSucker23'):
			if entity and entity.get('_thumbnail'):
				self.setThumbnail(entity)
		self.form.loadShotForm([entity])

		if UI2 and hasattr(self.gui, 'gridCombo') and not self._standalone:
			self._log.debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])

		# 3i93jd QuickScrub - shithack
		gridSelectionData = {
		    qgconst.SL_ROWDATA: [entity],
		    qgconst.SL_VIEW: self.formGrid
		}
		self.signal_detailsPageLoaded.emit([gridSelectionData]) # 3i93jd crappy fix for quick scrubbing

	set_entity = load

	def showWebView(self, rows=None):
		return
		if UI2:
			self._log.debug('DetailsTab.showWebView')
			rows = rows or self.initial_values
			self.gui.thumbSucker23.hide()
			self.gui.webView.load(rows)

	def showThumbnail(self):
		self.thumbController.show()

##	def setThumbnail__HACK(self, entity):
####		# goddamn bizarrro bug 2015-09-21
####		if not entity['thumbnail'] and entity['_thumbnail']:
####			try:
####				import qshot.sql.base as base
####				entity['thumbnail'] = qshot.core.extract_thumbnail(entity, sql=True)
####			except:
####				entity = None
##
##		self.setThumbnail(entity, secretArgument=938398383)
##		#self.showThumbnail()

	def setThumbnail(self, entity, secretArgument=None):
		if secretArgument!=938398383:
			secretArgument = 'breakpoint 2016-02-05'
		self.thumbController.setThumbnail(entity)
		if hasattr(self.gui, 'movieWarning'):
			self.gui.movieWarning.setText('')


	def clear(self): # from messy home version. test this!
		self._log.debug('DetailsTab.clear_form')
		if hasattr(self.gui, 'webView'):
			self.gui.webView.setHtml('')
			self._current_quicktime = None
		self.current_entity = None
		self.form.clear()

	def clearGrid(self):
		self.entity_page.clear()

	def reloadPanels(self, reloadGrid=False, caller=''):
		caller += 'Details.reloadPanels >'

		# Clear current_entity, so that when set_entity() is called, it will
		# reload the gui for current entity
		currentEntity = self.current_entity
		self.current_entity = None

		if reloadGrid and currentEntity:
			self.grid.LOADER.reload17(select_rows=[currentEntity['id']])
		elif reloadGrid:
			self.formGrid.reload(caller=caller)

		# Make the grid emit selectionChanged, which will force reloading entity in gui everywhere
		self.controller().viewManager.currentView._emitSelectionChange('afterSelectionChanged',
		                                                               'Details.reloadPanels')


	#---------------------------------------------------------------------------

	def __load_grid(): pass

	# load secondary grid with same as primary grid.
	# this needs major refactor
	def _load_shot_grid(self, currentRows, daddyGrid_currentFilters,
	                    caller='', force=True):
		"""Called from EntityPage._onDataLoaded (when Controller emits
		``signal_dataLoaded``. Copies the data in mainTab's grid and applies it to
		entityForm's grid"""
		self._log.info('LOAD ENTITYFORM\'S GRID')
		main_grid_data = [x['id'] for x in self.mainPageGrid.sourceData()]
		this_grid_data = [x['id'] for x in self.formGrid.sourceData()]
		if not force and main_grid_data == this_grid_data:
			# so, do we need this, yes we do. gotta fix reload though?
			return

		self.gui.thumbSucker23.setSource(None,None,None)
		self.gui.webView.setHtml('')

		sourcedata = self.mainPageGrid.sourceData()
		#self.formGrid.load(sourcedata)
		self.formGrid.LOADER.fillGrid(sourcedata)
		self.formGrid.LOADER._current_filters = daddyGrid_currentFilters
		self.select_rows_like_daddy()
		# scroll to row
##		view = self.formGrid.views().boxView
##		for index in view.getRows(indexes=True):
##			item = index.internalPointer()
##			id = item.get('id')['value']
##			if id == currentRows[0]['id']:
##				#view.selectRows([index], blockSignals=True)
##				view.setCurrentIndex(index)
##				view.visualRect(index).y()
##				#if index not in view.visibleIndexes():
##				#view.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
##				view.setAutoScroll(True)
##				view.scrollTo(index, QtGui.QAbstractItemView.EnsureVisible)


	def select_rows_like_daddy(self):
		selected_in_daddy_grid = self.mainPage.selectedEntities(quiet=True)
		if selected_in_daddy_grid:
			self.formGrid.select_rows_by_id([x['id'] for x in selected_in_daddy_grid])
			self.set_entity(selected_in_daddy_grid[0])
		else:
			#self.formGrid.viewManager.selectRows([0])
			self.formGrid._views.selectRows(0, blockSignals=False)
			try:
				self.set_entity(self.mainPage.ENTITY_LIST2[0], force=True)
			except:
				pass

	def __signals_slots(): pass

	def _on_parent_grid_injected_column(self, colname, data):
		"""Called when Controller.shotlist signal_injectedColumn is emitted"""
		if colname=='thumbnail' and self.current_entity:
			self.setThumbnail(self.current_entity)
		else:
			self.formGrid.inject_column(colname, data)

	def _on_parentGrid_delayedLoad(self, colname, data):
		# Called when Controller.signal_delayedLoad is emitted - for example when
		# shot.assets have been fetched, in which case we'll fill the Puppet, Set
		# and Prop widgets.
		if self.current_entity:
			currentEntityAssets = data.get(self.current_entity['id'], [])
			shotform_assetboxes.loadAssetBoxes(self, currentEntityAssets)


	def __save():pass


	def save(self, widget, value):
		self._log.debug('')
		if self.setting_initial_values:
			return
		if RELOAD: reload(scratch) # ok
		scratch.save(self, widget, widget.objectName().replace('f_',''), value)

##	def _after_save_new(self, entities):
##		e = entities[0]
##		e._set_id() # todo: do this in post insert event
##		result_text = [(u'Saved new item: <b>%s</b>' % e)]
##
##		for k, v in e.extract().items():
##			if k == 'ID':
##				continue
##			if v is None:
##				continue
##			result_text.append('<i>%s</i> = %s' % (k,v))
##		self._sig_show_info_p opup.emit(result_text, 6000)
##		self._sig_detailpage_save_new.emit([e.extract() for e in entities])


	def __gui_misc(): pass

	def _receive_command_from_view(self, what, kwargs):
		if what=='save_multiple':
			if RELOAD: reload(scratch) # ok
			scratch.save_MULTI_SHITBANG(self, **kwargs)
		elif what=='show_qtake':
			self.mainPage.widget.signal_command.emit('show_qtake', kwargs)
		else:
			self

	def controller(self):
		return self.formGrid

	def wheelEvent(self, event):
		return scratch.wheelEvent(self, event)

	def _onChildWheelEvent(self, event, widget):
		#print 'wheelEvent', widget.objectName()
		return scratch.wheelEvent(self, event)

	def _on_hotkey_pressed(self, hotkey):
		return scratch._on_hotkey_pressed(self, hotkey)

	def _command_delegator(self, what, args):
		if what=='save_multiple_sep2014':
			entities = args['entities']
			key = args['key']
			if not all([e[0]==entities[0][0] for e in entities]):
				raise Exception('only one entity type at a time')
			changed_records = self._set_multi_value(entities[0][0],
			                                        [e[1] for e in entities],
			                                        key, args['value'])
			self.reloadPanels(reloadGrid=True, caller='save_multiple_sep2014')

		elif what=='save_multiple':
			if RELOAD: reload(scratch) # ok
			scratch.save_MULTI_SHITBANG(self, **args)
		else:
			#def pass_on_command(what, args):
			#	print 'gloriously hacky'
			# kick all signals upstairs, except qtake, which somehow goes another way
			self.mainPage.widget.signal_command.emit(what, args)

	def _debug_info(self):
		data = {'ERRLOG: dirty': self.dirty,
		        'ERRLOG: projectname': self.projectname,
		        'ERRLOG: step': self.entity_page.step,
		        'ERRLOG: setting_initial_values': self.setting_initial_values}
		#if self.current_entity:
		data['ERRLOG: current_entity'] = (self.current_entity['ID']
		                                  if self.current_entity else None)
		return data

	def _set_multi_value(entity_type, ids, key, value, append=False, separator=''):
		"""
		Sets given value on matching entity/entities. ``ids`` can be a single int,
		in which case only a single record is updated, or a list of entities to update.

		If column type is string and ``append`` is True, given value is added to each record's valueSets given ``value`` on ``column`` on table of ``entity_type`` matching ``id``
		given ``value`` on ``entity_type``'s table *same* value on several records at once.
		If ``append`` adds to string or adds entities etc
		"""
		self._log.info('_set_multi_value: %s(%s).%s = %s' % (entity_type, ids, key, value))
		if entity_type=='Version' and key=='errors':
			key = '_errors' # fuckit

		import qshot.sql.model as model
		cls = model.TABLES[entity_type]
		#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
		records = cls.find(cls.id.in_(ids))
		for rec in records:
			setattr(rec, key, value)
		cls.commit()
		return [r.extract() for r in records]


DetailsTab = Details
DetailsForm = Details # wtf


class _FormBase(object):
	_log = loggers.getLogger(_LOGNAME+'._FormBase')

	def __init__(self, daddy, APPX, pconfig):
		self._log.debug('_FormBase.__init__')
		self.daddy = daddy
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'DetailsForm')
		self.pconfig = pconfig
		self._popup_messages = []
		self._popup_messages_showing = False
		self._saved_popupmessage = None
		self.sm = self.daddy.config_page['project']['technique'] == 'Stop Motion'

	def main(self):
		self._setupUi()
		self._connect_slots()
		self._setupCompleters()
		self._fill_combos()

		for name, widget in self.gui.__dict__.items():
			if hasattr(widget, 'setStatusTip'):
				help = self._getHelpText(name, True)
				widget.setStatusTip(help)


	def __repr__(self):
		rpr = super(_FormBase, self).__repr__()
		try:
			rpr += self.daddy._entityStr()
		except:
			pass
		return rpr

	def widgets(self):
		widgets = dict((name[2:], widget) \
		               for name, widget in self.gui.__dict__.items() \
		               if name.startswith('f_') or name.startswith('rb_'))
		return widgets

	def loadShotForm(self, sourcedata):
		self._log.debug('_FormBase.loadShotForm')
		self._log.debug('set values on %i sourcedata'%len(sourcedata))

		self.set_dirty(False, '_load_form')

		self.app18.gui.hidePopupThing()
		self.daddy.setting_initial_values = True # dont signal set_dirty while setting values

		if not sourcedata:
			self.daddy.clear_form()
			return

		self.daddy.setCursor(Qt.BusyCursor)
		sourcedata = [sourcedata[0]]
		editWidgets = self.widgets()

		for name, widget in editWidgets.items():
			if not isinstance(widget, tagEditor2.TagEditor):
				self.set_widget_value(name, widget, sourcedata)

		shotform_assetboxes.loadAssetBoxes(self, sourcedata[0].get(qshot.RELX+'assets',[]))

		if hasattr(self.gui, 'f_tagstr'):
			#tags = qshot.constants.TAG_SEPARATOR.join(assets_by_type[asstype])
			#widget = getattr(self.gui, 'f_asset_'+asstype)
			#assets = assets_by_type.get(asstype)
			if sourcedata[0]['tagstr']:
				self.gui.f_tagstr.setValue(sourcedata[0]['tagstr'])
				self.gui.f_tagstr._defaultValue = sourcedata[0]['tagstr']
			else:
				self.gui.f_tagstr.clear()
				self.gui.f_tagstr._defaultValue = ''

		if self.app18.preferences2018.playPrefs['quicktime']['auto_load']:
			self.daddy.showWebView(sourcedata)
		else:
			self.daddy.showThumbnail() # always hide webview when loading new entity
		self.daddy.multi_selected = len(sourcedata)>1 # deprecate
		self.daddy.initial_values = sourcedata


	def set_widget_value(self, name, widget, rows):
		if name in ('task_shoot_start','_dialogueYes', '_dialogueNo',
		            '_dialogueUnknown','sm_breakdown_status',
		            'sm_puppet', 'sm_prop_anim', 'location'):
			return
		if rows in ([{}], {}):
			return
		if name not in rows[0]:
			print 'set_widget_value error:', name
			return
		value = rows[0][name]
		multiple_values = False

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
			self._log.debug('set_widget_value %s %s' % (widget.objectName(), value))
		except UnicodeDecodeError:
			self._log.debug('set_widget_value %s %s' % (widget.objectName(), 'UNICODE'))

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
			qth.setValue(widget, value, True)#._QCombo_setMultiValue(widget, False)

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
			self._log.debug('set_widget_value_qtake %s %s' % (widget.objectName(), value))
		except UnicodeDecodeError:
			self._log.debug('set_widget_value_qtake %s %s' % (widget.objectName(), 'UNICODE'))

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
			qth.setValue(widget, value, True)#._QCombo_setMultiValue(widget, False)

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
		self._log.debug('')
		self.check_for_unsaved_changes()
		# 'setting_initial_values' cancels set_dirty() while setting values
		# Make sure you also set this in clear() methods on child classes

		self.daddy.setting_initial_values = True

		fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
                  if name.startswith('f_'))

		for name, widget in fields.items():
			if isinstance(widget, details_widgets.LineEdit):
				widget.setValue('')
			elif isinstance(widget, details_widgets.CompletionTextEdit):
				widget.setValue('')
			elif isinstance(widget, QtGui.QLineEdit):
				qth.setValue2(widget, '')
			elif isinstance(widget, QtGui.QComboBox):
				qth.setValue2(widget, 0)
			elif isinstance(widget, QtGui.QSpinBox):
				qth.setValue2(widget, -1)
			elif isinstance(widget, QtGui.QLabel):
				widget.setText('')
			elif isinstance(widget, (tagEditor2.TagEditor)):
				widget.clear()
		self.set_dirty(False, 'clear')
		self.daddy.setting_initial_values = False

		for name,widget in self.widgets().items():
			if hasattr(widget, 'setDirty'):
				widget.setDirty(False)

	def is_dirty(self, widgets=None):
		self._log.debug('')
		#LOG('')
		if self.daddy.setting_initial_values:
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
		self._log.debug('')
		if self.daddy.setting_initial_values:
			return

		for w in self.widgets():
			if hasattr(w, '_defaultValue'):
				if w._defaultValue != qth.getValue(w):
					return True
			else:
				print 'no default value:',w
		return False


	def set_dirty(self, dirty=None, caller=''):
		#self._log.debug('')
		if dirty is None:
			dirty = self.is_dirty()

		self._log.debug('set_dirty %s caller: %s' % (dirty, caller))
##		if dirty:
##		self.app18.gui.hidePopupThing()


	def check_for_unsaved_changes(self):
		self._log.debug('')
		if not AUTO_SAVE and self.dirty:
			#projectss = ['project','projects'][
			message = ('You have made changes to the previously selected item(s).\n'
				       'Do you want to save them first?')
			#self._log.debug(message)
			reply = QtGui.QMessageBox.question(self.daddy.parent(),
				                    'Unsaved changes', message,
				                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                    QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.Yes:
				self.daddy.save()


	def show_message(self, lines, timeout=1000, force=False):
		if not qshot.DEV:
			return
		# DEPRECATE OR MOVE
		from qshot.qt.gpl.message import PopupMessageWidget
		if self._saved_popupmessage:
			self._saved_popupmessage.hide()
		w = self.gui.widget
		self._saved_popupmessage = PopupMessageWidget(w)
		self._saved_popupmessage.showMessage('<br>'.join(lines), timeout=timeout)
		self._saved_popupmessage.updatePosition(QtCore.QPoint((w.x()+w.width()/2),0))


	def show_help(self, force):
		self._log.debug('')
		from qshot.qt.gpl.message import PopupMessageWidget

		HELP = {}
		if force or self.gui.helpButton.isChecked():
			self._popup_messages_showing = True
			for name, widget in self.gui.__dict__.items():
				help = self._getHelpText(name)
				if help and isinstance(widget, QtGui.QWidget):
					containerWidget = self.gui.widget
					rect = widget.rect()
					x = rect.x() + 5 + self.pconfig.CONFIG.get('offset_x', 0)
					y = rect.y() + 5 + self.pconfig.CONFIG.get('offset_y', 0)
					point = widget.mapToGlobal(QtCore.QPoint(x,y))
					point = containerWidget.mapFromGlobal(point)

					popup = PopupMessageWidget(containerWidget)
					popup.showMessage(help.replace('-','<br>'),
						              timeout=600000, point=point)
					self._popup_messages.append(popup)
		else:
			self._popup_messages_showing = False
			for pop in self._popup_messages:
				pop.hide()


	def _getHelpText(self, name, stripHtml=True):
		config = self.pconfig.CONFIG.get(name, {})
		hotkey = config.get('hotkey')
		help   = config.get('help')
		if self.pconfig.HOTKEYS:
			if hotkey and help:
				help = '<b>%s</b><br>%s' % (hotkey, help)
			elif hotkey:
				help = '<b>%s</b>' %hotkey
		if not help:
			return ''
		if stripHtml:
			import re
			p = re.compile(r'<.*?>')
			return p.sub(' ', help).replace('  ',' ')
		return help



class Form(_FormBase):
	__debug = loggers.getLogger(_LOGNAME+'.Form').debug

	def _setupUi(self):
		# Do this in ui to toggle sides:
		#
		## self.verticalLayout_24.addWidget(self.left_scrollArea)
		## +self.horizontalLayout_8.addWidget(self.mainFrame_left)
		## self.mainFrame_right = QtGui.QWidget(self.scrollAreaWidgetContents_3)

		## # jj
		## self.horizontalLayout_8.addWidget(self.mainFrame_right)
		## self.horizontalLayout_8.addWidget(self.mainFrame_left)

		for thing in ('clear','same','reject','missing'):
			widget = getattr(self.gui, 'breakdown_'+thing, None)
			if widget:
				widget.setVisible(False)

		if hasattr(self.gui, 'f_title'):
			self.gui.f_title.setFocus()
		self.clear()

		def override_wheelEvent(event):
			if event.modifiers() == Qt.ControlModifier:
				return
			QtGui.QScrollArea.wheelEvent(self.gui.left_scrollArea, event)
		if UI2:
			self.gui.left_scrollArea.wheelEvent = override_wheelEvent

		import qshot.config._stupid_gui_config as config_gui
		if config_gui.SCHEME == 'light':
			self.gui.f_code.setStyleSheet('color: rgb(22, 22, 22);')
			if hasattr(self.gui, 'f_title'):
				self.gui.f_title.setStyleSheet('color: rgb(22, 22, 22);')

		if hasattr(self.gui, 'button_cameraAttachment'):
			self.gui.button_cameraAttachment.hide()

		if UI3:
			self.gui.shitScroll.hide()

		if self.sm:
			self.shotGroup = details_widgets.ShotGroupHackParty(self)
			self.gui.button_create_take.clicked[bool].connect(self.create_take)
		else:
			self.shotGroup = None

		if hasattr(self.gui, 'button_edit'):
			self.editMenu = details_widgets.EditMenu(self.daddy)
			self.gui.button_edit.setMenu(self.editMenu)

		if hasattr(self.gui, 'button_shot'):
			self.shotMenu = details_widgets.EditMenu(self.daddy)
			self.gui.button_shot.setMenu(self.editMenu)

		self.gui.f_code.DADDY_PANEL = self.daddy

		# More hacks and then some
		if self.daddy.projectname in NEW_SABEL_UI:
			for name, widget in self.widgets().items():
				if name.startswith('f_vfx'):
					widget.setDisabled(True)

	def _fill_combos(self):
		def fillCombo(name, data):
			if hasattr(self.gui, name):
				widget = getattr(self.gui, name, None)
				#if widget:# and isinstance(widget, QtGui.QComboBox):
				if name in ('f_time_of_day', 'f_sm_mattepaint', 'f_sm_custom_light'):
					widget.fill(data)
				else:
					widget.blockSignals(True)
					widget.clear()
					widget.addItem('')
					for x in data:
						widget.addItem(x)
					widget.blockSignals(False)

		fillCombo('f_location', self.pconfig.SETS)
		fillCombo('f_sm_custom_light', self.pconfig.CUSTOM_LIGHT)
		fillCombo('puppet_combo', self.pconfig.PUPPETS)
		fillCombo('f_time_of_day', self.pconfig.TIME_OF_DAY)
		fillCombo('f_sm_mattepaint', self.pconfig.MATTEPAINT)
##		else:
##			def fillCombo(combo, data):
##				combo.blockSignals(True)
##				combo.clear()
##				combo.addItem('')
##				for x in data:
##					combo.addItem(x)
##				combo.blockSignals(False)
##
##			fillCombo(self.gui.f_location, self.pconfig.SETS)
##			fillCombo(self.gui.puppet_combo, self.pconfig.PUPPETS)
##
##			self.gui.f_time_of_day.fill(self.pconfig.TIME_OF_DAY, firstEmpty=True)
##			self.gui.f_sm_mattepaint.fill(self.pconfig.MATTEPAINT, firstEmpty=True)


	def create_take(self, *x):
		# The take page is child of the Shot > Take subtab page, so it's the same
		# when CreateTake is launched from Details ta, from the Take subtab or when
		# right clicking a shot
		#take_subtab_page = self.daddy.sub_tabs.tabs['Take'].content
		#take_subtab_page.show_create_gui2(self.daddy.current_entity)
		signal = self.daddy.mainPage.widget.signal_command
		signal.emit('show_qtake',
		            {'shot_record': self.daddy.current_entity,
		             'hello': '2303je309',
		             'caller': 'details.Form'})

	def __events(): pass

	def _on_take_edited(self, *x):
		scr.on_take_created(self, *x)


	def _connect_slots(self):
		daddy = self.daddy

		self._connect_help(daddy)
		self._connect_tabbing()
		self._connect_editSignal_to_setDirty(daddy)
		self._connect_copyPasteButtons()
		self._connect_puppet_widgets()

		if self.shotGroup:
			self.gui.button_showShotGroup.clicked.connect(
			    lambda: self.shotGroup.showDialog())

			self.gui.button_loadShotGroup.clicked.connect(
				lambda: self.shotGroup.loadGroupInGrid())


	def _connect_help(self, daddy):
		action = QtGui.QAction(daddy)
		action.setShortcut('F1')
		def show_help(*x):
			self.show_help(not self._popup_messages_showing)
		action.triggered[bool].connect(show_help)
		daddy.addAction(action)
		self.gui.helpButton.clicked.connect(lambda *x: show_help(daddy))


	def _connect_tabbing(self):
		pass
##		for previous, current, next in [
##	        [self.gui.f_title, self.gui.f_sm_passes, self.gui.f_sm_anim],
##	        [self.gui.f_sm_set, self.gui.f_sm_prop_anim, self.gui.f_sm_camera],
##	        [self.gui.f_sm_anim, self.gui.f_sm_notes, self.gui.f_sm_set],
##	        [self.gui.f_time_of_day, self.gui.f_sm_moco, self.gui.f_sm_puppet],
##	        [self.gui.f_sm_moco, self.gui.f_sm_puppet, self.gui.f_sm_rig],
##	        [self.gui.f_sm_puppet, self.gui.f_sm_rig, self.gui.f_sm_vfx]
##	        ]:
##			current.focusPrevious.connect(previous.setFocus)
##			current.focusNext.connect(next.setFocus)


	def _connect_copyPasteButtons(self):
		contr = self.daddy.controller()
		if hasattr(self.gui, 'puppet_copy'):
			self.gui.puppet_copy.clicked.connect(
				lambda *x: shat.copyPasteAssets(self.daddy.PANELS, contr, 'copy_assets'))
			self.gui.puppet_paste.clicked.connect(
				lambda *x: shat.copyPasteAssets(self.daddy.PANELS, contr, 'paste_char'))

		for typ in ('char','prop','set','other','vfx','vehicle','setdress','setprop'):
			if hasattr(self.gui, typ+'_copy'):
				copy, paste = getattr(self.gui, typ+'_copy'), getattr(self.gui, typ+'_paste')
				copy.clicked.connect(
				    lambda *x: shat.copyPasteAssets(self.daddy.PANELS, contr, 'copy_assets'))
				paste.clicked.connect(
				    partial(shat.copyPasteAssets, self.daddy.PANELS, contr, 'paste_'+typ))
				if qshot.DEV:
					copy.setToolTip(copy.toolTip()+'\ncopy_assets/paste_'+typ)

	# obfuscate fails here
	def _connect_editSignal_to_setDirty(self, daddy):
		self._log.debug('Connect edited signals on widgets to self.set_dirty')
		for name, widget in self.widgets().items():
			if 'thumbnail' in name:
				continue

			if self.pconfig.HOTKEYS:
				hotkey = self.pconfig.CONFIG.get(name,
					            self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')

				if hotkey:
					def focusBunny(widget):
						widget.setFocus()
					action = QtGui.QAction(DADDY)
					action.setShortcut(hotkey)
					action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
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

			elif isinstance(widget, (tagEditor2.TagEditor)):
				widget.valueChanged.connect(lambda *x: self._on_widget_lost_focus(*x))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
					            % (name, str(widget)))

		if hasattr(self.gui, 'rb_dialogueUnknown'):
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

	def _setupCompleters(self, refresh=False, which=None,
	                     caller='Details._setupCompleters'):
		if refresh:
			self.pconfig = getPageConfig(self.daddy.projectname, True)
			self.daddy.pconfig = self.pconfig

		pid = self.daddy.project['id']
		self.gui.f_tagstr._entity_type = 'Shot'
		self.gui.f_tagstr._project_id = pid
		if self.daddy.projectname in NEW_SABEL_UI:
			self._setupCompleters_sabeltann(self, refresh, which)
			return
		tags, props, puppets, sets, other = (self.gui.f_tagstr,
		                                     self.gui.f_sm_prop_anim,
		                                     self.gui.f_sm_puppet,
		                                     getattr(self.gui, 'f_sets', None),
		                                     getattr(self.gui, 'f_asset_other', None))

		props.appx = qshot.core.connect_to_app2(props, self.app18, 'DetailsForm/propsCompleter')
		puppets.appx = qshot.core.connect_to_app2(puppets, self.app18, 'DetailsForm/puppetsCompleter')
		if sets is not None:
			sets.appx = qshot.core.connect_to_app2(sets, self.app18, 'DetailsForm/setCompleter')
		if other is not None:
			other.appx = qshot.core.connect_to_app2(other, self.app18, 'DetailsForm/setCompleter')

		if not which or 'tags' in which:
			tags.setCompleterClass(column='tagstr', entity_type='Shot', project_id=pid)

		if not which or 'prop' in which:
			props.setCompleterClass(details_widgets.SmAssetCompleter, 'prop',
			                       pconfig=self.pconfig, instaLoad=True)
		if not which or 'puppet' in which:
			puppets.setCompleterClass(details_widgets.SmAssetCompleter, 'puppet',
			                       pconfig=self.pconfig, instaLoad=False) # instaLoad huh - I dont understand

		if sets is not None and (not which or 'sets' in which):
			sets.setCompleterClass(details_widgets.SmAssetCompleter, 'sets',
			                       pconfig=self.pconfig, instaLoad=True)
		if sets is not None and (not which or 'other' in which):
			other.setCompleterClass(details_widgets.SmAssetCompleter, 'other', pconfig=self.pconfig)

		if sets is not None and (not which or 'other' in which):
			other.setCompleterClass(details_widgets.SmAssetCompleter, 'other', pconfig=self.pconfig)

	def _setupCompleters(self, refresh=False, which=None,
	                     caller='Details._setupCompleters'):
		if refresh:
			self.pconfig = getPageConfig(self.daddy.projectname, True)
			self.daddy.pconfig = self.pconfig

		pid = self.daddy.config_page['project']['id']
		self.gui.f_tagstr._entity_type = 'Shot'
		self.gui.f_tagstr._project_id = pid
		if self.daddy.projectname in NEW_SABEL_UI:
			self._setupCompleters_sabeltann(refresh, which)
		else:
			# older projects
			tags, props, puppets, sets, other = (self.gui.f_tagstr,
			                                     self.gui.f_sm_prop_anim,
			                                     self.gui.f_sm_puppet,
			                                     getattr(self.gui, 'f_sets', None),
			                                     getattr(self.gui, 'f_asset_other', None))
			tags.APP = props.APP = puppets.APP = self.app18
			if not which or 'tags' in which:
				tags.setCompleterClass(tagEditor2.TagCompleter, entity_type='Shot', project_id=pid)

			if not which or 'prop' in which:
				props.setCompleterClass(details_widgets.SmAssetCompleter,
				                        column='prop', pconfig=self.pconfig)

			if not which or 'puppet' in which:
				puppets.setCompleterClass(details_widgets.SmAssetCompleter,
				                          column='puppet', pconfig=self.pconfig)

			if sets is not None and (not which or 'sets' in which):
				sets.setCompleterClass(details_widgets.SmAssetCompleter,
				                       column='sets', pconfig=self.pconfig)

			if sets is not None and (not which or 'other' in which):
				other.setCompleterClass(details_widgets.SmAssetCompleter,
				                        column='other', pconfig=self.pconfig)

##(self, completerClass=None, column=None,
##	                      instaLoad=False, **kwargs):

	def _setupCompleters_sabeltann(self, refresh, which):
		self.gui.f_tagstr.setCompleterClass(tagEditor2.TagCompleter,
		                                    entity_type='Shot',
		                                    project_id=self.daddy.config_page['project']['id'])
		#project_id=self.daddy.config_page['project']['id'],)


		for asstype in ('char','prop','set','setdress', 'setprop','vfx','vehicle'):
			widget = getattr(self.gui, 'f_asset_'+asstype, None)
			if widget is None:
				if asstype=='setprop':
					widget = getattr(self.gui, 'f_asset_setdress')
			if not widget is None:
				widget.setCompleterClass(completerClass = details_widgets.SabelAssetCompleter2018,
										assetType=asstype, assets=self.pconfig.ASSETS)

##			tags, char, prop, vfx, vehicle, sets, setdress = (
##			    self.gui.f_tagstr, self.gui.f_asset_char, self.gui.asset_prop,
##		                                     self.gui.f_sm_prop_anim,
##		                                     self.gui.f_sm_puppet,
##		                                     getattr(self.gui, 'f_sets', None),
##		                                     getattr(self.gui, 'f_asset_other', None))

##			if not which or 'prop' in which:
##				props.setCompleterClass(details_widgets.SmAssetCompleter, 'prop', pconfig=self.pconfig)
##
##			if not which or 'puppet' in which:
##				puppets.setCompleterClass(details_widgets.SmAssetCompleter, 'puppet', pconfig=self.pconfig)
##
##			if sets is not None and (not which or 'sets' in which):
##				sets.setCompleterClass(details_widgets.SmAssetCompleter, 'sets', pconfig=self.pconfig)
##
##			if sets is not None and (not which or 'other' in which):
##				other.setCompleterClass(details_widgets.SmAssetCompleter, 'other', pconfig=self.pconfig)


	def _on_widget_lost_focus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		key = widget.objectName()[2:]
		self._log.debug(key)

		if hasattr(widget, '_defaultValue') \
		   and widget._defaultValue in (None, '') and value in (None,''):
			return

		if not hasattr(widget, '_defaultValue'):
			warnings.warn("widget has no property '_defaultValue'")
			if key == 'sm_prop_anim':# and (widget._defaultValue or value):
				warnings.warn('SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value))
			else:
				self.daddy.save(widget, value)
		else:
			if isinstance(widget._defaultValue, list):
				qshot.RAISE_HELL('widget._defaultValue')
			if widget._defaultValue != value:
				self.daddy.save(widget, value)
			elif key == 'sm_prop_anim' and (widget._defaultValue or value):
				print 'SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value)


	def __load(): pass

	def loadShotForm(self, sourcedata):
		super(Form, self).loadShotForm(sourcedata)
		ent = sourcedata[0]
		if not ent:
			self.clearForm()
			return
		self.gui.f_id.setText(str(ent['id']))
		self._set_framelength_label(sourcedata)

		# dialogue radioButtons
		if hasattr(self.gui, 'rb_dialogueUnknown') and 'has_dialogue' in ent:
			self._set_dialogue_radioButtons(ent['has_dialogue'])

		if self.shotGroup:
			self.shotGroup.setText(sourcedata[0])
		self.daddy.setting_initial_values = None

		# Refresh gui and end busyCursor before loading webView.
		# It feels faster
		self.daddy.setCursor(Qt.ArrowCursor)

		assert self.daddy.mainPage.config_global == self.app18.global_config
		if self.app18.preferences2018.playPrefs['quicktime']['auto_load']:
			self.daddy.showWebView(sourcedata)
		else:
			self.daddy.showThumbnail() # always hide webview when loading new entity

	def clear(self, save=False):
		super(Form, self).clear(save)
		self.gui.thumbSucker23._thumbnail = None
		self.gui.thumbSucker23.repaint()
		self.gui.webView.setHtml('')

	def _set_dialogue_radioButtons(self, dialogue):
		if dialogue is None:
			self.gui.rb_dialogueUnknown.setChecked(True)
		elif dialogue:
			self.gui.rb_dialogueYes.setChecked(True)
		else:
			self.gui.rb_dialogueNo.setChecked(True)

	def _set_framelength_label(self, sourcedata):
		if sourcedata[0].get('cut_duration'):# is not None and ent['cut_out'] is not None:
			self.gui.label_length.show()
			data = qshot.core.compatibility.entity_dict(sourcedata[0])
			self.gui.label_length.setText(
				'{cut_duration} fr/{seconds}'.format(**data))
		else:
			self.gui.label_length.hide()
		self.daddy.setting_initial_values = None


	def _set_breakdown_status_buttons(self, same, reject, missing):
		values = [e.sourcedata['sm_breakdown_status']\
		          for e in self.daddyGrid.views().getSelected()]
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
		if RELOAD: reload(scratch) # ok
		ids = [e.sourcedata['id'] for e in self.daddyGrid.views().getSelected()]
		scratch.save_MULTI_SHITBANG(self.daddy, 'sm_breakdown_status', ids, what)


	def add_puppet(self, widget):
		'''Insert puppet names when user clicks the tiny *Re, So, Lu* etc buttons'''
		if isinstance(widget, QtGui.QComboBox):
			name = qth.getValue(widget)
			widget.blockSignals(True)
			widget.setCurrentIndex(0)
			widget.blockSignals(False)
		else:
			name = widget.whatsThis()
		if hasattr(self.gui, 'f_sm_puppet'):
			self.gui.f_sm_puppet.addTag(name)
		else:
			self.gui.f_asset_char.addTag(name)


	def clearForm(self, *x):
		commit = False
		for ent in self.daddyGrid.views().getSelected():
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
			commit = True

		if commit:
			Shot.commit()

		self.clear()
		self.daddy.current_entity = None
		self.daddy.entity_page.GRID.reload(caller='copy_solan_data', busyCursor=True)
		self.daddy.entity_page.GRID.select_rows_by_id([this.id],
			                                          emit_selection_changed=True)
		current_entity = [e for e in self.daddy.entity_page.GRID.ENTITY_LIST2 \
			              if e['id']==this.id][0]
		self.daddy.set_entity(current_entity, force=True)
		if hasattr(self.gui, 'f_title'):
			self.gui.f_title.setFocus()

		self._set_breakdown_status_buttons(False, False, False)

	def _debug_info(self):
		return self.daddy._debug_info()

def showUsd(parent, insertPosition, parentLayout, button):
	import qshot.gui.usdview
	usdapp = qshot.gui.usdview.init(minimal=True)
	parentLayout.insertWidget(insertPosition, usdapp._mainWindow)
	button.hide()

PRINT_SET_VALUE = False
def prent2(x, value, widget):
	if PRINT_SET_VALUE:
		print '%s: %s - %s (%s)' % (x, value, widget.objectName(),
	                                str(widget).split('.')[-1].split(' ')[0])
