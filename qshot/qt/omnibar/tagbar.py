#!/usr/bin/python
# -*- coding: utf-8-*-

# PROBABLY NOT IN USE

#Copyright (c) 2012 Brett Dixon

#Permission is hereby granted, free of charge, to any person obtaining a copy of
#this software and associated documentation files (the "Software"), to deal in
#the Software without restriction, including without limitation the rights to use,
#copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the
#Software, and to permit persons to whom the Software is furnished to do so,
#subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
#FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
#COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
#IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
#WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""Omnibar widget"""
from __future__ import print_function
import os
import sys
import fnmatch
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.omnibar.constants as constants
from qshot.qt.omnibar.loader import LoaderThread
from qshot.qsix import unicode

TAG_EDITOR = True

class OmnibarDelegate(QtGui.QStyledItemDelegate):
	"""QItemDelegate to display items in the listview"""
	def __init__(self, editor, root, parent=None):
		assert parent is not None
		super(OmnibarDelegate, self).__init__(parent)
		self.setObjectName('OmnibarDelegate')

		self._editor = editor
		self._root = root

	def paint(self, painter, option, index):
		"""Override of paaint.  Draws the matched filename and the full path underneath"""
		self.initStyleOption(option, index)

		painter.save()

		doc = QtGui.QTextDocument(self)
		doc.setObjectName('OmnibarDelegate-QTextDocument')
		doc.setDefaultStyleSheet(constants.STYLE)
		srcindex = index.model().mapToSource(index)
		editortext = self._editor.text().split(',')[-1]
		resulttext = srcindex.data(constants.FILTER_ROLE)
		if not isinstance(option, QtGui.QStyleOptionViewItemV4):
			option = QtGui.QStyleOptionViewItemV4(option)
			option.text = index.data()

		idx = unicode(option.text).lower().find(editortext.lower())
		if idx == -1:#ok
			text = option.text
		else:
			text = '%s<span>%s</span>%s' % (
				option.text[:idx],
				option.text[idx:idx + len(editortext)],
				option.text[idx + len(editortext):]
			)

		filepath = index.data(constants.LONG_NAME_ROLE)
		if editortext and index.data()[0] == '#':
			html = '<body>h3<h3>%s</h3>%s</body>' % (text, filepath)
		else:
			filepath = Path(filepath)
			idx = filepath.name.find(editortext.lower())

			filename = '%s<span>%s</span>%s' % (
				filepath.name[:idx],
				filepath.name[idx:idx + len(editortext)],
				filepath.name[idx + len(editortext):]
			)
			#filepath = filepath.parent / filename
			html = '<body><b><font size=+1>%s</font></b><br><font color=grey>%s</font></body>' % (text, filepath)
		doc.setHtml(html)

		option.text = ''
		QtGui.QApplication.style().drawControl(QtGui.QStyle.CE_ItemViewItem, option, painter)

		painter.translate(option.rect.left(), option.rect.top())
		clip = QtCore.QRectF(0, 0, option.rect.width(), option.rect.height())
		doc.drawContents(painter, clip)

		painter.restore()


	def sizeHint(self, option, index):
		"""Returns a QSize to get an appropraite height"""
		return QtCore.QSize(20, 40)


class OmniCompleter(QtGui.QCompleter):
	def __init__(self, proxy, parent=None):
		assert parent is not None
		super(OmniCompleter, self).__init__(parent)
		self._proxy = proxy
		self.setObjectName('OmniCompleter')

	def splitPath(self, path):
		self._proxy.setFilterFixedString(path.split(',')[-1].strip().lower())
		return []

	def complete(self, *x):
		print('OmniCompleter.complete', x)
		super(OmniCompleter, self).complete(*x)


