from __future__ import print_function
from functools import partial
import pprint
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.lib.qdebug import widgets as qdebug_widgets
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot.qsix import range2
from qshot.qsix import map2

SHOW_BOX_DEBUG_WIDGETS = False
SHOW_DEBUG_WIDGET = qshot.DEV2022
SHOW_BOOKMARK_WIDGET = False
MY_TASKS_ONLY = True
THREADED_LOAD = True
BOX_HASHES = False
TASK_DATEFILTERS = False

def boxDebugWidget(self):
	x = self._debugButtons = {}

	lay = QtGui.QHBoxLayout()
	lay.setContentsMargins(1,1,1,1) # ltrb
	self.mainLayout.addLayout(lay)

	x['debugPrinting'] = QtGui.QCheckBox('Debug')
	x['debugPrinting'].clicked[bool].connect(
        lambda state: setattr(self,'_debug_printing',state))
	lay.addWidget(x['debugPrinting'])

	for name, icon, callback in (
        ['Reload Grid', qicons.actions.refresh.QIcon,  lambda x: self.signal_reloadBox.emit(self.what)],
        ['Save Settings', qicons.actions.save_grey.QIcon, lambda x: self._appPrefs_save('debugButton')],
        ['Restore Settings', qicons.actions.undo_grey_16.QIcon, lambda x: self.restoreSidebarSettings_2019('debugButton')]):
		x[name] = qtw.PushButton(self, '', tip = name, icon = icon,
	                             clicked = callback,
	                             parentLayout = lay,
	                             APPX = self.appx,
	                             namedStyleSheet = 'greyButton2')


def _debug_saveRestoreWidget(self):
	from . import task_sidebar
	DADDY = self.DADDY
	isinstance(DADDY, task_sidebar.SideBar)

	lay1 = QtGui.QHBoxLayout()
	lay1.setContentsMargins(20,1,40,20) # ltrb
	lay2 = QtGui.QHBoxLayout()

	def set_debug_printing(state):
		self._debug_printing = state
		for box in self.boxes.values():
			box._debug_printing = state

	debug_printing = QtGui.QCheckBox('prnt')
	debug_printing.clicked[bool].connect(set_debug_printing)
	lay1.addWidget(debug_printing)

	def reloadBox():
		guiValues = self.DADDY.getGuiValues(DADDY, caller='reloadBox')
		self.DADDY._loadFilterBoxes(guiValues, caller='reloadBox')
	qdebug_widgets.makeWingButton(DADDY.gui, lay1)
	qdebug_widgets.makeReloadButton(DADDY.gui, lay1)
	qdebug_widgets.makeLogWindowButton(DADDY.gui, lay1)
	self._reloadButton = qtw.PushButton(DADDY.gui, 'Reload',
			                            clicked=reloadBox, parentLayout=lay1,
	                                    namedStyleSheet='greyButton2')

	def printTiming():
		import qshot.core._timing
		qshot.core._timing.printTiming2016(None)

	timingButton = qtw.PushButton(DADDY.gui, '',
			                      clicked = printTiming,
			                      icon = qicons.qshot.shot_retime.QIcon,
			                      tip = 'Timing',
			                      fixedSize = (20,20),
			                      parentLayout = lay1,
	                              namedStyleSheet='greyButton2')

	lay2.setContentsMargins(20,1,40,20) # ltrb
	self.mainLayout.insertLayout(1, lay1)
	self.mainLayout.insertLayout(2, lay2)

	qtw.PushButton(DADDY.gui, 'Save',
			       parentLayout=lay2,
			       #fixedSize=(25,25),
	               tip = 'appPrefs_sidebarGetState',
			       clicked = DADDY._appPrefs_save,
	               namedStyleSheet='greyButton2')
	qtw.PushButton(DADDY.gui, 'Restore',
			       parentLayout=lay2,
			       #fixedSize=(25,25),
	               tip = 'restoreSidebarSettings_2019',
			       clicked=DADDY.restoreSidebarSettings_2019,
	               namedStyleSheet='greyButton2')

