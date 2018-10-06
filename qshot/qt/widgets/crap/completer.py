"""
LineEdit with completer popup.
Adapted from tabtabtab for Nuke by tvnamer

Original version's homepage: https://github.com/dbr/tabtabtab-nuke
License: http://unlicense.org/

Disgusting mess code  - this overlaps with a lot of other widgets, but it's
the only auto completish version. Used by QGrid's CompleterDelegate, which is
only used by the Asset grid (type, subtype, technique)
"""

__version__ = (1, 5)

import os
import sys
QSHOT = True
from qshot.qt import QtGui, QtCore, Qt

##try:
##	from PySide import QtCore, QtGui
##	from PySide.QtCore import Qt
##except ImportError:
##	import sip
##	for mod in ("QDate", "QDateTime", "QString", "QTextStream", "QTime", "QUrl", "QVariant"):
##		sip.setapi(mod, 2)
##
##	from PyQt4 import QtCore, QtGui
##	from PyQt4.QtCore import Qt
##	QtCore.Signal = QtCore.pyqtSignal


##def find_menu_items(menu, _path = None):
##    """Extracts items from a given Nuke menu
##
##    Returns a list of strings, with the path to each item
##
##    Ignores divider lines and hidden items (ones like "@;&CopyBranch" for shift+k)
##
##    >>> found = find_menu_items(nuke.menu("Nodes"))
##    >>> found.sort()
##    >>> found[:5]
##    ['3D/Axis', '3D/Camera', '3D/CameraTracker', '3D/DepthGenerator', '3D/Geometry/Card']
##    """
##    import nuke
##
##    found = []
##
##    mi = menu.items()
##    for i in mi:
##        if isinstance(i, nuke.Menu):
##            # Sub-menu, recurse
##            mname = i.name().replace("&", "")
##            subpath = "/".join(x for x in (_path, mname) if x is not None)
##            sub_found = find_menu_items(menu = i, _path = subpath)
##            found.extend(sub_found)
##        elif isinstance(i, nuke.MenuItem):
##            if i.name() == "":
##                # Skip dividers
##                continue
##            if i.name().startswith("@;"):
##                # Skip hidden items
##                continue
##
##            subpath = "/".join(x for x in (_path, i.name()) if x is not None)
##            found.append(subpath)
##
##    return found


def _nonconsec_find(needle, haystack, anchored = False):
	"""checks if each character of "needle" can be found in order (but not
	necessarily consecutivly) in haystack.
	For example, "mm" can be found in "matchmove", but not "move2d"
	"m2" can be found in "move2d", but not "matchmove"

	>>> _nonconsec_find("m2", "move2d")
	True
	>>> _nonconsec_find("m2", "matchmove")
	False

	Anchored ensures the first letter matches

	>>> _nonconsec_find("atch", "matchmove", anchored = False)
	True
	>>> _nonconsec_find("atch", "matchmove", anchored = True)
	False
	>>> _nonconsec_find("match", "matchmove", anchored = True)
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

"""
class NodeWeights(object):
    def __init__(self, fname = None):
        self.fname = fname
        self._weights = {}

    def load(self):
        if self.fname is None:
            return

        def _load_internal():
            import json
            if not os.path.isfile(self.fname):
                print "Weight file does not exist"
                return
            f = open(self.fname)
            self._weights = json.load(f)
            f.close()

        # Catch any errors, print traceback and continue
        try:
            _load_internal()
        except Exception:
            print "Error loading node weights"
            import traceback
            traceback.print_exc()

    def save(self):
        if self.fname is None:
            print "Not saving node weights, no file specified"
            return

        def _save_internal():
            import json
            ndir = os.path.dirname(self.fname)
            if not os.path.isdir(ndir):
                try:
                    os.mkdir(ndir)
                except OSError, e:
                    if e.errno != 17: # errno 17 is "already exists"
                        raise

            f = open(self.fname, "w")
            # TODO: Limit number of saved items to some sane number
            json.dump(self._weights, fp = f)
            f.close()

        # Catch any errors, print traceback and continue
        try:
            _save_internal()
        except Exception:
            print "Error saving node weights"
            import traceback
            traceback.print_exc()

    def get(self, k, default = 0):
        if len(self._weights.values()) == 0:
            maxval = 1.0
        else:
            maxval = max(self._weights.values())
            maxval = max(1, maxval)
            maxval = float(maxval)

        return self._weights.get(k, default) / maxval

    def increment(self, key):
        self._weights.setdefault(key, 0)
        self._weights[key] += 1
