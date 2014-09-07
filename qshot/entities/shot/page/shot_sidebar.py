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


from qshot.qt import QtGui, QtCore, Qt
#if 'qshot-dev' in __file__:from PyQt4 import QtGui,QtCore # wing code completion

import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons2
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
from qshot.qt.widgets.separator import Separator
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.details_config as dconfig

import qshot.loggers
import qshot.config as CONFIG
_LOGNAME = qshot.loggers.get_logname(__file__)


# Shot
class SideBar(sidebar.SideBar):
	page_type = 'Shot'

	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.SOLAN_QUCKLINK_HACK = None

	def add_items(self, seqlist_height=120):
		self.__debug2('')

		self._settings = self.get_saved_settings()

		from qshot.lib.dicts import odict
		boxes = odict()
		if self.config_page['project']['code'] == 'solan2':
			boxes.quickfilters = ('quickfilters', 'Shoot')

		boxes.seqlist = ('seqlist', 'Sequence')

		if self.config_page['projectname'] in ('solan','solan2','solan2_animatic2',
		                    'solan2_animatic3','solan2_animatic35','solan2_animatic4'):
			boxes.sm_misc = ('sm_misc', 'Search Shot Data')
			boxes.sm_vfx = ('sm_vfx', 'Search Vfx')

		boxes.tasks = ('tasks', 'Tasks')

		box_order = self._settings.get('box_order') or boxes.keys()
		for box in boxes.keys():
			if box not in box_order:
				box_order.insert(1, box)

		for code in box_order:
			code, title = boxes[code]
			self._add_box(code, title)

		self._setup_custom_search_widgets()

		for code, box in self.boxes.items():
			self.accordions[code].clear_selection.connect(
				lambda b=box: b.clear_selection())


	def _add_box(self, code, title):
		collapsed = self._settings.get('collapse',{}).get(code, False)
		if code == 'sm_vfx':
			collapsed = True
		if self.config_page['project']['code']=='solan2' and code=='tasks':
			collapsed = True

		if code == 'quickfilters':
			box = SolanQuickLinks(self, 'solan2_quickfilters')
		if code == 'seqlist':
			box = Box_SeqList(self, self.page_type,
			                  self._projectname,
			                  height=250,
			                  config_page=self.config_page)
		elif code == 'sm_misc':
			box = Box_SolanMisc(self, self.page_type, self._projectname)
		elif code == 'sm_vfx':
			box = Box_SolanVfx(self, self.page_type, self._projectname)
		elif code=='tasks':
			box = sidebar.Box_TaskFilters(self, self.page_type, self._projectname)

		self.boxes[code] = box
		acc = self.accordions[code] = self.accordion_widget.addItem(code, title, box, collapsed)

		if code=='seqlist':
			box.content.entitylist_selection_changed.connect(self._emit_filters_changed)
		if code=='tasks':
			box.content.taskfilters_changed.connect(self._emit_filters_changed)

##		if code in ('seqlist', 'sm_misc', 'sm_vfx'):
##			box.signal_box2_is_dirty.connect(
##				lambda state, c=code: acc.setShowClearButton(state, repaint=True))

		if code in ('sm_misc', 'sm_vfx'):
			box.signal_box2_changed.connect(
				lambda x: self._emit_filters_changed())

	def _emit_filters_changed(self, *x):
		self.__debug('')
		self.sidebar_filters_changed.emit()

		for code, box in self.boxes.items():
			state = box.has_filters()
			self.accordions[code].setShowClearButton(state, repaint=True)


	def magickLINKSclickeddd(self, url):
		print 'magickLINKSclickeddd',url
		self.boxes['seqlist'].content.clearSelection()
		self.boxes['sm_misc'].clear_selection(blockSignals=True)
		self.boxes['sm_vfx'].clear_selection(blockSignals=True)
		self.boxes['tasks'].content.clear_selection(blockSignals=True)

		self.SOLAN_QUCKLINK_HACK = url if url != 'clear' else None
		if url!='date_search':
			self._emit_filters_changed()

	def _setup_custom_search_widgets(self):

		self.custom_search_checkbox = QtGui.QCheckBox('Custom Search')
		#self.custom_search_checkbox.setStyleSheet(CHECKBO_STYLESHEET)
		CONFIG._set_tooltip(self.custom_search_checkbox, 'shot_sidebar 02w2js')
		self.custom_search = qtwidgets.LineEdit(self,
		                                        readOnly=True,
		                                        visible=False,
		                                        styleSheet='color:yellow')
		CONFIG._set_tooltip([self.custom_search_checkbox,self.custom_search],
		                    'shot_sidebar 02w2js')

		def onClicked(*x):
			self.accordion_widget.setEnabled(True)
			self.custom_search.hide()
			self.custom_search_checkbox.hide()
			self._emit_filters_changed()

		self.custom_search_checkbox.clicked.connect(onClicked)
		self.custom_search_checkbox.hide()
