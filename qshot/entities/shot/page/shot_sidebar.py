# -*- coding: utf-8 -*-
_all__ = ['Box_FilterRows']

import os, sys, time
import datetime as dt
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.help
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.qt.qthelpers as qth


import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
from qshot.qt.widgets.separator import Separator
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True
import qshot.icons2 as qicons2
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_widgets as sbwidgets
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.sidebar_filters_compat as sidebar_filters_compat
import qshot.gui.pages.details_config as dconfig
import qshot.entities.shot.page.shot_sidebar_scratch as scratch
##import qshot.gui.pages.filterwidgets as filterwidgets

import qshot.config as CONFIG
import qshot._shameful_hacks as shame
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
from qshot._timing import print_timing2 as PRTIME


class SideBarGui(sidebar.SideBarGui):

	def _addItems(self, seqlist_height=120):
		self._debug2('')
		DADDY = self.DADDY
		self.boxes = DADDY.boxes

		# hack
		self.config_page['stopMotion'] = self.config_page['project']['technique'] == 'Stop Motion'

		from qshot.lib.dicts import odict
		boxes = odict()
		if self.config_page['stopMotion']:
			boxes.quickfilters = ('quickfilters', 'Schedule')

		boxes.seqlist = ('seqlist', 'Sequence')

		# self.config_page['project']['technique'] == 'Stop Motion'
		if self.config_page['stopMotion']:
			boxes.sm_misc = ('sm_misc', 'Shot Data')
			boxes.sm_shoot = ('sm_shoot', 'Shoot')
			boxes.sm_vfx = ('sm_vfx', 'Vfx')

		elif self.config_page['projectname']=='odd':
			scratch.odd_boxes(DADDY, boxes) # easier merge to 3.0
		elif self.config_page['projectname']=='elias':
			scratch.elias_boxes(DADDY, boxes) # easier merge to 3.0
		elif self.config_page['projectname']=='knerten4':
			scratch.knerten_boxes(DADDY, boxes) # easier merge to 3.0

		if not self.config_page['stopMotion']:
			boxes.qube = ('qube', 'Qube (beta)')

		boxes.tasks = ('tasks', 'Tasks')

		# Restore box order from prefs
		box_order = DADDY.sidebarSettings().get('box_order', [])# or boxes.keys()
		if any([x not in box_order for x in boxes]):
			# new box has been added since last time prefs were saved
			box_order = boxes.keys()
		if len(box_order) != len(boxes):
			box_order = boxes.keys()
		for x in box_order:
			if x not in boxes:
				# remembering the old box
				box_order.pop(box_order.index(x))

		for code in box_order:
			if code in boxes:
				code, title = boxes[code]
				self._add_box(code, title)


	def _add_box(self, code, title):
		self._debug2('')
		tm = time.time()
		DADDY, pageConfig = self.DADDY, self.config_page
		collapsed = DADDY.sidebarSettings().get('collapse',{}).get(code)
		if collapsed is None and 'qshot-dev' not in __file__:
			# default collapse some boxes
			collapsed = code in ('sm_vfx','sm_shoot')

		if code == 'quickfilters':
			# 2016-09-04 moved quicksearch
			import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
			box = quicksearch.Box_SmQuickFilters(DADDY, 'solan2_quickfilters', pageConfig)
			box.signal_box_changed_2015.connect(DADDY._smQuickSearch_setTaskStatus)

		if code == 'seqlist':
			import qshot.gui.pages.sidebar_seqlist as sb
			box = sb.Box_SeqList(DADDY, 'seqlist', pageConfig)
		elif code == 'sm_offline': # merge june
			box = _Box_SolanOffline(DADDY, 'sm_offline', pageConfig)
		elif code == 'sm_misc':
			box = _Box_SmShotData(DADDY, 'sm_misc', pageConfig)
		elif code == 'sm_shoot':
			box = _Box_SmShoot(DADDY, 'sm_shoot', pageConfig)
		elif code == 'sm_vfx':
			box = _Box_SmVfx(DADDY, 'sm_vfx', pageConfig)
		elif code == 'qube':
			box = Box_Qube(DADDY, 'qube', pageConfig)
		elif code=='tasks':
			box = sidebar.Box_TaskFilters(DADDY, DADDY.page_type,
			                              DADDY._projectname,
			                              objectName = DADDY._WIDGETNAMEX+'/TaskBox')

		self.boxes[code] = box
		acc = DADDY.accordions[code] = \
		    self.accordion_widget.addItem(code, title, box, collapsed)

		if code=='tasks':
			acc.setContentsMargins(0,0,0,0)
			acc.layout().setContentsMargins(5,0,0,0)

		PRTIME('build_sidebar', DADDY.objectName(),
		       'Sidebar added box '+code, tm)


