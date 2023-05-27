# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
__all__ = ['Details', 'Form', 'prent2']

import warnings

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.constants as qgconst
import qshot.application
import qshot.icons2 as qicons2
from qshot.entities.project.form import _project_details_base
from qshot.entities.project.form import project_form
from qshot.entities.project.form.ui import project_details_ui

from qshot import loggers

AUTO_SAVE = True

_ENABLE_GRIDCOMBO = False
_ENABLE_WHEEL_NAV = False

SHOTS = 'entities/shot' in __file__.lower().replace('\\', '/')
PROJECTS = 'entities/project' in __file__.lower().replace('\\', '/')
ENTITY_TYPE = 'Shot' if SHOTS else 'Project'
WIDGET_PREFIX = 'f_' if SHOTS else 'w_'

if 0:
	# Navigation helpers...
	# This is where the Form panel is inited from
	import qshot.gui.pages.entity_page_gui as __x
	__x.EntityPage_Gui._buildDetailsTab

	# Some helper methdos here and there
	__x.EntityPage_Gui.detailsTabActive
	__x.EntityPage_Gui._detailsTab
	__x.EntityPage_Gui._detailsPage
	__x.EntityPage_Gui.hasMainTabs()


class DetailsPanelBase(QtGui.QWidget):
	def __init__(self, parent, APPX, project, mainPage, standalone=False):
		self._log.debug('')
		self.DICT = self.__dict__
		super(DetailsPanelBase, self).__init__(parent) # reload fail
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)
		lay.addWidget(QtGui.QPushButton('button'))
		"""
		self.project = project
		self.projectname = project['code']
		self._standalone = standalone

		assert isinstance(APPX, qshot.core.Application)
		assert isinstance(mainPage, entity_page.EntityPage)

		self.mainPage = mainPage

		# Resuse same object as on main page, for getting to all the different
		# panels and grid on both mainpage and this page, and so on. There's a
		# lot of trash code all over the place that attempts to get hold of
		# various panels, grids and widgets, that can all be accessed much more
		# easily by using this class instead
		self.PANELS = mainPage.PANELS

		self.app18 = qshot.core.connect_to_app2(self, APPX, 'MegaFormBase') # type: qshot.core.Application

		self.config_page = self.mainPage.config_page
		self.current_entity = None
		self.pconfig = {}#getPageConfig(self.projectname)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

##		from .shotform import Form
##		self.form = Form(self, self.app18, self.pconfig)

		self.dirty = False
		self.initial_values = {}
		self.setting_initial_values = True

		# Build gui stuff on form. This all should  probably be moved down to form class
		self.gui = self._setupUi()
		self.form.gui = self.gui

		if hasattr(self.gui, 'f_tagstr'):
			qshot.core.connect_to_app2(self.gui.f_tagstr, self.app18, 'TagEditor2')
		self.setting_initial_values = False
		if not NEW_FORM:
			self.form.main()

		# Load the ShotDetail tab's shotlist with the same shots as those that
		# are loaded on the main shot tab
		self._shotFormLoadSameAsMainGrid(parentRows = mainPage.ENTITY_LIST2,
										 parentSelection = mainPage.selectedEntities(),
										 parentFilters = mainPage.pageGrid.LOADER._currentFilters)

"""

class DetailsPanel(DetailsPanelBase):
	page_type = None
	signal_detailsPageLoaded = QtCore.Signal(list) # 3i93jd QuickScrub

	_log = loggers.getLogger(__name__+'.Details')

	_details_config_overides = {}
	_resized  = QtCore.Signal()

	def __init__(self, parent, APPX, project, mainPage, standalone=False):
		self._log.debug('')
		self.DICT = self.__dict__
		super(DetailsPanelBase, self).__init__(parent) # reload fail
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)
		lay.addWidget(QtGui.QPushButton('button'))
		self.gui = self # booo

	def __repr__(self):
		rpr = '<%s ' % self.__class__.__name__
		if self.current_entity:
			try:
				rpr += ' (%s/%s)' % (self.current_entity['projectname'],
				                     self.current_entity['code'])
			except:
				pass
		rpr +=' at %s>' % hex(id(self))
		return rpr

	def __build():pass

	def _setupUi(self):
		"""Ugly hack - all ui stuff should be moved to Form"""
		# Note: Details.gui and Form.gui are the same (hacky)
		self._log.debug('Details._setupUi')
		self.gui = project_details_ui.Ui_FormDriteBolle()
		self.gui.setupUi(self)
		return