##		self.solan_quickLinks = SolanQuickLinks(self)
##		self.solan_quickLinks.setContentsMargins(10,7,10,15) # ltrb
##		self.solan_quickLinks.linkActivated.connect(self.magickLINKSclickeddd)
##		self.solan_quickLinks.dateChanged.connect(lambda x: self._emit_filters_changed())
##
##		self.mainLayout.insertWidget(0, self.solan_quickLinks)
		self.mainLayout.insertWidget(0, self.custom_search_checkbox)
		#self.mainLayout.insertWidget(2, Separator())
##		self.mainLayout.insertWidget(3, QtGui.QLabel(''))

	def has_filters(self):
		return any([box.has_filters() for box in self.boxes.values()])


	def get_filters(self):
		self.__critical('get database filters from sidebar')
		ID = int(time.time())
		self.LOAD_IDS.append(time.time())
		filters = {'uid': ID}

		if hasattr(self, 'custom_search_checkbox')\
		   and self.custom_search_checkbox.isChecked():
			key, value = self.custom_search.text().split(':')
			filters['conditions'] = {'operator': 'all',
			                         'conditions': [[key, 'is', value]]}
			return filters
		sequences = self.boxes['seqlist'].content.selected_entities()
		linked_tasks = self.boxes['tasks'].content.get_values()

		#filters['deleted'] = not self.hide_deleted.isChecked()
		if sequences:
			filters['sequences'] = sequences
		if linked_tasks:
			filters['linked'] = {'Task': linked_tasks}
		filters['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()

		filters['conditions'] = {'operator': 'all', 'conditions': []}
		if 'sm_vfx' in self.boxes:
			vfx_conditions = self.boxes['sm_vfx'].get_filters(ID)
			if vfx_conditions:
				filters['conditions']['conditions'].append(vfx_conditions)

			# SOLAN MISC SHOT SEARCHES
			shot_data_conditions = self.boxes['sm_misc'].get_filters(ID)
			if shot_data_conditions:
				filters['conditions']['conditions'].append(shot_data_conditions)

		def solan_lalalalala():
			return
			if self.SOLAN_QUCKLINK_HACK=='date_search':
				filters['conditions']['conditions'].append(
				    ['sched_date','is',self.solan_quickLinks.dateEdit.date().toPyDate()])
			elif self.SOLAN_QUCKLINK_HACK:
				filters['conditions']['conditions'].append(
				    ['SOLAN_QUCKLINK_HACK','is',self.SOLAN_QUCKLINK_HACK])
				#self.SOLAN_QUCKLINK_HACK  = None
			unit = self.solan_quickLinks.unitCombo.currentIndex()
			if unit:
				filters['conditions']['conditions'].append(
				    ['sched_unit','is',unit])


		if 'qshot-dev' in __file__ and self.config_page['page_type']=='Shot':
			solan_lalalalala()
		else:
			try:
				solan_lalalalala()
			except:
				pass

		if not filters['conditions']['conditions']:
			del(filters['conditions'])
		return filters


	def _on_clear_taskfilters(self, *x):
		self.__debug('')
		self.taskfilters.clear()
		self.sidebar_filters_changed.emit()


	def fill_seqlist(self, seqnames):
		self.__debug2('')
		if CONFIG.BETA_DELAYED_BUILD:
			if not self.boxes: # delayed load
				self.SEQUENCES = seqnames
			else:
				self.boxes['seqlist'].content.fill(seqnames)
		else:
			self.boxes['seqlist'].content.fill(seqnames)


	def set_seqnames(self, seqnames, blockSignals=True):
		self.__debug2('')
		self.boxes['seqlist'].set_value(seqnames, blockSignals)


	def add_comments_filter(self):
		self.__debug2('')
		self.gui.field_comments_placeholder.hide()
		self.field_comments = PlainTextEdit(self)
		self.field_comments.setFixedHeight(40)
		self.gui.verticalLayout_4.addWidget(self.field_comments)



class Box_SeqList(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_SeqList').debug
	#signal_box2_is_dirty = QtCore.Signal(bool)

	def build(self):
		self.__debug('')
		super(Box_SeqList, self).build()
		if NEW_THANHG:
			self.content = setupView(self)
		else:
			self.content = SeqListWidget(self, self._projectname,
			                             config_page=self.config_page, **self._kwargs)
##		self.content.signal_box2_is_dirty.connect(lambda x: self.signal_box2_is_dirty.emit(x))
		self.mainLayout.addWidget(self.content)
		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(9,9,9,0) # ltrb

		buttLay = QtGui.QHBoxLayout()
		buttLay.setMargin(0)

		import qshot.gui.widgets as widgets
		stylesheet = """QPushButton {color: grey;}
		                QPushButton::hover {color: rgb(200,200,200);}"""
		self.button_selectAll = widgets.FlatHoverButt('Select All', width=55)
		self.button_selectAll.setStyleSheet(stylesheet)
		self.button_selectAll.clicked.connect(lambda *x: self.select_all())

		self.button_clear = widgets.FlatHoverButt('Clear', width=45)
		self.button_clear.setStyleSheet(stylesheet)
		self.button_clear.clicked[bool].connect(self.clear_selection)

		buttLay.addWidget(self.button_selectAll)
		buttLay.addWidget(self.button_clear)
		buttLay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

		self.mainLayout.addLayout(buttLay)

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
			self.content.entitylist_selection_changed.emit([])
##		self.signal_box2_is_dirty.emit(True)

	def clear_selection(self, *x):
		self.__debug('')
		self.content.clearSelection()
		self.content.entitylist_selection_changed.emit([])
##		self.signal_box2_is_dirty.emit(False)

	def has_filters(self):
		return len(self.content.selectedItems())>0


class Box_SolanMisc(sidebar_box2.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_SolanMisc').debug

	def build(self):
		self.__debug('')
		super(Box_SolanMisc, self).build()

		# TEXT SEARCH
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page['project']['id']

		# tags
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
		#row.widget.setMinimumWidth(175)

		# text search combo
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
		self.textSearch.textEditedDelayed.connect(lambda *x: self.on_changed())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			if self.textSearch.text():
				self.signal_box2_changed.emit(self)
		self.textSearchCombo.currentIndexChanged.connect(onChangeSearchColumn)

		tip = ('Search for text in given field.\n'
		       'Use * for wildards.\n'
		       'Enter * to search for all shots with text in given field.\n'
		       'Enter / to search for all shots with no text in given field.')
		self.textSearch.setToolTip(tip)
		self.textSearchCombo.setToolTip(tip)

		# MISC SEARCH
		self.mainLayout.addWidget(Separator())

		for code, label, data in [
		    ('location',     'Set',         dconfig.SETS),
		    ('sm_puppet',    'Puppet',      dconfig.PUPPETS_ONLY),
		    #('NOT_PUPPET',   'Not Puppet',      dconfig.PUPPETS_ONLY),
		    ('sm_puppet_count', 'Pup. Count',map(str, range(1,15))),
		    ('sm_prop_anim', 'Prop',        dconfig.PROP),
		    ('time_of_day',  'Time of Day', dconfig.TIME_OF_DAY),
		    #('has_dialogue', 'Dialogue',    ['?', 'Yes', 'No'])
		    ]:
			combo = self._build_comboBox(data)
			setattr(self, 'f_'+code, combo)
			self._add_label_widget_pair(label, combo)



		if os.getenv('USERNAME') in ('carl','hugo'):
			self.mainLayout.addWidget(Separator())
			for code, label, data in [
			    ('sm_breakdown_status',
			                     'Breakdown',   ['same', 'reject', 'missing']),
			    ('sm_anm_source','Animatic',    ['2', '3', '4'])]:
				combo = self._build_comboBox(data)
				setattr(self, 'f_'+code, combo)
				self._add_label_widget_pair(label, combo)


	def get_filters(self, ID=None):
		from qshot.qt.qthelpers import getValue
		values = {
		    'location':     ['is',       getValue(self.f_location)],
		    'sm_puppet':    ['contains', getValue(self.f_sm_puppet)],
		    'sm_prop_anim': ['contains', getValue(self.f_sm_prop_anim)],
		    'sm_puppet_count':['is',     getValue(self.f_sm_puppet_count)],
		    'time_of_day':  ['is',       getValue(self.f_time_of_day)],
		    'tagstr':       ['contains',getValue(self.f_tagstr)]
		}
		if os.getenv('USERNAME') in ('carl','hugo'):
			values.update({
			    'sm_anm_source':['is',       getValue(self.f_sm_anm_source)],
			    'sm_breakdown_status': ['is', getValue(self.f_sm_breakdown_status)]
			})

		entries = []
		url = []

		for k, (operator, value) in values.items():
			if value:
				entries.append([k, operator, value])
				# url.append('%s:%s:%s' % (k, operator, value))

		if hasattr(self, 'f_has_dialogue'):
			dialogue = getValue(self.f_has_dialogue)
			if dialogue=='?':
				entries.append(['has_dialogue', 'is', None])
				# url.append('has_dialogue:is:None')
			if dialogue=='Yes':
				entries.append(['has_dialogue', 'is', True])
				# url.append('has_dialogue:is:True')
			if dialogue=='No':
				entries.append(['has_dialogue', 'is', False])
				# url.append('has_dialogue:is:False')

		if hasattr(self, 'f_NOT_PUPPET'):
			if getValue(self.f_NOT_PUPPET):
				entries.append(['sm_puppet', 'not_contains', getValue(self.f_NOT_PUPPET)])

		import qshot.gui.pages.details_config as dconfig

		searchText = self.textSearch.text()
		if searchText:
			name = getValue(self.textSearchCombo)
			code = [c for n,c in dconfig.TEXTSEARCH_COLUMNS if n==name][0]

			if searchText=='/':
				entries.append([code, 'is_null', None])
				# url.append('code:is_null:None')
			else:
				entries.append([code, 'contains', searchText])
				# url.append('code:contains:'+searchText)

		if entries:
			filters = {
				'operator': 'all',
				'uid': ID,
##			    'url': '&'.join(url),
				'what': 'shot_solan_filters',
				'conditions': entries
			}
		else:
			filters = {}
		if ID:
			self.current_filters = filters
		return filters

	def has_filters(self):
		filters = self.get_filters()
		return not all([f[2] == '' for f in filters])


	def _build_comboBox(self, values):
		class COBBO(QtGui.QComboBox):
			def addItem(self, *args):
				super(COBBO, self).addItem(*args)
##				def paintEvent(self, event):
##					super(COBBO, self).paintEvent(event)\
##
##					painter = QtGui.QPainter()
##					painter.begin(self)
##					icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\qshot\qt\widgets\close_btn.png")
##					rect = self.rect()
##					painter.drawPixmap(rect.x()+rect.width()-30, rect.y()+3, icon)
##					painter.end()

		combo = COBBO(self)
		combo.setFocusPolicy(Qt.NoFocus)
		combo.addItem('')
		for v in values:
			combo.addItem(v)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)
		height = len(values)*14
		if height > 666:
			height = 666
		combo.view().setMinimumHeight(height)

		combo.currentIndexChanged.connect(lambda *x: self.on_changed())
##		self.widgets.append(combo)
		return combo



class Box_SolanVfx(sidebar_box2.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_SolanVfx').debug
	def build(self):
		self.__debug('')
		super(Box_SolanVfx, self).build()
		import qshot.ui.shot_form_sm_search_vfx_ui as ui

		self.widgets = []

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(QtGui.QComboBox.NoInsert)

		import qshot.gui.pages.details_config as cnf
		self.gui.f_sm_mattepaint.fill(cnf.MATTEPAINT, firstEmpty=True)

		# todo: either override all widgets, or make a single
		# setValueSignalFactoryThingamaboob function for all widget types
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, QtGui.QCheckBox):
				widget.clicked.connect(lambda *x: self.on_changed())
				self.widgets.append(widget)

			if isinstance(widget, QtGui.QRadioButton):
				widget.clicked.connect(lambda *x: self.on_changed())

		self.gui.f_sm_mattepaint.valueChanged.connect(
		    lambda *x: self.on_changed())

		self.gui.combo_comparison.currentIndexChanged.connect(
		    lambda *x: self.on_changed())

		self.gui.f_sm_vfx.setDelay(0.3)
		self.gui.f_sm_vfx.textEditedDelayed.connect(
		    lambda *x: self.on_changed())

		self.gui.f_sm_vfx.setPlaceholderText('Vfx Comments')
		self.gui.f_sm_mattepaint.lineEdit().setPlaceholderText('Matte Paintings')

		self.widgets.append(self.gui.f_sm_vfx)
		self.widgets.append(self.gui.f_sm_mattepaint)


	def get_filters(self, ID=None):
##		import qshot.gui.scratch as scratch
##		return scratch.shot_solan_vfx_filters(self, ID)
		comparision = self.gui.combo_comparison.currentText()
		match_how = 'all'
		if self.gui.rb_match_any.isChecked():
			match_how = 'any'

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
			return {
		        'operator': match_how,
		        'uid': ID,
		        'what': 'shot_solan_vfx',
		        'conditions': entries
		    }
		return []
	get_values = get_filters


	def has_filters(self):
		return len(self.get_filters()) > 0



class Box_VersionFilters(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_VersionFilters').debug
	def build(self):
		self.__debug('')
		super(Box_VersionFilters, self).build()
		import qshot.gui.ui.scratch.filter_versions_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_TakeFilters(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_TakeFilters').debug
	def build(self):
		super(Box_TakeFilters, self).build()
		import qshot.gui.ui.scratch.filter_takes_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_QubeFilters(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_QubeFilters').debug
	def build(self):
		super(Box_QubeFilters, self).build()
		import qshot.gui.ui.scratch.filter_qube_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


##import qshot.qgrid.simpleGrid as simpleGrid
##class NewThang(simpleGrid.View):
##	entitylist_selection_changed = QtCore.Signal()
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
##	signal_box2_is_dirty = QtCore.pyqtSignal(bool)

	def __init__(self, *args, **kwargs):
		super(SeqListWidget, self).__init__(*args, **kwargs)
		self.DICT = self.__dict__
		self.items = []
		self.sequences = []
##		self.entitylist_selection_changed.connect(self._on_selection_changed)

##	def _on_selection_changed(self, selection):
##		self.signal_box2_is_dirty.emit(len(selection)>0)

	def fill(self, sequences):
		self.clear()
		self.sequences =  sequences
		self.items = []
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			self.items.append(item)

			if self.config_page['projectname'] == 'solan2':
				# TEMP HACK FOR HUGO 2014-08-18
				if seq['title']:
					self.item(i).setText('%s (%s) - %s'\
					                     % (seq['code'], seq['old_name'], seq['title']))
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
			self._shit_has_been_selected_hack = True

	def select_items(self, seqnames, blockSignals=True):
		if blockSignals:
			self.blockSignals(True)
		if isinstance(seqnames[0], dict):
			seqnames = [q['code'] for q in seqnames]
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
		self.setStyleSheet(['color:grey',''][state])
		self._isEnabled = state


import qshot.qt.qthelpers as qth
class SolanQuickLinks(sidebar_box2.Box):
	def __init__(self, *args, **kwargs):
		super(SolanQuickLinks, self).__init__(*args, **kwargs)
		self.date_filter = None


	def build(self):
		self.setMaximumWidth(230)
		vert = self.mainLayout
##		vert = QtGui.QVBoxLayout(self)
##		vert.setContentsMargins(0,0,0,0) # ltrb
##
##		self.horizontalLayout = QtGui.QHBoxLayout()
##		self.horizontalLayout.setContentsMargins(0,0,0,0) # ltrb

		self._build_combo()
		labelLayout = self._build_labels()
		vert.addLayout(labelLayout)
		vert.addItem(QtGui.QSpacerItem(1, 5, QtGui.QSizePolicy.Minimum,
			                                   QtGui.QSizePolicy.Fixed))
		#self.combo.hide()

		firstRow = QtGui.QHBoxLayout()

		# Unit
		unitLabel, unitCombo = self._biild_unit_combo()
		firstRow.addWidget(unitLabel)
		firstRow.addWidget(unitCombo)

##		firstRow.addWidget(QtGui.QLabel(' Date:'))
##		self.dateEdit = DateEdit(self)
##		self.dateEdit.setMaximumWidth(40)
##		self.dateEdit.setEnabled(False)
##		self.dateEdit.dateChanged.connect(self.on_date_changed)

####		self.hiddenPuppy = QtGui.QLineEdit()
####		vert.addWidget(self.hiddenPuppy)
####		firstRow.addWidget(self.dateEdit)


		vert.addLayout(firstRow)
		vert.addWidget(self.combo)

		secondRow = QtGui.QHBoxLayout()
		vert.addLayout(secondRow)

		BUTTON = True
		if BUTTON:
			cb = QtGui.QPushButton('Shooting')
			cb.setCheckable(True)
			cb.setIcon(qicons2.shotgun.ip.getQIcon())
			firstRow.addWidget(cb)

			cb = QtGui.QPushButton('Apr/Final')
			cb.setCheckable(True)
			cb.setIcon(qicons2.qshot.sg_task.getQIcon())
			firstRow.addWidget(cb)

		else:
			from qshot.configg.colors.dark import CHECKBOX
			cb = QtGui.QCheckBox('Shooting')
			cb.setIcon(qicons2.shotgun.ip.getQIcon())
			firstRow.addWidget(cb)
			cb.setStyleSheet(CHECKBOX)

			cb = QtGui.QCheckBox('Apr/Final')
			cb.setIcon(qicons2.qshot.sg_task.getQIcon())
			firstRow.addWidget(cb)
			cb.setStyleSheet(CHECKBOX)

##		l = QtGui.QLabel('Clear filters below')
##		l = QtGui.QLabel('                   ')
##		l.setStyleSheet('color:rgb(200,200,200)')
##		secondRow.addWidget(l)

	def _biild_unit_combo(self):
			unitLabel = QtGui.QLabel('Unit')
			unitLabel.setMaximumWidth(20)
##			firstRow.addWidget(unitLabel)
			self.unitCombo = QtGui.QComboBox()
			self.unitCombo.addItem('')
			for i in range(1,12):
				self.unitCombo.addItem(str(i))
			self.unitCombo.view().setMinimumHeight(170)
			self.unitCombo.setMinimumWidth(40)
			self.unitCombo.setMaximumWidth(40)
			self.unitCombo.currentIndexChanged.connect(lambda x:self.dateChanged.emit(object))
			return unitLabel, self.unitCombo

	def _build_combo(self):
		#shahha.addWidget(QtGui.QLabel(' '))

		c = self.combo = QtGui.QComboBox(self)
		c.addItem('')
##		for code, name in self._entries:
##			c.addItem(code)
		c.addItem('date_search')

		def quickclcl(index):
			if index == 0:
				self.quciklink_label.setStyleSheet('')
				self.qucklink_clearButton.setText('')
			else:#if c.currentText()=='date_search':
				self.quciklink_label.setStyleSheet('color:lightBlue')
				self.qucklink_clearButton.setText('x')

		c.currentIndexChanged.connect(self.on_combo_index_changed)


	def on_combo_index_changed(self):
		print 'on_combo_index_changed', self.combo.currentText()
		url = self.combo.currentText()
		for code, label in self.labels.items():
			if code != url:# or url=='clear':
				label._currentColor = None
				label.setText()
		#self.labels['clear'].setVisible(url!='clear')
		self.linkActivated.emit(url)
		print 'linkActivated', url


	def _build_labels(self):
		vertLayout = QtGui.QVBoxLayout()
		hoLayout1 = QtGui.QHBoxLayout()
		hoLayout1.setContentsMargins(0,0,0,0) # ltrb

		hoLayout2 = QtGui.QHBoxLayout()
		hoLayout2.setContentsMargins(0,0,0,0) # ltrb
		vertLayout.addLayout(hoLayout1)
		vertLayout.addLayout(hoLayout2)
		self.labels = {}

		for code, name in [('monday','Monday'),
		                   ('tuesday','Tuesday'),
		                   ('wednesday','Wed'),
		                   ('thursday','Thursday'),
		                   ('friday','Friday')]:
			label = LinkLabel(self, code, name, 45)
			self.labels[code] = label
			hoLayout1.addWidget(label)
			hoLayout1.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Minimum))
			label.linkActivated.connect(self.on_label_clicked)

		for code, name in [('prev_week','Previous Week'),
		                   ('this_week','This Week'),
		                   ('next_week','Next Week')]:
			label = LinkLabel(self, code, name, 70)
			self.labels[code] = label
			hoLayout2.addWidget(label)
			hoLayout2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
			                                   QtGui.QSizePolicy.Minimum))
			label.linkActivated.connect(self.on_label_clicked)

		return vertLayout

	def on_label_clicked(self, url):
		#self.dateEdit.setEnabled(False)
##		self.hiddenPuppy.setFocus(True)
		#qth.setValue(self.combo, url, blockSignals=True)
		self.date_filter = url

	def on_date_changed(self, qdate):
		#self.labels['clear'].show()
		qth.setValue(self.combo, 'date_search', blockSignals=False)
		self.dateChanged.emit(qdate.toPyDate)



if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )