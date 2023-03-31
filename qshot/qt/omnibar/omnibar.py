#!/usr/bin/python
# -*- coding: utf-8-*-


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
import os
import sys
import fnmatch
from qshot.qt import QtGui, QtCore, Qt, QApplicationContext
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit
import qshot.qt.widgets.lineEdit2
import qshot.qt.omnibar.constants as constants
import qshot.icons2 as qicons2
from qshot import Path
from qshot.lib.qdebug.testdata import ANIMALS
from qshot.qsix import unicode
from qshot.qsix import basestring


class OmnibarDelegate(QtGui.QStyledItemDelegate):
	"""QItemDelegate to display items in the listview"""
	def __init__(self, parent, editor=None, root=None):
		super(OmnibarDelegate, self).__init__(parent)

		self._editor = editor
		self._root = root

	def paint(self, painter, option, index):
		"""Draws the matched filename and the full path underneath"""
		self.initStyleOption(option, index)

		painter.save()

		doc = QtGui.QTextDocument(self)
		doc.setObjectName('OmnibarDelegate-QTextDocument')
		doc.setDefaultStyleSheet(constants.STYLE)
		srcindex = index.model().mapToSource(index)
		editortext = self._editor.text()
		resulttext = srcindex.data(constants.FILTER_ROLE)

		# QStyleOptionViewItemV4 is deprecated. Not sure what this does - let's
		# see how it goes if we just disable it
		# https://github.com/mottosso/Qt.py/issues/256
		if not qshot.qt._QT5:
			if not isinstance(option, QtGui.QStyleOptionViewItemV4):
				qshot.RAISE_HELL('QStyleOptionViewItemV4')
				option = QtGui.QStyleOptionViewItemV4(option)
				option.text = index.data()

		idx = unicode(option.text).lower().find(editortext.lower())
		if idx == -1:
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
	"""http://doc.qt.io/archives/qt-4.8/qcompleter.html"""
	def __init__(self, proxy, parent=None):
		assert parent is not None
		super(OmniCompleter, self).__init__(parent)
		self._proxyModel = proxy
		self.setObjectName('OmniCompleter')

	def splitPath(self, path):
		"""
		Splits the given path into strings that are used to match at each level
		in the model().

		The default implementation of splitPath() splits a file system path based
		on QDir::separator() when the sourceModel() is a QFileSystemModel.

		When used with list models, the first item in the returned list is used
		for matching.
		"""
		self._proxyModel._text = path
		self._proxyModel.setFilterFixedString(path)
		return []

##class CompleterView(QtGui.QListView):
##	def showEvent(self, event):
##		print 'Showing completer view'
##		self.clearFocus()
##		self.clearSelection()
##		self.scrollToTop()
##		super(CompleterView, self).showEvent(event)


class ProxyModel(QtGui.QSortFilterProxyModel):
	"""http://doc.qt.io/archives/qt-4.8/QSortFilterProxyModel.html"""
	#_searchStrings = {}
	def __init__(self, parent, filterCallable=None):
		super(ProxyModel, self).__init__(parent)
		self._text = ''
		self._filterCallable = filterCallable
		#self.setDynamicSortFilter(True) # force re-evaluate

	def filterAcceptsRow(self, sourceRow, sourceParent):
		"""
		Returns True if the item in the row indicated by the given source_row and
		source_parent should be included in the model; otherwise returns False.

		The default implementation returns true if the value held by the relevant
		item matches the filter string, wildcard string or regular expression.
		"""
		index = self.sourceModel().index(sourceRow, 0, sourceParent)
		itemText = index.data(constants.FILTER_ROLE)
		lineEditText = self._text.lower()

		self.DELEGATE_HACK._TYPED_TEXT = lineEditText
		if self._filterCallable:
			return self._filterCallable(lineEditText, itemText)
		return lineEditText in itemText.lower()


