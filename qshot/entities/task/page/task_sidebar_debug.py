from functools import partial
import pprint
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug
import qshot.lib.debug as libdebug

SHOW_BOX_DEBUG_WIDGETS = False
SHOW_DEBUG_WIDGET = True
SHOW_BOOKMARK_WIDGET = False
MY_TASKS_ONLY = True
THREADED_LOAD = True
BOX_HASHES = False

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
        ['Save Settings', qicons.actions.save_grey.QIcon, lambda x: self.saveBoxSettings2019('debugButton')],
        ['Restore Settings', qicons.actions.undo_grey_16.QIcon, lambda x: self.restoreBoxSettings2019('debugButton')]):
		x[name] = qtw.PushButton(self, '', tip = name, icon = icon,
	                             clicked = callback,
	                             parentLayout = lay,
	                             APPX = self.appx,
	                             namedStyleSheet = 'greyButton2')



#  print ' '.join([x[3].lower()+x[4:] for x in sorted(dir(QtGui.QHBoxLayout)) if x.startswith('set')])
class Layout(object):
	"""Just a test - using context to make code more readable"""
	def __init__(self, parent, direction='vertical', contentsMargins = None,
	             #alignment = None,
	             #contentsMargins = None,
	             #direction = None,
	             #enabled = None,
	             #geometry = None,
	             #margin = None,
	             #menuBar = None,
	             #objectName = None,
	             #parent = None,
	             #sizeConstraint = None,
	             #spacing stretch = None,
	             #stretchFactor):
	             ):
		self._parent = parent
		self._direction = direction.lower()
		self._layout = None
		self._contentsMargins = None

	def __enter__(self):
		if self._direction.startswith('v'):
			self._layout = QtGui.QVBoxLayout(self._parent)
		else:
			self._layout = QtGui.QHBoxLayout(self._parent)

		if isinstance(self._contentsMargins, int):
			m = self._contentsMargins
			self._layout.setContentsMargins(m, m, m, m)
		elif isinstance(self._contentsMargins, (list, tuple)):
			self._layout.setContentsMargins(*self._contentsMargins)
		return self._layout

	def __exit__(self, exc_type, exc_val, exc_tb):
		if exc_type or exc_val or exc_tb:
			self


def _debug_saveRestoreWidget(self):
	DADDY = self.DADDY

	lay1 = QtGui.QHBoxLayout()
	lay1.setContentsMargins(20,1,40,20) # ltrb
	lay2 = QtGui.QHBoxLayout()

