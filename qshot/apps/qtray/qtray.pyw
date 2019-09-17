import os, sys, time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
	os.environ['QTRAY_LOGGING'] = '1'
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtCore as QtCore
from qshot.qt import QtGui as QtGui
from qshot.apps.qtray.stuff import *
import qshot.icons2 as qicons
import qshot.apps.qtray.launcher as launcher

import qshot.loggers as loggers
_rootlogger = loggers.register_logger('qshot')
_rootlogger.setLevel(1)
LOG = loggers.register_logger('qshot.qtray.tray')

#-------------------------------------------------------------------------------

_VERSION_THREAD_SLEEP = 10

class Menu(object):
	def loadGui(self):
		LOG.debug('')
		import qtools
		self.gui = qtools.qTools.launch(None, self.qapp, childProcess=True)

	def doAddShit(self, menu, contents, newGroup=True):
		for thing in contents:
			if newGroup:
				menu.addSeparator()

			for item in thing['children']:
				if item=='-':
					menu.addSeparator()
					continue

				#self.menuItem(item['label'], lambda: item['func'](self),item['icon'])
				if 'children' in item: # submenu
					submenu = QtGui.QMenu(menu)
					submenu.setTearOffEnabled(True)
					submenu.setTitle(item['label'])
					self.menus[item['label']] = submenu
					menu.addAction(submenu.menuAction())
					if item.get('icon'):
						icon = QtGui.QIcon()
						icon.addPixmap(QtGui.QPixmap(item['icon']),
						               QtGui.QIcon.Normal, QtGui.QIcon.Off)
						submenu.setIcon(icon)
					self.doAddShit(submenu, [item])
				else:
					if item.get('visible') is False:
						continue

					if item.get('start'):
						self.menuItem(menu, item['label'],
							          lambda item=item: os.startfile(item['start']),
							          item['icon'], item.get('tooltip'))

					elif item['func'] == 'qshot_restore':
						self._restore_reply = None
						def qshot_restore(*x):
							self._restore_reply = QtGui.QMessageBox.question(menu,
							                                    'Restore Setting',
							                                    ('This will restore all of Qshot\'s default settings setttings. \n'
							                                     'You should only use this if Qshot crashes during startup.\n'
							                                     'Do you want to continue?'),
							                                    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
							if self._restore_reply==QtGui.QMessageBox.Yes:
								import qshot.gui.main
								# todo: This makes qtray exit
								import subprocess
								subprocess.Popen('%s "%s" clear_settings'\
								                 % (qhot.PYTHON,
								                    qshot.gui.main.__file__.replace('.pyc','.py')))

						self.menuItem(menu, item['label'],
							          qshot_restore,
						              item['icon'], item.get('tooltip'))
					else:
						self.menuItem(menu, item['label'],
							          lambda func=item['func']: func(self),
							          item['icon'], item.get('tooltip'))


	def createMenuItems(self, contents):
		ac = self.menuItem(self.menu, 'Qtray ' + version(), None)
		ac.setDisabled(True)
		self.menu.addSeparator()

		if 'qshot-dev' in __file__:
			self.doAddShit(self.menu, contents)
		else:
			try:
				self.doAddShit(self.menu, contents)
			except:
				pass

		restart = self.menuItem(self.menu, 'Restart',
		                        lambda *x: self.restart(),
		                        qicons.actions.refresh)
		self.menuItem(self.menu, 'Quit', lambda: sys.exit(1),
	                        qicons.actions.exit)

	def menuItem(self, parent, name, command, icon='', tooltip=''):
		action = QtGui.QAction(self)
		parent.addAction(action)
		action.setText(name)

		if tooltip:
			action.setToolTip(tooltip)

		if icon:
			qicon = QtGui.QIcon()
			qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
			action.setIcon(qicon)

		if command:
			self.connect(action, QtCore.SIGNAL('triggered()'), command)
		self.actions[name] = action
		return action


	def browser(self, what, icon, title='', url='', shotgun=False):
		title = title and title or 'Qvisten WebBrowser'
		if what not in self._windows:
			import gui.browser.browser as browser
			self._windows[what] = browser.Browser(
			                             shotgun=shotgun, url=url,
			                             showToolbar=False, showMenubar=False,
			                             developer=False, dontClose=True)
		self._windows[what].show()


class StandaloneMenu(QtGui.QMenu, Menu):
	def __init__(self, parent):
		QtGui.QMenu.__init__(self, parent)
		self.DICT = self.__dict__
		self.menu = self
		self.menus = {}
		self.actions = {}

##		if 'c:' in __file__.lower():
##			systray_icon = icons.qvistenBlue
##		elif 'beta' in __file__:
##			self.icon = icons.qvistenYellow
##		elif 'qshot-dev' in __file__:
##			self.icon = icons.qvistenRed
##		else:
##			self.icon = icons.qvistenGreen

##		self.icon = self.getIcon().getQIcon()
##		self.setIcon(self.icon)
		self.setTearOffEnabled(True)

		self.createMenuItems(CONTENTS)

		#self.menus['Restart/Switch'].setTitle('qTray')



class TrayIcon(QtGui.QSystemTrayIcon, Menu):
	def __init__(self, parent=None,qapp=None):
		LOG.debug('')
		QtGui.QSystemTrayIcon.__init__(self, parent)
		self.gui = None
		self.launcher = None
		self.qapp = qapp
		self.menus = {}
		self.actions = {}
		self.setToolTip(__file__)

		self.setIcon(self.getIcon().getQIcon())

		self.show()

		icon = QtGui.QSystemTrayIcon.MessageIcon(1)
		message = ('You are using the beta version of QTray.'
		           ' You should always use the release version (green icon),'
		           ' unless you have been told otherwise')
		username = os.getenv('USERNAME','')
		#if username == 'alexander':
		#	self.showMessage('Jag bruker inte pipeline',
		#	                 'Click this message or your computer will explode', icon, 100)
		if 'qshot-dev' in __file__.lower():
			self.showMessage('Annoying message', message, icon, 100)
		elif 'beta' in __file__:
			self.showMessage('Annoying message', message, icon, 100)

		self.menu = QtGui.QMenu()
		self.setContextMenu(self.menu)
		self.menu.setTearOffEnabled(True)

		self.createMenuItems(CONTENTS)
		self.activated.connect(self.on_sysTray_activated)

		# load Launcher so it's ready when the user click the tray button
		self.loadLauncher(False)

		self._versionCheckThread = VersionCheckThread(self)
		self._versionCheckThread.showUpdateWarning.connect(self._whenUpdated)
		#    lambda: self.showMessage('Restart', 'QTray has been updated.\nPlease click this message click the green Qvisten icon and select Restart',
		#                             icon, 1000))
		self._versionCheckThread.start()

	def _whenUpdated(self):
		LOG.debug('')
		try:
			self.setIcon(self.getIcon(die=True).getQIcon())
			from qshot.qt import QtGui
			QtGui.QApplication.processEvents()
		except:
			pass
		self.showMessage('Restarting QTray',
		                 'QTray has been updated and will now restart')
		time.sleep(5)
		self.restart()


	def getIcon(self, die=False):
		if die:
			return qicons.qvistenIcons.qvisten_bw
		if 'qshot-dev' in __file__.lower():
			systray_icon = qicons.qvistenIcons.qvistenBlue
		elif 'beta' in __file__:
			systray_icon = qicons.qvistenIcons.qvistenYellow
		elif 'qshot-dev' in __file__:
			systray_icon = qicons.qvistenIcons.qvistenRed
		else:
			systray_icon = qicons.qvistenIcons.qvistenGreen
		#systray_icon = qicons.qvistenIcons.qvistenGreen
		return systray_icon

	def mousePressEvent(self, event):
		super(TrayIcon, self).mousePressEvent(event)

	def on_sysTray_activated(self, activationReason):
		LOG.debug(str(activationReason))
		'''
		click: 3
		doubleClick: 2
		rightClick: 1
		'''
		if activationReason in (2,3):
			self.loadLauncher()
		elif activationReason==2:
			rv(False)

	def loadLauncher(self, show=True):
		LOG.debug('')
		if not self.launcher:
			import qshot.apps.qtray.launcher as launcher
			self.launcher = launcher.QLaunch()
		if show:
			if self.launcher.isVisible():
				self.launcher.hide()
			else:
				self.launcher.show()
				self.launcher.raise_()

	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape\
		   and self.launcher:
			self.launcher.hide()
		else:
			super(TrayIcon, self).keyPressEvent(event)

	def die(self, *x):
		LOG.debug('')
		self.hide()
		QtGui.QApplication.processEvents()
		sys.exit(0)
		self.qapp.exit()


	def restart(self):
		LOG.debug('')
		# from current
		try:
			self.setIcon(self.getIcon(die=True).getQIcon())
			from qshot.qt import QtGui
			QtGui.QApplication.processEvents()
		except:
			pass
		time.sleep(1)
		pyfile = __file__
		if pyfile.endswith('.py'):
			pyfile += 'w'
		if pyfile.endswith('.pyc'):
			pyfile = pyfile[:-1]+'w'
		os.startfile(pyfile)
		self.die()


def version():
	import qshot.apps.qtray
	reload(qshot.apps.qtray)
	return qshot.apps.qtray.__version__

class VersionCheckThread(QtCore.QThread):
	showUpdateWarning = QtCore.Signal()
	current_version = version()

	def run(self):
		while 1:
			if version() != self.current_version:
				self.showUpdateWarning.emit()
				break
			time.sleep(_VERSION_THREAD_SLEEP)

def main():
	qapp = QtGui.QApplication(sys.argv)
	cd=TrayIcon(qapp=qapp)
	cd.show()
	sys.exit(qapp.exec_())


if __name__=='__main__':
	try:
		import subprocess
		if any([os.getenv('USERNAME').lower().startswith(x)
			    for x in ('jo', 'carl', 'raymond', 'martin', 'randi', 'svein',
			              'frode', 'henrik', 'julija', 'kristian', 'steven')]):
			if os.path.exists(r'C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py'):
				subprocess.Popen(r'C:\Python27\pythonw.exe C:\qvisten_pipeline\qshot_testing\qshot-3\qshot\apps\qtray\qtray.py')
	except:
		pass
	main()