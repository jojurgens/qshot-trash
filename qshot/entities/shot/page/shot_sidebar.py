__all__ = ['Box_FilterRows', 'Box_Knutsen', 'Box_SmShoot',
           'Box_SmShotData', 'Box_SmVfx', 'Box_SolanOffline', 'ClearableComboWidget',
           'DateEdit',  'Separator', 'SideBar']

import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True


import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.help
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
from qshot.gui.pages.filterwidgets import ClearableComboWidget
import qshot.config.projects as config_projects
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.sidebar_filters_compat as sidebar_filters_compat
import qshot.sm.gui.shotform_config as dconfig
import qshot.entities.shot.page.shot_sidebar_scratch as scratch
import qshot.gui.pages.filterwidgets as filterwidgets
import qshot.config.projects as config_projects
from qshot.entities.shot.page.shot_sidebar_qube import Box_Qube

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
import qshot._shameful_hacks as shame


class SideBar(sidebar.SideBar):
	page_type = 'Shot'

	_debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	_debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
               if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	_log = loggers.register_logger(_LOGNAME+'SideBar') # oh just clean this shit up, man

	def __init__(self, *args, **kwargs):
		self._stopMotion = kwargs['config_page']['project'].get('technique') == 'Stop Motion'
		super(SideBar, self).__init__(*args, **kwargs)
		self.SOLAN_QUCKLINK_HACK = None

	def add_items(self, seqlist_height=120):
		self._debug2('')
		from qshot.lib.dicts import odict
		boxes = odict()
		if self._stopMotion:
			boxes.quickfilters = ('quickfilters', 'Schedule')

		boxes.seqlist = ('seqlist', 'Sequence')

		if self._stopMotion:
			boxes.sm_misc = ('sm_misc', 'Shot Data')
			boxes.sm_shoot_more = ('sm_shoot_more', 'Shoot')
			boxes.sm_vfx = ('sm_vfx', 'Vfx')
		elif self.config_page['projectname']=='odd':
			scratch.odd_boxes(self, boxes) # easier merge to 3.0
		elif self.config_page['projectname']=='elias':
			scratch.elias_boxes(self, boxes) # easier merge to 3.0
		elif self.config_page['projectname']=='knutsen':
			boxes.knutsen_box = ('knutsen_box', 'Knutsen')
		elif self.config_page['projectname']=='knerten4':
			scratch.knerten_boxes(self, boxes) # easier merge to 3.0
		#elif self.config_page['projectname']=='sabeltann':
		#	boxes.version_date = ('version_date', 'Version Date')
		elif config_projects.link_asset_seq or config_projects.link_asset_shot:
			boxes.sm_misc = ('sm_misc', 'Shot Data')
		boxes.version_date = ('version_date', 'Version Date')

		if self.config_page['projectname'] in ('elias','kutoppen','solan3','pode'):
			boxes.qube = ('qube', 'Qube')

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
		if collapsed is None:
			# default collapse some boxes
			collapsed = code in ('sm_vfx','sm_shoot_more')

		if code == 'quickfilters':
			# 2016-09-04 moved quicksearch
			import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
			box = quicksearch.Box_SmQuickFilters(self, 'solan2_quickfilters')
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
		elif code == 'version_date':
			import qshot.entities.task.page.task_sidebar_box as taskbox
			box = taskbox.DateBox2(self)
		elif code == 'sm_misc':
			box = Box_SmShotData(self, self.page_type, self._projectname)
		elif code == 'sm_offline':
			box = Box_SolanOffline(self, self.page_type, self._projectname)
		elif code == 'sm_shoot_more':
			box = Box_SmShoot(self, self.page_type, self._projectname)
		elif code == 'sm_vfx':
			box = Box_SmVfx(self, self.page_type, self._projectname)
		elif code == 'qube':
			box = Box_Qube(self, self.page_type, self._projectname)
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
			shame._obfuscate_ShotSidebar__accordionClearSelection(self, box, code)
			#self.accordions[code].clear_selection.connect(
			#	lambda b=box: b.clear_selection(blockSignals=False))

		if 'tasks' in self.boxes and 'quickfilters' in self.boxes:
			self.boxes['tasks'].signal_box_changed_2015.connect(lambda *x: \
						                                        self.boxes['quickfilters'].clear_selection(blockSignals=True,
						                                                                                   clearDateFilters=False))

	def _change_task_status(self, status, blockSignals=False):
		self._debug('')
		# 2016-09-04 moved quicksearch
		import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
		quicksearch._sidebar_setTaskStatus(self, status, blockSignals)


	def _change_task_status2(self, steps_statuses,
		                     blockSignals=False): # @2qr2-1
		"""Only used by task_status window"""
		self._debug('')
		# Do NOT clear selist selectuon
		## self.boxes['seqlist'].clear_selection(blockSignals=True)
		self.boxes['tasks'].clear_selection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].set_values(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


	def has_filters(self):
		self._debug2('')
		box_has_filters = any([box.has_filters() for box in self.boxes.values()])
		filters = self.get_filters()
		return box_has_filters or filters.get('text_search','').strip() != ''



	def get_filters(self, caller='?'):
		if 'qshot-dev' in __file__:
			reload(scratch)
		return scratch.ShotSidebar_getFilters(self, caller)

	def __get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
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
				# 2016-09-04 moved quicksearch
				import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
				quicksearch._sidebar_get_quickfilters(self, linked_tasks)
				"""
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
				"""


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
			vfx_conditions = self.boxes['sm_vfx'].get_filters('SideBar.get_filters')
			if vfx_conditions:
				filters['conditions']['conditions'].append(vfx_conditions)

		# SOLAN MISC SHOT SEARCHES
		if 'sm_misc' in self.boxes:
			shot_data_conditions = self.boxes['sm_misc'].get_filters('SideBar.get_filters')
			if shot_data_conditions:
				filters['conditions']['conditions'].append(shot_data_conditions)

		if 'qube' in self.boxes:
			shot_data_conditions = self.boxes['qube'].get_filters('SideBar.get_filters')
			if shot_data_conditions:
				filters['conditions']['conditions'].append(shot_data_conditions)

		if 'sm_shoot_more' in self.boxes:
			shoot_conditions = self.boxes['sm_shoot_more'].get_filters('SideBar.get_filters')
			if shoot_conditions:
				filters['conditions']['conditions'].append(shoot_conditions)

			if 'sm_offline' in self.boxes:
				shoot_conditions = self.boxes['sm_offline'].get_filters('SideBar.get_filters')
			if shoot_conditions:
				filters['conditions']['conditions'].append(shoot_conditions)

		if 'knutsen_box' in self.boxes:
			knut_conditions = self.boxes['knutsen_box'].get_filters('SideBar.get_filters')
			if knut_conditions:
				filters['conditions']['conditions'].append(knut_conditions)

		if self._stopMotion and self.config_page['page_type']=='Shot':
			# very hacky
			import qshot.entities.shot.page.shot_sidebar_scratch as scr
			quickfilters = scr.get_sm_quickFilters(self, filters)
			if quickfilters:
				filters['conditions']['conditions'].extend(quickfilters[0])
				if quickfilters[1]:
					filters['linked'] = {'Task': quickfilters[1]}

		if not filters['conditions']['conditions']:
			del(filters['conditions'])
		return filters


	def _on_clear_taskfilters(self, *x):
		self._debug('')
		self.taskfilters.clear()
		self._emit_filters_changed.emit()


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


##	def set_seqnames(self, sequences, blockSignals=True):
##		self._debug2('')
##		self.boxes['seqlist'].set_value(sequences, blockSignals)


	def add_comments_filter(self):
		self._debug2('')
		self.gui.field_comments_placeholder.hide()
		self.field_comments = PlainTextEdit(self)
		self.field_comments.setFixedHeight(40)
		self.gui.verticalLayout_4.addWidget(self.field_comments)



class Box_FilterRows(sidebar_box2.Box):
	"""oogga boogaa"""
	_debug = loggers.register_logger(_LOGNAME+'.Box_SeqList').debug

	def __init__(self, *args, **kwargs):
		self._debug('')
		super(Box_FilterRows, self).__init__(*args, **kwargs)
		self.setContentsMargins(0,0,0,0) # l t r b
		self.mainLayout.setContentsMargins(5,10,0,10) # l t r b

	def entries(self):
		"""Config for what combos to show in box"""
		return []

	def _add_any_none_to_entries(self, entries):
		for i, x in enumerate(entries):
			if entries[i][0] not in ('subshots','rotate'):
				# Hack - should have more config data in entry list. Fi in 3.0
				entries[i][3] = ['- None','- Any'] + list(entries[i][3])
		return entries

	def __getClearableComboFilters(self):
		return sidebar_filters_compat._Box_FilterRows__getClearableComboFilters(self)


	def get_filters(self, caller='?'):
		#entries = self._getClearableComboFilters()
		entries = sidebar_filters_compat._Box_FilterRows__getClearableComboFilters(self)
		if entries:
			filters = {
				'operator': 'all',
				'hello': 'shot_solan_filters',
				'conditions': entries
			}
		else:
			filters = {}
		return filters


	def has_filters(self):
		self._debug('')
		filters = self.get_filters('has_filters')
		if not filters:
			return False
		try:
			return not all([f[2] == '' for f in filters['conditions']])
		except KeyError:
			# Stupid hack fix - this breaks with custom search on subshots
			# The subshots filters need to be implemented properly, so let's just
			# pretend like nothing happened for now $948349
			return True


	def _build_comboBox(self, values):
		combo = QtGui.QComboBox(self)
		combo.setFocusPolicy(Qt.NoFocus)
		combo.addItem('')
		for v in values:
			combo.addItem(v)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)
		height = len(values)*14
		if height > 666:
			height = 666
		combo.setFixedWidth(170)
		combo.view().setMinimumHeight(height)
		combo.currentIndexChanged.connect(lambda *x: self.onChanged())
		return combo


	def _buildComboWidget(self, code, label, operator, data, checkable=False):
		comboWidget = ClearableComboWidget(self, label, data, checkable,
				                           comboWidth=135,
				                           operator=operator,
				                           objectName=code)
		comboWidget.currentIndexChanged.connect(
			lambda *x: self.onChanged())
		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+code, comboWidget)
		pname = self.parent().config_page['projectname']
		return comboWidget



	@qshot.catch_errors
	def save_settings(self):
		data = {}
		for k in [x[0] for x in self.entries()]:
			widget = getattr(self, 'f_'+k)
			value = widget.getValue()
			data[k] = [value, widget.operatorButton.isChecked()]

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)

		import pprint
		self.setToolTip('<pre>%s\n\n%s</pre>' \
				        % (pprint.pformat(self.get_filters('save_settings>setToolTip')),
				           pprint.pformat(data)))
		return qsettings, data


	@qshot.catch_errors
	def apply_settings(self):
		settings = QtCore.QSettings(*qshot.__id__)\
			.value('widgets///'+self._settings_name, {})
		for key, (value, operatorButtonChecked) in settings.items():
			#settings.pop(key)
			widget = getattr(self, 'f_'+key, None)
			if not widget:
				widget = getattr(self, key, None)
			if not widget:
				continue
			if hasattr(widget, 'setValue'):
				widget.setValue(value, True)
			elif isinstance(widget, QtGui.QComboBox):
				qth.setComboValue(widget, value, blockSignals=True, addMissing=False)
			if operatorButtonChecked:
				widget.setOperator(operatorButtonChecked,
								   blockSignals=True, setChecked=True)
		return settings


