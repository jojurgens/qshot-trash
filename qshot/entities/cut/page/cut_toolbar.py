from qshot.entities.shot.page.shot_toolbar import *
import qshot.icons2 as qicons
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Cut'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


	def add_items_first(self):
		pass

	def add_items(self):
		self.__debug('')
		layout = self.mainLayout#self.layout()
		layout.setContentsMargins(0,0,0,0)
##		layout.addWidget(QtGui.QLabel('Select Reel: '))
##		self.reel_combo = QtGui.QComboBox()
##		edls = EDLFILES[:]
##		edls.insert(5, 'ALL')
##		for f in edls:
##			if f=='ALL':
##				self.reel_combo.addItem(f)
##			else:
##				self.reel_combo.addItem(f.name)
##		layout.addWidget(self.reel_combo)

		#self.add_spacer(10,1,False)

##		self.info = QtGui.QLabel()
##		layout.addWidget(self.info)
##
##		self.add_spacer(20,1,False)

##		self.group_by_seq_button = QtGui.QPushButton('Group by Seq')
##		layout.addWidget(self.group_by_seq_button)
##		self.group_by_seq_button.clicked.connect(lambda x: self.group_by_seq.emit())
##
##
##		icondir = Path(__file__).parent.parent / 'treeview/ui/icons/view_settings/'
##		self.group_by_seq_button.setIcon(
##		    qicons.Icon(icondir+'grouping-darkbg.png').getQIcon())


		self.add_spacer(20,1,False)
		self.play_button = QtGui.QPushButton('Play Selected')
		self.play_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())
		layout.addWidget(self.play_button)
		self.play_button.clicked.connect(lambda x: self.play.emit())

		self.add_spacer(20,1,False)
		self.hiero_button = QtGui.QPushButton('Build Reel')
		self.hiero_button.setIcon(qicons.logos.hiero.getQIcon())
		layout.addWidget(self.hiero_button)
		self.hiero_button.clicked.connect(
		    lambda *x: self.signal_command.emit('hiero:build_reel', {}))

##		self.add_spacer(20,1,False)
##		layout.addWidget(QtGui.QLabel('Show:  '))
##
##		self.cb_all       = QtGui.QCheckBox('Ok ')
##		self.cb_errors    = QtGui.QCheckBox('Errors ')
##		self.cb_not_fin   = QtGui.QCheckBox('Not Final ')
##		self.cb_head_tail = QtGui.QCheckBox('Head/Tail ')
##
##		for cb in (self.cb_all, self.cb_errors, self.cb_not_fin, self.cb_head_tail):
##			layout.addWidget(cb)
##			cb.setChecked(True)
##			cb.clicked.connect(lambda *x: self.filters_changed.emit())
##
##		self.add_spacer(1,1,True)
##		helpbutt = QtGui.QPushButton('Help')
##		layout.addWidget(helpbutt)
##		helpbutt.clicked.connect(self.showHelp)


	def showHelp(self, *x):
		class Dialog(QtGui.QDialog):
			def __init__(self, parent=None):
				QtGui.QDialog.__init__(self, parent)

				self.layout = QtGui.QHBoxLayout(self)
				self.layout.setMargin(0)

				pixmap = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\qshot\entities\cut\page\conform.png")
				label = QtGui.QLabel()
				label.setPixmap(pixmap)
				self.layout.addWidget(label)
				self.show()
		Dialog(self)