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
#import qshot.qt.widgets.accordion as accordion
#accordion.AccordionWidget.NoDragDrop = True

import qshot.qt.icons as qicons
#import qshot.gui.ui.sidebar_shot_ui as ui
#import qshot.gui.taskfilters as taskfilters
import qshot.loggers
import qshot.config as CONFIG

import qshot.gui.pages.sidebar as sidebar


#import qshot.qt.widgets.statusCombo as COCK

class SideBar(QtGui.QScrollArea):
	#sidebar_sequence_selected = QtCore.pyqtSignal(list)
	sidebar_filters_changed = QtCore.pyqtSignal()

	__logname = 'qshot.entities.project.page.project_sidebar.SideBar'
	__logname = 'qshot.entities.project.page.project_sidebar.SideBar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__debug2 = qshot.loggers.register_logger(__logname).debug
	__critical = qshot.loggers.register_logger(__logname).critical
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent, projectname):
		self.__debug('')
		super(SideBar, self).__init__(parent)
		self._projectname = projectname
		self.build()

		#self.projects = get_projects()#[{'code':'project_%03d'%i, 'title':'','id':i} for i in range(1,66)]
		#self.fill_seqlist(self.projects)

	def build(self):
		self.__debug2('')
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setFrameShape(QtGui.QFrame.NoFrame)
		#self.gui = SidebarUi(parent)

		self.mainLayout = QtGui.QVBoxLayout(self)

		filter_layout = QtGui.QVBoxLayout(self)
		filter_layout.addWidget(QtGui.QLabel('Show'))
		radio_buttons = {}
		for thing in ('All','Active','Archived','Pitches'):
			radio_buttons[thing] = QtGui.QRadioButton(thing)
			filter_layout.addWidget(radio_buttons[thing])
		radio_buttons['All'].setChecked(True)

		self.mainLayout.addLayout(filter_layout)

		self.box_seqlist = Box_SeqList(self)
		self.mainLayout.addWidget(self.box_seqlist)

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.insertWidget(0, QtGui.QLabel('SideBar.mainLayout'))

		self.mainLayout.setContentsMargins(15,15,15,15) # l t r b

		if QtGui.QApplication.instance().dark:
			import qshot.qgrid._dependencies.darkscheme as scheme
			palette = self.palette()

			#sidebar_color = QtGui.QColor(1,111,222)
			#box_color = QtGui.QColor(0,0,254)

			sidebar_color = QtGui.QColor(*scheme.SIDEBAR)
			box_color = QtGui.QColor(*scheme.SIDEBAR_BOX_CONTENT)

			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Window, sidebar_color)
			palette.setBrush(QtGui.QPalette.Active, QtGui.QPalette.Base, box_color)
			palette.setBrush(QtGui.QPalette.Inactive, QtGui.QPalette.Base, box_color)
			self.setPalette(palette)


	def fill_seqlist(self, seqnames):
		self.__debug2('')
		self.box_seqlist.content.fill(seqnames)


	def set_seqnames(self, seqnames, blockSignals=True):
		self.__debug2('')
		self.box_seqlist.set_value(seqnames, blockSignals)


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

	def emit_signal(self, signal, *args):
		self.__signal(str(signal))
		print 'emit', signal
		signal.emit(*args)





class Box_SeqList(sidebar.Box):
	def build(self):
		super(Box_SeqList, self).build()
		self.content = SeqListWidget(self, self._projectname, **self._kwargs)
		self.mainLayout.addWidget(self.content)


##	def set_value(self, seqs, blockSignals=True):
##		self.content.select_items(seqs, blockSignals)

class SeqListWidget(sidebar.EntityListWidget):
	pass

def get_projects():
	import qshot.sql.model as m
	projects = m.Project.query().order_by(m.Project.code).all()
	projects = [{'code':p.code, 'title':'', 'id':p.id} for p in projects]
	return projects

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

			projects = get_projects()#[{'code':'project_%03d'%i, 'title':'','id':i} for i in range(1,66)]
			#seqnames.extend(['','','','',''])
			self.sidebar.fill_seqlist(projects)

		def sequence_selected(self, selected):
			print map(str, selected)

	Demo.launch(dark=True)


if __name__ == '__main__':
	demo()