class Box_Knutsen(Box_FilterRows):
	_debug = loggers.register_logger(_LOGNAME+'.Box_Knutsen').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Knutsen'
		super(Box_Knutsen, self).__init__(parent, *args, **kwargs)

	def build(self):
		self._debug('')
		super(Box_Knutsen, self).build()

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		"""Config for what combos to show in box"""
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		entries = [
			['sm_breakdown_status', 'Fix Shots',  ['is','is_not'], qshot.KNUTSEN_FIX_SHOT] ]
		return self._add_any_none_to_entries(entries)


class Box_SolanOffline(Box_FilterRows):
	_debug = loggers.register_logger(_LOGNAME+'.Box_SolanOffline').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_SolanOffline'
		super(Box_SolanOffline, self).__init__(parent, *args, **kwargs)

	def build(self):
		self._debug('')
		super(Box_SolanOffline, self).build()

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		"""Config for what combos to show in box"""
		isIsNot = ['is','is_not']
		entries = [
			['sm_crop',   'Offline',      isIsNot, ['wtg', 'rdy', 'rej', 'ip', 'use_cleanup', 'deflickered','autocrop', 'omt', 'hld', 'unknown', 'apr', 'fin']],
			['lut',       'Lut',          isIsNot, ['Exterior','Interior','Night']],
			['sm_anim2',  'Anim 2',       isIsNot, ['yes','no']],
			['sm_take_count',  'Take Count',  isIsNot, ['1','2','3','4']],
			['sm_exposures','Exposures',  isIsNot, ['1','2','3','4']],
		]
		return self._add_any_none_to_entries(entries)

