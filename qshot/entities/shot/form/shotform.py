# -*- coding: utf-8-*-
__all__ = ['Details', 'Form', 'prent2']

import warnings

import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid2.constants as qgconst
import qshot.application
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.config._stupid_gui_config
import qshot.qt.delayedSignalProxy
import qshot.entities.shot.form.shotform_widgets as details_widgets
import qshot.gui.misc
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.misc
from qshot.entities.shot.form.config import getPageConfig
import qshot.entities.shot.form.shotform_scratch as scratch
import qshot.gui.misc
import qshot.config._stupid_gui_config
import shotform_assetboxes
import _shotform_base

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)

RELOAD = CONFIG.debug['reload_details_scratch']
AUTO_SAVE = True

_ENABLE_GRIDCOMBO = False
_ENABLE_WHEEL_NAV = False

if 0:
	# Navigation helpers...
	# This is where the Form panel is inited from
	import qshot.gui.pages.entity_page_gui as __x
	__x.EntityPage_Gui._buildDetailsTab
	# if
	qshot.config.projects.has_shotform

	# Some helper methdos here and there
	__x.EntityPage_Gui.detailsTabActive
	__x.EntityPage_Gui._detailsTab
	__x.EntityPage_Gui._detailsPage

	__x.EntityPage_Gui.hasMainTabs()

class Details(_shotform_base.Details):
	page_type = None
	signal_detailsPageLoaded = QtCore.Signal(list) # 3i93jd QuickScrub

	_log = loggers.getLogger(_LOGNAME+'.Details')

	_details_config_overides = {}
	_resized  = QtCore.pyqtSignal()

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
		import qshot.entities.shot.form.ui.shot_form_kardemommeby_ui as shot_form_ui

		self.gui = shot_form_ui.Ui_Form()
		self.gui.setupUi(self)

		for name in ('stupidStuff', 'titleWidget', 'shotList_header', 'gridCombo',
					 'singleShot', 'multiSelectWarning'):
			getattr(self.gui, name).hide()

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
			if hasattr(w, 'styleSheet') and w.styleSheet()=='background-color: rgb(70, 70, 70);':
				w.setStyleSheet('background-color: rgb(220, 60, 60);')

		self._setStyle()
		return self.gui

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

		self.formGrid.STEPSTEPSTEP = 'animatic2'

		layout = self.gui.placeholder_shot_tab.parent().layout()
		self.gui.placeholder_shot_tab.hide()

		self.gui.grid_mainLayout = self.formGrid.views.setupLayout(self)
		layout.addWidget(self.entity_page.toolBar)
		layout.addLayout(self.gui.grid_mainLayout)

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

	def _formGridSelectionChanged(self, data):
		self.gui.multiSelectWarning.setVisible(len(data['selectedRowsData'])>1)
		if data[qgconst.SL_ROWDATA]: # da fokk
			self._loadShotPanel(data[qgconst.SL_ROWDATA][0])
		else:
			self._loadShotPanel(None)

	def _loadShotPanel(self, entity, force=False):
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
		entity = self.formGrid.selectedData()
		if not entity:
			self._clearShotPanel()
			return
		else:
			entity = entity[0]

		if not force:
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

		self.current_entity = entity
		if entity:
			self._log.info('load entity in Shot Form: '+entity['code'])
		else:
			self._log.info('No entity to load in Shot Form')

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

	def load(self, *args, **kwargs):
		self._loadShotPanel(*args, **kwargs)

	def _clearShotPanel(self): # from messy home version. test this!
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

		sourcedata = self.mainPageGrid.sourceData()
		self.formGrid.LOADER.fillGrid(sourcedata)
		self.formGrid.LOADER._setCurrentFilters(daddyGrid_currentFilters, caller='ShotForm.load_shot_grid')
		self.select_rows_like_daddy()

	def select_rows_like_daddy(self):
		selected_in_daddy_grid = self.mainPage._pageSelectedEntities()
		if selected_in_daddy_grid:
			self.formGrid._slectRowsById([x['id'] for x in selected_in_daddy_grid], emitSelectionChanged=False)
			self._loadShotPanel(selected_in_daddy_grid[0])
		else:
			#self.formGrid.viewManager.selectRows([0])
			self.formGrid.viewManager.selectRows(0, blockSignals=False)
			try:
				self._loadShotPanel(self.mainPage.ENTITY_LIST2[0], force=True)
			except:
				pass

	def __signals_slots(): pass

	def _on_parent_grid_injected_column(self, colname, data):
		"""Called when Controller.shotlist signal_injectedColumn is emitted"""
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
		reload(scratch)
		scratch.copyPasteClear(self, operation, args)

	def saveAssets(self, widget, assetType, value):
		scratch.save_assets_scratch(self, widget, assetType, value)

	def save(self, widget, value):
		self._log.debug('')
		if self.setting_initial_values:
			return
		if RELOAD: reload(scratch) # ok
		scratch.save(self, widget, widget.objectName().replace('f_',''), value)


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

	if _ENABLE_WHEEL_NAV:
		def wheelEvent(self, event):
			return scratch.wheelEvent(self, event)

		def _onChildWheelEvent(self, event, widget):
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

	def _set_multi_value(self, entity_type, ids, key, value, append=False, separator=''):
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

	def _setStyle(self):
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