class _DebugBox(QtGui.QWidget):
	BOOKMARKS =  {
	    'Ku': {c.t_showType_asset: False,
	           c.t_dates: {},
	           c.t_default_projects: False,
	           c.t_showType_other: False,
	           c.t_project: [u'kutoppen', u'solan3'],
	           c.t_showType_shot: True,
	           c.t_status: ['rdy', 'smhld', 'rev', 'rej'],
	           c.t_workStatusesOnly: True,
	           c.t_steps_asset: ['design'],
	           c.t_steps_shot: [],
	           c.sidebar_textSearch: u'',
	           c.t_user_tasks_only: False,
	           c.t_users: [u'Are', u'Carl', u'Eva', u'Henrik']},
	    'So': {c.t_showType_asset: False,
	           c.t_dates: {},
	           c.t_default_projects: False,
	           c.t_showType_other: False,
	           c.t_project: [u'solan3'],
	           c.t_showType_shot: False,
	           c.t_status: ['ip'],
	           c.t_workStatusesOnly: True,
	           c.t_steps_asset: [],
	           c.t_steps_shot: ['comp'],
	           c.sidebar_textSearch: u'',
	           c.t_user_tasks_only: False,
	           c.t_users: [u'Alvaro', u'Torbjorn']},
	    'Ass': {c.t_showType_asset: True,
	            c.t_dates: {},
	            c.t_default_projects: False,
	            c.t_showType_other: False,
	            c.t_project: [u'kutoppen'],
	            c.t_showType_shot: False,
	            c.t_status: ['rev', 'apr'],
	            c.t_workStatusesOnly: True,
	            c.t_steps_asset: ['look'],
	            c.t_steps_shot: [],
	            c.sidebar_textSearch: u'',
	            c.t_user_tasks_only: False,
	            c.t_users: [u'Borja', u'Randi']}
	}
	def __init__(self, parent):
		super(_DebugBox, self).__init__(parent.gui)
		##self.setStyleSheet('background-color:brown')
		DADDY = self.DADDY = parent
		GUI = parent.gui
		with qtw2.VBoxLayout(self, margins=0) as self.mainLayout:
			self.setLayout(self.mainLayout)

			with qtw2.HBoxLayout(None, margins=0) as self._lay1:
				self.mainLayout.addLayout(self._lay1)

				self.bookMarkButtons = []
				for i in range2(8):
					b = BookMarkButton(self, str(i+1), width=18, height=18,
					                   parentLayout=self._lay1,
					                   clicked=self.bookmarkHack)
					self.bookMarkButtons.append(object)

				self._debug_printing = QtGui.QCheckBox('Print')
				self._debug_printing.clicked[bool].connect(self.set_debug_printing)
				self._lay1.addWidget(self._debug_printing)

				qdebug_widgets.makeReloadButton(self, self._lay1)
				qdebug_widgets.makeWingButton(self, self._lay1)

				timingButton = qtw.PushButton(self, '',
					                          clicked = self.printTiming,
					                          icon = qicons.qshot.shot_retime.QIcon,
					                          tip = 'Timing',
					                          fixedSize = (20,20),
					                          parentLayout = self._lay1,
					                          namedStyleSheet='greyButton2')

			with qtw2.HBoxLayout(None, margins=0) as self._lay2:
				self.mainLayout.addLayout(self._lay2)

				self._reloadButton = qtw.PushButton(self, 'Reload',
						                            clicked=self.reloadBox,
						                            parentLayout=self._lay2,
				                                    namedStyleSheet='greyButton2')
				qtw.PushButton(self, 's',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'appPrefs_sidebarGetState',
					           #clicked=DADDY.appPrefs_sidebarGetState,
					           namedStyleSheet='greyButton2')
				qtw.PushButton(self, 'r',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'restoreSidebarSettings_2019',
					           #clicked=DADDY.restoreSidebarSettings_2019,
					           namedStyleSheet='greyButton2')

		with qtw2.HBoxLayout(None, margins=0) as self._lay3:
			self.mainLayout.addLayout(self._lay3)

			for name in ('Ku', 'So', 'Ass'):
				qtw.PushButton(self, name,
					           clicked=partial(self.setBookmark, name),
					           namedStyleSheet='greyButton2',
					           parentLayout=self._lay3,
				               toolTip=pprint.pformat(self.BOOKMARKS[name]),
					           objectName='bookmarkButton%s' % name)

	def bookmarkHack(self):
		self

	def setBookmark(self, name):
		self.DADDY.loadBookmark(self.BOOKMARKS[name])

	def reloadBox(self):
		guiValues = self.DADDY.getSidebarFilters(caller='_DebugBox')
		self.DADDY._loadFilterBoxes(guiValues, caller='_DebugBox')

	def set_debug_printing(self, state):
		self._debug_printing = state
		for box in self.DADDY.boxes.values():
			box._debug_printing = state

	def printTiming(self):
		import qshot.core._timing
		qshot.core._timing.printTiming2016(None)

class BookMarkButton(qtw2.PushButton):
	def boom(self):
		self


def _demo():
	from qshot.qt.window import FunkyWindow
	import qshot.gui.main_config
	from qshot.core import DemoApplication
	from .task_sidebar import SideBar
	from . import __init__
	globals()['MY_TASKS_ONLY'] = False

	# TODO: Make this work WITHOUT an app instance!
	sideBarDemoApp = DemoApplication(id_2018=[qshot.__id2__, 'Demo/TaskSideBar'])

	settings = qshot.gui.main_config.GuiConfig(None, sideBarDemoApp)
	from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

	class Demo(FunkyWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)
			self.buildWindow()

		def resizeEvent(self, e):
			print(self.width(), self.height())
			super(Demo, self).resizeEvent(e)

		def buildWindow(self):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			uglySearchWidgetHack = FunkyLineEdit(self)
			self.sidebar = SideBar(self,
			                       APPX = sideBarDemoApp,
			                       objectName2018 = 'sdsldksjdksjd',
			                       secretArgument = 92232372309,
			                       SEARCH_FIELD_UGLY_HACK = uglySearchWidgetHack,
			                       config_page={'projectname':
			                                    'test', 'name':'sidebarDemo',
			                                    'config_global': settings,
			                                    'page_type':'TaskSidebarDemo',})
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, QtGui.QLabel(''))

			self.sidebar.SEARCH_FIELD_UGLY_HACK = FunkyLineEdit(self.sidebar.gui)
			self.sidebar.mainLayout.insertWidget(1, QtGui.QLabel(''))

		def sequence_selected(self, selected):
			print('sequence_selected', map2(str, selected))

		def showEvent(self, event):
			super(Demo, self).showEvent(event)
			self.resize(245, 1040)
			self.move(22,22)

	Demo.launch(None, dark=True)

if __name__ == '__main__':
	_demo()