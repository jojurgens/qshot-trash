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
		self.add_play_quicktime_button(None, self.mainLayout, label='Play Quicktime')

		if 'qshot-dev' in __file__:
			import qshot.gui.misc as misc
			reloadButtn = misc.setup_reload_button(self, __file__)
			layout.addWidget(reloadButtn)
##		self.play_button = q.QPushButton('Play Selected')
##		self.play_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())
##		layout.addWidget(self.play_button)
##		self.play_button.clicked.connect(lambda x: self.play.emit())

		if qshot.EXECUTABLE == 'hiero' or 'qshot-dev' in __file__:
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
	def __init__(self, parent, app_id=None):
		super(ReelCombo, self).__init__(parent)
		self._app_id = app_id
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
		qsettings = QtCore.QSettings(*self._app_id)
		qsettings.setValue('ReelComboIndex', self.currentIndex())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self._app_id)
		selectedReel = qsettings.value('ReelComboIndex', None)
		if selectedReel is None:
			import socket
			# grini hack
			hostname = socket.gethostname()
			if socket.gethostbyname(hostname).split('.')[1] == '2':
				selectedReel = 1
			else:
				selectedReel = 2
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



class FilterWidget(q.QWidget):
	filters_changed = QtCore.Signal(dict)
	#signal_reelChanged = QtCore.Signal(dict)

	def __init__(self, parent, app_id):
		super(FilterWidget, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		lay = q.QHBoxLayout()
		lay.setContentsMargins(0,0,0,0)
		self.setLayout(lay)
		#self.filterBar.setStyleSheet('background-color:rgb(50,50,50)')

		lay.addWidget(q.QLabel('Select Reel: '))
		self.reel_combo = ReelCombo(self, app_id)
		self.reel_combo.signal_reelChanged.connect(self.emitChanged)
		lay.addWidget(self.reel_combo)

		self.searchLine = ClearableLineEdit()
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('Search...')
		self.searchLine.setMaximumWidth(180)
		def addadadad(text):
			if text not in ('q0','q00','s0','s00'):
				self.emitChanged()
		self.searchLine.textEditedDelayed.connect(self.emitChanged)
		lay.addWidget(self.searchLine)

		self.cb_all       = q.QRadioButton('All ')
		self.cb_ok        = q.QRadioButton('Ok ')
		self.cb_errors    = q.QRadioButton('Errors ')
		self.cb_not_fin   = q.QRadioButton('Not Final ')
		self.cb_all.setChecked(True)
		#self.cb_head_tail = q.QCheckBox('Head/Tail ')

		for cb in (self.cb_all, self.cb_ok, self.cb_errors, self.cb_not_fin):#, self.cb_head_tail):
			lay.addWidget(cb)
			#cb.setChecked(True)
			cb.setFocusPolicy(Qt.NoFocus)
			cb.clicked.connect(self.emitChanged)
		qth.createSpacer(lay, 1, 1, True)
##		lay.addWidget(q.QLabel('Filter This'))
##		lay.addWidget(q.QComboBox())
##		lay.addWidget(q.QLabel('Filter That'))
##		lay.addWidget(q.QComboBox())
##		lay.addWidget(q.QLabel('Ding Dong Daddy'))
##		lay.addWidget(q.QComboBox())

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

##	def _emitReelChanged(self, reel):
##		filters = {
##		    'reel':    reel,
##			'ok':      self.cb_ok.isChecked(),
##			'errors':  self.cb_errors.isChecked(),
##			'not_fin': self.cb_not_fin.isChecked(),
##			'text':     self.searchLine.text()
##		}
##		self.signal_reelChanged.emit(filters)