DetailsTab = Details


class _FormBase(object):
	_log = loggers.getLogger(_LOGNAME+'._FormBase')

	def __init__(self, daddy, APPX, pconfig):
		self._log.debug('_FormBase.__init__')
		self.daddy = daddy
		isinstance(self.daddy, Details)
		self.app18 = qshot.core.connect_to_app2(self, APPX, 'DetailsForm')
		self.pconfig = pconfig
		self._popup_messages = []
		self._popup_messages_showing = False
		self._saved_popupmessage = None
		self.sm = self.daddy.config_page['project']['technique'] == 'Stop Motion'
		self.gui = None

	def main(self):
		self._setupUi()
		self._connect_slots()
		self._setupCompleters()
		self._setupCombos()
		self.gui.assetTab._setupAssetBox(self)
		self.__repr__()

		for name, widget in self.gui.__dict__.items():
			if hasattr(widget, 'setStatusTip'):
				help = self._getHelpText(name, True)
				widget.setStatusTip(help)

	def __repr__(self):
		rpr = super(_FormBase, self).__repr__()
		proj_ent = self.daddy.__repr__().split('(')[-1]
		return '%s (%s' % (rpr, proj_ent)

	def widgets(self):
		widgets = dict((name[2:], widget) \
		               for name, widget in self.gui.__dict__.items() \
		               if name.startswith('f_') or name.startswith('rb_'))
		return widgets

	def _loadShotForm(self, sourcedata): # parent
		assert isinstance(sourcedata, list)
		self._log.debug('_FormBase._loadShotForm')
		self._log.debug('set values on %i sourcedata'%len(sourcedata))

		if len(sourcedata)>1:
			self._setMultiSelectMode()
			return
		else:
			self._setSingleSelectMode()

		self.set_dirty(False, '_load_form')

		self.app18.gui.hidePopupThing()
		self.daddy.setting_initial_values = True # dont signal set_dirty while setting values

		if not sourcedata:
			qshot.RAISE_HELL('Shouldnt have made it here')
			self.daddy.clear_form()
			return

		self.daddy.setCursor(Qt.BusyCursor)
		sourcedata = [sourcedata[0]]
		editWidgets = self.widgets()

		for name, widget in editWidgets.items():
			if not isinstance(widget, tagEditor.TagEditor):
				self.set_widget_value(name, widget, sourcedata)

		__firstSelectedEntity = qshot._entity_hash(sourcedata[0]) # debug
		firstShotAssets = sourcedata[0].get(qshot.RELX+'assets',[])
		self.gui.assetTab.setAssets(firstShotAssets)

		if hasattr(self.gui, 'f_tagstr'):
			if sourcedata[0]['tagstr']:
				self.gui.f_tagstr.setValue(sourcedata[0]['tagstr'])
				self.gui.f_tagstr._defaultValue = sourcedata[0]['tagstr']
			else:
				self.gui.f_tagstr.clear()
				self.gui.f_tagstr._defaultValue = ''

		self.daddy.multi_selected = len(sourcedata)>1 # deprecate
		self.daddy.initial_values = sourcedata
		self._loadShotForm2(sourcedata)

	def _loadShotForm2(self, sourcedata): # child
		#assert isinstance(sourcedata, list)
		#_FormBase._loadShotForm(self, sourcedata) # super
		#if len(sourcedata)>1:
		#	return

		ent = sourcedata[0]
		if not ent:
			qshot.RAISE_HELL('Shouldnt have made it here')
			self._clearEntityData_NOT_USED()
			return
		self.setEnabled(True)

		self.gui.f_id.setText(str(ent['id']))
		self._set_framelength_label(sourcedata)

		if self.shotGroup:
			self.shotGroup.setText(sourcedata[0])
		self.daddy.setting_initial_values = None
		self.daddy.setCursor(Qt.ArrowCursor)

	def _setMultiSelectMode(self):
		# shot1: billy, bobby
		# shot2: billy
		# shot3: billy, benny
		# muti select: billy, bobby*, benny*

		self.gui.multiSelectWarning.setText('Multiple Shots\nSelected')
		self.gui.singleShot.setChecked(False)
		self.clearForm(disableGui=False)

	def _setSingleSelectMode(self):
		self.gui.multiSelectWarning.setText('')
		self.gui.singleShot.setChecked(True)

	def set_widget_value(self, name, widget, rows):
		if name in ('task_shoot_start', 'sm_breakdown_status',
		            'sm_puppet', 'sm_prop_anim', 'location'):
			return
		if rows in ([{}], {}):
			return
		if name not in rows[0]:
			print 'set_widget_value error:', name
			return
		value = rows[0][name]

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
			self._log.nag('set_widget_value %s %s' % (widget.objectName(), value))
		except UnicodeDecodeError:
			self._log.nag('set_widget_value %s %s' % (widget.objectName(), 'UNICODE'))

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

	def clearForm(self, save=False, disableGui=True):
		self._log.debug('')
		self.check_for_unsaved_changes()
		# 'setting_initial_values' cancels set_dirty() while setting values
		# Make sure you also set this in clear() methods on child classes

		self.daddy.setting_initial_values = True
		self.gui.assetTab._clearAssetTab()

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
			elif isinstance(widget, tagEditor.TagEditor):
				widget.clear()
		self.set_dirty(False, 'clear')
		self.daddy.setting_initial_values = False

		for name,widget in self.widgets().items():
			if hasattr(widget, 'setDirty'):
				widget.setDirty(False)

		if disableGui:
			self.setEnabled(False)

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
		for thing in ('clear','same','reject','missing'):
			widget = getattr(self.gui, 'breakdown_'+thing, None)
			if widget:
				qshot.RAISE_HELL('old widget')
				widget.setVisible(False)

		if hasattr(self.gui, 'f_title'):
			self.gui.f_title.setFocus()
		if hasattr(self.gui, 'button_loadShotGroup'):
			self.gui.button_loadShotGroup.hide()
		self.gui.multiSelectWarning.setText('')
		self.clearForm()

		if _ENABLE_WHEEL_NAV:
			def override_wheelEvent(event):
				if event.modifiers() == Qt.ControlModifier:
					return
				QtGui.QScrollArea.wheelEvent(self.gui.left_scrollArea, event)
				self.gui.left_scrollArea.wheelEvent = override_wheelEvent

		if self.sm:# and hasattr(self, 'shot_group'):
			self.shotGroup = details_widgets.ShotGroupHackParty(self)
			self.gui.button_create_take.clicked[bool].connect(self.create_take)
		else:
			self.shotGroup = None

		self.editMenus = {}
		for k in ('all', 'paste', 'clear'):
			editButton = getattr(self.gui, 'editButton_'+ k, None)
			if editButton:
				self.editMenus[k] = details_widgets.EditMenu(self.daddy, k)
				editButton.setMenu(self.editMenus[k])

		if hasattr(self.gui, 'button_shot'):
			qshot.RAISE_HELL('button_shot')
			self.shotMenu = details_widgets.EditMenu(self.daddy)
			self.gui.button_shot.setMenu(self.editMenu)

		if hasattr(self.gui, 'optionsButton'):
			menu = DebugMenu(self.gui.optionsButton, self)
			self.gui.optionsButton.setMenu(menu)

	def _setupCombos(self):
		def fillCombo(name, data):
			if hasattr(self.gui, name):
				widget = getattr(self.gui, name, None)
				if name in ('f_time_of_day', 'f_sm_mattepaint', 'f_sm_custom_light'):
					widget.fill(data)
				else:
					widget.blockSignals(True)
					widget.clear()
					widget.addItem('')
					for x in data:
						widget.addItem(x)
					widget.blockSignals(False)

		fillCombo('f_time_of_day', self.pconfig.TIME_OF_DAY)
		fillCombo('f_sm_mattepaint', self.pconfig.MATTEPAINT)

		isinstance(self.gui.assetTab, shotform_assetboxes.AssetTab)

	def _setupAssetBoxes(self):
		boxes = dict((w.whatsThis(), w)
					 for w in self.gui.__dict__.values()
					 if isinstance(w, shotform_assetboxes.AssetBox))
		assets_by_type = {}
		for ass in self.pconfig.get_assets(self.daddy.projectname):
			k = ass['type'].lower()
			if not k.lower().startswith('z') and 'test' not in k.lower():
				assets_by_type.setdefault(k, [])
				assets_by_type[k].append(ass)

		for typ, box in boxes.items():
			if not box._inited:
				assets = assets_by_type.get(typ, [])
				box._setupAssetBox(assets)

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

		self._connect_help()
		self._connect_editSignal_to_setDirty()

		if self.shotGroup:
			self.gui.button_showShotGroup.clicked.connect(
			    lambda: self.shotGroup.showDialog())

			self.gui.button_loadShotGroup.clicked.connect(
				lambda: self.shotGroup.loadGroupInGrid())

		self.gui.assetTab.assetBoxChanged.connect(lambda *x: self.daddy.saveAssets(*x))
		self.gui.assetTab.copyPasteClear.connect(lambda *x: self.daddy.copyPasteClear(*x))

		for menu in self.editMenus.values():
			menu._copyPasteClear.connect(lambda x: self.daddy.copyPasteClear(x))
		if hasattr(self.gui, 'editButton_copy'):
			import shotform_actions as ac
			self.gui.editButton_copy.clicked.connect(
				lambda *x: self.daddy.copyPasteClear(ac.COPY_SHOTDATA))

	def _connect_help(self):
		action = QtGui.QAction(self.daddy)
		action.setShortcut('F1')
		def show_help(*x):
			self.show_help(not self._popup_messages_showing)
		action.triggered[bool].connect(show_help)
		self.daddy.addAction(action)
		self.gui.helpButton.clicked.connect(lambda *x: show_help(self.daddy))

	def _connect_editSignal_to_setDirty(self):
		self._log.debug('Connect edited signals on widgets to self.set_dirty')
		DADDY = self.daddy
		for name, widget in self.widgets().items():
			if 'thumbnail' in name:
				continue

			if self.pconfig.HOTKEYS:
				hotkey = self.pconfig.CONFIG.get(name,
					            self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')

				if hotkey:
					def focusBunny(widget):
						widget.setFocus()
					action = QtGui.QAction(self.daddy)
					action.setShortcut(hotkey)
					action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
					self.daddy.addAction(action)

			if isinstance(widget, details_widgets.ComboBox):
				# The ComboBox custom widgets emits signals for changes to lineEdit as well.
				# Use this for all editable combos
				# do we need editFinished or does it emit currentIndexChanged
				widget.valueChanged.connect(
					lambda combo, value, key=name: scratch.save(self.daddy, combo, key, value))

			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged[str].connect(
					lambda value, n=name, w=widget: scratch.save(self.daddy, w, n, value))

			elif isinstance(widget, (details_widgets.CompletionTextEdit,
				                     details_widgets.LineEdit)):
				widget.valueChanged.connect(lambda w=widget: self.set_dirty(True, w))
				widget.looseFocus.connect(lambda widget, value: self._widgetLostFocus(widget, value))

			elif isinstance(widget, (QtGui.QCheckBox)):
				widget.toggled[bool].connect(lambda x, w=widget: self.daddy.save(w, x))

			elif isinstance(widget, tagEditor.TagEditor):
				widget.tagStringChanged.connect(
				    lambda value, widget=widget: self._widgetLostFocus(widget, value))

			else:
				print TypeError("98981 - unsupported widget type: '%s' (%s)" \
					            % (name, str(widget)))

	def _setupCompleters(self, refresh=False, which=None,
	                     caller='Details._setupCompleters'):
		if refresh:
			self.pconfig = getPageConfig(self.daddy.projectname, True)
			self.daddy.pconfig = self.pconfig

		pid = self.daddy.project['id']# self.daddy.config_page['project']['id']
		self.gui.f_tagstr._entity_type = 'Shot'
		self.gui.f_tagstr._project_id = pid

		self.gui.f_tagstr.setCompleterClass(tagEditor.TagCompleter,
		                                    entity_type='Shot',
		                                    project_id=pid)

	def _widgetLostFocus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		assert isinstance(widget, QtGui.QWidget), TypeError('widget')
		assert not isinstance(value, QtGui.QWidget), TypeError('value')
		key = widget.objectName()[2:]
		self._log.debug(key)

		if hasattr(widget, '_defaultValue') \
		   and widget._defaultValue in (None, '') and value in (None,''):
			return

		if not hasattr(widget, '_defaultValue'):
			warnings.warn("widget has no property '_defaultValue'")
			if key == 'sm_prop_anim':# and (widget._defaultValue or value):
				qshot.RAISE_HELL('SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value))
			else:
				self.daddy.save(widget, value)
		else:
			if isinstance(widget._defaultValue, list):
				qshot.RAISE_HELL('widget._defaultValue')
			if widget._defaultValue != value:
				self.daddy.save(widget, value)
			elif key == 'sm_prop_anim' and (widget._defaultValue or value):
				qshot.RAISE_HELL('SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value))

	def __load(): pass

	def _set_framelength_label(self, sourcedata):
		if sourcedata[0].get('cut_duration'):# is not None and ent['cut_out'] is not None:
			self.gui.label_length.show()
			data = qshot.core.compatibility.entity_dict(sourcedata[0])
			self.gui.label_length.setText(
				'{cut_duration} fr/{seconds}'.format(**data))
		else:
			self.gui.label_length.hide()
		self.daddy.setting_initial_values = None

	def setEnabled(self, state):
		for k, w in self.gui.__dict__.items():
			if isinstance(w, (QtGui.QPushButton, QtGui.QLabel, QtGui.QComboBox)):
				w.setEnabled(state)

	def _debug_info(self):
		return self.daddy._debug_info()



class DebugMenu(QtGui.QMenu):
	def __init__(self, parent, form):
		QtGui.QMenu.__init__(self, parent)
		isinstance(form, Form)
		qth.makeAction(self, 'Destroy Everything (beta)')#, lambda: form.clearForm(disableGui=False))
		if not qshot.DEBUGMODE:
			parent.hide()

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
