from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.qt.icons as qicons
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname

class ToolBar(tb3.OldEntityToolBar):
	__debug = register_logger(get_logname(__file__)+'.ToolBar').debug

	group_by_seq = QtCore.pyqtSignal()
	play = QtCore.pyqtSignal()
	filters_changed = QtCore.pyqtSignal(str)
	edl_selected = QtCore.pyqtSignal(str)

	def __init__(self, parent, entity_type, edls):
		self.edls = edls
		super(ToolBar, self).__init__(parent, type)

	def add_items(self):
		self.__debug('')

		self.layout.addWidget(QtGui.QLabel('Select Reel: '))
		self._setup_reel_combo()

		self.layout.addWidget(self.reel_combo)

		self.add_spacer(self.layout, 10,1,False)

		self.info = QtGui.QLabel()
		self.layout.addWidget(self.info)

		self.add_spacer(self.layout, 20,1,False)

		self.group_by_seq_button = QtGui.QPushButton('Group by Seq')
		self.layout.addWidget(self.group_by_seq_button)
		self.group_by_seq_button.clicked[bool].connect(lambda x: self.group_by_seq.emit())

		icondir = Path(__file__).parent.parent / 'treeview/ui/icons/view_settings/'
		self.group_by_seq_button.setIcon(
		    qicons.Icon(icondir+'grouping-darkbg.png').getQIcon())


		self.add_spacer(self.layout, 20,1,False)
		self.play_button = QtGui.QPushButton('Play Selected')
		self.play_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())
		self.layout.addWidget(self.play_button)
		self.play_button.clicked[bool].connect(lambda x: self.play.emit())

		self.add_spacer(self.layout, 20,1,False)
		self.layout.addWidget(QtGui.QLabel('Show:  '))

		self.cb_all       = QtGui.QRadioButton('All ')
		self.cb_ok        = QtGui.QRadioButton('Ok ')
		self.cb_errors    = QtGui.QRadioButton('Errors ')
		self.cb_not_fin   = QtGui.QRadioButton('Not Final ')
		self.cb_head_tail = QtGui.QRadioButton('Head/Tail ')
		self.cb_m2        = QtGui.QRadioButton('Speed Change ')
		self.cb_all.setChecked(True)
		self.cb_head_tail.hide()

		for cb in (self.cb_all, self.cb_errors, self.cb_not_fin, self.cb_head_tail, self.cb_m2):
			self.layout.addWidget(cb)
			cb.clicked[bool].connect(lambda *x:
			        self.filters_changed.emit(self.get_selected_edl()))

		self.add_spacer(self.layout, 1,1,True)
		helpbutt = QtGui.QPushButton('Help')
		self.layout.addWidget(helpbutt)
		helpbutt.clicked[bool].connect(self.showHelp)

	def _setup_reel_combo(self):
		self.reel_combo = QtGui.QComboBox()
		self.reel_combo.addItem('')
		for e in self.edls:
			#if f=='ALL':
			#	self.reel_combo.addItem(f)
			#else:
			self.reel_combo.addItem(e[1])
		self.reel_combo.currentIndexChanged.connect(
	        lambda x:self.edl_selected.emit(self.get_selected_edl()))

	def get_selected_edl(self):
		index = self.reel_combo.currentIndex()
		if index==0:
			return ''
		else:
			return self.edls[index-1][0]

	#def on_edl_selected(self, i):
	#	selected = self.reel_combo.currentText()

	def showHelp(self, *x):
		class Dialog(QtGui.QDialog):
			def __init__(self, parent=None):
				QtGui.QDialog.__init__(self, parent)

				self.layout = QtGui.QHBoxLayout(self)
				self.layout.setMargin(0)

				pixmap = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\resources\doc\conform.png')
				label = QtGui.QLabel()
				label.setPixmap(pixmap)
				self.layout.addWidget(label)
				self.show()
		Dialog(self)


	def set_info(self, edlfile):
		if edlfile=='ALL':
			self.info.setText('')
		else:
			self.info.setText('%s'\
			        % (Path(edlfile).modified().format('%A %B %d, %H:%M')))