# 2.x
class Box_SmShoot(Box_FilterRows):
	_debug = loggers.register_logger(_LOGNAME+'.Box_SmShoot').debug
	#_settings_name = 'solan_shoot'

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_SmShoot'
		super(Box_SmShoot, self).__init__(parent, *args, **kwargs)

	def build(self):
		self._debug('')
		import qshot.sm.gui.shotform_config as dconfig
		self.dconfig = dconfig.getPageConfig(self.parent().config_page['projectname'])

		super(Box_SmShoot, self).build()

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		"""Config for what combos to show in box"""
		entries = [
			['sched_anim',  'Animator',     ['is','is_not'], self.dconfig.ANIMATORS,         True],
			['sched_dop',   'DOP',          ['is','is_not'], ['Morten.s','Janne','Morten.S/Janne','Alvaro'],         True],
			['shoot_week',  'Shoot Week',   ['is','is_not'], [str(i) for i in range(1, 52)], True],
		    ['rotate', 'Rotate', ['is','is_not'], ['0','180'], False],
			['subshots',    'SubShots',     ['is'], ['Not Parent/SubShot',
		                                             'Parent',
		                                             'SubShots',
		                                             'Not SubShot',
		                                             'Parent+SubShots'], False]
		]
		return self._add_any_none_to_entries(entries)

	def get_filters(self, caller='?'):
		self._debug('')
		# filter refactor $2017-07-11-multiChoiceCombo
		filters_newStyle = sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)
		filters_oldStyle = super(Box_SmShoot, self).get_filters(caller)


		# This is a disgusting hack. Need to figure out how to implement custom
		# searches properly this properly. $948349
		if filters_newStyle:
			customsearch = []
			filters_newStyle2 = []
			for i, c in enumerate(filters_newStyle['conditions']):
				if c[0]=='subshots':
					customsearch.append(c)
				else:
					filters_newStyle2.append(c)
			if customsearch and filters_newStyle2:
				condition = {'conditions': [{'conditions': filters_newStyle2, 'operator': 'all'},
					                        {'conditions': customsearch,
				                             'operator': 'all',
				                             'custom_search': True,
				                             'hello': 'dow309dij',
				                             'name': 'filter_subshots'}],
					         'hello': 'Box_SmShotData.filters',
					         'operator': 'all'}
				return condition
			elif customsearch:
				condition = filters_newStyle.copy()
				condition['custom_search'] = True
				condition['name'] = 'filter_subshots'
				condition['hello'] = '34904h0'
				return condition
			else:
				return filters_newStyle
		return {}