from qshot import Path
#class Omnibar(QtGui.QLineEdit):
class Omnibar(QtGui.QLineEdit):
	somethingSelected = QtCore.pyqtSignal(object)
	def __init__(self, loader, custom=None, parent=None,
	             showSearchButton=True):
		#assert parent is not None
		super(Omnibar, self).__init__(parent)
		self.setObjectName('OmniBar')

		## -- locals
		custom = custom or []
		width = 100
		height = 25
		#self.setPlaceholderText('Search Projects...')

		if showSearchButton:
			self._movie = QtGui.QMovie(str(Path(__file__).parent / 'spinner.gif'))
			self._movie.setObjectName('OmniBar-movie')
			import qshot.icons2 as qicons2
			self.button = QtGui.QToolButton(self)
			self.button.setIcon(qicons2.actions.search.getQIcon())
			self.button.setStyleSheet('border: 3px; padding: 3px;')
			self.button.setCursor(QtCore.Qt.ArrowCursor)
			self.button.setObjectName('OmniBar-button')

			self._label = QtGui.QLabel(self)
			self._label.setMovie(self._movie)
			self._label.move(width - 18, 2)
			self._label_hidden = False
			self._label.setObjectName('OmniBar-label')
		else:
			self._label = False

		self._setupCompleter(loader)

		## -- Setup UI
		#self.setMaximumSize(QtCore.QSize(width, height))
		#self.setMinimumSize(QtCore.QSize(width, height))
		self.setPlaceholderText('Search...')
		self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
		self.setStyleSheet(constants.MAIN_STYLE)
		self.setEnabled(False)
		self.setPlaceholderText('Gathering files...')
		#self.installEventFilter(OmnibarEventFilter(self))

##		for cmd in custom:
##			item = QtGui.QStandardItem('#%s' % cmd[0])
##			item.setData('#%s' % cmd[0].lower(), constants.FILTER_ROLE)
##			item.setData(cmd[1], constants.LONG_NAME_ROLE)
##			item.setData(cmd[2], constants.COMMAND_ROLE)
##			self._model.appendRow(item)

		## -- Start threads
		if self._label:
			self._movie.start()
		self._loader.start(secretArgument=939202)

	def _setupCompleter(self, loader):
		self._loader = loader

		view = QtGui.QListView(self)
		view.setObjectName('OmniBar-view')
		self._view = view
		self._model = QtGui.QStandardItemModel(self)
		self._proxy = QtGui.QSortFilterProxyModel(self)
		self._proxy.setFilterRole(constants.FILTER_ROLE)

		self._completer = OmniCompleter(self._proxy, self)
		self._loader.setModel(self._model)
		self.setCompleter(self._completer)

		self._completer.setModel(self._proxy)
		self._completer.setPopup(view)
		self._completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)


	"""


		self._completer = OmniCompleter(self._proxy, self)
		self._loader.setModel(self._model)

		## -- Setup members
		self._label.setMovie(self._movie)
		self._label.move(width - 18, 2)
		self._label_hidden = False

		self._completer.setModel(self._proxy)
		self._completer.setPopup(view)
		self._completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
		self._completer.setWidget(self)

##		#self._completer.activated.disconnect(self._insertCompletion)
##		def _insertCompletion(text):
##			QtGui.QApplication.pro2cessEvents()
##			self.setText(self.text()+'--'+text)
##			QtGui.QApplication.pro2cessEvents()
##			#print '_insertCompletion', x
##		self._completer.activated.connect(_insertCompletion)
##	def setCompleter(self, completer):
##		if self.completer:
##			self.disconnect(self.completer, 0, self, 0)
##
##		completer.setWidget(self)
##		completer.setCompletionMode(QtGui.QCompleter.PopupCompletion)
##		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
##		self.completer = completer
		self.connect(self._completer,
				     QtCore.SIGNAL("activated(const QString&)"), self.insertCompletion)




	def insertCompletion(self, completion):
		print 'insertCompletion', completion
		tc = self.textCursor()
		extra = (len(completion) - len(self.completer.completionPrefix()))
		tc.movePosition(QtGui.QTextCursor.Left)
		tc.movePosition(QtGui.QTextCursor.EndOfWord)
##		for i in (1,2,3,4,5,6,7):
##			tc.movePosition(QtGui.QTextCursor.StartOfWord)
##			tc.deleteChar()
		tc.insertText(completion[len(self.completer.completionPrefix()):])#.right(extra)
		self.setTextCursor(tc)
	"""
	def showEvent(self, event):
		self.setText('')
		return super(Omnibar, self).showEvent(event)

