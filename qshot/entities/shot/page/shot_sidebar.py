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
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons2
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.details_config as dconfig

import qshot.loggers as loggers
import qshot.config as CONFIG
_LOGNAME = loggers.get_logname(__file__)

LABEL_WIDTH = 65 # move to config

# Shot S:\pipeline\qscripts\qshot\qshot_2_3_6\qshot\gui
class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Shot)')

	def __init__(self, *args, **kwargs):
		self._debug2('shot_sidebar.SideBar.__init__')
		super(SideBar, self).__init__(*args, **kwargs)
		self._debug('')
		self.SOLAN_QUCKLINK_HACK = None
		self._debug2('shot_sidebar.SideBar.__init__ DONE')

	def add_items(self, seqlist_height=120):
		self._debug2('')
		from qshot.lib.dicts import odict
		boxes = odict()
		if self.config_page['project']['code'] == 'solan2':
			boxes.quickfilters = ('quickfilters', 'Schedule')

		boxes.seqlist = ('seqlist', 'Sequence')

		if self.config_page['projectname'] in ('solan','solan2','solan2_animatic2',
		                                       'solan2_animatic3','solan2_animatic35','solan2_animatic4'):
			boxes.sm_misc = ('sm_misc', 'Shot Data')
			boxes.sm_shoot_more = ('sm_shoot_more', 'Shoot')
			boxes.sm_vfx = ('sm_vfx', 'Vfx')
		elif self.config_page['projectname']=='knutsen':
			boxes.knutsen_box = ('knutsen_box', 'Knutsen')

		boxes.tasks = ('tasks', 'Tasks')

		box_order = self._settings.get('box_order', [])# or boxes.keys()
		if len(box_order) != len(boxes):
			box_order = boxes.keys()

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
			collapsed = code in ('sm_vfx','sm_shoot_more')

		if self.config_page['project']['code']=='solan2'\
		   and code=='tasks' and collapsed is None:
			collapsed = True

		if code == 'quickfilters':
			box = SolanQuickLinks(self, 'solan2_quickfilters')
##			box.signal_change_task_status.connect(self._change_task_status)
			box.signal_box_changed_2015.connect(self._change_task_status)

		if code == 'seqlist':
			import qshot.gui.pages.sidebar_seqlist as sb
			box = sb.Box_SeqList(self,
			                     self._projectname,
			                     height=250,
			                     config_page=self.config_page,
			                     _WIDGETNAMEX = self._WIDGETNAMEX+'/seqlist',
			                     objectName = self._WIDGETNAMEX+'/seqlist')
		elif code == 'knutsen_box':
			box = Box_Knutsen(self, self.page_type, self._projectname)
		elif code == 'sm_misc':
			box = Box_SolanMisc(self, self.page_type, self._projectname)
		elif code == 'sm_shoot_more':
			box = Box_SolanShoot(self, self.page_type, self._projectname)
		elif code == 'sm_vfx':
			box = Box_SolanVfx(self, self.page_type, self._projectname)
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
		loggers.time_build(tm, '   Sidebar added box '+code)

	def _setupBoxSignals(self):
		for code, box in self.boxes.items():
			if code!='quickfilters':
