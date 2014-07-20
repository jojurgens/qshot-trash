# -*- coding: utf-8 -*-

NEW_THANHG = False

import os, sys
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
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.qt.icons as qicons
import qshot.qt.widgets.lineEdit as qLineEdit
import qshot.qt.qtwidgets as qtwidgets
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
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


	def add_items(self, seqlist_height=120):
		# very ugly code: gonna refactor this, baby
		self.__debug2('')
##		if self.config_page['projectname'] in ('pelle1', 'pelle2','solan', 'solan2', 'knerten2',
##		                                       'knerten3','kurt','kutoppen','knutsen'):
		seqlist_height = 250

		add = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		boxes['seqlist'] = Box_SeqList(self, self.page_type,
		                               self._projectname,
		                               height=seqlist_height,
		                               config_page=self.config_page)
		accordions['seqlist'] = add('Sequence', boxes['seqlist'], False)

		if self.config_page['projectname'] in ('solan','solan2','solan2_animatic3',
		                                       'solan2_animatic35','solan2_animatic4'):


			boxes['sm_misc'] = Box_SolanMisc(self, self.page_type, self._projectname)
			accordions['sm_misc'] = add('Search Shot Data', boxes['sm_misc'], False)

			boxes['sm_vfx'] = Box_SolanVfx(self, self.page_type, self._projectname)
			accordions['sm_vfx'] = add('Search Vfx', boxes['sm_vfx'], False)

		boxes['tasks'] = sidebar.Box_TaskFilters(self, self.page_type, self._projectname)
		accordions['tasks'] = add('Tasks', boxes['tasks'], False)

		for name in ('seqlist', 'tasks'):
			accordions[name].clear_selection.connect(
			        lambda: boxes[name].content.clear_selection())

			accordions['tasks'].clear_selection.connect(
			        lambda: boxes['tasks'].content.clear_selection())

		self.boxes['seqlist'].content.entitylist_selection_changed.connect(self._emit_filters_changed)
		self.boxes['tasks'].content.taskfilters_changed.connect(self._emit_filters_changed)

		if 'sm_vfx' in self.boxes:
			self.boxes['sm_misc'].signal_box_changed_NEW_SIGNAL.connect(self._emit_filters_changed)
			self.boxes['sm_vfx'].signal_box_changed_NEW_SIGNAL.connect(self._emit_filters_changed)

		self._setup_custom_search_widgets()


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
		self.mainLayout.insertWidget(0, self.custom_search_checkbox)
		self.mainLayout.insertWidget(1, self.custom_search)


	def get_filters(self):
		self.__critical('get database filters from sidebar')
		filters = {}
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

		if 'sm_vfx' in self.boxes:
			bananas = self.boxes['sm_vfx'].get_values()
			if bananas:
				filters['conditions'] = bananas

		import qshot.gui.scratch as scratch
		if 'qshot-dev' in __file__:
			reload(scratch)
		filters = scratch.shot_solan_filters(self, filters)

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
	def build(self):
		self.__debug('')
		super(Box_SeqList, self).build()
		if NEW_THANHG:
			self.content = setupView(self)
		else:
			self.content = SeqListWidget(self, self._projectname,
			                             config_page=self.config_page, **self._kwargs)
		self.mainLayout.addWidget(self.content)
		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(9,9,9,0)

		buttLay = QtGui.QHBoxLayout()
		buttLay.setMargin(0)

		import qshot.gui.widgets as widgets
		stylesheet = """QPushButton {color: grey;}
		                QPushButton::hover {color: rgb(200,200,200);}"""
		self.button_selectAll = widgets.FlatHoverButt('Select All', width=55)
		self.button_selectAll.setStyleSheet(stylesheet)
		self.button_selectAll.clicked[bool].connect(self.select_all)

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

	def select_all(self, *x):
		self.__debug('')
		self.content.selectAll()
		self.content.entitylist_selection_changed.emit([])

	def clear_selection(self, *x):
		self.__debug('')
		self.content.clearSelection()
		self.content.entitylist_selection_changed.emit([])