class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Shot)')

	def __init__(self, *args, **kwargs):
		tm = time.time()
		self._debug2('shot_sidebar.SideBar.__init__')
		super(SideBar, self).__init__(*args, **kwargs)
		self._debug('')
		self._debug2('shot_sidebar.SideBar.__init__ DONE')

		PRTIME('build_sidebar', self.objectName(), 'Sidebar DONE', tm)


	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()
		##for code, box in self.boxes.items():
		##	if code!='quickfilters':
		##		print '>>>',code,box
		##		box.signal_box_changed_2015.connect(
		##			lambda *x: self._emit_filters_changed(*x))
		##	"""
		##	self.accordions[code].clear_selection.connect(
		##	    lambda b=box: b.clearSelection(blockSignals=False))
		##	"""
		##	shame._obfuscate_ShotSidebar__accordionClearSelection(self, box, code)
		##	#self.accordions[code].clear_selection.connect(
		##	#	lambda b=box: b.clear_selection(blockSignals=False))


		if 'tasks' in self.boxes and 'quickfilters' in self.boxes:
			self.boxes['tasks'].signal_box_changed_2015.connect(
			    lambda *x: self.boxes['quickfilters'].clearStatusFilters(blockSignals=True))


	def _smQuickSearch_setTaskStatus(self, status, blockSignals=False):
		self._debug('')
		# 2016-09-04 moved quicksearch
		import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
		quicksearch._sidebar_setTaskStatus(self, status, blockSignals)


	def _change_task_status2(self, steps_statuses,
	                         blockSignals=False): # @2qr21
		"""Only used by task_status window"""
		self._debug2('')
		self.boxes['seqlist'].clearSelection(blockSignals=True)
		self.boxes['tasks'].clearSelection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].setValues(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


	def getSidebarFilters(self, caller):
		# This is exact same as super class method. Just added it here for easier debugging
		import qshot.gui.pages.sidebar_filters as sbf
		filters = sbf.getSidebarFilters(self, caller)
		return filters


class _Box_SolanOffline(sidebar_box2.Box_FilterRows):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SolanOffline')
	_settings_name = 'sm_offline'

	def _setRows(self):
		cropStatuses = ['wtg', 'rdy', 'rev', 'apr', 'omt', 'use_cleanup', 'unknown']
		entries = [
		    self._addRow('sm_crop',       'Crop/Pushin', cropStatuses),
		    self._addRow('lut',           'Lut',         ['Exterior','Interior','Night']),
		    self._addRow('sm_anim2',      'Anim 2',      ['yes','no']),
		    self._addRow('sm_take_count', 'Take Count',  ['1','2','3','4']),
		    self._addRow('sm_exposures',  'Exposures',   ['1','2','3','4']),
		]
		return entries

	def entries(self):
		"""Config for what combos to show in box"""
		isIsNot = ['is','is_not']
		entries = [
		    ['sm_crop',   'Crop/Pushin',  isIsNot, ['wtg', 'rdy', 'rev', 'apr', 'omt', 'use_cleanup', 'unknown']],
		    ['lut',       'Lut',          isIsNot, ['Exterior','Interior','Night']],
		    ['sm_anim2',  'Anim 2',       isIsNot, ['yes','no']],
		    ['sm_take_count',  'Take Count',  isIsNot, ['1','2','3','4']],
		    ['sm_exposures','Exposures',  isIsNot, ['1','2','3','4']],
		]
		return self._add_any_none_to_entries(entries)

# 3.x
class _Box_SmShoot(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SmShoot')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_SmShoot, self).__init__(parent, name, config_page, **kwargs)

	def _setRows(self): #
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		import qshot.entities.shot.shot_help as hlp
		def tip(key):
			return hlp.COLUMNS.get(key, '')

		# BUG @934820: Several args implemented but dont work properly yet
		# (checkableCombo, negate/showOperatorButton) - gui elelemnts should be hidden

		config = [{'code':'sched_anim', 'label':'Animator',   'values': self.dconfig.ANIMATORS},
		          {'code':'sched_dop',  'label':'DOP',        'values': ['Morten.s','Janne','Morten.S/Janne','Alvaro']},
		          {'code':'shoot_week', 'label':'Shoot Week', 'values': [str(i) for i in range(1, 52)]},

		          {'code':'rotate',     'label':'Rotate',     'values':  ['0','180'],
		           'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},

		          {'code':'subshots',     'label':'SubShots',
		           'values':  ['Not Parent/SubShot',
		                       'Parent',
		                       'SubShots',
		                       'Parent+SubShots'],
		           'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},
		          ]
		defaults = {'widgetType': 'combo', 'checkableCombo': True,
		           'anyNoneClauses': True, 'negate': True}
		entries = []
		for entry in config:
			for k, v in defaults.items():
				if k not in entry:
					entry[k] = v
			entries.append(self._addRow(**entry)) # breakpoint entry['code'] in ('rotate','subshots')

##		entries = [
##		    self._addRow('sched_anim',  'Animator',
##		                 self.dconfig.ANIMATORS,
##		                 anyNoneClauses=True, checkableCombo=True, negate=True),
##		    self._addRow('sched_dop',   'DOP',
##		                 ['Morten.s','Janne','Morten.S/Janne','Alvaro'],
##		                 anyNoneClauses=True, checkableCombo=True, negate=True),
##		    self._addRow('shoot_week',  'Shoot Week',
##		                 [str(i) for i in range(1, 41)],
##		                 anyNoneClauses=True, checkableCombo=True, negate=True),
##		    self._addRow('rotate',      'Rotate',      ['0','180'],
##		                 anyNoneClauses=False, checkableCombo=False, negate=False),
##		    self._addRow('subshots',    'SubShots',    ['Not Parent/SubShot',
##		                                                'Parent',
##		                                                'SubShots',
##		                                                'Parent+SubShots'],
##		                 anyNoneClauses=False, checkableCombo=False, negate=False),
##		]
		return entries

##		    self._addRow('sched_date', 'Scheduled',
##		                 widgetType='date',  tip=tip('sched_date'),
##		                 start=dt.date(2014,8,1), end=dt.date(2015,7,1)),
##
##		    self._addRow('shoot_started', 'Shoot Start',
##		                 widgetType='date',  tip=tip('shoot_started'),
##		                 start=dt.date(2014,8,1), end=dt.date(2015,7,1)),
##
##		    self._addRow('shoot_finished', 'Shoot End',
##		                 widgetType='date', tip=tip('shoot_finished'),
##		                 start=dt.date(2014,8,1), end=dt.date(2015,7,1)),

##	        self._addRow('audio_created', 'Xsheet Date',
##	                        widgetType='date',
##	                        defaultDate=dt.date(2015,3,1)),
##
##	        self._addRow('xsheet_created',  'Audio Date',
##	                        widgetType='date',
##	                        defaultDate=dt.date(2015,3,1))


	# 2.6.9 merge
	def __get_filters(self, caller='?'):
		self._debug('')
		# filter refactor $2017-07-11-multiChoiceCombo
		filters_newStyle = sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)
		filters_oldStyle = super(Box_SmShoot, self).get_filters(caller)
		return filters_newStyle

class _Box_SmShotData(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SmShotData')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_SmShotData, self).__init__(parent, name, config_page, **kwargs)
		self._project_id = parent.config_page['project']['id']


	def __build(self):
		self._debug('')
		import qshot.gui.pages.details_config as dconfig
		self.dconfig = dconfig.getPageConfig(self.config_page['projectname'])

		super(_Box_SmShotData, self).build()

		# Text search combo/lineEdit
		self._buildTextSearchWidget()
		self.mainLayout.addWidget(Separator(self))

		# Tags
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		self._buildTagsRow(api_cache, project_id)
		self.mainLayout.addWidget(Separator(self))

		# Misc search combos
		for entry in self.entries():
			comboWidget = self._buildComboWidget(entry)
		super(_Box_SmShotData, self).build()


	def build(self):
		self._debug2('')
		# Text search combo
		self._buildTextSearchWidget()
		self.mainLayout.addWidget(Separator(self))

		# Tags
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page.project['id']
		self._buildTagsRow(api_cache, project_id)
		self.mainLayout.addWidget(Separator(self))

		# Misc search combos
		super(_Box_SmShotData, self).build()


	def entries(self):
		"""Config for what combos to show in box"""
		if self.config_page['projectname']=='elias':
			entries =  [
				['sm_puppet',      'Chars',       ['contains','not_contains'],     self.dconfig.PUPPETS2, True]]
		elif self.config_page['projectname']=='knerten4':
			entries =  []
		else:
			#    code              label          operator                         values                 checkable
			entries =  [
				['location',       'Set',         ['contains','not_contains'],     self.dconfig.SETS2,    True],
				['sm_puppet',      'Puppet',      ['contains','not_contains'],     self.dconfig.PUPPETS2, True],
##				['sm_puppet_not',  'Not Puppet',  ['not_contains','not_contains'], self.dconfig.PUPPETS2, True],
				['sm_prop_anim',   'Prop',        ['contains','not_contains'],     self.dconfig.PROPS2,   True],
				['sm_puppet_count','Pup. Count',  ['is','is_not'],                 map(str, range(0,15)), True],
				['sm_passes',      'Layers',      ['contains','not_contains'],     self.dconfig.LAYERS, True],
				['time_of_day',    'Time of Day', ['is','is_not'],                 self.dconfig.TIME_OF_DAY, True],
			]
			#['time_of_day',    'Time of Day', ['is','is_not'],             self.dconfig.TIME_OF_DAY]]
		return entries


	def _buildTextSearchWidget(self):
		self.textSearchColumns = q.QComboBox()
		self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
		for name, code in self.dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchColumns.addItem(name)
		row = self._add_label_widget_pair('Search Text', self.textSearchColumns)

		# text search ClearableLineEdit
		self.textSearch = qLineEdit.ClearableLineEdit(self)
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.setDelay(0.3)
		self.textSearch.textEditDone.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			self._debug('')
			if self.textSearch.text():
				self.onChanged()
		self.textSearchColumns.currentIndexChanged.connect(onChangeSearchColumn)

		for widget in (row, row.label, self.textSearch, self.textSearchColumns):
			tip = qshot.help.shot_sidebar_shotdata_textsearch
			widget.setToolTip(tip)
			widget.setStatusTip(qshot.help.strip_html(tip))


	def _buildTagsRow(self, api_cache, project_id):
		tagFiltersHack(self, api_cache, project_id)


	def __buildTagsRow(self, api_cache, project_id):
		import qshot.api.cache as api_cache
		tags = api_cache.Tags.get('Shot', project_id)
		rowConfig = self._addRow(code='tagstr', label='Tags', operator=['is','is_not'],
	                 values=tags,
	                 active = True,
	                 negate = False,
	                 viewWidth = None,
	                 anyNoneClauses = True,
	                 checkableCombo = True)

		self.TAGS_2016 = self._buildComboWidget(rowConfig)
##			icon = QtGui.QPushButton(self)
##			icon.setFlat(True)
##			icon.setIcon(qicons2.qshot.Tag.getQIcon())
##			icon.setMaximumWidth(16)
##			self._noLeaks.append(icon)
##			self.TAGS_2016.mainLayout.insertWidget(0, icon)
##			self.TAGS_2016.label.setFixedSize(50,15)

		appi = qshot._get_app_from_parent(self.parent()) # 2.6.5 tags
		if appi:
			appi.gui.register_widget('Shot', project_id,
			                        'tagCombo', self.TAGS_2016)

	def __load_and_filters(): pass

	def _setRows(self):
		# ehh. the way that entries worked() in 2x was better. Restoring to use that
		rows = []
		for code, label, operator, values, checkable in self.entries():
			rows.append(self._addRow(code, label, values,
			                         anyNoneClauses=False,
			                         checkableCombo=checkable))
		return rows
##		return [
##		    self._addRow('location',    'Set',    self.dconfig.SETS2,
##		                 anyNoneClauses=False, checkableCombo=False),
##		    self._addRow('sm_puppet',   'Puppet', self.dconfig.PUPPETS2,
##		                 anyNoneClauses=False, checkableCombo=True),
##		    self._addRow('sm_prop_anim','Prop',   self.dconfig.PROPS2,
##		                 anyNoneClauses=False, viewWidth=200, checkableCombo=True),
##		]

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		# Get the ClearableCombo values
		values = super(_Box_SmShotData, self).getGuiValues()

		# get additional values for textSearch, textSearchColumns, tagstr
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmShotData__getGuiValues(self, values)

	def getCondition(self, caller='?'):
		return sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)


	def clearSelection(self, blockSignals=False):
		sidebar_box2.Box2.clearSelection
		textSearch = qth.getValue(self.textSearchColumns)
		super(_Box_SmShotData, self).clearSelection(blockSignals)
		# Restore value in TextSearch combo
		qth.setComboValue(self.textSearchColumns, textSearch, True)


	def saveBoxSettings(self, caller=''):
		super(_Box_SmShotData, self).saveBoxSettings(caller)

	def applyBoxSettings(self, blockSignals=True):
		super(_Box_SmShotData, self).applyBoxSettings(blockSignals)


class _Box_SmVfx(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SmVfx')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_SmVfx, self).__init__(parent, name, config_page, **kwargs)

	def build(self):
		self._debug2('')
		super(_Box_SmVfx, self).build()
		import qshot.ui.sm.search_vfx_box_ui as ui

		Frame = q.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(q.QComboBox.NoInsert)

		self.statefulWidgets = {
		    'sm_mattepaint': [self.gui.f_sm_mattepaint, None],
		    'sm_vfx': [self.gui.f_sm_vfx, '']
		}
		self.widgets = []

		self.gui.f_sm_mattepaint.fill(self.dconfig.MATTEPAINT, firstEmpty=True)

		# todo: either override all widgets, or make a single
		# setValueSignalFactoryThingamaboob function for all widget types
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, q.QCheckBox):
				widget.clicked.connect(lambda *x: self.onChanged())
				if name.startswith('f_'):
					name = name[2:]
				self.statefulWidgets[name] = [widget, False]
				self.widgets.append(widget)

			if isinstance(widget, q.QRadioButton):
				widget.clicked.connect(lambda *x: self.onChanged())

		self.gui.f_sm_mattepaint.valueChanged.connect(
		    lambda *x: self.onChanged())

		self.gui.combo_comparison.currentIndexChanged.connect(
		    lambda *x: self.onChanged())

		self.gui.f_sm_vfx.setDelay(0.3)
		self.gui.f_sm_vfx.textEditedDelayed.connect(
		    lambda *x: self.onChanged())

		self.gui.f_sm_vfx.setPlaceholderText('Vfx Comments')
		self.gui.f_sm_mattepaint.lineEdit().setPlaceholderText('Matte Paintings')

		self.widgets.append(self.gui.f_sm_vfx)
		self.widgets.append(self.gui.f_sm_mattepaint)

		self._buildDebugBar()

	def __load_and_filters(): pass

	def getCondition(self, caller='?'):
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmVfx__getCondition(self, caller)


	def operator(self):
		if self.gui.rb_match_any.isChecked():
			return 'any'
		return 'all'


	def setOperator(self, operator, blockSignals=False):
		if operator is None:
			return
		self.gui.rb_match_all.blockSignals(blockSignals)
		self.gui.rb_match_any.blockSignals(blockSignals)
		if operator==qshot.CONDITION_GROUP_ALL:
			self.gui.rb_match_all.setChecked(True)
		if operator==qshot.CONDITION_GROUP_ANY:
			self.gui.rb_match_any.setChecked(True)
		self.gui.rb_match_all.blockSignals(True)
		self.gui.rb_match_any.blockSignals(True)


	def comparision(self):
		return self.gui.combo_comparison.currentText()


	def setComparision(self, comparision, blockSignals=False):
		if comparision not in ('is','is not'):
			if comparision is None:
				comparision = 'is'
				raise Exception('DEBUG WARNING: comparision is None') # 2015-05-24
			else:
				raise ValueError("comparision not in ('is','is not')")
		qth.setComboValue(self.gui.combo_comparison, comparision, blockSignals)


	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmVfx__getGuiValues(self)


	def applyBoxSettings(self, blockSignals=True): # _Box_SmVfx
		statefulWidgets = self.statefulWidgets
		settings = QtCore.QSettings(*qshot.__id__)\
		    .value('widgets///'+self.objectName(), {})
		if settings:
			#clauses = dict((x[0], x[2]) for x in settings['clauses'])

			self.setOperator(settings.get('operator'), True)
			self.setComparision(settings.get('comparision'), True)

			for name, (widget, default) in self.statefulWidgets.items():
				if name in settings['clauses']:
					qth.setValue(widget, settings['clauses'][name], True, True)
				else:
					qth.setValue(widget, default, True, True)

			if not blockSignals:
				self.onChanged()
				raise ArithmeticError('wasnt supposed to happen')





class Box_Qube(sidebar_box2.Box2):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.WidgetRow')

	def __init__(self, parent, name, config_page, height=None, **swallow):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Qube'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		super(Box_Qube, self).__init__(parent, name, config_page, height)

	def build(self):
		self._debug('')
		super(Box_Qube, self).build()
		import qshot.ui.sidebar_shot_qube_ui as ui

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)

		# stupid infinite loop on  text search. Dealt with it later
		self.gui.w_textsearch.hide()
		self.gui.w_filter_by_date.hide()
		self.gui.w_filter_by_date_select_period.hide()

		for w in ('w_filter_by_status',
		          'w_filter_by_date',
		          #'w_filter_by_date_select_period',
		          #'w_filter_by_date_what',
		          'w_rendertype',
		          'w_status_complete',
		          'w_status_failed',
		          'w_status_pending',
		          'w_status_running',):
			w = self.gui.__dict__[w]
			if isinstance(w, QtGui.QComboBox):
				w.currentIndexChanged.connect(lambda *x: self.onChanged())
			else:
				w.clicked.connect(lambda *x: self.onChanged())
			self.gui.w_textsearch.enterKeyPressed.connect(lambda *x: self.onChanged())

		self.gui.w_from_date.setDate(dt.date.today())
		self.gui.w_from_date.dateChanged.connect(self.onChanged)

		#self.gui.w_filter_by_date_select_period.currentIndexChanged.connect(self.onChangeTimePeriod)

		def hljhljkhuioyiouyuiy(*x):
			what = qth.getComboValue(self.gui.w_filter_by_date_what)
			if what=='Completed':
				self.gui.w_status_pending.setChecked(False)
				self.gui.w_status_running.setChecked(False)
				self.gui.w_status_failed.setChecked(False)
				self.gui.w_status_complete.setChecked(True)
				self.onChanged()
		self.gui.w_filter_by_date_what.currentIndexChanged.connect(hljhljkhuioyiouyuiy)

		self.gui.w_filter_by_date_what.setEnabled(False)
		self.gui.label.setEnabled(False)
		self.gui.w_from_date.setEnabled(False)
	##def onChangeTimePeriod(self):
	##	period = qth.getValue(self.gui.w_filter_by_date_select_period)
	##	#self.gui.w_from_date.setEnabled(period=='Since')
	##	today = dt.date.today()
	##	if period=='Today':
	##		self.gui.w_from_date.setDate(today)
	##	elif period=='Yesterday+Today':
	##		self.gui.w_from_date.setDate(today-dt.timedelta(days=1))
	##	elif period=='This Week':
	##		self.gui.w_from_date.setDate(today-dt.timedelta(days=-today.weekday()))
	##	self.onChanged()

	def getGuiValues(self):
		values = {}
		for w in ('w_filter_by_status',
		          'w_filter_by_date',
		          'w_filter_by_date_select_period',
		          'w_from_date',
		          'w_filter_by_date_what',
		          'w_status_complete',
		          'w_status_failed',
		          'w_status_pending',
		          'w_status_running',
		          'w_rendertype',
		          'w_textsearch',
		          ):
			widget = self.gui.__dict__[w]
			values[w[2:]] = qth.getValue(widget)
		values['w_filter_by_date'] = True
		if not isinstance(values['from_date'], dt.date):
			values['from_date'] = values['from_date'].toPyDate()
		return values

	def onChanged(self, *x):
		filters = self.getCondition()
		self._previousFilters =  []
		self.updateEnabledWidgets()
		if filters != self._previousFilters:
			self.signal_box_changed_2015.emit('')
			self._previousFilters = filters


	""""
	if 'qube' in self.boxes:
		shot_data_conditions = self.boxes['qube'].get_filters('SideBar.get_filters')
		if shot_data_conditions:
			filters['conditions']['conditions'].append(shot_data_conditions)
			"""

	def getCondition(self, caller='?'):
		values = self.getGuiValues()
		values['projectname'] = self._projectname
		hasStatusFilters = any([values[x] for x in ['status_complete',
		                                            'status_failed',
		                                            'status_pending',
		                                            'status_running']])
		values.pop('filter_by_date_select_period')

		if values['textsearch'] \
		       or (values['filter_by_status'] and hasStatusFilters):
			values['filter_by_date'] = True
			return {'custom_search': True,
				    'code': 'qube',
				    'filters': values}

	def hasFilters(self):
		return self.getCondition('has_filters') is not None

	@qshot.catch_errors
	def save_settings(self):
		data = self.getGuiValues()
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)
		return qsettings, data

	@qshot.catch_errors
	def apply_settings(self, blockSignals=True):
		import qshot.qt.qthelpers as qth
		settings = QtCore.QSettings(*qshot.__id__)\
			.value('widgets///'+self._settings_name, {})

		self.gui.w_filter_by_status.setChecked(settings.get('filter_by_status',False))
		if settings.get('rendertype'):
			qth.setComboValue(self.gui.w_rendertype, settings['rendertype'], True)
		self.gui.w_status_pending.setChecked(settings.get('status_pending',False))
		self.gui.w_status_running.setChecked(settings.get('status_running',False))
		self.gui.w_status_failed.setChecked(settings.get('status_failed',False))
		self.gui.w_status_complete.setChecked(settings.get('status_complete',False))
		if settings.get('filter_by_date_what'):
			qth.setComboValue(self.gui.w_filter_by_date_what, settings['filter_by_date_what'], True)
		if settings.get('from_date'):
			qth.setValue(self.gui.w_from_date, settings['from_date'], True)

		self.updateEnabledWidgets()

	@qshot.catch_errors
	def updateEnabledWidgets(self):
		conditions = self.getCondition()
		if self.gui.w_filter_by_status.isChecked():
			if conditions:
				f = conditions['filters']
				enableStatusWidget = True
				if ((f['status_pending'] or f['status_running'])\
					and not f['status_failed']
					and not f['status_complete']):
					enableDateWidgets = False
				else:
					enableDateWidgets = True
			else:
				enableStatusWidget = True
				enableDateWidgets = True
		else:
			enableStatusWidget = False
			enableDateWidgets = False

		for w in ('w_rendertype', 'w_status_pending', 'w_status_running',
		          'w_status_failed', 'w_status_complete'):
			getattr(self.gui, w).setEnabled(enableStatusWidget)

		self.gui.w_filter_by_date_what.setEnabled(enableDateWidgets)
		self.gui.label.setEnabled(enableDateWidgets)
		self.gui.w_from_date.setEnabled(enableDateWidgets)


"""
put this where it belongs:

			if hasattr(self, 'TAGS_2016_vfx'):
				TAGS_2016_vfx = self._getTAGS_clearableComboFilters(self.TAGS_2016_vfx)
				if TAGS_2016_vfx:
					entries.append(TAGS_2016_vfx)
"""

def tagFiltersHack(self, api_cache, project_id):
	import qshot.api.cache as api_cache
	tags = api_cache.Tags.get('Shot', self.config_page.project['id'])

	if self.config_page.projectname=='solan3':
		tagstrings = [{'code': t, 'id': t}
		              for t in tags if not t.lower().startswith('vfx')]
	else:
		tagstrings = [{'code': t, 'id': t} for t in tags]

	rowConfig = self._addRow(code='tagstr',
	                         label='Tags',
                             operator=['is','is_not'],
                             values = tagstrings,
                             active = True,
                             negate = False,
                             viewWidth = None,
                             anyNoneClauses = True,
                             checkableCombo = True)

	# Alvaro's vfx request
	self.TAGS_2016 = self._buildComboWidget(rowConfig)
	#icon = QtGui.QPushButton(self)
	#icon.setFlat(True)
	#icon.setIcon(qicons2.qshot.Tag.getQIcon())
	#icon.setMaximumWidth(16)
	#self._noLeaks.append(icon)
	#self.TAGS_2016.mainLayout.insertWidget(0, icon)
	#self.TAGS_2016.label.setFixedSize(50,15)

	appi = qshot._get_app_from_parent(self.parent())

	if self.config_page.projectname=='solan3': # dbconfig
		tagstrings = [{'code': t, 'id': t}
	                  for t in tags if t.lower().startswith('vfx')]

		rowConfigVfx = self._addRow(code = 'tagstr',
		                            label = 'Vfx',
		                            operator = ['is','is_not'],
		                            values = tagstrings,
		                            active = True,
		                            negate = False,
		                            viewWidth = None,
		                            anyNoneClauses = True,
		                            checkableCombo = True)

		self.TAGS_2016_vfx = self._buildComboWidget(rowConfigVfx)
		#icon = QtGui.QPushButton(self)
		#icon.setFlat(True)
		#icon.setIcon(qicons2.qshot.Tag.getQIcon())
		#icon.setMaximumWidth(16)
		#self._noLeaks.append(icon)
		#self.TAGS_2016_vfx.mainLayout.insertWidget(0, icon)
		#self.TAGS_2016_vfx.label.setFixedSize(50,15)
		#self.TAGS_2016_vfx.label.setText('Vfx ')

		appi = qshot._get_app_from_parent(self.parent())


if __name__ == '__main__':
	print sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and any([x.startswith(c) for c in list('ABCDEFGHIHJKLMNOPQRSTUVWXYZ')])
				  and callable(globals()[x])])

if __name__ == '__main__':
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'solan3',
	                                      'project': {'code':'solan3','id':1000,
	                                                  'technique':'Stop Motion'},
	                                      'name':'solan3',
	                                      'page_type':'Shot'}),
		          )
# bitnami exo user/qvisten123 - root/Qvisten123
