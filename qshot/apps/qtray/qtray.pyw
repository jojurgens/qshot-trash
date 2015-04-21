"""
http://qt-project.org/doc/qt-4.8/desktop-systray.html
"""

import os, sys
print sys.executable
print __file__
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtCore as QtCore
from qshot.qt import QtGui as QtGui
from qshot.apps.qtray.stuff import *
import qshot.icons2 as qicons

if qshot.LOCATION == 'grini' or qshot.HOSTNAME=='sm05':
	import qshot.apps.qtray.launcher_solan as launcher
else:
	import qshot.apps.qtray.launcher as launcher
#-------------------------------------------------------------------------------


class Menu(object):
	def loadGui(self):
		import qtools
		self.gui = qtools.qTools.launch(None, self.app, childProcess=True)

	def startfile(self, script):
		print 'os.startfile("%s")' % script
		if not os.path.exists(script):
			raise OSError(script)
		os.startfile(script)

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
							          lambda item=item: self.startfile(item['start']),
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
##								bat = Path().tempfile(suffix='.bat')
##								bat.write('c:/python26/python.exe "%s" clear_settings'\
##								                 % qshot.gui.main.__file__.replace('.pyc','.py'))
##								bat.startfile()
								# todo: This makes qtray exit
								import subprocess
								subprocess.Popen('c:/python26/python.exe "%s" clear_settings'\
								                 % qshot.gui.main.__file__.replace('.pyc','.py'))

						self.menuItem(menu, item['label'],
							          qshot_restore,
						              item['icon'], item.get('tooltip'))
					else:
						self.menuItem(menu, item['label'],
							          lambda func=item['func']: func(self),
							          item['icon'], item.get('tooltip'))


	def createMenuItems(self, contents):
		if 'qshot-dev' in __file__:
			self.doAddShit(self.menu, contents)
		else:
			try:
				self.doAddShit(self.menu, contents)
			except:
				pass

##		menu = self.menus['Restart/Switch']
##		menu.addSeparator()

		def restart_command(*x):
			# from current
			try:
				self.setIcon(self.getIcon(die=True).getQIcon())
				from qshot.qt import QtGui
				QtGui.QApplication.processEvents()
			except:
				pass
			time.sleep(5)
			pyfile = __file__
			if pyfile.endswith('.py'):
				pyfile += 'w'
			if pyfile.endswith('.pyc'):
				pyfile = pyfile[:-1]+'w'
			self.startfile(pyfile)
			self.die()

		restart = self.menuItem(self.menu, 'Restart', restart_command, qicons.actions.refresh)

		if hasattr(self, 'die'):
			self.menuItem(self.menu, 'Quit', self.die, qicons.actions.exit)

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
	def __init__(self, parent=None,app=None):
		QtGui.QSystemTrayIcon.__init__(self, parent)
		self.gui = None
		self.launcher = None
		self.app = app
		self.menus = {}
		self.actions = {}
		self.setToolTip(__file__)

		self.setIcon(self.getIcon().getQIcon())

		self.show()

		icon = QtGui.QSystemTrayIcon.MessageIcon(1)
		message = ('You are using the beta version of qTray.\n'
		           'You should always use the release version (green icon),\n'
		           'unless you have been told otherwise')
		if 'qshot-dev' in __file__.lower():
			self.showMessage('Qtray', message, icon, 100)
		elif 'qshot-dev' in __file__:
			self.showMessage('Qtray', message, icon, 100)
		elif 'beta' in __file__:
			self.showMessage('Qtray', message, icon, 100)

		self.menu = QtGui.QMenu()
		self.setContextMenu(self.menu)
		self.menu.setTearOffEnabled(True)

		self.createMenuItems(CONTENTS)
		self.activated.connect(self.on_sysTray_activated)

		# load Launcher so it's ready when the user click the tray button
		self.loadLauncher(False)
		os.startfile(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\launcher.pyw")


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
		'''
		click: 3
		doubleClick: 2
		rightClick: 1
		'''
		#print 'on_sysTray_activated', activationReason
		if activationReason in (2,3):
			self.loadLauncher()
		elif activationReason==2:
			rv(False)

	def loadLauncher(self, show=True):
		if not self.launcher:
			if qshot.LOCATION == 'grini' or qshot.HOSTNAME=='sm05':
				import qshot.apps.qtray.launcher_solan as launcher
				self.launcher = launcher.QLaunch()
			else:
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
		self.hide()
		QtGui.QApplication.processEvents()
		sys.exit(0)
		self.app.exit()

def main():
	app = QtGui.QApplication(sys.argv)
	cd=TrayIcon(app=app)
	cd.show()
	sys.exit(app.exec_())


if __name__=='__main__':
	main()