##				print '>>>>>>>>',code,box
				box.signal_box_changed_2015.connect(
				    lambda *x: self._emit_filters_changed(*x))
			self.accordions[code].clear_selection.connect(
			    lambda b=box: b.clear_selection(False))

		if 'tasks' in self.boxes and 'quickfilters' in self.boxes:
			self.boxes['tasks'].signal_box_changed_2015.connect(lambda *x: \
			                                                    self.boxes['quickfilters'].clear_selection(blockSignals=True,
			                                                                                               clearDateFilters=False))

	def _emit_filters_changed(self, *x, **xx):
		self._info('')
		self.set_accordion_clearButton()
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
		self.boxes['tasks'].clear_selection(blockSignals=True)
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
		self.boxes['seqlist'].clear_selection(blockSignals=True)
		self.boxes['tasks'].clear_selection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].set_values(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


	def has_filters(self):
		self._debug2('')
		return any([box.has_filters() for box in self.boxes.values()])


	def get_filters(self, called_from='?'):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters
##		ID = filters['uid'] # this should be defined elsewhere, just ONE place

		if filters.pop('custom_search_filter', None):
			return filters

		if hasattr(self, 'custom_search_checkbox')\
		   and self.custom_search_checkbox.isChecked():
			key, value = self.custom_search.text().split(':')
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [[key, 'is', value.split(',')]]}
			return filters

		sequences = self.boxes['seqlist'].content.selected_entities()

		if 'tasks' in self.boxes:
			linked_tasks = self.boxes['tasks'].content.get_values()
			#WHAT THE FLYING FUCK!
			if linked_tasks \
			   and 'quickfilters' in self.boxes \
			   and self.boxes['quickfilters'].has_status_filters():
				# hacky business - need to use 'any' operator if user has
				# selected shoot AND clean/comp buttons
				# Todo: Disable TaskBox while QuickFilters are active
				# ToDoDo: Have a hidden TaskBox that QuickFilters can use
				# ToDoDoDo: Don't depend on TaskBox at all
				# ToDoDoDoDo: Why 'any' queries so goddamn slow
				values = self.boxes['quickfilters'].status
				status_shoot = [x for x in values \
				                if x in ('shoot_wtg','shoot_ip','shoot_fin')]
				if status_shoot and ('clean_ip' in values or 'comp_ip' in values)\
				   or sorted(values)==['clean_ip', 'comp_ip']:
					linked_tasks['operator'] = 'any'
				else:
					linked_tasks['operator'] = 'all'


##				import pprint
##				print '-'*80
##				print 'shot.Sidebar.get_filters()'
##				pprint.pprint(linked_tasks)
##				print '-'*80

		else:
			# no tasks in movie page, which inherits this
			linked_tasks = None
		#filters['deleted'] = not self.hide_deleted.isChecked()

##		if sequences:
##			filters['sequences'] = sequences
		if linked_tasks:
			filters['linked'] = {'Task': linked_tasks}
		del(linked_tasks)

		filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		filters['conditions'] = {'operator': 'all', 'conditions': []}
		# todo 2015-05-12: Find boxes automatically
		if 'sm_vfx' in self.boxes:
			vfx_conditions = self.boxes['sm_vfx'].get_filters('SideBar.get_filters') # old get_filters
			if vfx_conditions:
				filters['conditions']['conditions'].append(vfx_conditions)

			# SOLAN MISC SHOT SEARCHES
			shot_data_conditions = self.boxes['sm_misc'].getFilters('SideBar.get_filters')
			if shot_data_conditions:
				filters['conditions']['conditions'].append(shot_data_conditions)

			shoot_conditions = self.boxes['sm_shoot_more'].getFilters('SideBar.get_filters')
			if shoot_conditions:
				filters['conditions']['conditions'].append(shoot_conditions)

		elif 'knutsen_box' in self.boxes:
			knut_conditions = self.boxes['knutsen_box'].getFilters('SideBar.get_filters')
			if knut_conditions:
				filters['conditions']['conditions'].append(knut_conditions)


		def solan_lalala(filters):
			quick_conditions = self.boxes['quickfilters'].get_filters('SideBar.get_filters')
			if quick_conditions:
				filters['conditions']['conditions'].extend(quick_conditions)

			# filthy hacking to make sure seqlist lights up in pretty blue if this
			# is still initial load and something has been selected
			if filters.get('sequences'):
				self.accordions['seqlist'].setShowClearButton(True, repaint=True)

			return filters

		if self.config_page['page_type']=='Shot' and self.config_page['project']['code']=='solan2':
			if 'qshot-dev' in __file__:
				filters = solan_lalala(filters)
			elif self.config_page['page_type']=='Shot':
				try:
					filters = solan_lalala(filters)
				except:
					pass

		if not filters['conditions']['conditions']:
			del(filters['conditions'])
		return filters


	def _on_clear_taskfilters(self, *x):
		self._debug2('')
		self.taskfilters.clear()
		self.sidebar_filters_changed.emit()


	def fill_seqlist(self, sequences):
		self._debug2('')
		if CONFIG.BETA_DELAYED_BUILD:
			if not self.boxes: # delayed load
				self.SEQUENCES = sequences
			else:
				self.boxes['seqlist'].content.fill(sequences)
		else:
			self.boxes['seqlist'].content.fill(sequences)
			if self.boxes['seqlist'].has_filters():
				# ugly hacking to get accordion highlight to work
				# refactor needed
				self.accordions['seqlist'].setShowClearButton(True, repaint=True)

	def add_comments_filter(self):
		self._debug2('')
		self.gui.field_comments_placeholder.hide()
		self.field_comments = PlainTextEdit(self)
		self.field_comments.setFixedHeight(40)
		self.gui.verticalLayout_4.addWidget(self.field_comments)



