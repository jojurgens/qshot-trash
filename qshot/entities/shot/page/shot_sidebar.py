# -*- coding: utf-8 -*-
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
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons2
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_widgets as sbwidgets
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.details_config as dconfig

import qshot.loggers as loggers
import qshot.config as CONFIG
_LOGNAME = loggers.get_logname(__file__)


class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Shot)')

	def __init__(self, *args, **kwargs):
		self._debug2('shot_sidebar.SideBar.__init__')
		self._stopMotion = kwargs['config_page']['project']['technique'] == 'Stop Motion'
		super(SideBar, self).__init__(*args, **kwargs)
		self._debug('')
		self.SOLAN_QUCKLINK_HACK = None
		self._debug2('shot_sidebar.SideBar.__init__ DONE')

	def _addItems(self, seqlist_height=120):
		self._debug2('')
		from qshot.lib.dicts import odict
		boxes = odict()
		if self._stopMotion:
			boxes.quickfilters = ('quickfilters', 'Schedule')

		boxes.seqlist = ('seqlist', 'Sequence')

		if self._stopMotion:
			boxes.sm_misc = ('sm_misc', 'Shot Data')
			boxes.sm_shoot = ('sm_shoot', 'Shoot')
			boxes.sm_vfx = ('sm_vfx', 'Vfx')
			if self.config_page['projectname'] == 'solan2':
				boxes.sm_offline = ('sm_offline', 'Solan Offline')
		elif self.config_page['projectname']=='odd':
			odd_boxes(self, boxes) # easier merge to 3.0
		elif self.config_page['projectname']=='knutsen':
			boxes.knutsen_box = ('knutsen_box', 'Knutsen')

		boxes.tasks = ('tasks', 'Tasks')

		# Restore box order from prefs
		box_order = self._settings.get('box_order', [])# or boxes.keys()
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
		collapsed = self._settings.get('collapse',{}).get(code)
		if collapsed is None and 'qshot-dev' not in __file__:
			# default collapse some boxes
			collapsed = code in ('sm_vfx','sm_shoot')

		if code == 'quickfilters':
			box = Box_SmQuickFilters(self, 'solan2_quickfilters', self.config_page)
##			box.signal_change_task_status.connect(self._change_task_status)
			box.signal_box_changed_2015.connect(self._change_task_status)

		if code == 'seqlist':
			import qshot.gui.pages.sidebar_seqlist as sb
			box = sb.Box_SeqList(self, 'seqlist', self.config_page)
		elif code == 'knutsen_box':
			box = Box_Knutsen(self, 'knutsen_box', self.config_page)
		elif code == 'sm_offline': # merge june
			box = Box_SolanOffline(self, 'sm_offline', self.config_page)
		elif code == 'sm_misc':
			box = Box_SmShotData(self, 'sm_misc', self.config_page)
		elif code == 'sm_shoot':
			box = Box_SmShoot(self, 'sm_shoot', self.config_page)
		elif code == 'sm_vfx':
			box = Box_SmVfx(self, 'sm_vfx', self.config_page)
		elif code=='tasks':
			box = sidebar.Box_TaskFilters(self, self.page_type,
			                              self._projectname,
			                              objectName = self._WIDGETNAMEX+'/TaskBox')

		self.boxes[code] = box
		acc = self.accordions[code] = \
		    self.accordion_widget.addItem(code, title, box, collapsed)

		if code=='tasks':
			acc.setContentsMargins(0,0,0,0)
			acc.layout().setContentsMargins(5,0,0,0)
		loggers.timing('Build Sidebar', 'Sidebar added box '+code, tm)


	def _setupBoxSignals(self):
		for code, box in self.boxes.items():
			if code!='quickfilters':
