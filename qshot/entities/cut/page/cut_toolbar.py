import qshot
from qshot.entities.shot.page.shot_toolbar import *
q = QtGui
import qshot.entities.cut.page as cut_page
from qshot.qt.widgets.lineEdit import ClearableLineEdit
#import qshot.qt.qthelpers as qth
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

		self.add_spacer(20,1,False)
		self.add_play_button(None, self.mainLayout, label='Play All')
		self.add_play_selected_button(None, self.mainLayout, label='Play Selected')
		#self.add_play_quicktime_button(None, self.mainLayout, label='Play Quicktime')

		if 'qshot-dev' in __file__:
			import qshot.gui.misc as misc
			reloadButtn = self.APP.build_reload_button()
			layout.addWidget(reloadButtn)
			wingButtn = self.APP.build_wing_button()
			layout.addWidget(wingButtn)
##		self.play_button = q.QPushButton('Play Selected')
##		self.play_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())
##		layout.addWidget(self.play_button)
##		self.play_button.clicked.connect(lambda x: self.play.emit())


		self.add_spacer(20,1,False)
		self.playQuicktimeCheckBox = q.QCheckBox('Play Quicktime')
		layout.addWidget(self.playQuicktimeCheckBox)

		if qshot.EXECUTABLE == 'hiero':# or 'qshot-dev' in __file__:
			self.add_spacer(20,1,False)
			self.hieroButton = q.QPushButton('Build Reel')
			self.hieroButton.setIcon(qicons.logos.hiero.getQIcon())
			self.hieroButton.clicked.connect(self.showBuildWindow)
			layout.addWidget(self.hieroButton)

##			self.add_spacer(20,1,False)
##			self.hieroOptionsButton = q.QPushButton('Options ')
##			self.hieroOptionsButton.setIcon(qicons.logos.hiero.getQIcon())
##			self.hieropOptionsMenu = _OptionsMenu(self)
##			self.hieroOptionsButton.setMenu(self.hieropOptionsMenu)
##			layout.addWidget(self.hieroOptionsButton)

##			self.hieroButton.clicked.connect(
##				lambda *x: self.signal_command.emit('hiero:build_reel', {}))
		self.add_spacer(1,1,True)

	def showBuildWindow(self):
		#self.__dict__.setdefault('buildWindow', None)
		#if not self.buildWindow:
		import qshot.programs.hiero.build_reel_gui as gui
		reload(gui)
		self.buildWindow = gui.BuildWindow(self)
		self.buildWindow.show()

	def showHelp(self, *x):
		class Dialog(q.QDialog):
			def __init__(self, parent=None):
				q.QDialog.__init__(self, parent)

				self.layout = q.QHBoxLayout(self)
				self.layout.setMargin(0)

				pixmap = q.QPixmap(r"C:\qvisten_pipeline\qshot-dev\qshot\entities\cut\page\conform.png")
				label = q.QLabel()
				label.setPixmap(pixmap)
				self.layout.addWidget(label)
				self.show()
		Dialog(self)

class ReelCombo(q.QComboBox):
	signal_reelChanged = QtCore.Signal(str)
	def __init__(self, parent, MEGA):
		super(ReelCombo, self).__init__(parent)
		self.APP = MEGA
		self.addItem('')
		for project, name, edl in cut_page.EDLS:
			self.addItem(name.replace('_',' '))
		self.restoreSettings()
		self.currentIndexChanged.connect(self._onReelChanged)
		self.setFocusPolicy(Qt.NoFocus)
		self.view().setMinimumHeight(150)

	def _onReelChanged(self, index):
		if index == 0:
			self.signal_reelChanged.emit('')
		else:
			self.signal_reelChanged.emit('fiskefjert')

	def currentEdl(self):
		index = self.currentIndex()
		if index == 0:
			return '',''
		else:
			return [cut_page.EDLS[index-1][0], cut_page.EDLS[index-1][2]]

	def saveSettings(self):
		qsettings = QtCore.QSettings(*self.APP.__id__)
		qsettings.setValue('ReelComboIndex', self.currentIndex())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self.APP.__id__)
		selectedReel = qsettings.value('ReelComboIndex', None)
		if selectedReel:
			self.setCurrentIndex(selectedReel)


