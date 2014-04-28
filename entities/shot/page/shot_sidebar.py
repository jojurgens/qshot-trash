# -*- coding: utf-8 -*-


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
#import qshot.gui.ui.sidebar_shot_ui as ui
import qshot.gui.taskfilters as taskfilters
import qshot.loggers
import qshot.config as CONFIG
import qshot.gui.pages.sidebar as sidebar


class SideBar(QtGui.QScrollArea):
	#sidebar_sequence_selected = QtCore.pyqtSignal(list)
	sidebar_filters_changed = QtCore.pyqtSignal()

	__logname = 'qgui.pages.shot.shot_sidebar.SideBar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__debug2 = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).critical
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent, projectname):
		self.__debug('')
		super(SideBar, self).__init__(parent)
		self._projectname = projectname
		self.build()

	def build(self):
		self.__debug2('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)
		#self.gui = SidebarUi(parent)

		self.mainLayout = QtGui.QVBoxLayout(self)
		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)
		self.frame = self
		self.mainLayout.setContentsMargins(5,5,0,5) # l t r b

		self.accordion_widget = accordion.AccordionWidget(self)
		self.accordion_widget.setFrameShape(QtGui.QFrame.NoFrame)
		self.accordion_widget.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
		self.accordion_widget.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		#self.accordion_widget.layout().setContentsMargins(0,0,220,0)

		acordionLayout = QtGui.QVBoxLayout(self)
		acordionLayout.addWidget(self.accordion_widget)
		self.mainLayout.insertWidget(0, self.accordion_widget)

		if QtGui.QApplication.instance().dark:
			import qshot.qgrid._dependencies.darkscheme as scheme
			palette = self.palette()
			sidebar_color = QtGui.QColor(*scheme.SIDEBAR)
			box_color = QtGui.QColor(*scheme.SIDEBAR_BOX_CONTENT)

			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, box_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, box_color)
			self.frame.setPalette(palette)

		self.add_items()


	def add_items(self):
		self.__debug2('')
		self.box_seqlist = Box_SeqList(self, self._projectname, height=370)

		self.box_taskfilters = Box_TaskFilters(self, self._projectname)

		self.box_version_filters = Box_VersionFilters(self, self._projectname)
		self.box_take_filters = Box_TakeFilters(self, self._projectname)
		self.box_qube_filters = Box_QubeFilters(self, self._projectname)
		#self.accordion_widget.setContentsMargins(0,0,10,0)

		#self.box_seqlist.setContentsMargins(2,0,2,6)# left top right bottom

		self.box_seqlist_accordionItem = self.accordion_widget.addItem(
	        'Sequences', self.box_seqlist, False)#settings['collapse_state'][boxname])
		self.box_taskfilters_accordionItem = self.accordion_widget.addItem(
	        'Tasks', self.box_taskfilters, False)#settings['collapse_state'][boxname])
		self.box_version_filters_accordionItem = self.accordion_widget.addItem(
	        'Versions', self.box_version_filters, False)#settings['collapse_state'][boxname])
		self.box_take_filters = self.accordion_widget.addItem(
	        'Takes', self.box_take_filters, False)#settings['collapse_state'][boxname])
		self.box_qube_filters = self.accordion_widget.addItem(
	        'Qube', self.box_qube_filters, False)#settings['collapse_state'][boxname])

		self.box_seqlist_accordionItem.clear_selection.connect(
	        lambda: self.box_seqlist.content.clear_selection())
		self.box_taskfilters_accordionItem.clear_selection.connect(
	        lambda: self.box_taskfilters.content.clear_selection())

		self.box_seqlist.content.entitylist_selection_changed.connect(
		    lambda x: self.sidebar_filters_changed.emit())

		self.box_taskfilters.content.taskfilters_changed.connect(
		    lambda: self.emit_signal(self.sidebar_filters_changed))

		#self.frame.setStyleSheet('background-color:rbg(27,171,221)')

##
##		vig = self.accordion_widget.widgetAt(0)
#	KUK(self.box_seqlist)
##
##		vig = self.accordion_widget.widgetAt(0)
##		vig.setContentsMargins(19,31,23,22)