class Box_Knutsen(sidebar_box2.Box_FilterRows):
	_settings_name = 'knutsen_box'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Knutsen')

	def build(self):
		self._debug2('')
		super(Box_Knutsen, self).build()

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		entries = [
		    ['sm_breakdown_status', 'Fix Shots',  ['is','is_not'], qshot.KNUTSEN_FIX_SHOT] ]
		return self._add_any_none_to_entries(entries)



class Box_SolanShoot(sidebar_box2.Box_FilterRows):
	_settings_name = 'solan_shoot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SolanShoot')

	def entries(self):
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')

		TIP = {
		    'sched_date': ('The date that the shot is supposed to start shooting. '
		                   'This is set by Hugo in the Schedule editor. '
		                   "This may be different from the <i>Shoot Started</i>, "
		                   'which is set automatically when the first frame is taken'),
		    'shoot_started': ('The date that the shot is supposed to start shooting. '
		                      'This is set by Hugo in the Schedule editor. '
		                      "This may be different from the <i>Shoot Started</i>, "
		                      'which is set automatically when the first frame is taken'),
		    'shoot_finished':('The time the <b>first</b> frame was taken on the shot. This is set '
		                      'automatically by Qshot, and should not be confused with <i>Scheduled Start</i>, '
		                      'which is set by Hugo')}

		entries = [
		    self._makeEntry('sched_anim',  'Animator',    dconfig.ANIMATORS),
		    self._makeEntry('sched_unit',  'Unit',        [str(i) for i in range(1, 12)]),
		    self._makeEntry('shoot_week',  'Shoot Week',  [str(i) for i in range(1, 41)]),
		    self._makeEntry('comp_week',   'Comp Week',   [str(i) for i in range(8, 50)]),		    
		    self._makeEntry('rotate',      'Rotate',   ['0','180']),
		    self._makeEntry('xsheet_audio_offset', 'XsheetOffset',   ['0','10']),

		    self._makeEntry('sched_date', 'Scheduled',  
		                    widgetType='date',  tip=TIP['sched_date'], 
		                    start=dt.date(2014,8,1), end=dt.date(2015,7,1)),

		    self._makeEntry('shoot_started', 'Shoot Start',  
		                    widgetType='date',  tip=TIP['shoot_started'], 
		                    start=dt.date(2014,8,1), end=dt.date(2015,7,1)),

		    self._makeEntry('shoot_finished', 'Shoot End',  
		                    widgetType='date', tip=TIP['shoot_finished'], 
		                    start=dt.date(2014,8,1), end=dt.date(2015,7,1)),

		    self._makeEntry('audio_created', 'Xsheet Date', 
		                    widgetType='date',  
		                    defaultDate=dt.date(2015,3,1)),

		    self._makeEntry('xsheet_created',  'Audio Date',  
		                    widgetType='date',  
		                    defaultDate=dt.date(2015,3,1))
		]
		return entries



