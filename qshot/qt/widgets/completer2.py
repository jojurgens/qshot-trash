"""LineEdit with pretty completer popup.
Adapted from tabtabtab for Nuke by tvnamer

Original version's homepage: https://github.com/dbr/tabtabtab-nuke
License: http://unlicense.org/
"""

__version__ = (1, 5)

import os
import sys
QSHOT = True
HOTBOX = False
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.qthelpers import makeAction
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = True

IN_MENU = False

def nonconsec_find(needle, haystack, anchored = False):
	"""checks if each character of "needle" can be found in order (but not
	necessarily consecutivly) in haystack.
	For example, "mm" can be found in "matchmove", but not "move2d"
	"m2" can be found in "move2d", but not "matchmove"

	>>> nonconsec_find("m2", "move2d")
	True
	>>> nonconsec_find("m2", "matchmove")
	False

	Anchored ensures the first letter matches

	>>> nonconsec_find("atch", "matchmove", anchored = False)
	True
	>>> nonconsec_find("atch", "matchmove", anchored = True)
	False
	>>> nonconsec_find("match", "matchmove", anchored = True)
	True
	"""

	if len(haystack) == 0 and len(needle) > 0:
		# "a" is not in ""
		return False

	elif len(needle) == 0 and len(haystack) > 0:
		# "" is in "blah"
		return True

##	if "[" not in needle:
##		haystack = haystack.rpartition(" [")[0]

	# Turn haystack into list of characters (as strings are immutable)
	haystack = [hay for hay in str(haystack)]

	if anchored:
		if needle[0] != haystack[0]:
			return False
		else:
			# First letter matches, remove it for further matches
			needle = needle[1:]
			del haystack[0]

	for needle_atom in needle:
		try:
			needle_pos = haystack.index(needle_atom)
		except ValueError:
			return False
		else:
			# Dont find string in same pos or backwards again
			del haystack[:needle_pos + 1]
	return True


class NodeModel(QtCore.QAbstractListModel):
	def __init__(self, mlist, weights, num_items = 15, filtertext = ""):
		super(NodeModel, self).__init__()

		self.weights = weights or {}
		self.num_items = num_items

		self._all = mlist
		self._filtertext = filtertext

		# _items is the list of objects to be shown, update sets this
		self._items = []
		self.update()

	def set_filter(self, filtertext):
		self._filtertext = filtertext
		self.update()

	def update(self):
		filtertext = self._filtertext.lower()

		# Two spaces as a shortcut for [
		filtertext = filtertext.replace("  ", "[")

		scored = []
		for n in self._all:
##			# Turn "3D/Shader/Phong" into "Phong [3D/Shader]"
##			uiname = "%s [%s]" % (n.rpartition("/")[2], n.rpartition("/")[0])

			if nonconsec_find(filtertext, n, anchored=True):
				# Matches, get weighting and add to list of stuff
				score = 0#self.weights.get(n)

				scored.append({
					'text': n,
					'menupath': n,
					'score': score})

		if not QSHOT:
			# Store based on scores (descending), then alphabetically
			s = sorted(scored, key = lambda k: (-k['score'], k['text']))
		else:
			s = sorted(scored, key = lambda k: k['text'].lower())

		self._items = s
		self.modelReset.emit()

	def rowCount(self, parent = QtCore.QModelIndex()):
		return min(self.num_items, len(self._items))

	def data(self, index, role = Qt.DisplayRole):
		if role == Qt.DisplayRole:
			# Return text to display
			raw = self._items[index.row()]['text']
			return raw

		elif role == Qt.BackgroundRole:
			return
			weight = self._items[index.row()]['score']

			hue = 0.4
			sat = weight ** 2 # gamma saturation to make faster falloff

			sat = min(1.0, sat)

			if index.row() % 2 == 0:
				return QtGui.QColor.fromHsvF(hue, sat, 0.9)
			else:
				return QtGui.QColor.fromHsvF(hue, sat, 0.8)
		else:
			# Ignore other roles
			return None

	def getorig(self, selected):
		# TODO: Is there a way to get this via data()? There's no
		# Qt.DataRole or something (only DisplayRole)

		if len(selected) > 0:
			# Get first selected index
			selected = selected[0]

		else:
			# Nothing selected, get first index
			selected = self.index(0)

		# TODO: Maybe check for IndexError?
		selected_data = self._items[selected.row()]
		return selected_data


