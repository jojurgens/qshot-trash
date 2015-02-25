# -*- coding: utf-8 -*-

NEW_THANHG = False

import os, sys, time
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
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons2
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.separator import Separator
import qshot.gui.taskfilters as taskfilters
from qshot.gui.taskfilters import ClearableComboWidget
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.details_config as dconfig
import qshot.scratch as sc

import qshot.loggers as loggers
import qshot.config as CONFIG
_LOGNAME = loggers.get_logname(__file__)

# Shot S:\pipeline\qscripts\qshot\qshot_2_3_6\qshot\gui
class SideBar(sidebar.SideBar):
	page_type = 'Shot'

	__debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.SOLAN_QUCKLINK_HACK = None

	def add_items(self, seqlist_height=120):
		self.__debug2('')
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

		boxes.tasks = ('tasks', 'Tasks')

		box_order = self._settings.get('box_order', [])# or boxes.keys()
		if len(box_order) != len(boxes):
			box_order = boxes.keys()

		for code in box_order:
			if code in boxes:
				code, title = boxes[code]
				self._add_box(code, title)

##		for code, box in self.boxes.items():
##			self.accordions[code].clear_selection.connect(
##				lambda b=box: b.clear_selection())


##	def apply_sidebar_settings(self):
##		super(SideBar, self).apply_sidebar_settings()
####		if 'quickfilters' in self.boxes:
####			quickf = self.boxes['quickfilters']
####			#status = quickf.get_saved_settings().get('status')
####			#if status:
####			"""Set QuickFilters box, AND Task box if any relevant status buttons
####			were previously checked. Note that this should NOT fire a filters changed
####			event that will then call grid.load, as that is done no matter what by
####			EntityPage."""
####			quickf.apply_settings()
##
##		for box in self.boxes.values():
##			if hasattr(box, 'apply_settings'):
##				box.apply_settings()
##		self.set_accordion_clearButton()


	def _add_box(self, code, title):
		self.__debug2('')
		tm = time.time()
		collapsed = self._settings.get('collapse',{}).get(code)
		if collapsed is None:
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
			box = sb.Box_SeqList(self, self.page_type,
			                     self._projectname,
			                     height=250,
			                     config_page=self.config_page,
			                     _WIDGETNAMEX = self._WIDGETNAMEX+'/seqlist',
			                     objectName = self._WIDGETNAMEX+'/seqlist')
		elif code == 'sm_misc':
			box = Box_SolanMisc(self, self.page_type, self._projectname)
		elif code == 'sm_shoot_more':
			box = Box_SolanShoot(self, self.page_type, self._projectname)
		elif code == 'sm_vfx':
			box = Box_SolanVfx(self, self.page_type, self._projectname)
		elif code=='tasks':
			box = sidebar.Box_TaskFilters(self, self.page_type,
			                              self._projectname,
			                              objectName = self._WIDGETNAMEX+'/tasks')

		self.boxes[code] = box
		acc = self.accordions[code] = \
		    self.accordion_widget.addItem(code, title, box, collapsed)

		if code=='tasks':
			acc.setContentsMargins(0,0,0,0)
			acc.layout().setContentsMargins(5,0,0,0)


