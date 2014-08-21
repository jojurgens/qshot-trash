import os, sys
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


print sys.executable
print __file__
#from threading import Thread
try:
	from qshot.qt import QtCore as QtCore
	from qshot.qt import QtGui as QtGui
except:
	from PyQt4 import QtCore, QtGui

from qshot.apps.qtray.stuff import *

try:
	import qshot
except:
	try:
		refresh_pth_file()
	except:
		pass
try:
	import qshot.icons2 as qicons
except:
	import _dependencies.icons as qicons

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
							                                    ('This will restore all qShots setttings. \n'
							                                     'You should only use this if qShot crashes during startup.\n'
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
		if 'jj' in __file__:
			self.doAddShit(self.menu, contents)
		else:
			try:
				self.doAddShit(self.menu, contents)
			except:
				pass

		menu = self.menus['Restart/Switch']
		menu.addSeparator()

		def restart_command(*x):
			# from current
			try:
				self.setIcon(self.getIcon(die=True).getQIcon())
				from qshot.qt import QtGui
				QtGui.QApplication.processEvents()
			except:
				pass
			refresh_pth_file()
			#refresh_pth_file()
			time.sleep(5)
			pyfile = __file__
			if pyfile.endswith('.py'):
				pyfile += 'w'
			if pyfile.endswith('.pyc'):
				pyfile = pyfile[:-1]+'w'
			self.startfile(pyfile)
			self.die()

		restart = self.menuItem(menu, 'Restart', restart_command, qicons.actions.refresh)

		if hasattr(self, 'die'):
			self.menuItem(menu, 'Quit', self.die, qicons.actions.exit)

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
		self.menu = self
		self.menus = {}

##		if 'c:' in __file__.lower():
##			systray_icon = icons.qvistenBlue
##		elif 'beta' in __file__:
##			self.icon = icons.qvistenYellow
##		elif 'jj' in __file__:
##			self.icon = icons.qvistenRed
##		else:
##			self.icon = icons.qvistenGreen

		self.icon = self.getIcon().getQIcon()
		self.setIcon(self.icon)
		self.setTearOffEnabled(True)

		self.createMenuItems(CONTENTS)

		self.menus['Restart/Switch'].setTitle('qTray')


class TrayIcon(QtGui.QSystemTrayIcon, Menu):
	def __init__(self, parent=None,app=None):
		QtGui.QSystemTrayIcon.__init__(self, parent)
		self.gui = None
		self.launcher = None
		self.app = app
		self.menus = {}

		self.setIcon(self.getIcon().getQIcon())

		self.show()

		icon = QtGui.QSystemTrayIcon.MessageIcon(1)
		message = ('You are using the beta version of qTray.\n'
		           'You should always use the release version (green icon),\n'
		           'unless you have been told otherwise')
		if 'c:' in __file__.lower():
			self.showMessage('qTray', message, icon, 100)
		elif 'jj' in __file__:
			self.showMessage('qTray', message, icon, 100)
		elif 'beta' in __file__:
			self.showMessage('qTray', message, icon, 100)
		#else:
		#	self.showMessage('qTray', 'Qvisten SysTray (Release Version)', icon, 100)

		self.menu = QtGui.QMenu()
		self.setContextMenu(self.menu)
		self.menu.setTearOffEnabled(True)

		self.createMenuItems(CONTENTS)
		self.activated.connect(self.on_sysTray_activated)
##		self.connect(self,
##		             QtCore.SIGNAL("activated(QSystemTrayIcon::ActivationReason)"),
##		             self.on_sysTray_activated)

	def getIcon(self, die=False):
		if die:
			return qicons.qvistenIcons.qvisten_bw
		if 'c:' in __file__.lower():
			systray_icon = qicons.qvistenIcons.qvistenBlue
		elif 'beta' in __file__:
			systray_icon = qicons.qvistenIcons.qvistenYellow
		elif 'jj' in __file__:
			systray_icon = qicons.qvistenIcons.qvistenRed
		else:
			systray_icon = qicons.qvistenIcons.qvistenGreen
		return systray_icon


	def mousePressEvent(self, event):
		super(TrayIcon, self).mousePressEvent(event)

	def on_sysTray_activated(self, activationReason):
		'''
		click: 3
		doubleClick: 2
		rightClick: 1
		'''
		print 'on_sysTray_activated', activationReason
		if activationReason in (2,3):
			if not self.launcher:
				import qshot.apps.qtray.launcher as launcher
				self.launcher = launcher.QLaunch()
			self.launcher.show()
			self.launcher.raise_()
			#self.launcher.setFocus(True)
			#QtGui.QApplication.processEvents()
			#self.launcher.omnibar.setFocus(False)
		elif activationReason==2:
			rv(False)
		#if activationReason==3 and 'qscripts_jj' in __file__:
		#	#self.menu.show()
		#	self.menu.exec_(self.mapToGlobal(event.pos()))

	#def quit(self):


	def die(self, *x):
		self.hide()
		QtGui.QApplication.processEvents()
		sys.exit(0)
		self.app.exit()

##def makeMenuItem(parent, owner, name, command, icon='', tip=''):
##	action = QtGui.QAction(owner)
##	parent.addAction(action)
##	action.setObjectName('action_'+name)
##	action.setText(name)
##	if tip:
##		action.setToolTip(tip)
##
##	if icon:
##		qicon = QtGui.QIcon()
##		qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		action.setIcon(qicon)
##
##	owner.connect(action, QtCore.SIGNAL('triggered()'), command)
##	return action



##def catchExceptions(func):
##	def wrapper(*args, **kw):
##		class_functionName = args[0].__class__.__name__ + '.' + func.func_name
##		try:
##			res = func()
##			return res
##		except:
##			QtGui.QMessageBox.critical(None, "Error","That didn't work. Sorry.")
##			return True
##	return wrapper

##class ExecuteInThread(Thread):
##	def __init__(self, filePath, *args, **kwargs):
##		self.filePath = filePath
##		super(ExecuteInThread, self).__init__(*args, **kwargs)
##	def run(self):
##		import os
##		os.system(self.filePath)


##class Window(QtGui.QTabWidget):
##	def __init__(self,parent=None, title='Happy Window'):
##		QtGui.QTabWidget.__init__(self,parent)
##		self.resize(626, 511)
##
##		self.tab = QtGui.QWidget()
##		self.addTab(self.tab,QtGui.QIcon("icons/apple-green.png"),"Tab")
##
##		# doesnt work:
##		exit=QtGui.QAction(self)
##		exit.setShortcut('Ctrl+Q')
##		self.connect(exit,QtCore.SIGNAL('triggered()'), QtCore.SLOT('close()'))
##
##	def closeEvent(self, event):
##		print 'tab close event'
##		event.ignore()
##		##QtGui.QMessageBox.QtGuiestion(self, 'Message',"Window.closeEvent", QtGui.QMessageBox.Yes,QtGui.QMessageBox.No)
##		self.hide()

##class SwallowStdOut:
##	def write(self, string):
##		pass
##	def close(self):
##		pass
##	def flush(self):
##		pass


##if __name__=='__main__':
##	##	if 1:
##	##		from socket import gethostname
##	##		import time
##	##
##	##		version = 'current'
##	##		if 'beta' in __file__:
##	##			version = 'beta'
##	##		elif 'jj' in __file__:
##	##			version = 'alpha'
##	##
##	##		pth = r'S:/pipeline/qscripts/logs'
##	##		hostname = gethostname()
##	##		user = os.environ.get('USER', os.environ.get('USERNAME'))
##	##		timestart = time.strftime("%Y-%m-%d %I-%M%p")
##	##
##	##		fname =  '%(pth)s/qtray_%(version)s_%(user)s_%(hostname)s_%(timestart)s.txt' % locals()
##	##
##	##		sys.stdout = SwallowStdOut()
##	##		sys.stderr = open(fname, 'a')
##	##	#except Exception as err:
##	##	#	print err

def main():
	app = QtGui.QApplication(sys.argv)
	cd=TrayIcon(app=app)
	cd.show()
	sys.exit(app.exec_())


if __name__=='__main__':
	main()