class Box_SmShotData(Box_FilterRows):
	_debug = loggers.register_logger(_LOGNAME+'.Box_SmShotData').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_SmShotData'
		self._project = parent.config_page['project']
		self._project_id = parent.config_page['project']['id']
		self._projectname = parent.config_page['projectname']
		#self._stopmotion = self._project['technique'] == 'Stop Motion'
		super(Box_SmShotData, self).__init__(parent, *args, **kwargs)

	def build(self):
		self._debug('')
		import qshot.sm.gui.shotform_config as dconfig
		self.dconfig = dconfig.getPageConfig(self._projectname)

		super(Box_SmShotData, self).build()

		# Text search combo/lineEdit
		if self._projectname != 'kutoppen': # kutoppen-hack
			self._build_textSearchj_field()
			self.mainLayout.addWidget(Separator())

		# Tags
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		self._build_tags_field(api_cache, project_id)
		self.mainLayout.addWidget(Separator())

		# Misc search combos
		for entry in self.entries():
			comboWidget = self._buildComboWidget(*entry)


	def entries(self):
		"""Config for what combos to show in box"""
		if self._projectname=='elias':
			entries =  [
				['sm_puppet',      'Chars',       ['contains','not_contains'],     self.dconfig.PUPPETS2, True]]
		elif self._projectname=='knerten4':
			entries =  []
		elif self._project['technique'] == 'Stop Motion':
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
		else:
			entries = [
				['sm_puppet',      'Char',        ['contains','not_contains'],     self.dconfig.PUPPETS2, True],
				['sm_prop_anim',   'Prop',        ['contains','not_contains'],     self.dconfig.PROPS2,   True],
				['location',       'Set',         ['contains','not_contains'],     self.dconfig.SETS2,    True]]
		return entries # self._add_any_none_to_entries(entries)


	def __getClearableComboFilters(self):
		self._debug('')
		entries = super(Box_SmShotData, self)._getClearableComboFilters()
		return sidebar_filters_compat.Box_SmShotData__getClearableComboFilters(self, entries)


	def get_filters(self, caller='?'):
		self._debug('')
		return sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)


	def _build_textSearchj_field(self):
		self.textSearchCombo = QtGui.QComboBox()
		self.textSearchCombo.setFocusPolicy(Qt.NoFocus)
		for name, code in self.dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchCombo.addItem(name)
		self.textSearchCombo.setCurrentIndex(1)
		row = self._add_label_widget_pair('Search Text', self.textSearchCombo)

		# text search ClearableLineEdit
		self.textSearch = qLineEdit.ClearableLineEdit()
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.setDelay(0.3)
		self.textSearch.textEditDone.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			self._debug('')
			if self.textSearch.text():
				self.onChanged()
		self.textSearchCombo.currentIndexChanged.connect(onChangeSearchColumn)

		for widget in (row, row.label, self.textSearch, self.textSearchCombo):
			tip = qshot.help.shot_sidebar_shotdata_textsearch
			widget.setToolTip(tip)
			widget.setStatusTip(qshot.help.strip_html(tip))


	def _build_tags_field(self, api_cache, project_id):
		tagFiltersHack(self, api_cache, project_id)

	def clear_selection(self, blockSignals=False):
		if hasattr(self, 'textSearchCombo'):
			textSearch = qth.getValue(self.textSearchCombo)
		sidebar_box2.Box.clear_selection
		super(Box_SmShotData, self).clear_selection(blockSignals)
		# Restore value in TextSearch combo
		if hasattr(self, 'textSearchCombo'):
			qth.setComboValue(self.textSearchCombo, textSearch, True)

	@qshot.catch_errors
	def save_settings(self):
		qsettings, data = super(Box_SmShotData, self).save_settings()
		more_values = {'tagstr': [qth.getValue(self.f_tagstr), None]}
		if hasattr(self, 'textSearchCombo'):
			more_values.update({'textSearch': [qth.getValue(self.textSearch), None],
			                    'textSearchCombo': [qth.getValue(self.textSearchCombo), None]})

		for k,v in more_values.items():
			if v[0]:
				data[k] = v
		qsettings.setValue('widgets///'+self._settings_name, data)

		import pprint
		self.setToolTip('<pre>%s\n\n%s</pre>' % (pprint.pformat(self.get_filters()),
				                                 pprint.pformat(data)))
		return qsettings, data

