# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import

import os, sys, time
_total_time = time.time()

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp


	# run with SqLite. Doesn't work with OmniBar
	### -sqlite -create_demo_project -sqlite_file C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qclock.db
	##sys.argv = [sys.argv[0], '-sqlite', '-create_demo_project',
	##			'-sqlite_file', 'C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\qshot-dev\\qclock.db']

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets import separator
from qshot import application

from .ui import header_ui, summary_ui, add_task_row_ui

qshot.QCLOCK_HACK = True

OTHER_TASKS = u"""Andre Kostnader
Anim Test
Animasjonsmateriell
Animasjonsregi
Animation Supervisor
Animator 1
Annet Personale
Asset Supervisor
Break Down/Produksjonsplan
Cgi Supervisor
Comp Supervisor
Dekorasjon 1
Dekorasjon 2
Design
Edit (Technical)
Ideling
Innspillingsleder
It Support Animasjon
Kameraassistent
Klippeassistent
Klipper
Manuskript
Møtekostnader
Nedbrekk
New Employee / Setup
Online Tekster
Pipelineutvikler
Pre-Prod: Asset R&D
Pre-Prod: Design
Pre-Prod: Model
Pre-Prod: Møtekostnader
Pre-Prod: Prosjektleder/Line Producer
Pre-Prod: Rig
Pre-Prod: Rig R&D
Pre-Prod: Storyboard/Animatic
Presentasjon
Production Designer
Produksjon Trailer/Teaser
Produksjonsleder
Produsent
Prosjektleder/Line Producer
Regissør
Rig Supervisor
Roms, Poses
Scenograf
Storyboard/Animatic
Tech Fix
Teksting/Oversett
Testing/Delivery
Textless Versjon
Utvikling: Design
Vfx Development
Vfx Supervisor""".split('\n')

class Summary(QtGui.QWidget):
	tooMuchStuff = False

	def __init__(self, parent):
		super(Summary, self).__init__(parent)
		if self.tooMuchStuff:
			self.ui = summary_ui.Ui_Form()
			self.ui.setupUi(self)
		else:
			self.ui = self
			self.mainLayout = QtGui.QHBoxLayout(self)
			self.l_total = QtGui.QLabel(self)
			font = QtGui.QFont()
			font.setPointSize(13)
			self.l_total.setFont(font)
			self.l_total.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
			self.mainLayout.addWidget(self.l_total)


	def refresh(self):
		tasks = self.page.ENTITY_LIST2
		tasksSelected = self.page.selectedEntities()
		if self.tooMuchStuff:
			if len(tasksSelected)==1:
				task = tasksSelected[0]
				adjust = task['days_adjust'] or 0
				bid = (task['bid_days'] or 0) + adjust
				worked = task['worked'] or 0
				remain = bid - worked

				self.ui.l_linkname.setText(task['code'])
				self.ui.l_bid_days.setText('Bid Days: %.1f d' % bid)
				self.ui.l_total_worked.setText('Total Worked: %.1f d' % worked)
				self.ui.l_remaining.setText('Remaining: %.1f d' % remain)
			else:
				for l in ('l_linkname', 'l_bid_days', 'l_total_worked', 'l_remaining'):
					getattr(self.ui, l).setText('')

			if tasksSelected:
				totalSelected = sum([(t['worked2'] or 0) for t in tasksSelected])
				self.ui.l_selected.setText('Selected: %.1f hrs' % totalSelected)
			else:
				self.ui.l_selected.setText('')

		if tasks:
			totaTotal = sum([(t['hours'] or 0) for t in tasks])
			self.ui.l_total.setText('Total: %.1f hrs' % totaTotal)
		else:
			self.ui.l_total.setText('')



class AddTaskWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(AddTaskWidget, self).__init__(parent)
		self.ui = add_task_row_ui.Ui_Form()
		self.ui.setupUi(self)
		for task in OTHER_TASKS:
			self.ui.SelectTaskCombo.addItem(task)