##		self.form_ORIGINAL = self.form
		self.form = project_form.VeryNewForm(self, self.app18)#, self.gui)
		#self.form.gui = self.gui

		# form is one ui file, while main DetailsPanel is another one
		# parent the form into widget named formContainer in main ui
		lay = QtGui.QHBoxLayout(self.gui.formContainer)
		self.gui.formContainer.setLayout(lay)
		lay.addWidget(self.form.widget)

		# Compatibility hack to make older uis work
		if not hasattr(self.gui, 'assetTab'):
			self.gui.assetTab = _StupidPlaceholderHack('assetTab')

		for name in ('stupidStuff', 'titleWidget', 'shotList_header',
					 'singleShot', 'multiSelectWarning', 'gridCombo'):
			if hasattr(self.gui, name):
				getattr(self.gui, name).hide()
			else:
				setattr(self.gui, name, _StupidPlaceholderHack(name))

		# set objectName AFTER loading ui, so we override default from ui file
		self.setObjectName(self.mainPage.objectName()+'/details')

		self._build_entity_subpage()

		self.gui.f_id.setVisible(False)
		self.gui.f_id.setMinimumWidth(80)

		for k,widget in self.gui.__dict__.items():
			if getattr(widget, 'whatsThis', None) == 'HIDE':
				widget.hide()

		if hasattr(self.gui, 'button_loadShotGroup'):
			self.gui.button_loadShotGroup.setIcon(qicons2.arrow.thin_right_8.getQIcon())

		for w in self.gui.__dict__.values():
			if _ENABLE_WHEEL_NAV and isinstance(w, QtGui.QWidget):
				w.wheelEvent = lambda e: self._onChildWheelEvent(e, w)

		self._setStyle()
		return self.gui

	def _build_entity_subpage(self): # used
		self._WIDGETNAMEX = 'sdjksjdkjskjdksjjdskdjksj'
		if SHOTS:
			import qshot.entities.shot.page.shot_page as page
		else:
			import qshot.entities.project.page.project_page as page

		args = dict(
		        project       = self.config_page['project'],
		        parentPage    = self.mainPage,
		        subTab        = True,
		        gridConfig    = {
		            'columnOverrides': {'widthOverride': {'thumbnail': 30}},
		            },
		        objectName2018 = (self.config_page['projectname']+'/ShotForm-ShotSubPage-o23b'
		                          if SHOTS else 'ProjectMegaForm')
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

		self.formGrid.STEPSTEPSTEP = 'animatic2'
		if PROJECTS:
			self.formGrid.viewManager._vm_setLayout('cardView')

		layout = self.gui.placeholder_shot_tab.parent().layout()
		self.gui.placeholder_shot_tab.hide()

		self.gui.grid_mainLayout = self.formGrid.viewManager.setupLayout(self)
		layout.addWidget(self.entity_page.toolBar)
		layout.addLayout(self.gui.grid_mainLayout)

		tb = self.entity_page.toolBar
		if SHOTS:
			tb.playback_menu_button.setText('Rv Settings')

		self.formGrid.signal_afterGridSelectionChanged.connect(
	        self._formGridSelectionChanged)

		self.formGrid.signal_command_view.connect(
		    lambda *x: self._receive_command_from_view(*x))

	@property
	def grid(self): # in use
		return self.formGrid

	def __load(): pass

	def _formGridSelectionChanged(self, data): # in use
		self.gui.multiSelectWarning.setVisible(len(data['selectedRowsData'])>1)
		if data[qgconst.SL_ROWDATA]: # da fokk
			self._loadShotPanel(data[qgconst.SL_ROWDATA][0])
		else:
			self._loadShotPanel(None)

	def _loadShotPanel(self, entity, force=False): # in use
		self._log.debug('DetailsTab._loadShotPanel')
		# 3i93jd QuickScrub
		"""Normally, this method is called through
		       Controller.signal_afterGridSelectionChanged >
		          EntityPage._after_grid_selection_changed_DATA

		But we just disregard whatever entity is passed to here and get it directly
		from the grid. This avoid a major problem with entities being loaded out
		of order when the user is switching selected row in grid very quickly,
		like when using Control + mouse wheel
		"""
		pass
		"""entity = self.formGrid.selectedData()
		if not entity:
			self._clearShotPanel()
			return
		else:
			entity = entity[0]

		if not force:
			if self.current_entity and self.current_entity['id'] == entity['id']:
				return

		self.current_entity = entity
		if entity:
			self._log.info('load entity in Shot Form: '+entity['code'])
		else:
			self._log.info('No entity to load in Shot Form')

		if _project_details_base.NEW_FORM:
			self.form.loadForm([entity])
		else:
			self.form._loadShotForm([entity])

		if _ENABLE_GRIDCOMBO and hasattr(self.gui, 'gridCombo') and not self._standalone:
			self._log.debug('set gridCombo')
			self.gui.gridCombo.setValue(entity['code'])

		# 3i93jd QuickScrub - shithack
		gridSelectionData = {
		    qgconst.SL_ROWDATA: [entity],
		    qgconst.SL_VIEW: self.formGrid
		}
		self.signal_detailsPageLoaded.emit([gridSelectionData]) # 3i93jd crappy fix for quick scrubbing
		"""
	def load(self, *args, **kwargs):
		self._loadShotPanel(*args, **kwargs)

	def _clearShotPanel(self): # in use
		self._log.debug('DetailsTab.clear_form')
		self.current_entity = None
		self.form.clearForm()
	clear = _clearShotPanel

	def clearGrid(self):
		self.entity_page._clearPage()

	def reloadPanels(self, reloadGrid=False, caller=''):
		caller += 'Details.reloadPanels >'

		# Clear current_entity, so that when load() is called, it will
		# reload the gui for current entity
		self.current_entity = None

		currentSelection = [x['id'] for x in self.formGrid.selectedData()]
		if reloadGrid and currentSelection:
			self.formGrid.LOADER.reload17(select_rows=currentSelection)
		elif reloadGrid:
			self.formGrid.LOADER.reload17(caller=caller)

		# Make the grid emit selectionChanged, which will force reloading entity in gui everywhere
		self.controller().viewManager.currentView._emitSelectionChange('afterSelectionChanged',
		                                                               'Details.reloadPanels')

	#---------------------------------------------------------------------------

	def __load_grid(): pass

	# @2022_shotdetails_assetsave_fail
	# 2022: renamed from `_load_shot_grid`
	def _shotFormLoadSameAsMainGrid(self, parentRows, parentSelection,
	                                parentFilters=-1,
	                                caller='', force=True):
		"""Called from Details.__init__() and EntityPage.finishedLoadingGrid() (when Controller emits
		``signal_dataLoaded``. Copies the data in mainTab's grid and applies it to
		entityForm's grid"""

		self._log.info('LOAD ENTITYFORM\'S GRID')

		if  sorted([x['id'] for x in self.mainPageGrid.sourceData()]) \
		    != sorted([x['id'] for x in parentRows]):
			qshot.RAISE_HELL(';sojxdi')
			qshot.report_message('babababa1', payload_data=locals().copy())
		if parentFilters==-1:
			qshot.RAISE_HELL('daddyGrid_currentFilters')
			qshot.report_message('babababa2', payload_data=locals().copy())

		main_grid_data = [x['id'] for x in self.mainPageGrid.sourceData()]
		this_grid_data = [x['id'] for x in self.formGrid.sourceData()]

		if not force and main_grid_data == this_grid_data:
			# so, do we need this, yes we do. gotta fix reload though?
			return

		sourcedata = self.mainPageGrid.sourceData()
		if sourcedata != parentRows:
			qshot.RAISE_HELL('sourcedata != parentRows')
			qshot.report_message('babababa3', payload_data=locals().copy())
		self.formGrid.LOADER.fillGrid(sourcedata)
		self.formGrid.LOADER._setCurrentFilters(parentFilters,
		                                        caller='ShotForm.load_shot_grid')
		self._shotFormSelectRows(parentSelection)

	# @2022_shotdetails_assetsave_fail
	# 2022: renamed from select_rows_like_daddy
	def _shotFormSelectRows(self, parentSelection): # in use
		selected_in_daddy_grid = self.mainPage._pageSelectedEntities()
		if parentSelection != selected_in_daddy_grid:
			qshot.RAISE_HELL('oh daddy')
			qshot.report_message('babababa4', payload_data=locals().copy())
		if selected_in_daddy_grid:
			self.formGrid._slectRowsById([x['id'] for x in selected_in_daddy_grid], emitSelectionChanged=False)
			self._loadShotPanel(selected_in_daddy_grid[0])
		else:
			self.formGrid.viewManager.selectRows(0, blockSignals=False)
			try:
				self._loadShotPanel(self.mainPage.ENTITY_LIST2[0], force=True)
			except:
				pass

	def __signals_slots(): pass

	def _on_parent_grid_injected_column(self, colname, data):
		"""Called when Controller.shotlist signal_injectedColumn is emitted"""
		qshot.RAISE_HELL('hello there')
		self.formGrid.inject_column(colname, data)

	def _on_parentGrid_delayedLoad(self, colname, data):
		# This method is probably really old and is just failing because there
		# is no function named shotform_assetboxes.loadAssetBoxes(). Will be removed
		### Called when Controller.signal_delayedLoad is emitted - for example when
		### shot.assets have been fetched, in which case we'll fill the Puppet, Set
		### and Prop widgets.
		##if self.current_entity:
		##	currentEntityAssets = data.get(self.current_entity['id'], [])
		##	shotform_assetboxes.loadAssetBoxes(self, currentEntityAssets)
		pass

	def __save():pass

	def copyPasteClear(self, operation, args=None):
		qshot.RAISE_HELL('not implemented')
		shotform_save.copyPasteClear(self, operation, args)

	def saveAssets(self, widget, assetType, value):
		qshot.RAISE_HELL('not implemented')
		shotform_save.save_assets_scratch(self, widget, assetType, value)

	def save(self, widget, value):
		qshot.RAISE_HELL('not implemented')
		self._log.debug('')
		if self.setting_initial_values:
			return
		shotform_save.save(self, widget, widget.objectName().replace(WIDGET_PREFIX,''), value)


	def __gui_misc(): pass

	def _receive_command_from_view(self, what, kwargs):
		qshot.RAISE_HELL('not implemented')
		if what=='save_multiple':
			shotform_save.save_MULTI_SHITBANG(self, **kwargs)
		elif what=='show_qtake':
			self.mainPage.widget.signal_command.emit('show_qtake', kwargs)
		else:
			qshot.deprecation_warning('_receive_command_from_view')

	def controller(self):
		qshot.RAISE_HELL('not implemented')
		return self.formGrid

	if _ENABLE_WHEEL_NAV:
		def wheelEvent(self, event):
			return shotform_save.wheelEvent(self, event)

		def _onChildWheelEvent(self, event, widget):
			return shotform_save.wheelEvent(self, event)

	def _on_hotkey_pressed(self, hotkey):
		qshot.RAISE_HELL('not implemented')
		return shotform_save._on_hotkey_pressed(self, hotkey)

	def _command_delegator(self, what, args):
		qshot.RAISE_HELL('not implemented')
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
			shotform_save.save_MULTI_SHITBANG(self, **args)
		else:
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

	def _set_multi_value(self, entity_type, ids, key, value, append=False, separator=''):
		"""
		Sets given value on matching entity/entities. ``ids`` can be a single int,
		in which case only a single record is updated, or a list of entities to update.

		If column type is string and ``append`` is True, given value is added to each record's valueSets given ``value`` on ``column`` on table of ``entity_type`` matching ``id``
		given ``value`` on ``entity_type``'s table *same* value on several records at once.
		If ``append`` adds to string or adds entities etc
		"""
		qshot.RAISE_HELL('not implemented')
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

	def _setStyle(self): # in use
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

		if qshot._GUI_STYLE == 'light':
			self.gui.f_code.setStyleSheet('color: rgb(22, 22, 22);')
			if hasattr(self.gui, 'f_title'):
				self.gui.f_title.setStyleSheet('color: rgb(22, 22, 22);')
			# This no workie:
			for w in self.gui.__dict__.values():
				if isinstance(w, QtGui.QWidget):
					styleSheet = w.styleSheet()
					change = False
					for light, dark in (('rgb(50, 50, 50)', 'rgb(245, 245, 245)'),
										('rgb(60, 60, 60)', 'rgb(250, 250, 250)')):
						if dark in styleSheet:
							styleSheet = styleSheet.replace(dark, light)
							change = True
					if change:
						w.setStyleSheet(styleSheet)


class _StupidPlaceholderHack(object):
	def __init__(self, name):
		self.name = name
	def __getattr__(self, attr):
		return self.fake_method
	def fake_method(self, *args, **kwarg):
		pass

PRINT_SET_VALUE = False
def prent2(x, value, widget):
	if PRINT_SET_VALUE:
		print('%s: %s - %s (%s)' % (x, value, widget.objectName(),
	                                str(widget).split('.')[-1].split(' ')[0]))
