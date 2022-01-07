# Signal spaghetti madness
class Gui:
	def build(self):
		self.page = Page()
		self.page.signal.connect(self.doIt)

	def doIt(self, *args):
		import whatever
		watever.doIt(*args, **kwargs)


class Page:
	signal = QtCore.Signal()
	self.panel = Panel()
	self.panel.signal.connect(self.signal)

class Panel:
	signal = QtCore.Signal()
	button = ButtonWithMenu()
	button.signal.connect(self.signal)

class ButtonWithMenu:
	signal = QtCore.Signal()
	self.menu = MyMenu()

class MyMenu:
	signal = QtCore.Signal()
	action = QtCore.QAction()
	action.triggered.connect(self.signal)

	subMenu = MySubMenu()
	submenu.signal.connect(self.signal)

	# and so on


# Simpler way - just pass a callback all the way down
# (React/Vue style)
class Gui:
	def build(self):
		self.page = Page(self.commandCallback)

	def commandCallback(self, *args, **kwargs):
		import whatever
		watever.doIt(*args, **kwargs)

class Page:
	def __init__(self, parent, commandCallback):
		self.commandCallback = commandCallback
		self.panel = Panel(commandCallback)

# and so on all the way down
# Gui > Page > Panel > ButtonWithMenu > MyMenu

class MyMenu:
	def __init_(self, parent, commandCallback):
		self.commandCallback = commandCallback

		action = QtCore.QAction()
		action.triggered.connect(self.actionTriggered)

	def actionTriggered(self):
		args = {'something': 'foo'}
		self.commandCallback(args)



# ./constants.py
DO_SOMETHING_FUNKY = 'watever'

class Gui:
	def commandCallback(self, what, *args):
		if what==constants.DO_SOMETHING_FUNKY:
			import whatever
			watever.doIt(*args, **kwargs)

# Gui > Page > Panel > ButtonWithMenu > MyMenu > SubMenu
class SubMenu:
	def actionTriggered(self):
		args = {'what': constants.DO_SOMETHING_FUNKY, 'something': 'foo'}
		self.commandCallback(args)


# just trying this out to see how it looks:
class PageCommands:
	# page specific commands
	def jumpTo():
		pass
	def reloadPage():
		pass
	def reloadSubTab():
		pass
	def save():
		pass
	def copyUrl():
		pass
	def addCustomColumn():
		pass

	def pushPriorityToTasks():
		pass
	def pushPriorityToShots():
		pass
	def showAddEntitiesWindow():
		pass
	def openDir():
		pass
	def exportCsv():
		pass



class ShotPageActions:
	def renameShots():
		pass
	def moveShots():
		pass
	def submitCache():
		pass
	def exportEdl():
		pass

	def exportMov():
		pass
	def exportEditorialMov():
		pass


def myFunkyFunction(args):
    print(1)

# ----------------------------------------------------------------------
# 1
# Just emit a string to tell what command we want to run
# This is the simplest way, but it can make locating all usages of a command
# much harder in large code bases
class Gui:
	buttonClicked = QtCore.Signal(str)

	butt = QtGui.QPushButton('Run funky')
	butt.QPushButton.clicked(self.buttonClicked.emit('funky'))

class Controller1:
	self.gui.buttonClicked.connect(self.runCommand)

	def runCommand(self, what):
		# Controller gathers a standardised set of args and figures out what to call
		args = self.gatherBunchOfInfo()
		if what=='funky':
			from wherever import funky
			function = funky(args)


# ----------------------------------------------------------------------
# 1b
# At least using constants rather than strings makes finding usages
# in hundreds of thousands of lines of code a lot easier

# constants.py
FUNKY = 'funky'


class Gui:
	butt.QPushButton.clicked(self.buttonClicked.emit(constants.FUNKY))

class Controller:
	def runCommand(self, what):
		args = self.gatherBunchOfInfo()
		if what==constants.FUNKY:
			myFunkyFunction(args)



# ----------------------------------------------------------------------
# 2
# Slightly more organised - have one method per command on the controller
# A lot more typing, but real easy to find all commands that are available,
# and works with
COMMANDS = {
    'funky': myFunkyFunction
}

class Controller1:
	def runCommand(self, what):
		args = self.gatherBunchOfInfo()
		function = getattr(self, what)
		function(args)

		def myFunkyFunction(self, args):
			from . import myFunkyFunction

# ----------------------------------------------------------------------

# have the gui pass the actual unction to be executed. Ugly I guess.
# Advantage is that finding all usages of a function gets real easy


class Gui:
	butt.QPushButton.clicked(self.buttonClicked.emit(myFunkyFunction))

class Controller:

	def runCommand(self, function):
		args = self.gatherBunchOfInfo()
		function(args)