##	def setText(self, text):
##		super(Omnibar, self).setText(text)
##		print 'setText', text
##
##	def complete(self, *x):
##		print 'Omnibar.complete', x
##		super(Omnibar, self).complete(*x)

	def doit(self, index):
		"""Handles executing the proper function based on item selection"""
		print('doit', index, index.data())
		QtGui.QApplication.processEvents()
		self.somethingSelected.emit(index.data(constants.DATA_ROLE))
		#self.close()
##        command = index.data(constants.COMMAND_ROLE)
##        if hasattr(command, '__call__'):
##            if index.data()[0] == '#':
##                command()
##            else:
##                command(index.data(constants.LONG_NAME_ROLE))
##        else:
##            exec(str(command), globals())

##	def keyReleaseEvent(self, e):
##		"""Closes if the user hits escape"""
##		if e.key() == QtCore.Qt.Key_Escape:
##			self.close()

	def resizeEvent(self, e):
		super(Omnibar, self).resizeEvent(e)
		if not self._label_hidden:
			try:
				self._label.move(self.width() - 18, 2)
			except:
				pass

	def endGather(self):
		"""Ends the gathering phase and sets up the UI for the user"""
		print('endGather')
		self._proxy.setSourceModel(self._model)
		self._label.deleteLater()
		self.setEnabled(True)
		self.setPlaceholderText('')
		self.setFocus()
		self._label.hide()
		self._label_hidden = True


class OmnibarEventFilter(QtCore.QObject):
	"""A Simple event filter to close the window when focus is lost"""
	def eventFilter(self, obj, event):
		if event.type() == QtCore.QEvent.FocusOut:
			obj.close()
			return True
		else:
			return QtCore.QObject.eventFilter(self, obj, event)


class DataLoader(LoaderThread):
	"""Thread to populate the initial file list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def isWord(self, word):
		if len(word)>2:
			return all([x in list('abcdefghijklmnopqrstuvwxyz123456789') \
			            for x in word])

	def run(self):
##		#tm = time.time()
##		records = _sq_exe('SELECT subject, content FROM Note')
##		words = []
##		for rec in records:
##			if rec['subject']:
##				words.extend(rec['subject'].split(' '))
##			if rec['content']:
##				words.extend(rec['content'].split(' '))
##		words = sorted(set([x for x in words if self.isWord(x)]))
##
##		for word in words:
##			subject = word
##			item = QtGui.QStandardItem(subject)
##			content = 'xxx'
##			item.setData(word.lower(), constants.FILTER_ROLE)
##			item.setData(word,
##						 constants.LONG_NAME_ROLE)
##			self._model.appendRow(item)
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
		for word in ITEMS:
			item = QtGui.QStandardItem(word)
			item.setData(word.lower(), constants.FILTER_ROLE)
			item.setData(word,
						 constants.LONG_NAME_ROLE)
			self._model.appendRow(item)

		#print 'got %i in %s' % (len(assets), time.time()-tm)


if __name__=='__main__':
	loader = DataLoader()
	qapp = QtGui.QApplication(sys.argv)
	omnibar = Omnibar(loader)

	omnibar.setMaximumSize(QtCore.QSize(300,20))
	omnibar.setMinimumSize(QtCore.QSize(300,20))
	omnibar._view.setMinimumWidth(250)
	omnibar._view.setMaximumHeight(600)
	omnibar.move(1200,500)
	omnibar.show()

	sys.exit(qapp.exec_())