class Box_SolanMisc(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_SolanMisc').debug
	def build(self):
		self.__debug('')
		super(Box_SolanMisc, self).build()
		import qshot.gui.pages.details_config as dconfig

		def label_widget_pair(text, widget):
			label = QtGui.QLabel(text+' ')
			label.setMinimumWidth(66)
			label.setMaximumWidth(66)
			label.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignRight|QtCore.Qt.AlignVCenter)

			#widget.setMinimumWidth(150)

			layout = QtGui.QHBoxLayout()
			layout.addWidget(label)
			layout.addWidget(widget)
			self.mainLayout.addLayout(layout)
			return layout, label

		#self.combo_shotCollections = QtGui.QComboBox()
		def comboBox(values):
			combo = QtGui.QComboBox(self)
			combo.setFocusPolicy(Qt.NoFocus)
			combo.addItem('')
			for v in values:
				combo.addItem(v)
			#combo.view().sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.MinimumExpanding)
			combo.view().setMinimumHeight(len(values)*14)
			combo.currentIndexChanged.connect(lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())
			return combo

		self.f_location = comboBox(dconfig.SETS)
		label_widget_pair('Sets', self.f_location)

		self.f_sm_puppet = comboBox(dconfig.PUPPETS_ONLY)
		label_widget_pair('Puppets', self.f_sm_puppet)

		self.f_sm_prop_anim = comboBox(dconfig.PROP)
		label_widget_pair('Props', self.f_sm_prop_anim)

		self.f_time_of_day = comboBox(dconfig.TIME_OF_DAY)
		label_widget_pair('Time of Day', self.f_time_of_day)

		self.f_has_dialogue = comboBox(['?', 'Yes', 'No'])
		label_widget_pair('Dialogue', self.f_has_dialogue)


		self.f_sm_breakdown_status = comboBox(['same', 'reject', 'missing'])
		label_widget_pair('Breakdown', self.f_sm_breakdown_status)

		self.f_sm_anm_source = comboBox(['2', '3'])
		label_widget_pair('Animatic', self.f_sm_anm_source)

		from qshot.qt.widgets.separator import Separator
		self.mainLayout.addWidget(Separator())

		self.textSearchCombo = QtGui.QComboBox()

		for name, code in dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchCombo.addItem(name)
		self.textSearchCombo.setCurrentIndex(1)
		label_widget_pair('Search Text', self.textSearchCombo)

		# text search ClearableLineEdit
		self.textSearch = qLineEdit.ClearableLineEdit()
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.setDelay(0.3)
		self.textSearch.textEditedDelayed.connect(
		    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())
		self.mainLayout.addWidget(self.textSearch)

		def onChangeSearchColumn(*x):
			if self.textSearch.text():
				self.signal_box_changed_NEW_SIGNAL.emit()
		self.textSearchCombo.currentIndexChanged.connect(onChangeSearchColumn)

		tip = ('Search for text in given field.\n'
		       'Use * for wildards.\n'
		       'Enter * to search for all shots with text in given field.\n'
		       'Enter / to search for all shots with no text in given field.')
		self.textSearch.setToolTip(tip)
		self.textSearchCombo.setToolTip(tip)



class Box_SolanVfx(sidebar.Box):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Box_SolanVfx').debug
	def build(self):
		self.__debug('')
		super(Box_SolanVfx, self).build()
		import qshot.ui.shot_form_sm_search_vfx_ui as ui

		Frame = QtGui.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(QtGui.QComboBox.NoInsert)

		import qshot.gui.pages.details_config as cnf
		self.gui.f_sm_mattepaint.fill(cnf.MATTEPAINT, firstEmpty=True)

		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, QtGui.QCheckBox):
				widget.clicked.connect(
				    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())
			if isinstance(widget, QtGui.QRadioButton):
				widget.clicked.connect(
				    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())
		self.gui.f_sm_mattepaint.valueChanged.connect(
		    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())
		self.gui.combo_comparison.currentIndexChanged.connect(
		    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())

		self.gui.f_sm_vfx.setDelay(0.3)
		self.gui.f_sm_vfx.textEditedDelayed.connect(
		    lambda *x: self.signal_box_changed_NEW_SIGNAL.emit())

		self.gui.f_sm_vfx.setPlaceholderText('Vfx Comments')
		self.gui.f_sm_mattepaint.lineEdit().setPlaceholderText('Matte Paintings')


	def get_values(self):
		import qshot.gui.scratch as scratch
		if 'qshot-dev' in __file__:
			reload(scratch)
		return scratch.shot_solan_vfx_filters(self)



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
	def __init__(self, *args, **kwargs):
		super(SeqListWidget, self).__init__(*args, **kwargs)
		self.DICT = self.__dict__
		self.items = []
		self.sequences = []

	def fill(self, sequences):
		self.clear()
		self.sequences =  sequences
		self.items = []
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			self.items.append(item)
			if seq['title']:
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


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'name':'solan2',
	                        'page_type':'Shot'})