"""

class _NodeModel(QtCore.QAbstractListModel):
	def __init__(self, mlist, weights, num_items = 15, filtertext = ""):
		super(_NodeModel, self).__init__()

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

			if _nonconsec_find(filtertext, n, anchored=True):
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
			"""
			elif role == Qt.DecorationRole:
				weight = self._items[index.row()]['score']

				hue = 0.4
				if not QSHOT:
					sat = weight
				else:
					sat = 0.4

				if index.row() % 2 == 0:
					col = QtGui.QColor.fromHsvF(hue, sat, 0.9)
				else:
					col = QtGui.QColor.fromHsvF(hue, sat, 0.8)

				pix = QtGui.QPixmap(6, 12)
				pix.fill(col)
				return pix
			"""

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


class _TabyLineEdit(QtGui.QLineEdit):
	pressed_arrow = QtCore.Signal(str)
	cancelled = QtCore.Signal()

	def set_value(self, value):
		self.setText(value)

	def event(self, event):
		"""Make tab trigger returnPressed

		Also emit signals for the up/down arrows, and escape.
		"""

		is_keypress = event.type() == QtCore.QEvent.KeyPress

		if is_keypress and event.key() == QtCore.Qt.Key_Tab:
			# Can't access tab key in keyPressedEvent
			self.returnPressed.emit()
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Up:
			# These could be done in keyPressedEvent, but.. this is already here
			self.pressed_arrow.emit("up")
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Down:
			self.pressed_arrow.emit("down")
			return True

		elif is_keypress and event.key() == QtCore.Qt.Key_Escape:
			self.cancelled.emit()

			return True

		else:
			return super(_TabyLineEdit, self).event(event)

	def closeEvent(self, event):
		event.ignore()


class CompleterWidget(QtGui.QWidget):

	# emitted when a menu item is selected, OR user presses return or tab and
	# current text matches one in the list
	itemSelected = QtCore.pyqtSignal(str)

	# emitted when user presses enter or tab after entering something with no
	# match in list
	unknownEntered = QtCore.pyqtSignal(str)

	_minimumHeight = 150


	def __init__(self, parent, option=None, index=None, nodes=None,
	             default_value='', auto_resize=False):
		super(CompleterWidget, self).__init__(parent = parent)
		self.auto_resize = auto_resize
		# Input box
		self.input = _TabyLineEdit()
		self.input.setText(default_value)

		"""
		# Node weighting
		#self.weights = NodeWeights(os.path.expanduser("~/.nuke/tabtabtab_weights.json"))
		# jj
		if not nodes:
			if not QSHOT:
				self.weights = NodeWeights("C:/qvisten_pipeline/qshot/tabtabtab_weights.json")
				self.weights.load() # weights.save() called in close method
			else:
				self.weights = {}

				try:
					import nuke
					nodes = find_menu_items(nuke.menu("Nodes"))
				except ImportError:
					# FIXME: For testing outside Nuke, should be refactored
					from qshot.qt.widgets.data_test import menu_items
					nodes = menu_items
		"""

		# List of stuff, and associated model
		self.things_model = _NodeModel(nodes, weights = {})
		self.things = QtGui.QListView(self)
		self.things.setModel(self.things_model)

		# Add input and items to layout
		layout = QtGui.QVBoxLayout()
		layout.addWidget(self.input)
		layout.addWidget(self.things)

		# Remove margins
		layout.setContentsMargins(0, 0, 0, 0)
		self.setLayout(layout)

		if option:
			self.input.setMaximumWidth(option.rect.width())
			self.input.setMaximumHeight(option.rect.height())
			self.input.setMinimumWidth(option.rect.width())
			self.input.setMinimumHeight(option.rect.height())
		else:
			self.input.setMinimumHeight(20)
			self.things.setMinimumHeight(self._minimumHeight-40)
			self.setMinimumHeight(self._minimumHeight)

		# Update on text change
		self.input.textChanged.connect(self.update)

		# Reset selection on text change
		self.input.textChanged.connect(lambda: self.move_selection(where="first"))
		self.move_selection(where = "first") # Set initial selection

		# Create node when enter/tab is pressed, or item is clicked
		self.input.returnPressed.connect(self.complete)
		self.things.clicked.connect(self.complete)

		# When esc pressed, close
		self.input.cancelled.connect(self.close)

		# todo

		# Up and down arrow handling
		self.input.pressed_arrow.connect(self.move_selection)

	def lineEdit(self):
		return self.input

	def under_cursor(self):
		return
		def clamp(val, mi, ma):
			return max(min(val, ma), mi)

		# Get cursor position, and screen dimensions on active screen
		cursor = QtGui.QCursor().pos()
		screen = QtGui.QDesktopWidget().screenGeometry(cursor)

		# Get window position so cursor is just over text input
		xpos = cursor.x() - (self.width()/2)
		ypos = cursor.y() - 13

		# Clamp window location to prevent it going offscreen
		xpos = clamp(xpos, screen.left(), screen.right() - self.width())
		ypos = clamp(ypos, screen.top(), screen.bottom() - (self.height()-13))

		# Move window
		self.move(xpos, ypos)


	def move_selection(self, where):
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
			self.close()
			return True
		else:
			return super(CompleterWidget, self).event(event)

	FAEN_FGISK = 0
	def update(self, text):
		"""On text change, selects first item and updates filter text
		"""
		self.things.setCurrentIndex(self.things_model.index(0))
		self.things_model.set_filter(text)
		self.FAEN_FGISK += 1
		#if self.FAEN_FGISK > 5:
		self.FAEN_FGISK
		rowCount = self.things_model.rowCount()
		if self.things_model.rowCount()==0:
			self.things.hide()
		else:
			self.things.show()
		if self.auto_resize:
			self.things.setFixedHeight(rowCount*18)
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

		super(CompleterWidget, self).show()


	def close(self):
		"""Save weights when closing
		"""
		if not QSHOT:
			self.weights.save()
		super(CompleterWidget, self).close()


	def complete(self):
		# Get selected item
		selected = self.things.selectedIndexes()
		if len(selected) == 0:
			self.unknownEntered.emit(self.input.text())
			self.close()
			return

		thing = self.things_model.getorig(selected)

		# Store the full UI name of the created node, so it is the
		# active node on the next [tab]
		self.input.setText(thing['text'])

		# Get Nuke menu path of selected
		menupath = thing['menupath']

		# Create node, increment weight and close
		#self.cb_on_create(menupath = menupath)
		if not QSHOT:
			self.weights.increment(menupath)
		self.itemSelected.emit(thing['text'])
		self.close()


_tabtabtab_instance = None
def main():
	ASSSETS = [u'knutsen', u'pizzatrynet', u'roret', u'castle_ext',
	           u'ludvigsen', u'alfred', u'amanda', u'baby', u'bergenser', u'felle',
	           u'grevling', u'gris', u'helga', u'jendor', u'rasputin', u'rotte',
	           u'skjelettet', u'spokelse', u'castle_int', u'draisine', u'outerspace',
	           u'scenery', u'sewage', u'tunnel_entrance', u'hvaltivoli_ext', u'jellyfish',
	           u'octopus', u'fish', u'shark', u'torture_device', u'serum_canon', u'sack',
	           u'rowboat', u'motorboat', u'tunnell_generic', u'side_track',
	           u'hvaltivoli_kanal', u'hvaltivoli_kjeften', u'castle_lab', u'castle_stairs',
	           u'castle_rat_prison', u'sewage_rat_colony', u'hill', u'city_street',
	           u'knutsen_props', u'ludvigsen_props', u'grevling_props',
	           u'pizzatrynet_props', u'roret_props', u'felle_props', u'alfred_props',
	           u'helga_props', u'jendor_props', u'rotte_props', u'bergenser_props',
	           u'sealizard', u'chain', u'draisine_props', u'spaceship_ext', u'train_ext',
	           u'pimped_draisine', u'pimped_draisine_props', u'tunnel_home',
	           u'tunnel_home_props', u'hvaltivoli_kanal_props', u'castle_lab_props',
	           u'castle_stairs_props', u'sewage_rat_colony_props', u'city_street_props',
	           u'set_dress', u'spaceship_int', u'train_compartment', u'mountains_pointy',
	           u'mountains_round', u'trees', u'rocks']

	global _tabtabtab_instance

	if _tabtabtab_instance is not None:
		# TODO: Is there a better way of doing this? If a
		# CompleterWidget is instanced, it goes out of scope at end of
		# function and disappers instantly. This seems like a
		# reasonable "workaround"

		_tabtabtab_instance.under_cursor()
		_tabtabtab_instance.show()
		_tabtabtab_instance.raise_()
		return

	def on_create(menupath):
		try:
			import nuke
			m = nuke.menu("Nodes")
			mitem = m.findItem(menupath)
			mitem.invoke()
		except ImportError:
			print "creating %s" % menupath

	t = CompleterWidget(None, nodes=ASSSETS)#: = on_create, winflags = Qt.FramelessWindowHint)
	return t

""" NUKE
##	# Make dialog appear under cursor, as Nuke's builtin one does
##	t.under_cursor()
##
##	# Show, and make front-most window (mostly for OS X)
##	t.show()
##	t.raise_()

	# Keep the CompleterWidget alive, but don't keep an extra
	# reference to it, otherwise Nuke segfaults on exit. Hacky.
	# https://github.com/dbr/tabtabtab-nuke/issues/4
	import weakref
	_tabtabtab_instance = weakref.proxy(t)