class QClockWindow(QtGui.QMainWindow):
	def __init__(self, parent):
		super(QClockWindow, self).__init__(parent)

		self.centralWidget = QtGui.QWidget(self)
		self.setCentralWidget(self.centralWidget)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.centralWidget.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.centralWidget.setContentsMargins(0,0,0,0)

		self.header = header_ui.Ui_Form()
		self.header.setupUi(self)
		self.mainLayout.addLayout(self.header.verticalLayout_2)
		self.header.widget.setFixedHeight(72)
		self.mainLayout.addWidget(separator.Separator(self))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap('C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/icons/icons/clocks/pngaaa.com-329592.png'))
		self.header.logoButton.setIcon(icon)
		self.header.widget.setStyleSheet('background-color:#243961')

		self.innerLayout = QtGui.QVBoxLayout()
		w = 15
		self.innerLayout.setContentsMargins(w,w,w,w)
		self.mainLayout.addLayout(self.innerLayout)

		self.otherTasks = AddTaskWidget(self)
		self.innerLayout.addWidget(self.otherTasks)
		self.innerLayout.addWidget(separator.Separator(self))
		self.otherTasks.setFixedHeight(165)

		self.summaryWIdget = Summary(self)
		self.innerLayout.addWidget(self.summaryWIdget)
		#self.summaryWIdget.setFixedHeight(89)

	def injectQshot(self, toolbar, grid):
		self.grid = grid
		self.summaryWIdget.grid = grid
		self.innerLayout.insertWidget(0, toolbar)
		self.innerLayout.insertWidget(1, grid.VIEW)
		toolbar.megaWidget.userLabel.hide()
		toolbar.megaWidget.userWidget.hide()
		toolbar.megaWidget.addButton.setText('Add')

def demo():
	qshot.startup.create_demo_project()
	qapp = QtGui.QApplication([])
	from qshot.qt import style
	style.applyQshotStyle()
	appStyle = qapp.styleSheet()
	appStyle += """
	QLineEdit {{
		border: 1px solid rgb({0},{0},{0});
	}}
	QComboBox {{
		border: 1px solid rgb({0},{0},{0});
	}}
	QPushButton {{
		border: 1px solid rgb({0},{0},{0});
	}}
	""".format(75)
	qapp.setStyleSheet(appStyle)

	#style.applyQshotStyle()
	qshotWindow = application.EntityWindow.taskwork(has_sidebar=False,
													has_details=False,
													#has_movie=False,
													auto_load=True,

													viewLayout_box = True,
													viewLayout_card = True,
													##has_text_search=False,
													##has_add_entity = None,
													##has_edit_entity = None,
													##has_open_dir =   None,
													has_tabs = False,
													hasDetailsForm = None,
													#has_retire = None,
													#has_editMenu = None,
													has_subtabs=False,
													#has_right_sidebar=False,
													exec_=False,
													show=False,
													gridConfig={
														'showSwitchWidget': False})
	#qshotWindow.show()
	qshot.wing()

	window = QClockWindow(None)
	window.setWindowTitle('TripleQ')

	icon = QtGui.QIcon()
	icon.addPixmap(QtGui.QPixmap('C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\icons/icons/clocks/pngaaa.com-329592.png'))
	window.setWindowIcon(icon)

	qshotWindow.page.QCLOCK_HACK = True

	grid = qshotWindow.page.PANELS._mainGrid()
	window.injectQshot(qshotWindow.page.PANELS.mainPage.toolBar,
					   qshotWindow.page.PANELS._mainGrid())
	window.resize(570, 741)
	window.show()

	page = qshotWindow.page
	filters = {'conditions': {'conditions': [{'_hello': u'standalone/TaskWork/SideBar/bx/projectname/e789',
                                'conditions': [['projectname',
                                                'is',
                                                [u'kardemommeby']]],
                                'operator': 'all'},
                               {'_hello': u'standalone/TaskWork/SideBar/bx/username/e789',
                                'conditions': [['username', 'is', [u'Jo']]],
                                'operator': 'all'}]}}
	page.loadManager.gigaLoad(filters, caller='_initialLoad>')

	window.summaryWIdget.page = page
	grid.signal_gridSelectionChanged.connect(lambda x: window.summaryWIdget.refresh())
	grid._dataSavedSignal.connect(lambda x: window.summaryWIdget.refresh())
	window.summaryWIdget.refresh()


	#header = _Header(widget)
	#widget.page.PANELS.injectWidget('top', header)

	qapp.exec_()

if __name__=='__main__':
	demo()