class Omnibar(qshot.qt.widgets.lineEdit.ClearableLineEdit):
	somethingSelected = QtCore.pyqtSignal(object)
	"""Emits complete data upon completion, not just text"""

	funkyTextCompleted = QtCore.Signal(unicode)
	"""Emits text upon completion, not complete data"""

	funkyTextEditDone = QtCore.Signal(unicode)
	"""Emitted when widget looses focus or user hits Enter. *Not* emitted on text completion**"""

	_placeHolderText = 'Loading...'
	_viewMaximumWidth = 250
	_viewMaximumHeight = 350
	_sourceModelClass = QtGui.QStandardItemModel
	_proxyModelClass = ProxyModel
	_proxyFilterRole = constants.FILTER_ROLE
	_completerClass = OmniCompleter
	_viewClass = QtGui.QListView
	_delegateClass = OmnibarDelegate
	_selectTextOnFocus = False # Avoid annoying glitch: text gets selected when popup is hidden

	#_log = loggers.getLogger(__name__+'.EntityBar')

	def __init__(self, parent, loader=None, showSpinner=False,
	             showSearchIcon=False, autoClose=False,
	             objectName='', dataType='', filterCallable=None, **classes):
		super(Omnibar, self).__init__(parent)
		if classes:
			for k, v in classes.items():
				if not k.startswith('_') and v is not None:
					k = '_' + k
				setattr(self, k, v)
		self._objectName = objectName or 'OmniBar'
		self.setObjectName(self._objectName)
		self._autoClose = autoClose
		self._showSpinner = showSpinner
		self._label_hidden = True
		self._dataType = dataType
		self._currentSelection = None
		self._filterCallable = filterCallable

		if showSpinner:
			self._buildSpinner()
		# searchIconButton
		if showSearchIcon:
			self.button = QtGui.QToolButton(self)
			self.button.setObjectName(self._objectName+'/searchButton')
			self.button.setIcon(qicons2.actions.search.getQIcon())
			self.button.setStyleSheet('border: 3px; padding: 3px;')
			self.button.setCursor(QtCore.Qt.ArrowCursor)

		if loader is not None:
			self.setupCompletion(loader)
		self.textChanged.connect(self.onTextChanged)

		self.setPlaceholderText('Search...')
		self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
		#self.setStyleSheet(constants.MAIN_STYLE)
		self.setHighlightCss(False)
		#self.setEnabled(False)
		if self._placeHolderText:
			self.setPlaceholderText(self._placeHolderText)
##		self.installEventF	ilter(OmnibarEventFilter(self))

	def currentSelection(self):
		return self._currentSelection

	def hideSearchIcon(self):
		self._label.hide()
		self._label_hidden = True

	def setupCompletion(self, loader):
		self._loader = loader
		# fuck
		##if self._view is not None:
		##	delegate.deleteLater()
		##	self._view.deleteLater()
		##	completer.deleteLater()
		##	sourceModel.deleteLater()
		##	proxyModel.deleteLater()

		view = self._viewClass(self)
		view.setFocusPolicy(Qt.NoFocus)
		view.setObjectName(self._objectName+'/view')

		if self._viewMaximumWidth:
			view.setMinimumWidth(self._viewMaximumWidth)
		if self._viewMaximumHeight:
			view.setMaximumHeight(self._viewMaximumHeight)

		sourceModel = self._sourceModelClass(self)
		try:
			proxyModel = self._proxyModelClass(self, filterCallable=self._filterCallable)
		except:
			proxyModel = self._proxyModelClass(self)
		sourceModel.setObjectName(self._objectName+'/sourceModel')
		proxyModel.setObjectName(self._objectName+'/proxyModel')

		if self._proxyFilterRole:
			proxyModel.setFilterRole(self._proxyFilterRole)

		completer = self._completerClass(proxyModel, self)
		proxyModel.setObjectName(self._objectName+'/completer')
		self._loader.setModel(sourceModel)
		self.setCompleter(completer)

		completer.setModel(proxyModel)
		completer.setPopup(view)
		completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)

		view.setModel(proxyModel)
		delegate = self._delegateClass(self, self, len(self._loader))
		delegate.setObjectName(self._objectName+'/delegate')
		view.setItemDelegate(delegate)
		proxyModel.DELEGATE_HACK = delegate # lazy bastard

		# -- Events
		completer.activated[QtCore.QModelIndex].connect(
		    lambda x: self.completionSelected(x))
		self._loader.finished.connect(lambda: self.endGather())