##	button = qtw.PushButton(DADDY, '',
##	                        icon = qicons.icons.bug.QIcon,
##	                        tip = 'Timing',
##	                        fixedSize = (20,20),
##	                        parentLayout = lay1,
##	                        namedStyleSheet='greyButton2')
##	lay1.addWidget(button)

	def set_debug_printing(state):
		self._debug_printing = state
		for box in self.boxes.values():
			box._debug_printing = state

	debug_printing = QtGui.QCheckBox('prnt')
	debug_printing.clicked[bool].connect(set_debug_printing)
	lay1.addWidget(debug_printing)

	def reloadBox():
		guiValues = sb_load.getGuiValues(DADDY, caller='reloadBox')
		self.DADDY._loadFilterBoxes(guiValues, caller='reloadBox')
	self.app18.debug.build_wing_button(DADDY.gui, lay1)
	self.app18.debug.build_reload_button(DADDY.gui, lay1)
	self.app18.debug.build_logwindow_button(DADDY.gui, lay1)
	self._reloadButton = qtw.PushButton(DADDY.gui, 'Reload',  APPX=self.app18,
			                            clicked=reloadBox, parentLayout=lay1,
	                                    namedStyleSheet='greyButton2')

	def printTiming():
		import qshot._timing
		qshot._timing.printTiming2016(None)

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
			       clicked = DADDY.appPrefs_sidebarGetState,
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
		super(_DebugBox, self).__init__(parent)
		##self.setStyleSheet('background-color:brown')
		DADDY = self.DADDY = parent

		with Layout(self, 'vertical', 0) as self.mainLayout:
			self.setLayout(self.mainLayout)

			with Layout(None, 'horizontal', 0) as self._lay1:
				self.mainLayout.addLayout(self._lay1)

				self._debug_printing = QtGui.QCheckBox('Print')
				self._debug_printing.clicked[bool].connect(self.set_debug_printing)
				self._lay1.addWidget(self._debug_printing)

				libdebug.build_reload_button(DADDY, self._lay1)
				libdebug.build_wing_button(DADDY, self._lay1)

				timingButton = qtw.PushButton(DADDY, '',
					                          clicked = self.printTiming,
					                          icon = qicons.qshot.shot_retime.QIcon,
					                          tip = 'Timing',
					                          fixedSize = (20,20),
					                          parentLayout = self._lay1,
					                          namedStyleSheet='greyButton2')

			with Layout(None, 'horizontal', 0) as self._lay2:
				self.mainLayout.addLayout(self._lay2)

				self._reloadButton = qtw.PushButton(DADDY, 'Reload',
						                            APPX=DADDY.app18,
						                            clicked=self.reloadBox,
						                            parentLayout=self._lay2,
				                                    namedStyleSheet='greyButton2')
				qtw.PushButton(DADDY, 's',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'appPrefs_sidebarGetState',
					           clicked=DADDY.appPrefs_sidebarGetState,
					           namedStyleSheet='greyButton2')
				qtw.PushButton(DADDY, 'r',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'restoreSidebarSettings_2019',
					           clicked=DADDY.restoreSidebarSettings_2019,
					           namedStyleSheet='greyButton2')


		with Layout(self, 'horizontal', 0) as self._lay3:
			self.mainLayout.addLayout(self._lay3)

			for name in ('Ku', 'So', 'Ass'):
				qtw.PushButton(self, name,
					           clicked=partial(self.set_bookmark, name),
					           namedStyleSheet='greyButton2',
					           parentLayout=self._lay3,
				               toolTip=pprint.pformat(self.BOOKMARKS[name]),
					           objectName='bookmarkButton%s' % name)

	def set_bookmark(self, name):
		self.DADDY.loadBookmark(self.BOOKMARKS[name])

	def reloadBox(self):
		guiValues = sb_load.getGuiValues(self.DADDY, caller='reloadBox')
		self.DADDY._loadFilterBoxes(guiValues, caller='reloadBox')

	def set_debug_printing(self, state):
		self._debug_printing = state
		for box in self.DADDY.boxes.values():
			box._debug_printing = state

	def printTiming(self):
		import qshot._timing
		qshot._timing.printTiming2016(None)

def _demo():
	from qshot.qt.window import MainWindow
	import qshot.gui.main_config
	from qshot.core import Application
	from task_sidebar import SideBar
	import __init__
	globals()['MY_TASKS_ONLY'] = False

	sideBarDemoApp = Application(id_2018=[qshot.__id2__,
	                                      'SideBarDemo-Task'])

	settings = qshot.gui.main_config.GuiConfig(None, sideBarDemoApp)
	from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)

		def resizeEvent(self, e):
			print self.width(), self.height()
			super(Demo, self).resizeEvent(e)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			uglySearchWidgetHack = FunkyLineEdit(self)
			self.sidebar = SideBar(self,
			                       APPX = sideBarDemoApp,
			                       objectName2018 = 'sdsldksjdksjd',
			                       SEARCH_FIELD_UGLY_HACK = uglySearchWidgetHack,
			                       config_page={'projectname':
			                                    'test', 'name':'sidebarDemo',
			                                    'config_global': settings,
			                                    'page_type':'TaskSidebarDemo',})
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, QtGui.QLabel(''))

			self.sidebar.SEARCH_FIELD_UGLY_HACK = FunkyLineEdit(self.sidebar)
			self.sidebar.mainLayout.insertWidget(1, QtGui.QLabel(''))

		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def showEvent(self, event):
			super(Demo, self).showEvent(event)
			self.resize(245, 1040)
			self.move(22,22)

	Demo.launch(None, dark=True)

if __name__ == '__main__':
	_demo()