##	def setValue(self, value, blockSignals=False, setClearButton=True):#, skipMissing=False):
##		super(Box_SmShotData, self).setValue(value, blockSignals, setClearButton)

	def apply_settings(self, *args, **kwargs):
		super(Box_SmShotData, self).apply_settings(*args, **kwargs)


##	@qshot.catch_errors
##	def apply_settings(self):
##		from qshot.qt.qthelpers import getValue
##		settings = super(Box_SmShotData, self).apply_settings()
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




class Box_SmVfx(sidebar_box2.Box):
	_debug = loggers.register_logger(_LOGNAME+'.Box_SmVfx').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_SmVfx'
		super(Box_SmVfx, self).__init__(parent, *args, **kwargs)

	def build(self):
		self._debug('')
		import qshot.sm.gui.shotform_config as dconfig
		self.dconfig = dconfig.getPageConfig(self.parent().config_page['projectname'])

		super(Box_SmVfx, self).build()
		import qshot.sm.gui.ui.search_vfx_box_ui as ui

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(QtGui.QComboBox.NoInsert)

		self.widgets = []
		self.statefulWidgets = {
			'sm_mattepaint': [self.gui.f_sm_mattepaint, None],
			'sm_vfx': [self.gui.f_sm_vfx, '']
		}

		self.gui.f_sm_mattepaint.fill(self.dconfig.MATTEPAINT, firstEmpty=True)

		# todo: either override all widgets, or make a single
		# setValueSignalFactoryThingamaboob function for all widget types
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, QtGui.QCheckBox):
				widget.clicked.connect(lambda *x: self.onChanged())
				self.widgets.append(widget)
				if name.startswith('f_'):
					name = name[2:]
				self.statefulWidgets[name] = [widget, False]

			if isinstance(widget, QtGui.QRadioButton):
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