##				print '>>>>>>>>',code,box
				box.signal_box_changed_2015.connect(
				    lambda *x: self._emit_filters_changed(*x))
			self.accordions[code].clear_selection.connect(
			    lambda b=box: b.clearSelection(blockSignals=False))

		"""if CONFIG.QUICKFILTERS and \
		   'tasks' in self.boxes and 'quickfilters' in self.boxes:
			clear = lambda *x: self.boxes['quickfilters'].clearSelection(blockSignals=True,
			                                                              clearDateFilters=False)
			self.boxes['tasks'].signal_box_changed_2015.connect(clear)
		"""

		if 'tasks' in self.boxes and 'quickfilters' in self.boxes:
			self.boxes['tasks'].signal_box_changed_2015.connect(lambda *x: \
						                                        self.boxes['quickfilters'].clear_selection(blockSignals=True,
						                                                                                   clearDateFilters=False))


	def _emit_filters_changed(self, *x, **xx):
		self._info('')
		self.refreshClearButtons()
		self.sidebar_filters_changed.emit()


	def _change_task_status(self, status, blockSignals=False):
		"""
		Example
		::

		  {'clause_operator': 'is',
		   'group_operator': 'all',
		   'clauses': [{'enabled': True, 'operator': 'is', 'status': ['fin', 'omt'],        'step': 'shoot',     'user': None},
					   {'enabled': True, 'operator': 'is', 'status': ['apr', 'fin', 'omt'], 'step': 'comp',      'user': None},
					   {'enabled': True, 'operator': 'is', 'status': ['apr', 'fin', 'omt'], 'step': 'cleanup',   'user': None},
					   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'editorial', 'user': None},
					   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'vfx',       'user': None},
					   {'enabled': True, 'operator': 'is', 'status': [],                    'step': 'xsheet',    'user': None}]}
		"""
		self._debug2('')
		clauses = dict((step,
		                {'operator': 'is', 'status': [], 'step': step, 'user': None})
		               for step in ('xsheet','shoot','editorial','cleanup','vfx','comp'))

		status = self.boxes['quickfilters'].status
		self.boxes['tasks'].clearSelection(blockSignals=True)
##		if not blockSignals: # why the hell would we don that?
		shoot_values, clean_values, comp_values = [],[],[]
		if 'shoot_wtg' in status:
			shoot_values.extend(['wtg','rdy'])
		if 'shoot_ip' in status:
			shoot_values.extend(['ip','hld'])
		if 'shoot_fin' in status:
			shoot_values.extend(['apr','fin'])
##
		if 'clean_ip' in status:
			clean_values = ['ip','rdy',]
		if 'comp_ip' in status:
			comp_values = ['ip']
##
		if 'fin' in status:
			shoot_values.extend(['omt','fin'])
			clean_values.extend(['apr','omt','fin'])
			comp_values.extend(['apr','omt','fin'])
##

		clauses = dict((step,
		                {'operator': 'is', 'status': [], 'step': step, 'user': None})
		               for step in ('xsheet','shoot','editorial','cleanup','vfx','comp'))
		clauses['shoot']['status'] = shoot_values
		clauses['cleanup']['status'] = clean_values
		clauses['comp']['status'] = comp_values

		settings =  {'clause_operator': 'is',
		             'group_operator': 'all',
		             'clauses': clauses.values()}
		self.boxes['tasks'].content.applySettings(settings)
		self._emit_filters_changed('_change_task_status')