class Box_SolanMisc(sidebar_box2.Box_FilterRows):
	_settings_name = 'solan_misc'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SolanMisc')

	def build(self):
		self._debug2('')

		# TEXT SEARCH
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		# Tags
		self._build_tags_field(api_cache, project_id)

		# Text search combo
		self._build_textSearchj_field()
		self.mainLayout.addWidget(Separator())

		# Misc search combos
		super(Box_SolanMisc, self).build()

	def entries(self):
		entries =  [
		    self._makeEntry('location',        'Set',        dconfig.SETS),
		    self._makeEntry('sm_puppet',       'Puppet',     dconfig.PUPPETS_ONLY,  ['contains','not_contains']),
		    self._makeEntry('sm_puppet_count', 'Pup. Count', map(str, range(0,15))),
		    self._makeEntry('sm_prop_anim',    'Prop',       dconfig.PROP,          ['contains','not_contains']),
		    self._makeEntry('time_of_day',    'Time of Day', dconfig.TIME_OF_DAY),
		    self._makeEntry('splitscreen',    'Splitscreen', ['Tv Split','Extra Shot'])
		]
		return entries

	def get_filters(self, called_from='?'):
		return {}
		entries = self.getValues()

		import qshot.gui.pages.details_config as dconfig
		searchText = self.textSearch.text()
		if searchText:
			name = qth.getValue(self.textSearchCombo)
			code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is_null', None])
			else:
				entries.append([code, 'contains', searchText])
		if qth.getComboValue(self.f_tagstr):
			entries.append(['tagstr', 'contains', qth.getComboValue(self.f_tagstr)])
		if entries:
			filters = {
			    'operator': 'all',
			    'hello': 'shot_solan_filters',
			    'conditions': entries
			}
		else:
			filters = {}
##		if ID:
##			self.current_filters = filters
		return filters


	def _build_textSearchj_field(self):
		self.textSearchCombo = q.QComboBox()
		self.textSearchCombo.setFocusPolicy(Qt.NoFocus)
		for name, code in dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchCombo.addItem(name)
		self.textSearchCombo.setCurrentIndex(1)
		self._add_label_widget_pair('Search Text', self.textSearchCombo)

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
		self.textSearchCombo.currentIndexChanged.connect(onChangeSearchColumn)

		tip = ('Search for text in given field.\n'
		       'Use * for wildards.\n'
		       'Enter * to search for all shots with text in given field.\n'
		       'Enter / to search for all shots with no text in given field.')
		self.textSearch.setToolTip(tip)
		self.textSearchCombo.setToolTip(tip)


	def _build_tags_field(self, api_cache, project_id):
		tags = api_cache.Tags.get('Shot', project_id)
		self.f_tagstr = self._build_comboBox(tags)
		row = self._add_label_widget_pair('Tags', self.f_tagstr, True)
		icon = q.QPushButton('')
		icon.setFlat(True)
		icon.setIcon(qicons2.qshot.Tag.getQIcon())
		icon.setMaximumWidth(16)
		row.layout().insertWidget(0, icon)
		row.label.setMinimumWidth(50)
		row.label.setMaximumWidth(50)


	@qshot.catch_errors
	def save_settings(self):
		qsettings, data = super(Box_SolanMisc, self).save_settings()
		more_values = {'tagstr':             [qth.getValue(self.f_tagstr), None],
		               'textSearch':        [qth.getValue(self.textSearch), None],
		               'textSearchCombo': [qth.getValue(self.textSearchCombo), None]}
		for k,v in more_values.items():
			if v[0]:
				data[k] = v
		qsettings.setValue('widgets///'+self._settings_name, data)


		import pprint
		self.setToolTip('<pre>%s\n\n%s</pre>' % (pprint.pformat(self.get_filters()),
		                                         pprint.pformat(data)))
		return qsettings, data


##	@qshot.catch_errors
##	def apply_settings(self):
##		from qshot.qt.qthelpers import getValue
##		settings = super(Box_SolanMisc, self).apply_settings()
####		more_widgets = {'tagstr':             [self.f_tagstr, None],
####		                'text_search':        [self.textSearch, None],
####		                'text_search_column': [self.textSearchCombo, None]}
####		for key, widget in more_widgets.items():
####			if settings.get(key) is not None:
####				if hasattr(widget, 'setValue'):
####					widget.setValue(settings[key], True)
####				else:
####					qth.setValue(widget, settings[key], True)
##		self.textSearch.updateClearButton(settings.get('textSearch'))