class TabyLineEdit(QtGui.QLineEdit):
	pressed_arrow = QtCore.Signal(str)
	cancelled = QtCore.Signal()
	__debug = register_logger(_LOGNAME+'TabyLineEdit').debug

	def set_value(self, value):
		self.setText(value)

	def event(self, event):
		"""Make tab trigger returnPressed

		Also emit signals for the up/down arrows, and escape.
		"""
		is_keypress = event.type() == QtCore.QEvent.KeyPress

		if is_keypress and event.key() == QtCore.Qt.Key_Tab:
			# Can't access tab key in keyPressedEvent
			if LOG: self.__debug('pressed tab')
			self.returnPressed.emit()
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Up:
			# These could be done in keyPressedEvent, but.. this is already here
			if LOG: self.__debug('pressed up')
			self.pressed_arrow.emit("up")
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Down:
			if LOG: self.__debug('pressed down')
			self.pressed_arrow.emit("down")
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Escape:
			if LOG: self.__debug('pressed esc')
			self.cancelled.emit()
			return True
		else:
			return super(TabyLineEdit, self).event(event)

	def closeEvent(self, event):
		if LOG: self.__debug('')
		event.ignore()

	def hideEvent(self, event):
		if LOG: self.__debug('')
		event.ignore()

class NodeView(QtGui.QListView):
	__debug = register_logger(_LOGNAME+'NodeView').debug
	def show(self):
		if LOG: self.__debug('')
		super(NodeView, self).show()
	def hide(self):
		if LOG: self.__debug('')
		pass

class CompleterWidget(QtGui.QWidget):
	__debug = register_logger(_LOGNAME+'CompleterWidget').debug

	# emitted when a menu item is selected, OR user presses return or tab and
	# current text matches one in the list
	itemSelected = QtCore.pyqtSignal(str)

	# emitted when user presses enter or tab after entering something with no
	# match in list
	unknownEntered = QtCore.pyqtSignal(str)


	def __init__(self, parent, listContainer, option=None, index=None, nodes=None,
	             default_value=''):
		super(CompleterWidget, self).__init__(parent = parent)
		if LOG: self.__debug('')
		self.listContainer = listContainer

		# Input box
		self.input = TabyLineEdit()
		self.input.setText(default_value)

		# List of stuff, and associated model
		self.things_model = NodeModel(nodes, weights = {})
		self.things = NodeView(parent)
		self.things.setModel(self.things_model)
		self.things.setFrameShape(QtGui.QFrame.NoFrame)
		self.things.setFocusPolicy(Qt.NoFocus)
		#listContainer.addWidget(self.things)

		# Add input and items to layout
		layout = QtGui.QVBoxLayout()
		layout.addWidget(self.input)
		#layout.addWidget(self.things)

		# Remove margins
		layout.setContentsMargins(0, 0, 0, 0)
		self.setLayout(layout)

		if option:
			self.input.setMaximumWidth(option.rect.width())
			self.input.setMaximumHeight(option.rect.height())
			self.input.setMinimumWidth(option.rect.width())
			self.input.setMinimumHeight(option.rect.height())

		# Update on text change
		self.input.textChanged.connect(self.update)

		# Reset selection on text change
		self.input.textChanged.connect(
		    lambda: self.move_selection(where="first"))
		self.move_selection(where = "first") # Set initial selection

		# Create node when enter/tab is pressed, or item is clicked
		self.input.returnPressed.connect(self.complete)
		self.things.clicked.connect(self.complete)

		# When esc pressed, close
		self.input.cancelled.connect(self.close)

		# todo
		# Up and down arrow handling
		self.input.pressed_arrow.connect(self.move_selection)


	def move_selection(self, where):
		if LOG: self.__debug(where)
		if where not in ["first", "up", "down"]:
			raise ValueError("where should be either 'first', 'up', 'down', not %r" % (
				where))

		first = where == "first"
		up = where == "up"
		down = where == "down"

		if first:
			self.things.setCurrentIndex(self.things_model.index(0))
			return

		cur = self.things.currentIndex()
		if up:
			new = cur.row() - 1
			if new < 0:
				new = self.things_model.rowCount() - 1
		elif down:
			new = cur.row() + 1
			count = self.things_model.rowCount()
			if new > count-1:
				new = 0

		self.things.setCurrentIndex(self.things_model.index(new))


	def event(self, event):
		"""Close when window becomes inactive (click outside of window)
		"""
		if event.type() == QtCore.QEvent.WindowDeactivate:
			if LOG: self.__debug('WindowDeactivate')
			self.close()
			return True
		else:
			return super(CompleterWidget, self).event(event)


	FAEN_FGISK = 0
	def update(self, text):
		"""On text change, selects first item and updates filter text
		"""
		self.input.setFocus()
		if LOG: self.__debug(text)
		self.things.setCurrentIndex(self.things_model.index(0))
		self.things_model.set_filter(text)
		self.FAEN_FGISK += 1
		#if self.FAEN_FGISK > 5:
		self.FAEN_FGISK
		rowCount = self.things_model.rowCount()

		if self.things_model.rowCount()==0:
			self.closeMenu()
		else:
			self.showMenu()

		self.things.setFixedHeight(rowCount*18)

		w, h = self.input.width(), self.things.height()
		self.__debug('w/h: %s/%s'%(w, h))
		self.things.resize(w, h+5)

		if not QSHOT:
			self.setFixedHeight(self.input.height()+self.things.height())


	def show(self):
		"""Select all the text in the input (which persists between
		show()'s)

		Allows typing over previously created text, and [tab][tab] to
		create previously created node (instead of the most popular)
		"""
		if not QSHOT:
			# Load the weights everytime the panel is shown, to prevent
			# overwritting weights from other Nuke instances
			self.weights.load()

		# Select all text to allow overwriting
		self.input.selectAll()
		self.input.setFocus()

		#super(CompleterWidget, self).show()

	def buildMenu(self):
		if IN_MENU:
			menu = QtGui.QMenu(self)
			import qshot.qt.icons as qicons

			wac = QtGui.QWidgetAction(menu)
			wac.setDefaultWidget(self.things)
			menu.addAction(wac)

			return menu
		else:
			dialog = QtGui.QDialog(self)
			layout = QtGui.QVBoxLayout(dialog)
			dialog.setLayout(layout)
			layout.addWidget(self.things)
			return dialog
		#else:
		#	self.things.show()

	def closeMenu(self):
		if IN_MENU:
			self.listContainer.hide()
		else:
			self.things.hide()


	def showMenu(self):
		self.__debug('')
		if not self.listContainer:
			self.listContainer = self.buildMenu()

		rect = self.input.rect()
		pos = QtCore.QPoint(rect.x()+10, rect.height()+10)
		globalPos = self.mapToGlobal(pos)
		#w, h = self.input.width(), self.things.height()
		#self.__debug('w/h: %s/%s'%(w, h))

		if IN_MENU:
			if not self.listContainer:
				#makeAction(self.listContainer, str(globalPos))
				#self.listContainer.setMaximumHeight(h+5)
				self.listContainer.exec_(globalPos)
			else:
				#makeAction(self.listContainer, str(globalPos))
				self.listContainer.move(globalPos)
				self.listContainer.show()
				#self.listContainer.resize(w, h)
				#self.listContainer.setMaximumHeight(h+5)
				#prinxt self.things.rect().height()
		else:
			self.things.show()
			self.things.move(globalPos)
			self.things.raise_()
			#self.input.setFocus()


	def close(self):
		"""Save weights when closing
		"""
		if LOG: self.__debug('')

		if not QSHOT:
			self.weights.save()
		if HOTBOX:
			super(CompleterWidget, self).close()
		else:
			self.closeMenu()


	def complete(self):
		if LOG: self.__debug('')
		# Get selected item
		selected = self.things.selectedIndexes()
		if len(selected) == 0:
			self.unknownEntered.emit(self.input.text())
			self.close()
			return

		thing = self.things_model.getorig(selected)

		if not QSHOT:
			# Store the full UI name of the created node, so it is the
			# active node on the next [tab]
			self.input.setText(thing['text'])

			# Get Nuke menu path of selected
			menupath = thing['menupath']

			# Create node, increment weight and close
			#self.cb_on_create(menupath = menupath)
			self.weights.increment(menupath)

		self.itemSelected.emit(thing['text'])

		if HOTBOX:
			self.close()
		else:
			self.listContainer.hide()