##		butt1 = QtGui.QPushButton('Save Settings')
##		butt1.clicked.connect(lambda *x: self.save_settings())
##		self.mainLayout.addWidget(butt1)
##
##		butt2 = QtGui.QPushButton('Apply Settings')
##		butt2.clicked.connect(lambda *x: self.apply_settings())
##		self.mainLayout.addWidget(butt2)



	def get_filters(self, caller='?'):
		comparision = self.comparision()
##		match_how = 'all'
##		if self.gui.rb_match_any.isChecked():
##			match_how = 'any'

		entries = []
		for name, widget in self.gui.__dict__.items():
			name = name.replace('f_','')
			if isinstance(widget, QtGui.QCheckBox) and widget.isChecked():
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
		self._debug('')
		return len(self.get_filters('has_filters')) > 0

	@qshot.catch_errors
	def save_settings(self):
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
		settings = QtCore.QSettings(*qshot.__id__).value('widgets///'+self._settings_name, {})
		clauses = dict((x[0], x[2]) for x in settings.get('clauses', []))

		self.setOperator(settings.get('operator'), True)
		self.setComparision(settings.get('comparision', 'is'), True)

		for name, (widget, default) in self.statefulWidgets.items():
			if name in clauses:
				qth.setValue(widget, clauses[name], True, True)
			else:
				qth.setValue(widget, default, True, True)

		if not blockSignals:
			#self.onChanged()
			raise ArithmeticError('wasnt supposed to happen')