class Box_SolanVfx(sidebar_box2.Box):
	_settings_name = 'shot_solan_vfx'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SolanVfx')

	def build(self):
		self._debug2('')
		super(Box_SolanVfx, self).build()
		import qshot.ui.shot_form_sm_search_vfx_ui as ui

		Frame = q.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(q.QComboBox.NoInsert)

		self.widgets = []
		self.statefulWidgets = {
		    'sm_mattepaint': [self.gui.f_sm_mattepaint, None],
		    'sm_vfx': [self.gui.f_sm_vfx, '']
		}

		import qshot.gui.pages.details_config as cnf
		self.gui.f_sm_mattepaint.fill(cnf.MATTEPAINT, firstEmpty=True)

		# todo: either override all widgets, or make a single
		# setValueSignalFactoryThingamaboob function for all widget types
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, q.QCheckBox):
				widget.clicked.connect(lambda *x: self.onChanged())
				self.widgets.append(widget)
				if name.startswith('f_'):
					name = name[2:]
				self.statefulWidgets[name] = [widget, False]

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

##		butt1 = q.QPushButton('Save Settings')
##		butt1.clicked.connect(lambda *x: self.save_settings())
##		self.mainLayout.addWidget(butt1)
##
##		butt2 = q.QPushButton('Apply Settings')
##		butt2.clicked.connect(lambda *x: self.apply_settings())
##		self.mainLayout.addWidget(butt2)



	def get_filters(self, called_from='?'):
		comparision = self.comparision()
##		match_how = 'all'
##		if self.gui.rb_match_any.isChecked():
##			match_how = 'any'

		entries = []
		for name, widget in self.gui.__dict__.items():
			name = name.replace('f_','')
			if isinstance(widget, q.QCheckBox) and widget.isChecked():
				entries.append(([name, comparision, True]))

		searchText = self.gui.f_sm_vfx.text()
		if searchText == '/':
			entries.append(['sm_vfx', 'is_null', None])
		elif searchText:
			entries.append(['sm_vfx', 'contains', searchText])

		if self.gui.f_sm_mattepaint.getValue():
			entries.append(self.gui.f_sm_mattepaint.getCondition())

		if entries:
			result = {
			    qshot.CONDITION_GROUP_OPERATOR: self.operator(),
			    qshot.CLAUSES: entries
			}
			return result
		return {}
	get_values = get_filters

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
			raise ValueError("comparision not in ('is','is not')")
		qth.setComboValue(self.gui.combo_comparison, comparision, blockSignals)

	def has_filters(self):
		self._debug2('')
		return len(self.get_filters('has_filters')) > 0

	@qshot.catch_errors
	def save_settings(self):
		q = qshot
		filters = self.get_filters()
		data = {
		    'enabled':     True,
		    'comparision': self.comparision(), # comparision
		    'operator':    self.operator(), # operator
		    'clauses':     filters.get('conditions',[]) # conditions
		}
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)

		import pprint
		self.setToolTip('<pre>%s</pre>' % pprint.pformat(filters))
		return qsettings, data

	@qshot.catch_errors
	def apply_settings(self, blockSignals=True):
		import qshot.qt.qthelpers as qth
		settings = QtCore.QSettings(*qshot.__id__)\
		    .value('widgets///'+self._settings_name, {})
		clauses = dict((x[0], x[2]) for x in settings['clauses'])

		self.setOperator(settings.get('operator'), True)
		self.setComparision(settings.get('comparision'), True)

		for name, (widget, default) in self.statefulWidgets.items():
			if name in clauses:
				qth.setValue(widget, clauses[name], True, True)
			else:
				qth.setValue(widget, default, True, True)

		if not blockSignals:
			#self.onChanged()
			raise ArithmeticError('wasnt supposed to happen')

##class Box_VersionFilters(sidebar.Box):
##    _info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_VersionFilters')
##
##    def build(self):
##        self._debug2('')
##        super(Box_VersionFilters, self).build()
##        import qshot.gui.ui.scratch.filter_versions_ui as v_ui
##
##        Frame = q.QFrame()
##        self.mainLayout.addWidget(Frame)
##        ui = v_ui.Ui_Frame()
##        ui.setupUi(Frame)