class _OptionsMenu(q.QMenu):
	def __init__(self, parent):
		super(_OptionsMenu, self).__init__(parent)
		#self.layout = q.QVBoxLayout(self)
		#self.layout.setMargin(0)
		self.options = {}
		for code, label, checked in [('proxy', 'Use Proxy (jpg/png)', True),
		                             ('comp_only', 'Comp Only', False)]:
			#lay = q.QVBoxLayout()
			qth.makeAction(self, label,
				           lambda x, c=code: self.onChecked(x, c),
				           checkable=True, checked=checked)



class FilterWidget(QtGui.QWidget):
	filters_changed = QtCore.Signal(dict)
	loadEdl = QtCore.Signal()
	def __init__(self, parent, MEGA):
		super(FilterWidget, self).__init__(parent)
		self.APP = MEGA
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(0,0,0,0)
		self.setLayout(lay)
		#self.filterBar.setStyleSheet('background-color:rgb(50,50,50)')

		lay.addWidget(QtGui.QLabel('Select Reel: '))
		self.reel_combo = ReelCombo(self, self.APP)
		self.reel_combo.signal_reelChanged.connect(self.loadEdl)
		lay.addWidget(self.reel_combo)

		self.searchLine = ClearableLineEdit()
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('Search...')
		self.searchLine.setMaximumWidth(180)
		self.searchLine.enterKeyPressed.connect(self.emitChanged)
		self.searchLine.setToolTip("""
Search for any cut matching given reel frame number, <br>
or for shots by name, using wildcards or various shorter forms. <br>
For example:<br>
<pre>1 1, 1 2, etc
q1, s1, q1_s1, q1s1, q1 s1
q00*
q00*_s001*
s*.1
q02*_s001
*s001*
q001*_s001*""")

		lay.addWidget(self.searchLine)

		self.cb_all       = QtGui.QRadioButton('All ')
		self.cb_ok        = QtGui.QRadioButton('Ok ')
		self.cb_errors    = QtGui.QRadioButton('Errors ')
		self.cb_not_fin   = QtGui.QRadioButton('Not Final ')
		self.cb_all.setChecked(True)
		#self.cb_head_tail = QtGui.QCheckBox('Head/Tail ')

		for cb in (self.cb_all, self.cb_ok, self.cb_errors, self.cb_not_fin):#, self.cb_head_tail):
			lay.addWidget(cb)
			#cb.setChecked(True)
			cb.setFocusPolicy(Qt.NoFocus)
			cb.clicked.connect(self.emitChanged)

##		lay.addWidget(QtGui.QLabel('Filter This'))
##		lay.addWidget(QtGui.QComboBox())
##		lay.addWidget(QtGui.QLabel('Filter That'))
##		lay.addWidget(QtGui.QComboBox())
##		lay.addWidget(QtGui.QLabel('Ding Dong Daddy'))
##		lay.addWidget(QtGui.QComboBox())

		qth.createSpacer(lay, 1, 1, True)

	def emitChanged(self, *x):
		projectname, edl = self.reel_combo.currentEdl()
		filters = self.getFilters()
		self.filters_changed.emit(filters)

	def getFilters(self):
		projectname, edl = self.reel_combo.currentEdl()
		return {
		    'projectname':projectname,
		    'edl':     edl,
			'all':     self.cb_all.isChecked(),
			'ok':      self.cb_ok.isChecked(),
			'errors':  self.cb_errors.isChecked(),
			'not_fin': self.cb_not_fin.isChecked(),
			'text':     self.searchLine.text()
		}
		self.filters_changed.emit(filters)