##if __name__ == '__main__':
##	try:
##		import nuke
##		m_edit = nuke.menu("Nuke").findItem("Edit")
##		m_edit.addCommand("Tabtabtab", main, "Tab")
##	except ImportError:
##		# For testing outside Nuke
##		qapp = QtGui.QApplication(sys.argv)
##		main()
##		qapp.exec_()
"""


if __name__=='__main__':
	qapp = QtGui.QApplication(sys.argv)
	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	cmpl = main()
	cmpl.setContentsMargins(0,0,0,0)
	cmpl.layout().setMargin(0)
	cmpl.layout().setSpacing(0)
	#cmpl.hide()

	class LineEditWithCompleter(QtGui.QLineEdit):

		def mousePressEvent(self, event):
			QtGui.QLineEdit.mousePressEvent(self, event)
			rect = self.rect()
			pos = QtCore.QPoint(rect.x()-2, rect.y()-2)
			globalPos = self.mapToGlobal(pos)

			print pos, globalPos

			menu = QtGui.QMenu(self)
			widgetAction = QtGui.QWidgetAction(menu)
			widgetAction.setDefaultWidget(cmpl)
			menu.addAction(widgetAction)
			cmpl.input.setFocus()
			cmpl.show()
			menu.move(globalPos)
			menu.setMaximumWidth(cmpl.input.width())
			menu.exec_(globalPos)

	text = LineEditWithCompleter(widget)

	lay.addWidget(QtGui.QPushButton('aaa'))
	lay.addWidget(text)
	#lay.addWidget(cmpl)
	lay.addWidget(QtGui.QPushButton('bbb'))

	widget.show()
	qapp.exec_()
