# -*- coding: utf-8-*-

from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui, Qt

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOGGING = True
QSHOT = True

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
	def __init__(self, parent):#mlist, weights, num_items = 15, filtertext = ""):
		super(NodeModel, self).__init__()

		self.weights = {}#weights or {}
		self.num_items = 22#num_items

		self._all = [] # mlist
		self._filtertext = '' #= filtertext

		# _items is the list of objects to be shown, update sets this
		self._items = []
		#self.update()

	def appendRow(self, item):
		self._all.append(item.DATA.name)

	def set_filter(self, filtertext):
		self._filtertext = filtertext
		self.update()

	def update(self):
		filtertext = self._filtertext.lower()

		# Two spaces as a shortcut for [
		filtertext = filtertext.replace("  ", "[")

		scored = []
		for n in self._all:
			if not n:
				continue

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
		self.MODEL_RESETTING = True
		self.modelReset.emit()
		self.MODEL_RESETTING = False

	def rowCount(self, parent = QtCore.QModelIndex()):
		return min(self.num_items, len(self._items))

	def data(self, index, role = Qt.DisplayRole):
		if role == Qt.DisplayRole:
			# Return text to display
			raw = self._items[index.row()]['text']
			return raw

##		elif role == Qt.DecorationRole:
##			weight = self._items[index.row()]['score']
##
##			hue = 0.4
##			if not QSHOT:
##				sat = weight
##			else:
##				sat = 0.4
##
##			if index.row() % 2 == 0:
##				col = QtGui.QColor.fromHsvF(hue, sat, 0.9)
##			else:
##				col = QtGui.QColor.fromHsvF(hue, sat, 0.8)
##
##			pix = QtGui.QPixmap(6, 12)
##			pix.fill(col)
##			return pix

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



class SortFilterProxyModel(QSortFilterProxyModel):
##	def __init__(self, parent):
##		super(SortFilterProxyModel, self).__init__(parent)
##		#self.items = {}
##		#self.textItems = {}
##		#self.searchString = ''
##		self.DICT = self.__dict__

##	def data(self, index, role):
##		if role == Qt.DisplayRole:
##			text = super(SortFilterProxyModel, self).data(index, Qt.DisplayRole)
##			text = str(text.toString())
##			if self.searchString != '':
##				html = insert_tags(text, self.searchString.replace(' ','*'))
##			else:
##				html = text
##			self.textItems[html] = text
##			return html
##		super(SortFilterProxyModel, self).data(index, role)

	def filterAcceptsRow (self, source_row, source_parent):
		# how to get this properly, without going through combo
		#source_index = self.sourceModel().index(source_row, 0, source_parent)
		#itemData = source_index.data()

		# so, does this start at 1 or 0?
		if source_row >= len(self.COMBO.children):
			print source_row, len(self.COMBO.children)
			return False
		itemData = self.COMBO.children[source_row].DATA

		#self.items[data] = True

		text =self.COMBO.currentText().lower()

		if not text and SHOW_ALL_IF_NOTHING_WRITTEN:
			return True
		elif text and ALLOW_MULTIPLE_VALUES:
			if text[-1] in (',',' '):
				# show complete menu when last char is space or comma - user is
				# probably about to add another word
				return True
			else:
				words = [x for x in re.split(' |,', text) if x!='']
				text = words[-1]

		#self.searchString = text

		if text=='':
			return True

		if text in itemData.name\
		   or fnmatch.fnmatch(itemData.name, '*%s*'%text):
			return True
		else:
			wildcards = '*'.join(text.split(' '))
			if fnmatch.fnmatch(itemData.name, '*%s*'%wildcards):
				return True
		#self.items[data] = False
		return False



class ComboView(QtGui.QListView):
	tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)
	hideView = QtCore.pyqtSignal()

	keyPressed = QtCore.pyqtSignal(unicode)

	__debug = register_logger(_LOGNAME+'.ComboView').debug \
        if LOGGING else lambda *x: None

##	def hide(self):
##		super(ComboView, self).hide()
##
##	def hideEvent(self, event):
##		super(ComboView, self).hideEvent(event)

	def event(self, event):
		if event.type()==QEvent.KeyPress:
			if event.key()==Qt.Key_Tab:
				self.__debug('emit tabKeyPressed')
				self.tabKeyPressed.emit(event)
				return True
			elif event.matches(QKeySequence.InsertParagraphSeparator):
				self.__debug('emit enterKeyPressed')
				self.enterKeyPressed.emit(event)
				return False
			elif event.key() == Qt.Key_Backspace:
				self.keyPressed.emit('Qt.Key_Backspace')
			else:
				text = event.text()
				if text in u'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890, æøåÆØÅ':
					self.keyPressed.emit(text)
				return False

		return QtGui.QListView.event(self, event)

	def mouseReleaseEvent(self, event):
		'''Figure out if user clicked a checkBox or the text area, based on
		mouse position.'''
		pos =  event.pos()
		#self.__debug(str(pos))
		self._clickedCheckBoxArea = pos.x() < 17
		#self.__debug('mouse clicked: x/y %i/%i' % (pos.x(),pos.y()))
		return super(ComboView, self).mouseReleaseEvent(event)

	def hideEvent(self, event):
		#self.__debug('')
		super(ComboView, self).hideEvent(event)
		self.hideView.emit()