##class Box_TakeFilters(sidebar.Box):
##    _info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_TakeFilters')
##
##    def build(self):
##        self._debug2('')
##        super(Box_TakeFilters, self).build()
##        import qshot.gui.ui.scratch.filter_takes_ui as v_ui
##
##        Frame = q.QFrame()
##        self.mainLayout.addWidget(Frame)
##        ui = v_ui.Ui_Frame()
##        ui.setupUi(Frame)


##class Box_QubeFilters(sidebar.Box):
##    _info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_QubeFilters')
##    def build(self):
##        self._debug2('')
##        super(Box_QubeFilters, self).build()
##        import qshot.gui.ui.scratch.filter_qube_ui as v_ui
##
##        Frame = q.QFrame()
##        self.mainLayout.addWidget(Frame)
##        ui = v_ui.Ui_Frame()
##        ui.setupUi(Frame)



class LinkLabel(q.QLabel):
	linkColor = 'rgb(200,200,200)'
	def __init__(self, parent, url, text, width):
		super(LinkLabel, self).__init__(parent)
		self._selected = False
		#self.setAttribute(Qt.WA_Hover)
		self.setMouseTracking(True)
		#self.linkActivated.connect(self.magickLINKSclickeddd)
		self._url = url
		self._text = text
		self._currentColor = None
		self.setText()
		self.setMaximumWidth(width)
		#self.setFlat(True)

	def setText(self, color=None):
		if self._url == 'clear':
			color = 'yellow'
		elif self._currentColor:
			color = self._currentColor
		else:
			color = color or self.linkColor
		#decoration = ('decoration:none','')[color=='lightBlue']
		super(LinkLabel, self).setText('<a href="%s" style="color:%s;">%s</a>' \
		                               % (self._url,color,self._text))# background-color:blue

	def mousePressEvent(self,event):
		super(LinkLabel, self).mousePressEvent(event)
		self._currentColor = 'orange'
		self.setText()

	def enterEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText('lightBlue')

	def leaveEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText()

	def setActive(self, state):
		self._currentColor = 'orange'
		self.setText()


class DateEdit(q.QDateEdit):
	clicked = QtCore.pyqtSignal()
	def __init__(self, parent):
		super(DateEdit, self).__init__(parent)
		self.setMinimumSize(QtCore.QSize(88, 0))
		self.setMaximumSize(QtCore.QSize(88, 16777215))
		self.setCalendarPopup(True)
		import datetime as dt
		self.setDate(dt.datetime.now())
		self.setDisplayFormat('MMM d')
		self._isEnabled = False
		#self.lineEdit.mousePressEvent = lambda

		class LineEdit(q.QLineEdit):
			clicked = QtCore.Signal()
			def mousePressEvent(self, event):
				super(LineEdit, self).mousePressEvent(event)
				self.clicked.emit()
		self.setLineEdit(LineEdit())

		self.lineEdit().clicked.connect(lambda: self.setEnabled(True))

	def mousePressEvent(self, event):
		super(DateEdit, self).mousePressEvent(event)
		self.setEnabled(True)


	def setEnabled(self, state):
		if label.today:
			self.setStyleSheet(['color:grey;font-weight:bold',''][state])
		self._isEnabled = state

class QuickFilterButton(q.QPushButton):
	signal_clicked = QtCore.Signal()
	signal_toggle = QtCore.Signal(str)

	def __init__(self, parent, what, label, icon):
		super(QuickFilterButton, self).__init__(parent)
		self.what = what
		self.setStyleSheet("""QPushButton {
				                    padding-top: 4px;
				                    padding-bottom: 4px;
				                    padding-left: 5px;
				                    /*padding-right: 1px;*/
				                    background: rgb(85,85,85);
				                    color: #FFF;
				                    border: solid 1px #20538D;
				                    border-radius: 4px;
				                 }
				                QPushButton::hover {
				                    background: rgb(99,99,99);
				                 }
				                QPushButton::checked {
				                    background: green;
				                    color: white;
				                 }""")
		self.setIcon(icon)
		self.setCheckable(True)
		self.setText(label)
		self.clicked.connect(self.onClicked)
		self.setFocusPolicy(Qt.NoFocus)

	def onClicked(self, *x):
		if q.QApplication.keyboardModifiers() in (Qt.AltModifier, Qt.ControlModifier):
			print 'ALT KEY DOWN'
			self.signal_toggle.emit(self.what)
		else:
			self.signal_clicked.emit()