##		if self._label:
##			self._movie.start()

		if qshot.database_config().sqlite:
			#  SQLite objects created in a thread can only be used in that same thread
			self._loader.run()
		else:
			self._loader.start()

		self._view, self._completer = view, completer
		self._sourceModel, self._proxyModel = sourceModel, proxyModel

	def _resetSourceModel(self):
		"""
		Seems the sourceModel must be cleared and have all items added
		over again after each completion (or each time splitPath  has been called).
		Otherwise, the previous view selection will remain active and we get all
		sorts of annoying behavior.

		https://stackoverflow.com/questions/5129211/qcompleter-custom-completion-rules/28215036
		"""
		self._sourceModel.clear()
		self._loader.run() # Fetches data every time - stupid, don't care

	def completionSelected(self, index):
		"""Handles executing the proper function based on item selection"""
		# Omnibar.somethingSelected() is specific to the OmniBar widget and
		# usually emits the complete data.
		#
		# Aditionally, we emit textEditDone, which belongs to ClearableLineEdit.
		# That is to get the same behavour when OmniBar sets the lineEdit's value
		# as when the user does so. We should clean this up
		#
		# At the point this method is called, the lineEdit has not been updated
		# yet, so that any classes that grabs the value from the lineEdit will
		# actually get the *old* none-completed text. So we'll just set the text
		# on the lineEdit here right away
		if isinstance(index, basestring):
			# bug 37839 - _completer.activated passes string, not data
			qshot.RAISE_HELL('_DATA_HACK')
			data = self._loader._DATA_HACK
			entry = dict((x['name'], x) for x in data).get(index)
			if not entry:
				entry = dict((x['code'], x) for x in data).get(index)

				qth.setValue2(self, entry)
			# Emit text
			self.somethingSelected.emit(entry)
			self.funkyTextEditDone.emit(entry)
			self._currentSelection = entry
		else:
			entry = index.data(constants.DATA_ROLE)
			qth.setValue2(self, entry['code']) # Set lineEdit text
			self.somethingSelected.emit(entry) # Emit data
			self.funkyTextEditDone.emit(entry['code']) # Emit text
			self._currentSelection = entry
		if self._autoClose:
			self.close()

		self._resetSourceModel()

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		if self._autoClose and e.key() == QtCore.Qt.Key_Escape:
			self.close()

	def resizeEvent(self, e):
		super(Omnibar, self).resizeEvent(e)
		if not self._label_hidden:
			try:
				self._label.move(self.width() - 18, 2)
			except:
				pass

	def endGather(self):
		"""Ends the gathering phase and sets up the UI for the user"""
		self._proxyModel.setSourceModel(self._sourceModel)
		if self._dataType:
			self.setPlaceholderText(self._dataType.capitalize()+'s...')
		else:
			self.setPlaceholderText('Search...')

		if not self._label_hidden:
			self._label.deleteLater()
			self.setEnabled(True)
			self.setPlaceholderText('')
			self.setFocus()
			self._label.hide()
			self._label_hidden = True

	def _buildSpinner(self):
		self._movie = QtGui.QMovie(self)
		self._movie.setFileName(str(Path(__file__).parent / 'spinner.gif'))
		self._movie.setObjectName(self._objectName+'/spinner-QMovie')

		self._label = QtGui.QLabel(self)
		self._label.setObjectName(self._objectName+'/spinnerLabel')
		#self._label.setMovie(self._movie)
		self._label.move(self.width() - 18, 2)
		self._label_hidden = False
		self._label.hide()

	def onTextChanged(self, text):
		pass

	def setHighlightCss(self, state):
		tx, bg, br = '240', '55', '100'
		if state:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(68, 121, 186); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg))

		else:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(BR,BR,BR); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg).replace('BR',br))

	def setFocus(self, selectContents=None):
		QtGui.QLineEdit.setFocus(self)
		if selectContents:
			self.selectAll()

	def focusInEvent(self, event):
		# LineEdit auto selects text on focus, but that interferes with
		# typing text past  the point where the OmniBar popup is hidden
		QtGui.QLineEdit.focusInEvent(self, event)
		##eventFilter - if event.type() == QtCore.QEvent.FocusOut:



def _demo(exit=True):
	from functools import partial
	import qshot.qt.omnibar.loader as loader
	class DemoLoader(loader.LoaderThread):
		def run(self):
			for i, animal in enumerate(ANIMALS[:12]):
				itemData = {'code': animal,
				            'id': i,
				            'whatever': 'xxx'}
				item = QtGui.QStandardItem(animal)
				item.setData(animal, constants.FILTER_ROLE)
				item.setData(itemData, constants.DATA_ROLE)
				self._model.appendRow(item)
			self.finished.emit()

	with QApplicationContext(exit):
		mainWidget = QtGui.QWidget()
		layout = QtGui.QVBoxLayout(mainWidget)
		mainWidget.setLayout(layout)

		loader = DemoLoader(None)
		omnibar = Omnibar(None, loader, showSearchIcon=False)
		#def somethingSelected(x):
		#	print('somethingSelected: %s' % x)
		#omnibar.somethingSelected.connect(somethingSelected)

		omnibar.setMaximumSize(QtCore.QSize(200,20))
		omnibar.setMinimumSize(QtCore.QSize(200,20))
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(250)
		layout.addWidget(omnibar)

		#somethingSelected = QtCore.pyqtSignal(object)
		#"""Emits complete data upon completion, not just text"""
		#
		#funkyTextCompleted = QtCore.Signal(unicode)
		#"""Emits text upon completion, not complete data"""
		#
		#funkyTextEditDone = QtCore.Signal(unicode)
		#"""Emitted when widget looses focus or user hits Enter. *Not* emitted on text completion**"""

##		labels = {}
##		for name, doc in [('somethingSelected',   'Emits complete data upon completion, not just text'),
##		                  ('funkyTextCompleted',  'Emits text upon completion, not complete data'),
##		                  ('funkyTextEditDone',   'Emitted when widget looses focus or user hits Enter. *Not* emitted on text completion'),
##		                  ('funkyTextEdited',     'Bugga burger'),
##		                  ('textEditedDelayed',   'Bugga burger'),
##		                  ('textEditedUndelayed', 'Bugga burger'),
##		                  ('textEditDone',        'Bugga burger')]:
##			label = QtGui.QLabel(name, mainWidget)
##			label.setToolTip(doc)
##
##			labelText = '%s:%s' % (name, '\n' if name=='somethingSelected' else ' ')
##			signal = getattr(omnibar, name)
##			signal.connect(lambda t, l=labelText: label.setText(l + unicode(t)))
##			layout.addWidget(label)

		mainWidget.show()
		return mainWidget

if __name__=='__main__':
	_demo()