##		elif code=='tasks':
##			box.content.taskfilters_changed.connect(self._emit_filt ers_changed)
##		else:
##			for box in self.boxes.values():
##				box.signal_box_chan ged_2015.connect(
##					lambda x: self._emit_filte rs_changed())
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
		self.__debug('')
		self.set_accordion_clearButton()
		self.sidebar_filters_changed.emit()


	def _change_task_status(self, status, blockSignals=False):
		self.__debug('')
		#self.boxes['tasks'].set_values('shoot', None, status)
		status = self.boxes['quickfilters'].status
		self.boxes['tasks'].clear_selection(blockSignals=True)
		if not blockSignals: # why the hell would we don that?
			shoot_values, clean_values, comp_values = [],[],[]
			if 'shoot_wtg' in status:
				shoot_values.extend(['wtg','rdy'])
			if 'shoot_ip' in status:
				shoot_values.extend(['ip','hld'])
			if 'shoot_fin' in status:
				shoot_values.extend(['apr','fin'])

			if 'clean_ip' in status:
				clean_values = ['ip','rdy',]
			if 'comp_ip' in status:
				comp_values = ['ip']

			if 'fin' in status:
				shoot_values.extend(['omt','fin'])
				clean_values.extend(['apr','omt','fin'])
				comp_values.extend(['apr','omt','fin'])

			for step, values in [('shoot',shoot_values),
			                     ('cleanup',clean_values),  ('comp',comp_values)]:
				if values:
					self.boxes['tasks'].set_values(step, None, values)
			self._emit_filters_changed('_change_task_status')


	def _change_task_status2(self, steps_statuses,
	                         blockSignals=False): # @2qr21
		"""Only used by task_status window"""
		self.__debug('')
		self.boxes['seqlist'].clear_selection(blockSignals=True)
		self.boxes['tasks'].clear_selection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].set_values(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


	def has_filters(self):
		self.__debug2('')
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
			if linked_tasks \
			   and 'quickfilters' in self.boxes \
			   and self.boxes['quickfilters'].has_status_filters():
				# hacky business - need to use 'any' operator if user has
				# selected shoot AND clean/comp buttons
				# Todo: Disable TaskBox while QuickFilters are active
				# ToDoDo: Have a hidden TaskBox that QuickFilters can use
				# ToDoDoDo: Don't depend on TaskBox at all
				# ToDoDoDoDo: Why 'any' queries so goddamn slow
				if  len(linked_tasks['conditions'])>1:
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
		if 'sm_vfx' in self.boxes:
			vfx_conditions = self.boxes['sm_vfx'].get_filters('SideBar.get_filters')
			if vfx_conditions:
				filters['conditions']['conditions'].append(vfx_conditions)

			# SOLAN MISC SHOT SEARCHES
			shot_data_conditions = self.boxes['sm_misc'].get_filters('SideBar.get_filters')
			if shot_data_conditions:
				filters['conditions']['conditions'].append(shot_data_conditions)

			shoot_conditions = self.boxes['sm_shoot_more'].get_filters('SideBar.get_filters')
			if shoot_conditions:
				filters['conditions']['conditions'].append(shoot_conditions)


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
		self.__debug('')
		self.taskfilters.clear()
		self.sidebar_filters_changed.emit()


	def fill_seqlist(self, sequences):
		self.__debug2('')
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
##		self.__debug2('')
##		self.boxes['seqlist'].set_value(sequences, blockSignals)


	def add_comments_filter(self):
		self.__debug2('')
		self.gui.field_comments_placeholder.hide()
		self.field_comments = PlainTextEdit(self)
		self.field_comments.setFixedHeight(40)
		self.gui.verticalLayout_4.addWidget(self.field_comments)


class __Box_SeqList(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SeqList').debug
	#signal_box2_is_dirty = QtCore.Signal(bool)
	def __init__(self, *args, **kwargs):
		super(Box_SeqList, self).__init__(*args, **kwargs)

	def build(self):
		self.__debug('')
		super(Box_SeqList, self).build()
		if NEW_THANHG:
			self.content = setupView(self)
		else:
			self.content = SeqListWidget(self, self._projectname,
			                             config_page=self.config_page, **self._kwargs)
			self.content.entitylist_selectionChanged.connect(self.onChanged)
##		self.content.signal_box2_is_dirty.connect(lambda x: self.signal_box2_is_dirty.emit(x))
		self.mainLayout.addWidget(self.content)
		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(9,9,9,0) # ltrb

		self.buttonLayout = QtGui.QHBoxLayout()
		self.buttonLayout.setMargin(0)
		self.mainLayout.addLayout(self.buttonLayout)

		self.button_selectAll = self._makeButton('Select All', 60,
		                                         lambda *x: self.select_all(),
		                                         tip='Select all sequences in list')

		self.button_clear = self._makeButton('Clear', 35,
		                                     lambda *x: self.clear_selection(),
		                                     'Clear list selection')

		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))


		self._build_showWhatButton()
		self._build_sortButton()

		from qshot.qt.widgets.splitterWidget import SplitterWidget
		self.button_resize = SplitterWidget(self, self._WIDGETNAMEX+'/resizeButton')

		self.mainLayout.addWidget(self.button_resize)

	def _build_showWhatButton(self):
		self.button_show = self._makeButton('Layout', 55, None,
		                                    'Set what statuses to show')
		menu = QtGui.QMenu(self)
		if self.config_page['projectname'] == 'solan2':
			for st in ('Xsheet','Shoot','Clean','Vfx','Comp'):
				qth.makeAction(menu, st)
		else:
			qth.makeAction(menu, 'All')
			menu.addSeparator()
			for st in ('Layout','Block','Anim','Sim','Focus',
			           'Light','Render', 'Vfx','Comp'):
				qth.makeAction(menu, st)
		self.button_show.setMenu(menu)
		#self.button_show.setIcon(qicons2.qshot.sg_task.QIcon)

	def _build_sortButton(self):
		self.button_sort = self._makeButton('Status', 55, None, 'Order list by name or status')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Name')
		qth.makeAction(menu, 'Status')
		self.button_sort.setMenu(menu)
		#self.button_sort.setIcon(qicons2.actions.sort_az.QIcon)


	def _makeButton(self, label, width, callback, tip=''):
		import qshot.gui.widgets as widgets
		stylesheet = """QPushButton {color: rgb(180,180,180);}
	                    QPushButton::hover {color: orange;}"""
		butt = widgets.FlatHoverButt(label, width=width)
		butt.setStyleSheet(stylesheet)
		if callback:
			butt.clicked.connect(callback)
		if tip:
			butt.setToolTip(tip)
			butt.setStatusTip(tip)
		self.buttonLayout.addWidget(butt)
		return butt

	def __get_set(): pass

	def set_value(self, seqs, blockSignals=True):
		self.__debug('')
		self.content.select_items(seqs, blockSignals)

	def get_sequences(self):
		self.__debug('')
		return self.content.sequences

	def select_all(self, blockSignals=False):
		self.__debug('')
		self.content.selectAll()
		if not blockSignals:
			self.onChanged()