import qshot.qt.qthelpers as qth
class SolanQuickLinks(sidebar_box2.Box):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SolanQuickLinks')

	def __init__(self, *args, **kwargs):
		super(SolanQuickLinks, self).__init__(*args, **kwargs)
		self.date_filter = None
		self.status = []
		self._WIDGETNAMEX = 'solan_quickfilters'
		self.DICT = self.__dict__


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

		if CONFIG.NUKE_FILTERBUTTONS:
			def statusFilterButton(layout, label, what, icon):
				b = QuickFilterButton(self, what, label, icon)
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
		else:
			b = self.status_ip = q.QPushButton(' Shooting ')
			#b.setEnabled(False)
			b.setCheckable(True)
			b.clicked.connect(lambda *x: self._on_status_buttons_clicked()) # _on_status_changed
			b.setIcon(qicons2.shotgun.ip.getQIcon())
			firstRow.addWidget(b)

			b = self.status_apr_fin = q.QPushButton(' Apr/Fin ')
			#b.setEnabled(False)
			b.setCheckable(True)
			b.clicked.connect(lambda *x: self._on_status_buttons_clicked()) # _on_status_changed
			b.setIcon(qicons2.qshot.sg_task.getQIcon())
			firstRow.addWidget(b)
			for b in (self.status_ip, self.status_apr_fin):
				b.setStyleSheet("""QPushButton {
				                    padding: 4px;
				                    padding-left: 7px;
				                    padding-right: 7px;
				                    background: rgb(85,85,85);
				                    color: #FFF;
				                    border: solid 1px #20538D;
				                    border-radius: 4px;
				                 }
				                QPushButton::hover {
				                    background: rgb(99,99,99);
				                 }
				                QPushButton::checked {
				                    background: green;
				                    color: white;
				                 }""")



	def _on_status_buttons_clicked(self, blockSignals=False, toggle=False, what='', processEvents=True):
		if CONFIG.NUKE_FILTERBUTTONS:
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
		else:
			self.status = []
			if self.status_ip.isChecked():
				self.status.extend(['ip','hld'])
			if self.status_apr_fin.isChecked():
				self.status.extend(['apr','fin'])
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
			label = LinkLabel(self, code, name, 45)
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
			label = LinkLabel(self, code, name, 70)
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


	def get_filters(self, called_from='?'):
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


	@qshot.catch_errors
	def save_settings(self):
		values = {}
		if self.date_filter:
			values['date'] = self.date_filter
##		if self.unitCombo.currentIndex():
##			values['unit'] = self.unitCombo.currentIndex()
		if self.status:
			values['status'] = self.status

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///solan_quickLinks', values)

	def get_saved_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///solan_quickLinks', {})


	@qshot.catch_errors
	def apply_settings(self):
		# This is called from sidebar after everything has been built, since we
		# need the taskfilters box to exist
		settings = self.get_saved_settings()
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







##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = DateFilter(None, config={
##	                           'code':  'comp_week',   
##	                           'label': 'Shoot Date',   
##	                           'operator': ['before', 'on', 'after'], 
##	                           'type':  'date',
##	                           'start':  dt.date(2014,8,1),
##	                           'end':    dt.date(2015,7,1)})
##	widget.show()
##	app.exec_()

if __name__ == '__main__':
##	sidebar._demo(SideBar, {'projectname': 'knutsen',
##	                        'project': {'code':'solan2','id':408},
##	                        'name':'solan2',
##	                        'page_type':'Shot'},
##	              )

	SideBar._debug('CLEAR_LOGVIEW!')
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':408},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