def _demo():

	ITEMS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear beaver bighorn bison boar buffalo bull bunny burro camel
	canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
	coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
	elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
	gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
	hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
	jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
	llama lovebird lynx mandrill mare mink mole mongoose monkey moose
	mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
	newt ocelot opossum orangutan otter ox panda panther parakeet parrot
	peccary pig platypus polar bear pony porcupine porpoise prairie dog puma
	puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
	sheep silver@fox skunk sloth snake springbok squirrel stallion steer
	tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
	wolf wolverine wombat woodchuck'''
	ITEMS = sorted([w for w in ' '.join([line for line in ITEMS.replace('\t', ' ').split('\n')]).split(' ') if w], key=str.lower)

	window = QtGui.QMainWindow(None)
	widget = QtGui.QWidget(window)
	window.setCentralWidget(widget)
	lay = QtGui.QVBoxLayout(widget)
	#widget.setLayout(lay)

	completer = CompleterWidget(widget, lay, nodes=ITEMS)#winflags = Qt.FramelessWindowHint)
	completer.things.hide()

	lay.addWidget(completer.input)
	lay.addWidget(QtGui.QPushButton('a'))
	lay.addWidget(QtGui.QPushButton('b'))
	lay.addWidget(QtGui.QPushButton('c'))
	window.show()

	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	return window

if __name__=='__main__':
	app = QtGui.QApplication([])
	gui = _demo()
	app.exec_()