##		#self.setLayout(self.gui)
##		self.add_seqlist()
##		self.add_comments_filter()
##		self.add_taskfilters()
##		self.connect_slots()

		#self.box_seqlist.setStyleSheet('background-color:rgb(1,221,233)')
##		#-----------------------------------------------------------------


##		# debug text QPlainTextEdit
##		filters_panel = QtGui.QPlainTextEdit()
##		filters_panel.setFixedHeight(130)
##		filters_panel.setWordWrapMode(0)
##		font = QtGui.QFont()
##		font.setFamily('Courier New')
##		filters_panel.setFont(font)
##
##		import pprint
##		def on_sidebar_filters_changed():
##			text = pprint.pformat(self.get_filters())
##			filters_panel.setPlainText(text)
##		self.sidebar_filters_changed.connect(on_sidebar_filters_changed)
##		self.gui.verticalLayout_2.insertWidget(23, filters_panel)
##		#self.gui.verticalLayout_4.addWidget(filters_panel)

		#-----------------------------------------------------------------


	def get_filters(self):
		self.__critical('get database filters from sidebar')
		return {
		    'all_seqs': False,#self.gui.checkBox_2.isChecked(),
		    'seqnames': [x for x in self.box_seqlist.content.selectedNames()],
		    'linked': {
		        'Task': self.box_taskfilters.content.get_values()
		    },
		    'comments': ''#unicode(self.field_comments.toPlainText())
		}

	def has_filters(self):
		print 'has_filters() ALWASY TRUE'
		return True
		self.__debug2('')
		fltr = self.get_filters()
		if any([fltr['all_seqs'], fltr['comments'], fltr['seqnames']]):
			return True
		for t in fltr['linked']['Task']:
			if [v for v in t.values() if v not in (None,'')]:
				return True
		return False

#	def connect_slots(self):


		#def _on_all_seqs_on(*x):
		#	self.seqlist.selectNone(True)
		#	self.sidebar_filters_changed.emit()
		#self.gui.checkBox_2.clicked.connect(_on_all_seqs_on)

##		self.field_comments.plainTextEdit_changed.connect(
##		    lambda: self.sidebar_filters_changed.emit())


##		def _on_clear_seqs(*x):
##			self.seqlist.selectNone(True)
##			self.gui.checkBox_2.setChecked(False)
##			self.sidebar_filters_changed.emit()
##
##		self.gui.clear_seqlist.clicked.connect(_on_clear_seqs)

##		def _on_clear_taskfilters(*x):
##			self.taskfilters.clear()
##			self.sidebar_filters_changed.emit()
##		self.gui.clear_taskfilters.clicked.connect(_on_clear_taskfilters)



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
		self.box_seqlist.content.fill(seqnames)


	def set_seqnames(self, seqnames, blockSignals=True):
		self.__debug2('')
		self.box_seqlist.set_value(seqnames, blockSignals)


##	def add_taskfilters(self):
##		self.gui.placeholder_taskfilters.hide()
##		self.taskfilters = taskfilters.TaskFilters(self, 'Shot', None, 'pelle2')
##		#self.gui.box_taskfilters.insertWidget(7, self.taskfilters)
##
##		self.gui.verticalLayout_3.addWidget(self.taskfilters)
##		self.taskfilters.taskfilters_changed.connect(
##		    lambda: self.emit_signal(self.sidebar_filters_changed))


	def add_comments_filter(self):
		self.__debug2('')
		self.gui.field_comments_placeholder.hide()
		self.field_comments = PlainTextEdit(self)
		self.field_comments.setFixedHeight(40)
		self.gui.verticalLayout_4.addWidget(self.field_comments)


	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)







class SidebarUi(QtGui.QScrollArea):
	def __init__(self, parent):
		super(SidebarUi, self).__init__(parent)
		self.setupUi(self)
		self.setFixedWidth(190)
		#self.initSlots()

	def setupUi(self, parent):
		super(SidebarUi, self).setupUi(parent)

		self.field_qube_status_blocked.setIcon(qicons.balls.yellow.getQIcon())
		self.field_qube_status_pending.setIcon(qicons.balls.grey.getQIcon())
		self.field_qube_status_failed.setIcon(qicons.balls.red.getQIcon())
		self.field_qube_status_killed.setIcon(qicons.balls.red.getQIcon())
		self.field_qube_status_running.setIcon(qicons.balls.green.getQIcon())
		self.field_qube_status_complete.setIcon(qicons.balls.blue.getQIcon())