##			for step, values in [('shoot',shoot_values),
##			                     ('cleanup',clean_values),  ('comp',comp_values)]:
##				if values:
##					self.boxes['tasks'].set_values(step, None, values)
##			self._emit_filters_changed('_change_task_status')


	def _change_task_status2(self, steps_statuses,
	                         blockSignals=False): # @2qr21
		"""Only used by task_status window"""
		self._debug2('')
		self.boxes['seqlist'].clearSelection(blockSignals=True)
		self.boxes['tasks'].clearSelection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].set_values(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


##	def _on_clear_taskfilters(self, *x):
##		self._debug2('')
##		self.taskfilters.clear()
##		self.sidebar_filters_changed.emit()


	def fill_seqlist(self, sequences):
		raise Exception('fill_seqlist')
##		self._debug2('')
##		if CONFIG.BETA_DELAYED_BUILD:
##			if not self.boxes: # delayed load
##				self.SEQUEN CES = seque nces
##			else:
##				self.bo xes['se qlist'].cont ent.fi l(sequences)
##		else:
##			self.bo xes['seqli st'].con tent.fi ll(sequences)
##			if self.bo xes['se qlist'].has_fi lters():
##				# ugly hacking to get accordion highlight to work
##				# refactor needed
##				self.accord ions['seql ist'].setShowC learButton(True, repaint=True)

##	def add_comments_filter(self):
##		self._debug2('')
##		self.gui.field_comments_placeholder.hide()
##		self.field_comments = sbwidgets.PlainTextEdit(self)
##		self.field_comments.setFixedHeight(40)
##		self.gui.verticalLayout_4.addWidget(self.field_comments)



class Box_Knutsen(sidebar_box2.Box_FilterRows):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Knutsen')
	what = 'Knutsen TAGS'
	def _setRows(self):
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		return [
		    sidebar.RowConfig('combo', 'sm_breakdown_status', 'Fix Shots',
		                      ['is','is_not'], qshot.KNUTSEN_FIX_SHOT)]


class Box_SolanOffline(sidebar_box2.Box_FilterRows):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SolanOffline')
	_settings_name = 'sm_offline'

##	def build(self):
##		self._debug('')
##		super(Box_SolanOffline, self).build()
##
##		# Misc search combos
##		for entry in self.():
##			self._buildComboWidget(*entry)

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


class Box_SmShoot(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SmShoot')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(Box_SmShoot, self).__init__(parent, name, config_page, **kwargs)

	def _setRows(self):
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		import qshot.entities.shot.shot_help as hlp
		def tip(key):
			return hlp.COLUMNS.get(key, '')

		entries = [
		    self._addRow('sched_anim',  'Animator',    self.dconfig.ANIMATORS),
		    self._addRow('sched_unit',  'Unit',        [str(i) for i in range(1, 12)]),
		    self._addRow('shoot_week',  'Shoot Week',  [str(i) for i in range(1, 41)]),
		    self._addRow('comp_week',   'Comp Week',   [str(i) for i in range(8, 50)]),
		    self._addRow('rotate',      'Rotate',   ['0','180']),
		    self._addRow('xsheet_audio_offset', 'XsheetOffset',   ['0','10']),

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
		]
		return entries



class Box_SmShotData(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SmShotData')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(Box_SmShotData, self).__init__(parent, name, config_page, **kwargs)

	def build(self):
		self._debug2('')
		# TEXT SEARCH
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		# Tags
		self._buildTagsRow(api_cache, project_id)

		# Text search combo
		self._buildTextSearchWidget()
		self.mainLayout.addWidget(Separator())

		# Misc search combos
		super(Box_SmShotData, self).build()

	def _buildTextSearchWidget(self):
		self.textSearchColumns = q.QComboBox()
		self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
		for name, code in self.dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchColumns.addItem(name)
		self.textSearchColumns.setCurrentIndex(1)
		self._add_label_widget_pair('Search Text', self.textSearchColumns)

		# text search ClearableLineEdit
		self.textSearch = qLineEdit.ClearableLineEdit()
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.setDelay(0.3)
		self.textSearch.textEditedDelayed.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			if self.textSearch.text():
				self.onChanged()
		self.textSearchColumns.currentIndexChanged.connect(onChangeSearchColumn)

		tip = ('Search for text in given field.\n'
		       'Use * for wildards.\n'
		       'Enter * to search for all shots with text in given field.\n'
		       'Enter / to search for all shots with no text in given field.')
		self.textSearch.setToolTip(tip)
		self.textSearchColumns.setToolTip(tip)


	def _buildTagsRow(self, api_cache, project_id):
		tags = api_cache.Tags.get('Shot', project_id)
		self.f_tagstr = self._buildComboBox(tags)
		row = self._add_label_widget_pair('Tags', self.f_tagstr, True)
		icon = q.QPushButton('')
		icon.setFlat(True)
		icon.setIcon(qicons2.qshot.Tag.getQIcon())
		icon.setMaximumWidth(16)
		row.layout().insertWidget(0, icon)
		row.label.setMinimumWidth(50)
		row.label.setMaximumWidth(50)

	def __load_and_filters(): pass

	def _setRows(self):
		return [
		    self._addRow('location',        'Set',        self.dconfig.SETS2),
		    self._addRow('sm_puppet',       'Puppet',     self.dconfig.PUPPETS2,  ['contains','not_contains']),
		    self._addRow('sm_puppet_count', 'Pup. Count', map(str, range(0,15))),
		    self._addRow('sm_prop_anim',    'Prop',       self.dconfig.PROPS2,          ['contains','not_contains']),
##		    self._addRow('time_of_day',     'Time of Day', self.dconfig.TIME_OF_DAY),
##		    self._addRow('splitscreen',     'Splitscreen', ['Tv Split','Extra Shot'])
		]

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		values = super(Box_SmShotData, self).getGuiValues()
		import qshot.gui.pages.sidebar_filters as epl; reload(epl)
		return epl.Box_SmShotData__getGuiValues(self, values)

	def getCondition(self, caller='?'):
		import qshot.gui.pages.sidebar_filters as epl; reload(epl)
		return epl.Box_SmShotData__getCondition(self, caller)

	def applyBoxSettings(self): # Box_SmShotData
		settings = super(Box_SmShotData, self).applyBoxSettings()
		guiValues = self.getGuiValues()
		self


class Box_SmVfx(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SmVfx')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(Box_SmVfx, self).__init__(parent, name, config_page, **kwargs)

	def build(self):
		self._debug2('')
		super(Box_SmVfx, self).build()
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
		import qshot.gui.pages.sidebar_filters as epl; reload(epl)
		return epl.Box_SmVfx__getCondition(self, caller)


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
		import qshot.gui.pages.sidebar_filters as epl; reload(epl)
		return epl.Box_SmVfx__getGuiValues(self)


	#@qshot.catch_errors
	def applyBoxSettings(self, blockSignals=True): # Box_SmVfx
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



import qshot.qt.qthelpers as qth
class Box_SmQuickFilters(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SmQuickFilters')

	def __init__(self, *args, **kwargs):
		super(Box_SmQuickFilters, self).__init__(*args, **kwargs)
		self.date_filter = None
		self.status = []

	def build(self):
		self.setMaximumWidth(230)
		vert = self.mainLayout

		labelLayout = self._build_labels()
		vert.addLayout(labelLayout)
		vert.addItem(q.QSpacerItem(1, 5, q.QSizePolicy.Minimum,
		                           q.QSizePolicy.Fixed))

		firstRow = q.QHBoxLayout()

		# Unit
		unitLabel, unitCombo = self._biild_unit_combo()
		firstRow.addWidget(unitLabel)
		firstRow.addWidget(unitCombo)

		vert.addLayout(firstRow)

		secondRow = q.QHBoxLayout()
		vert.addLayout(secondRow)

		def statusFilterButton(layout, label, what, icon):
			b = sbwidgets.QuickFilterButton(self, what, label, icon)
			b.signal_clicked.connect(lambda *x: self._on_status_buttons_clicked())
			b.signal_toggle.connect(lambda wat: self._on_status_buttons_clicked(toggle=True, what=wat))
			layout.addWidget(b)
			return b
		self.status_buttons = {
	        'shoot_wtg': statusFilterButton(firstRow, 'Not shot ', 'shoot_wtg',  qicons2.gui.transparent.getQIcon()),
	        'shoot_ip':  statusFilterButton(firstRow, 'Shooting ', 'shoot_ip',   qicons2.shotgun.ip.getQIcon()),
	        'shoot_fin': statusFilterButton(firstRow, 'Apr/Fin ',  'shoot_fin',  qicons2.qshot.sg_task.getQIcon()),
	        'clean_ip':  statusFilterButton(secondRow, 'Clean ',   'clean_ip',   qicons2.tasks.cleanup_12.getQIcon()),
	        'comp_ip':   statusFilterButton(secondRow, 'Comp ',    'comp_ip',    qicons2.tasks.comp_12.getQIcon()),
	        'fin':       statusFilterButton(secondRow, 'Done ',    'fin',        qicons2.shotgun.fin.getQIcon())
	    }
		unitLabel.hide()
		unitCombo.hide()
		self.setDisabled(True)
		for w in self.mainLayout.children():
			try:
				w.setDisabled(0)
			except:
				pass


	def _on_status_buttons_clicked(self, blockSignals=False, toggle=False, what='', processEvents=True):
		if toggle:
			for k, butt in self.status_buttons.items():
				butt.blockSignals(True)
				butt.setChecked(k==what)
				butt.blockSignals(False)
			if processEvents:
				q.QApplication.processEvents()
			self._on_status_buttons_clicked()
			return

		self.status = []
		for k in self.status_buttons.keys():
			if self.status_buttons[k].isChecked():
				self.status.append(k)

		if not blockSignals:
			self.onChanged()
			#self.signal_change_task_status.emit(self.status, False)


	def _biild_unit_combo(self):
		unitLabel = q.QLabel('Unit')
		unitLabel.setMaximumWidth(20)
		self.unitCombo = q.QComboBox()
		self.unitCombo.addItem('')
		for i in range(1,12):
			self.unitCombo.addItem(str(i))
		self.unitCombo.view().setMinimumHeight(170)
		self.unitCombo.setMinimumWidth(40)
		self.unitCombo.setMaximumWidth(40)
		self.unitCombo.currentIndexChanged.connect(
		    lambda x: self.onChanged())
##		    lambda x: self.signal_box2_changed.emit(object))
		return unitLabel, self.unitCombo


	def _build_labels(self):
		vertLayout = q.QVBoxLayout()
		hoLayout1 = q.QHBoxLayout()
		hoLayout1.setContentsMargins(0,0,0,0) # ltrb

		hoLayout2 = q.QHBoxLayout()
		hoLayout2.setContentsMargins(0,0,0,0) # ltrb
		vertLayout.addLayout(hoLayout1)
		vertLayout.addLayout(hoLayout2)
		self.labels = {}
		import datetime as dt
		today = dt.datetime.now().strftime('%A').lower()

		for code, name in [('monday','Monday'),
		                   ('tuesday','Tuesday'),
		                   ('wednesday','Wed'),
		                   ('thursday','Thursday'),
		                   ('friday','Friday')]:
			label = sbwidgets.LinkLabel(self, code, name, 45)
			self.labels[code] = label
			hoLayout1.addWidget(label)
			label.linkActivated.connect(self.on_label_clicked)
			if code == 'friday':
				label.setAlignment(Qt.AlignRight)
			else:
				hoLayout1.addItem(q.QSpacerItem(1, 1, q.QSizePolicy.Expanding,
				                                q.QSizePolicy.Minimum))
			if code == today:
				label.setStyleSheet('font-weight: bold')
				label.today = True
			else:
				label.today = False

		for code, name in [('prev_week','Previous Week'),
		                   ('this_week','This Week'),
		                   ('next_week','Next Week')]:
			label = sbwidgets.LinkLabel(self, code, name, 70)
			self.labels[code] = label
			hoLayout2.addWidget(label)
			if code == 'this_week':
				label.setAlignment(Qt.AlignCenter)
			elif code == 'next_week':
				label.setAlignment(Qt.AlignRight)
			if code != 'next_week':
				hoLayout2.addItem(q.QSpacerItem(1, 1, q.QSizePolicy.Expanding,
				                                q.QSizePolicy.Minimum))
			label.linkActivated.connect(self.on_label_clicked)
			label.today = False

		return vertLayout


	def on_label_clicked(self, url):
		if self.date_filter == url:
			# disable filter when user clicks same label second time
			url = None
		self.date_filter = url
		for code, label in self.labels.items():
			if code == url:
				label._currentColor = 'orange'
			else:
				label._currentColor = None
			label.setText()
		self.signal_box_changed_2015.emit(object)

	def hasFilters(self): # Box_SmQuickFilters
		return False

	def __load_and_filters(): pass

	def get_filters(self, caller='?'):
		raise Exception('get_filters')
		filters = []
		if self.date_filter:
			filters.append(['SOLAN_QUCKLINK_HACK', 'is', self.date_filter])
		if self.unitCombo.currentIndex():
			filters.append(['sched_unit', 'is', self.unitCombo.currentIndex()])
##		if self.status:
##			filters.append(['SOLAN_STATUS_HACK', 'is', self.status])
		return filters

	def has_filters(self):
		return len(self.get_filters('has_filters')) > 0 or len(self.status) > 0

	def has_status_filters(self):
		return any([b.isChecked() for b in self.status_buttons.values()])


	def clear_selection(self, blockSignals=False, clearDateFilters=True):
		for k, butt in self.status_buttons.items():
			butt.blockSignals(True)
			butt.setChecked(False)
			butt.blockSignals(False)
		self.status = []

		qth.setValue(self.unitCombo, '', True)

		if clearDateFilters:
			self.date_filter = None
			for l in self.labels.values():
				l._currentColor = None
				l.setText()

		if not blockSignals:
			self.onChanged()

	def __settings(): pass

	#@qshot.catch_errors
	def saveBoxSettings(self, caller=''): # Box_SmQuickFilters
		return
		values = {}
		if self.date_filter:
			values['date'] = self.date_filter
##		if self.unitCombo.currentIndex():
##			values['unit'] = self.unitCombo.currentIndex()
		if self.status:
			values['status'] = self.status

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///solan_quickLinks', values)

	def boxSettings(self): # rename
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///solan_quickLinks', {})


	@qshot.catch_errors
	def applyBoxSettings(self): # Box_SmQuickFilters
		# This is called from sidebar after everything has been built, since we
		# need the taskfilters box to exist
		return
		settings = self.boxSettings()
		statuses = settings.get('status', [])
		for status in statuses:
			for k, butt in self.status_buttons.items():
				butt.blockSignals(True)
				butt.setChecked(k in statuses)
				butt.blockSignals(False)
			#self._on_status_buttons_clicked() # you fuckmonkey
		#settings['date']
		if 'date' in settings:
			self.labels[settings['date']].setActive(True)
			self.date_filter = settings['date']


def odd_boxes(self, boxes):	
	boxes.sm_misc = ('sm_misc', 'Shot Data')
	#boxes.sm_shoot_more = ('sm_shoot_more', 'Shoot')
	boxes.sm_vfx = ('sm_vfx', 'Vfx')


if __name__ == '__main__':
	SideBar._debug('CLEAR_LOGVIEW!')
##	sidebar._demo(SideBar, {'projectname': 'knutsen',
##	                        'project': {'code':'knutsen','id':409},
##	                        'name':'knutsen',
##	                        'page_type':'Shot'},
##	              )

	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':408},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