class __Box_Qube(sidebar_box2.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SmVfx').debug

	def __init__(self, parent, *args, **kwargs):
		self._settings_name = parent.config_page['projectname']+'/Shot/Box_Qube'
		self._projectname = parent.config_page['projectname']
		self._previousFilters =  []
		super(Box_Qube, self).__init__(parent, *args, **kwargs)

	def build(self):
		self.__debug('')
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
		filters = self.get_filters()
		self._previousFilters =  []
		self.updateEnabledWidgets()
		if filters != self._previousFilters:
			self.signal_box_changed_2015.emit('')
			self._previousFilters = filters

	def get_filters(self, caller='?'):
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

	def has_filters(self):
		return self.get_filters('has_filters') is not None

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
		filters = self.get_filters()
		if self.gui.w_filter_by_status.isChecked():
			if filters:
				f = filters['filters']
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
class DateEdit(QtGui.QDateEdit):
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

		class LineEdit(QtGui.QLineEdit):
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

"""
put this where it belongs:

			if hasattr(self, 'TAGS_2016_vfx'):
				TAGS_2016_vfx = self._getTAGS_clearableComboFilters(self.TAGS_2016_vfx)
				if TAGS_2016_vfx:
					entries.append(TAGS_2016_vfx)
"""

def tagFiltersHack(self, api_cache, project_id):
	import qshot.api.cache as api_cache
	tags = api_cache.Tags.get('Shot', self._project_id)
	if CONFIG.devoptions.CHECKABLE_TAGCOMBO:
		if not self._projectname=='solan3':
			# Alvaro's vfx request
			tagstrings = [{'code': t, 'id': t} for t in tags]
			self.TAGS_2016 = self._buildComboWidget('tagstr', 'Tags', ['is','is_not'],
		                                            tagstrings, checkable=True)
			icon = QtGui.QPushButton(self)
			icon.setFlat(True)
			icon.setIcon(qicons2.qshot.Tag.getQIcon())
			icon.setMaximumWidth(16)
			self._noLeaks.append(icon)
			self.TAGS_2016.mainLayout.insertWidget(0, icon)
			self.TAGS_2016.label.setFixedSize(50,15)

			APP = qshot._get_app_from_parent(self.parent())
			if APP:
				APP.register_widget('Shot', project_id,
			                        'tagCombo', self.TAGS_2016)
		else:
			# Alvaro's vfx request
			tagstrings = [{'code': t, 'id': t} for t in tags if not t.lower().startswith('vfx')]
			self.TAGS_2016 = self._buildComboWidget('tagstr', 'Tags', ['is','is_not'],
		                                            tagstrings, checkable=True)
			icon = QtGui.QPushButton(self)
			icon.setFlat(True)
			icon.setIcon(qicons2.qshot.Tag.getQIcon())
			icon.setMaximumWidth(16)
			self._noLeaks.append(icon)
			self.TAGS_2016.mainLayout.insertWidget(0, icon)
			self.TAGS_2016.label.setFixedSize(50,15)

			APP = qshot._get_app_from_parent(self.parent())
			if APP:
				APP.register_widget('Shot', project_id,
			                        'tagCombo', self.TAGS_2016)


			vfx_tags = [{'code': t, 'id': t} for t in tags if t.lower().startswith('vfx')]
			self.TAGS_2016_vfx = self._buildComboWidget('tagstr', 'Tags', ['is','is_not'],
		                                                vfx_tags, checkable=True)
			icon = QtGui.QPushButton(self)
			icon.setFlat(True)
			icon.setIcon(qicons2.qshot.Tag.getQIcon())
			icon.setMaximumWidth(16)
			self._noLeaks.append(icon)
			self.TAGS_2016_vfx.mainLayout.insertWidget(0, icon)
			self.TAGS_2016_vfx.label.setFixedSize(50,15)
			self.TAGS_2016_vfx.label.setText('Vfx ')

			APP = qshot._get_app_from_parent(self.parent())
			if APP:
				APP.register_widget('Shot', project_id,
			                        'tagCombo_vfx', self.TAGS_2016_vfx)


	else:
		self.f_tagstr = self._build_comboBox(tags)
		row = self._add_label_widget_pair('Tags', self.f_tagstr, True)
		icon = QtGui.QPushButton('')
		icon.setFlat(True)
		icon.setIcon(qicons2.qshot.Tag.getQIcon())
		icon.setMaximumWidth(16)
		row.layout().insertWidget(0, icon)
		row.label.setMinimumWidth(50)
		row.label.setMaximumWidth(50)

		APP = qshot._get_app_from_parent(self.parent())
		if APP:
			APP.register_widget('Shot', project_id,
		                        'tagCombo', row.widget)

if __name__ == '__main__':
	print sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and any([x.startswith(c) for c in list('ABCDEFGHIHJKLMNOPQRSTUVWXYZ')])
				  and callable(globals()[x])])

if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'kutoppen',
                            'project': {'code':'kutoppen','id':999,
                                        'technique':'3d'},
                            'name':'solan3',
                            'page_type':'Shot'},
                  )
# bitnami exo user/qvisten123 - root/Qvisten123