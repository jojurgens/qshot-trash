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


	def add_items(self, seqlist_height=370):
		# very ugly code: gonna refactor this, baby
		self.__debug2('')
		add = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		boxes['seqlist'] = Box_SeqList(self, self.page_type, self._projectname, height=seqlist_height)
		accordions['seqlist'] = add('Sequence', boxes['seqlist'], False)

		boxes['tasks'] = sidebar.Box_TaskFilters(self, self.page_type, self._projectname)
		accordions['tasks'] = add('Tasks', boxes['tasks'], False)

		for name in ('seqlist', 'tasks'):
			accordions[name].clear_selection.connect(
			        lambda: boxes[name].content.clear_selection())

			accordions['tasks'].clear_selection.connect(
			        lambda: boxes['tasks'].content.clear_selection())

		self.boxes['seqlist'].content.entitylist_selection_changed.connect(self._emit_filters_changed)
		self.boxes['tasks'].content.taskfilters_changed.connect(self._emit_filters_changed)


	def get_filters(self):
		self.__critical('get database filters from sidebar')
		filters = {}
		sequences = self.boxes['seqlist'].content.selected_entities()
		linked_tasks = self.boxes['tasks'].content.get_values()
		if sequences:
			filters['sequences'] = sequences
		if linked_tasks:
			filters['linked'] = {'Task': linked_tasks}
		return filters

	def _on_clear_taskfilters(self, *x):
		self.taskfilters.clear()
		self.sidebar_filters_changed.emit()



##	def add_seqlist(self):
##		self.seqlist = SeqListWidget(self.gui.box_seqlist)
##		#self.gui.box_seqlist.addw(1, self.seqlist)
##		self.gui.verticalLayout_2.insertWidget(1, self.seqlist)
##		self.gui.placeholder_seqlist.hide()
##		palette = self.gui.box_seqlist.palette()
##
####		palette = self.gui.box_seqlist.palette()
####		COLOR = (163,245,63)
####		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, QtGui.QColor(*COLOR))
####		palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, QtGui.QColor(21,34,123))
####
####		self.gui.box_seqlist.setPalette(palette)

	def fill_seqlist(self, seqnames):
		self.__debug2('')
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


##	def _emit_signal(self, signal, *args):
##		self.__signal('Sidebar emit %s(%s)' % (signal, args))
##		signal.emit(*args)


class Box_SeqList(sidebar.Box):
	def build(self):
		super(Box_SeqList, self).build()
		if NEW_THANHG:
			self.content = setupView(self)
		else:
			self.content = SeqListWidget(self, self._projectname, **self._kwargs)

		self.mainLayout.addWidget(self.content)


	def set_value(self, seqs, blockSignals=True):
		self.content.select_items(seqs, blockSignals)

	def get_sequences(self):
		return self.content.sequences

	def select_all(self):
		self.content.selectAll()


##		k = QtGui.QHBoxLayout(self)
##		k.addWidget(QtGui.QLabel('All  '))
##		k.addWidget(QtGui.QLabel('  Filters  '))
##		k.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
##		self.mainLayout.addLayout(k)



class Box_VersionFilters(sidebar.Box):
	def build(self):
		super(Box_VersionFilters, self).build()
		import qshot.gui.ui.scratch.filter_versions_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_TakeFilters(sidebar.Box):
	def build(self):
		super(Box_TakeFilters, self).build()
		import qshot.gui.ui.scratch.filter_takes_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


class Box_QubeFilters(sidebar.Box):
	def build(self):
		super(Box_QubeFilters, self).build()
		import qshot.gui.ui.scratch.filter_qube_ui as v_ui

		Frame = QtGui.QFrame()
		self.mainLayout.addWidget(Frame)
		ui = v_ui.Ui_Frame()
		ui.setupUi(Frame)


import qshot.qgrid.simpleGrid as simpleGrid
class NewThang(simpleGrid.View):
	entitylist_selection_changed = QtCore.Signal()

	def fill(self, sequences):
		self.model.setupData(['seqname'], [x['code'] for x in sequences])

	def selectionChanged(self, *x):
		x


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

	def selected_entities(self):
		return [x.DATA for x in self.selectedItems()]


	def select_items(self, seqnames, blockSignals=True):
		if blockSignals:
			self.blockSignals(True)
		seqnames = map(unicode, seqnames)
		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in seqnames)
			if text in seqnames:
				items.append(item)
		if not seqnames or seqnames==['']:
			self.clear_selection()
		else:
			self.scrollToItem(items[0])
		self.blockSignals(False)


"""
	QList<QListWidgetItem*> MyListWidget::visibleItems() {
    QList<QListWidgetItem>* output = new QList<QListWidgetItem*>();

    // make sure we have some items
    if ( !this->count() ) {
        return output;
    }

    // calculate the beginning and end items in our range
    QListWidgetItem* minimumItem = this->itemAt(5, 5);
    QListWidgetItem* maximumItem = this->itemAt(5, this->height() - 5);

    if ( !minimumItem ) { minimumItem = this->item(0); }
    if ( !maximumItem ) { maximumItem = this->item(this->count() - 1); }

    // get the start and end rows
    int minimum_row = this->indexForItem(minimumItem)->row();
    int maximum_row = this->indexForItem(maximumItem)->row();

    for (int row = minimum_row; row <= maximum_row; row++) {
        output->append(this->item(row));
    }

    return output;
	}"""

if __name__ == '__main__':
	_demo()