class PlainTextEdit(QtGui.QPlainTextEdit):
	'''LineEdit with key events'''
	# todo: fix unicode - scandinavian chars etc
	plainTextEdit_changed = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None):
		super(PlainTextEdit, self).__init__(parent)
		self.setTabChangesFocus(True)


	def event(self, event):
		# The Tab and Shift+Tab keys are only passed to the widget if they are
		# not used by the focus-change mechanisms.
		if event.type() == QtCore.QEvent.KeyPress:
			if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
				self.plainTextEdit_changed.emit(self.toPlainText())
				return super(PlainTextEdit, self).event(event)
			elif event.key() == Qt.Key_Escape:
				self.setPlainText('')
				self.plainTextEdit_changed.emit('')
				return True
			else:
				return super(PlainTextEdit, self).event(event)
		else:
			return super(PlainTextEdit, self).event(event)





class Box_SeqList(sidebar.Box):
	def build(self):
		super(Box_SeqList, self).build()
		self.content = SeqListWidget(self, self._projectname, **self._kwargs)
		self.mainLayout.addWidget(self.content)


	def set_value(self, seqs, blockSignals=True):
		self.content.select_items(seqs, blockSignals)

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


class Box_TaskFilters(sidebar.Box):
	def build(self):
		super(Box_TaskFilters, self).build()

		self.content = taskfilters.TaskFilters(self, self._entity_type, None,
		                                       self._projectname)
		self.mainLayout.addWidget(self.content)




class SeqListWidget(sidebar.EntityListWidget):

	def __init__(self, *args, **kwargs):
		super(SeqListWidget, self).__init__(*args, **kwargs)
		self.items = []

	def fill(self, sequences):
		self.clear()
		self.items = []
		#seqnames.remove('')
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			self.items.append(item)
			if seq['title']:
				self.item(i).setText('%s - %s' % (seq['code'], seq['title']))
			else:
				self.item(i).setText(seq['code'])


	def selectedNames(self):
		return [unicode(x.text()).split(' - ')[0] \
		        for x in self.selectedItems()]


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

##		self.setToolTip('delta: %s, ori: %s, min: %s, max: %s, val: %s'\
##		                % (event.delta(), event.orientation(), minimum, maximum, value))


def demo():
	from qshot.qgrid._dependencies.window3 import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(250, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = SideBar(self, 'solan')
			widget.setLayout(self.sidebar.mainLayout)

##			filters_panel = QtGui.QPlainTextEdit()
##			filters_panel.setFixedHeight(150)
##			filters_panel.setWordWrapMode(0)
##			font = QtGui.QFont()
##			font.setFamily('Courier New')
##			filters_panel.setFont(font)
##
##			self.sidebar.gui.verticalLayout_2.insertWidget(13, filters_panel)
##
##			import pprint
##			def on_sidebar_filters_changed():
##				text = pprint.pformat(self.sidebar.get_filters())
##				filters_panel.setPlainText(text)
##			self.sidebar.sidebar_filters_changed.connect(on_sidebar_filters_changed)

			#self.sidebar.sequence_selected.connect(self.sequence_selected)

			seqnames = [{'code':'q%03d.0'%i, 'title':'','id':i} for i in range(1,66)]
			#seqnames.extend(['','','','',''])
			self.sidebar.fill_seqlist(seqnames) # rename to fill_seqlist

##			shak = QtGui.QTextBrowser()
##			shak.setMaximumHeight(250)
##			self.sidebar.mainLayout.addWidget(shak)
##
##			def show_filters():
##				filters = self.sidebar.get_filters()
##				import pprint
##				shak.setText('<pre>%s</pre>' % pprint.pformat(filters))
##			self.sidebar.sidebar_filters_changed.connect(show_filters)

		def sequence_selected(self, selected):
			print map(str, selected)


	Demo.launch(dark=True)


if __name__ == '__main__':
	demo()