##		self.signal_box2_is_dirty.emit(True)

	def clear_selection(self, whateverArgumentTestThis=None, blockSignals=False):
		self.__debug('')
		if whateverArgumentTestThis is not None:
			whateverArgumentTestThis # breakpoint
		self.content.clearSelection()
		if not blockSignals:
			self.onChanged()
##		self.signal_box2_is_dirty.emit(False)

	def has_filters(self):
		return len(self.content.selectedItems())>0



class Box_FilterRows(sidebar_box2.Box):
	"""oogga boogaa"""
	__debug = loggers.register_logger(_LOGNAME+'.Box_SeqList').debug

	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(Box_FilterRows, self).__init__(*args, **kwargs)
		self.setContentsMargins(0,0,0,0) # l t r b
		self.mainLayout.setContentsMargins(5,10,0,10) # l t r b

	def entries(self):
		return []

	def _add_any_none_to_entries(self, entries):
		for i, x in enumerate(entries):
			entries[i][3] = ['- None','- Any'] + entries[i][3]
		return entries

	def _getClearableComboFilters(self):
		from qshot.qt.qthelpers import getValue

		values = {}
		for k in [x[0] for x in self.entries()]:
			widget = getattr(self, 'f_'+k)
			operator = 'is'
			if hasattr(widget, 'operator'):
				operator = widget.operator
			else:
				operator = 'is'
			value = widget.getValue()
			if value=='yes':
				value = True
			elif value == 'no':
				value = False
			values[k] = [operator, value]

		entries = []
		url = []

		for k, (operator, value) in values.items():
			if value not in ('',None):
				entries.append([k, operator, value])
		return entries


	def get_filters(self, called_from='?'):
		entries = self._getClearableComboFilters()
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
		self.__debug('')
		filters = self.get_filters('has_filters')
		if not filters:
			return False
		return not all([f[2] == '' for f in filters['conditions']])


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
		combo.view().setMinimumHeight(height)
		combo.currentIndexChanged.connect(lambda *x: self.onChanged())
		return combo


	def _buildComboWidget(self, code, label, operator, data):
		comboWidget = ClearableComboWidget(
	        self, label, data, comboWidth=135, operator=operator)
		comboWidget.currentIndexChanged.connect(
	        lambda *x: self.onChanged())
		self.mainLayout.addWidget(comboWidget)
		self.widgets.append(comboWidget)
		setattr(self, 'f_'+code, comboWidget)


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
		self.setToolTip('<pre>%s\n\n%s</pre>' % (pprint.pformat(self.get_filters()),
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
			else:
				qth.setValue(widget, value, True)
			if operatorButtonChecked:
				widget.setOperator(operatorButtonChecked,
				                   blockSignals=True, setChecked=True)
		return settings


class Box_SolanShoot(Box_FilterRows):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SolanShoot').debug
	_settings_name = 'solan_shoot'

	def build(self):
		self.__debug('')
		super(Box_SolanShoot, self).build()

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		entries = [
		    ['sched_anim',  'Animator',     ['is','is_not'], dconfig.ANIMATORS],
		    ['shoot_week',  'Shoot Week',   ['is','is_not'], [str(i) for i in range(1, 37)]],
		    ['comp_week',   'Comp Week',    ['is','is_not'], [str(i) for i in range(8, 20)]],
		    ['sched_unit',  'Unit',         ['is','is_not'], [str(i) for i in range(1, 12)]]]
		if 'qshot-dev' in __file__:
			entries.append(['rotate', 'Rotate', ['is','is_not'], ['0','180']])
		return self._add_any_none_to_entries(entries)



class Box_SolanMisc(Box_FilterRows):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SolanMisc').debug
	_settings_name = 'solan_misc'

	def build(self):
		self.__debug('')
		super(Box_SolanMisc, self).build()

		# TEXT SEARCH
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		# Tags
		self._build_tags_field(api_cache, project_id)

		# Text search combo
		self._build_textSearchj_field()
		self.mainLayout.addWidget(Separator())

		# Misc search combos
		for entry in self.entries():
			self._buildComboWidget(*entry)

	def entries(self):
		entries =  [
		    ['location',       'Set',         ['is','is_not'],             dconfig.SETS],
		    ['sm_puppet',      'Puppet',      ['contains','not_contains'], dconfig.PUPPETS_ONLY],
		    ['sm_puppet_count','Pup. Count',  ['is','is_not'],             map(str, range(0,15))],
		    ['sm_prop_anim',   'Prop',        ['contains','not_contains'], dconfig.PROP],
		    ['time_of_day',    'Time of Day', ['is','is_not'],             dconfig.TIME_OF_DAY],
		    ['splitscreen',    'Splitscreen', ['is','is_not'],             ['Tv Split','Extra Shot']]]
		return self._add_any_none_to_entries(entries)

	def get_filters(self, called_from='?'):
		entries = self._getClearableComboFilters()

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
		self.textSearchCombo = QtGui.QComboBox()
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
		icon = QtGui.QPushButton('')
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
	__debug = loggers.register_logger(_LOGNAME+'.Box_SolanVfx').debug
	_settings_name = 'shot_solan_vfx'
	def build(self):
		self.__debug('')
		super(Box_SolanVfx, self).build()
		import qshot.ui.shot_form_sm_search_vfx_ui as ui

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

		import qshot.gui.pages.details_config as cnf
		self.gui.f_sm_mattepaint.fill(cnf.MATTEPAINT, firstEmpty=True)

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



	def get_filters(self, called_from='?'):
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
		q = qshot
		if entries:
			result = {
		        q.CONDITION_GROUP_OPERATOR: self.operator(),
		        q.CLAUSES: entries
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
		self.__debug('')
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
		#reload(qshot.scratch)
		#qshot.scratch.FUNC_1(self)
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

class Box_VersionFilters(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_VersionFilters').debug
	def build(self):
		self.__debug('')
		super(Box_VersionFilters, self).build()
		import qshot.gui.ui.scratch.filter_versions_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_TakeFilters(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_TakeFilters').debug
	def build(self):
		self.__debug('')
		super(Box_TakeFilters, self).build()
		import qshot.gui.ui.scratch.filter_takes_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_QubeFilters(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_QubeFilters').debug
	def build(self):
		self.__debug('')
		super(Box_QubeFilters, self).build()
		import qshot.gui.ui.scratch.filter_qube_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


##import qshot.qgrid.simpleGrid as simpleGrid
##class NewThang(simpleGrid.View):
##	entitylist_selectionChanged = QtCore.Signal()
##
##	def fill(self, sequences):
##		self.model.setupData(['seqname'], [x['code'] for x in sequences])
##
##	def selectionChanged(self, *x):
##		x


def setupView(parent):
	model = simpleGrid.Model(parent)
	seqs = ['q%03d.0'%i for i in range(20)]
	model.setupData(['gaga'], seqs)
	view = NewThang()
	view.setRootIsDecorated(False)
	view.setModel(model)
	view.header().hide()
	return view


class SeqListWidget(sidebar.EntityListWidget):
	__debug = loggers.register_logger(_LOGNAME+'.SeqListWidget').debug

	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(SeqListWidget, self).__init__(*args, **kwargs)
		self.DICT = self.__dict__
		self.items = []
		self.sequences = []

	def fill(self, sequences):
		import qshot.config_tasks as cnf
		c = cnf.status_colors

		self.__debug('')
		self.clear()
		self.sequences =  sequences
		self.items = []
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			status = seq.get('status')

			color = cnf.get_status_color(status, self.config_page['projectname'])
			item.setForeground(QtGui.QColor(*color))

			if c['show_status_icons'] and status:
				#if status=='hld':
				#	item.setIcon(qicons2.qshot.paused.QIcon)
				#else:
				item.setIcon(cnf.STATUSES.get(status).icon.QIcon)

			self.items.append(item)

			if self.config_page['projectname'] == 'solan2':
				# TEMP HACK FOR HUGO 2014-08-18
				old_name = ' (%s)' % seq['old_name']
				old_name = ''
				if seq['title']:
					self.item(i).setText('%s%s - %s'\
					                     % (seq['code'], old_name, seq['title']))
				else:
					self.item(i).setText('%s (%s)' % (seq['code'], seq['old_name']))

			elif seq['title']:
				self.item(i).setText('%s - %s' % (seq['code'], seq['title']))
			else:
				self.item(i).setText(seq['code'])

		# remember EntityList selection hack 38k39x
		select = self.get_previously_selected()
		if select:
			self.select_items([x['code'] for x in select])

	def select_items(self, seqnames, blockSignals=True):
		self.__debug('')
		if blockSignals:
			self.blockSignals(True)
		if isinstance(seqnames[0], dict):
			seqnames = [q['code'] for q in seqnames]
		elif seqnames and isinstance(seqnames[0], (int,long)):
			seqs_by_id = dict((q['id'],q) for q in self.sequences)
			codes = []
			for seq_id in seqnames:
				if seq_id in seqs_by_id:
					codes.append(seqs_by_id[seq_id]['code'])
			seqnames = codes
		seqnames = map(unicode, seqnames)
		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in seqnames)
			if text in seqnames:
				items.append(item)
		if not seqnames or seqnames==['']:
			self.clear_selection()
		elif items:
			self.scrollToItem(items[0])
		self.blockSignals(False)

	def reload(self):
		sequences = qshot.reader2.get_seqnames(self.config_page['projectname'],
		                                       status=True,
		                                       title=True,
		                                       caller='SeqlistWidget.reload')
		self.clear()
		self.fill(sequences)
		self.clearSelection()

	def contextMenuEvent(self, event):
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, "Reload", lambda *x: self.reload())
		menu.exec_(event.globalPos())


class LinkLabel(QtGui.QLabel):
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

class QuickFilterButton(QtGui.QPushButton):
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

	def onClicked(self, *x):
		if QtGui.QApplication.keyboardModifiers() in (Qt.AltModifier, Qt.ControlModifier):
			print 'ALT KEY DOWN'
			self.signal_toggle.emit(self.what)
		else:
			self.signal_clicked.emit()



import qshot.qt.qthelpers as qth
class SolanQuickLinks(sidebar_box2.Box):
##	signal_change_task_status = QtCore.Signal(list, bool)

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
		vert.addItem(QtGui.QSpacerItem(1, 5, QtGui.QSizePolicy.Minimum,
			                                   QtGui.QSizePolicy.Fixed))

		firstRow = QtGui.QHBoxLayout()

		# Unit
		unitLabel, unitCombo = self._biild_unit_combo()
		firstRow.addWidget(unitLabel)
		firstRow.addWidget(unitCombo)

		vert.addLayout(firstRow)

		secondRow = QtGui.QHBoxLayout()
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
			b = self.status_ip = QtGui.QPushButton(' Shooting ')
			#b.setEnabled(False)
			b.setCheckable(True)
			b.clicked.connect(lambda *x: self._on_status_buttons_clicked()) # _on_status_changed
			b.setIcon(qicons2.shotgun.ip.getQIcon())
			firstRow.addWidget(b)

			b = self.status_apr_fin = QtGui.QPushButton(' Apr/Fin ')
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
					QtGui.QApplication.processEvents()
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
		unitLabel = QtGui.QLabel('Unit')
		unitLabel.setMaximumWidth(20)
		self.unitCombo = QtGui.QComboBox()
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
		vertLayout = QtGui.QVBoxLayout()
		hoLayout1 = QtGui.QHBoxLayout()
		hoLayout1.setContentsMargins(0,0,0,0) # ltrb

		hoLayout2 = QtGui.QHBoxLayout()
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
				hoLayout1.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                    QtGui.QSizePolicy.Minimum))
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
				hoLayout2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                    QtGui.QSizePolicy.Minimum))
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



if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'knutsen',
	                        'project': {'code':'solan2','id':408},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )
