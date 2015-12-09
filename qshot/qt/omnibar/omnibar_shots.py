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
from qshot.qt import QtGui,QtCore,Qt
import os
import sys
import fnmatch
import qshot.qt.omnibar.constants as constants
import qshot.qt.omnibar.loader as loader

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname('ShotGroup')

class OmnibarDelegate(QtGui.QStyledItemDelegate):
	"""QItemDelegate to display items in the listview"""
	pixmaps = {}
	def __init__(self, editor, root, parent=None):
		super(OmnibarDelegate, self).__init__(parent)

		self._editor = editor
		self._root = root

	def paint(self, painter, option, index):
		"""Override of paaint.  Draws the matched filename and the full path underneath"""
		self.initStyleOption(option, index)

		painter.save()

		doc = QtGui.QTextDocument()
		doc.setDefaultStyleSheet(constants.STYLE)

		srcindex = index.model().mapToSource(index)
		data = srcindex.data(constants.LONG_NAME_ROLE)
		editortext = self._editor.text()
		resulttext = srcindex.data(constants.FILTER_ROLE)

		# todo: what if no thumbnail
		if data.get('thumbnail'):
			url = data['url'] = 'file:///'+data['thumbnail']
			if url not in self.pixmaps:
				self.pixmaps[url] = QtGui.QPixmap(data['thumbnail'])
			doc.addResource(QtGui.QTextDocument.ImageResource,
			                QtCore.QUrl(url), self.pixmaps[url])
		else:
			data['url'] = ''

##		if not isinstance(option, QtGui.QStyleOptionViewItemV4):
##			option = QtGui.QStyleOptionViewItemV4(option)
##			option.text = index.data()

		html = u"""
		    <table><tr>
		        <td> <img src="{url}" width=64 height=36>
		        <td><b>{code}</b> - {cut_duration} f<br>
		        {title}</td></tr></table>""".format(**data)

##		idx = unicode(option.text).lower().find(editortext.lower())
##		if idx == -1:
##			text = option.text
##		else:
##			text = '%s<span>%s</span>%s' % (
##				option.text[:idx],
##				option.text[idx:idx + len(editortext)],
##				option.text[idx + len(editortext):]
##			)
##
####		filepath = index.data(constants.LONG_NAME_ROLE)
####		if editortext and index.data()[0] == '#':
####			html = '<body>h3<h3>%s</h3>%s</body>' % (text, filepath)
####		else:
####			filepath = Path(filepath)
####			idx = filepath.name.find(editortext.lower())
####
####			filename = '%s<span>%s</span>%s' % (
####				filepath.name[:idx],
####				filepath.name[idx:idx + len(editortext)],
####				filepath.name[idx + len(editortext):]
####			)
####			#filepath = filepath.parent / filename
##			html = '<body><b><font size=+1>%s</font></b><br><font color=grey>%s</font></body>' % (text, filepath)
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
		super(OmniCompleter, self).__init__(parent)

		self._proxy = proxy

	def splitPath(self, path):
		self._proxy.setFilterFixedString(str(path).lower())

		return []

from qshot import Path

class ShotOmnibar(QtGui.QLineEdit):
	somethingSelected = QtCore.pyqtSignal(object)
	__debug = register_logger(_LOGNAME+'.ShotOmnibar').debug
	__debug2 = lambda *x: x

	def __init__(self, parent=None, loader=None, custom=None,
	             showSearchButton=True, autoClose=False):
		super(ShotOmnibar, self).__init__(parent)
		self.__debug('init')

		self._autoClose = autoClose
		## -- locals
		custom = custom or []
		width = 100
		height = 25
		#self.setPlaceholderText('Search Projects...')

		if showSearchButton:
			self._movie = QtGui.QMovie(str(Path(__file__).parent / 'spinner.gif'))
			import qshot.icons2 as qicons2
			self.button = QtGui.QToolButton(self)
			self.button.setIcon(qicons2.actions.search.getQIcon())
			self.button.setStyleSheet('border: 3px; padding: 3px;')
			self.button.setCursor(QtCore.Qt.ArrowCursor)

			self._label = QtGui.QLabel(self)
			self._label.setMovie(self._movie)
			self._label.move(width - 18, 2)
			self._label_hidden = False
		else:
			self._label = None
			self._label_hidden = True

		if loader is not None:
			self.setupCompletion(loader)

		## -- Setup UI
		#self.setMaximumSize(QtCore.QSize(width, height))
		#self.setMinimumSize(QtCore.QSize(width, height))
		#self.setPlaceholderText('Search...')
		self.setWindowFlags(QtCore.Qt.FramelessWindowHint)
		self.setStyleSheet("""
		           QLineEdit { background: #313437;
		                       color: #d2d2d2;
		                       border: none; font-family: Verdana;
		                       font-size: 11px;
		                       padding: 2px;
		                       padding-left: 25px;
		                       }
	   """)
		self.setEnabled(False)
		#self.setPlaceholderText('Gathering files...')
		#self.installEventFilter(OmnibarEventFilter(self))

##		for cmd in custom:
##			item = QtGui.QStandardItem('#%s' % cmd[0])
##			item.setData('#%s' % cmd[0].lower(), constants.FILTER_ROLE)
##			item.setData(cmd[1], constants.LONG_NAME_ROLE)
##			item.setData(cmd[2], constants.COMMAND_ROLE)
##			self._model.appendRow(item)


	def hideSearchIcon(self):
		self.__debug2('')
		self._label.hide()
		self._label_hidden = True

	def setupCompletion(self, loader):
		self.__debug2('')
		self._loader = loader

		view = QtGui.QListView(self)
		self._view = view
		self._view.setMinimumWidth(250)
		self._view.setMaximumHeight(250)

		self._model = QtGui.QStandardItemModel(self)
		self._proxy = QtGui.QSortFilterProxyModel(self)
		self._proxy.setFilterRole(constants.FILTER_ROLE)

		self._completer = OmniCompleter(self._proxy, self)
		self._loader.setModel(self._model)
		self.setCompleter(self._completer)

		self._completer.setModel(self._proxy)
		self._completer.setPopup(view)
		self._completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)

		view.setModel(self._proxy)
		view.setItemDelegate(OmnibarDelegate(self, len(self._loader)))

		## -- Events
##		self.connect(self._completer, QtCore.SIGNAL('activated(const QModelIndex&)'), self.doit)
		self._completer.activated.connect(lambda x: self.doit(x))
		self._loader.finished.connect(self.endGather)

		if self._label:
			self._movie.start()
		self._loader.start()

	def showEvent(self, event):
		self.__debug2('')
		self.setText('')
		return super(ShotOmnibar, self).showEvent(event)

	def doit(self, index):
		"""Handles executing the proper function based on item selection"""
		self.__debug('')
		self.somethingSelected.emit(index.data(constants.LONG_NAME_ROLE))
		if self._autoClose:
			self.close()
##        command = index.data(constants.COMMAND_ROLE)
##        if hasattr(command, '__call__'):
##            if index.data()[0] == '#':
##                command()
##            else:
##                command(index.data(constants.LONG_NAME_ROLE))
##        else:
##            exec(str(command), globals())

	def keyReleaseEvent(self, e):
		"""Closes if the user hits escape"""
		self.__debug('')
		if self._autoClose and e.key() == QtCore.Qt.Key_Escape:
			self.close()

	def resizeEvent(self, e):
		self.__debug2('')
		super(ShotOmnibar, self).resizeEvent(e)
		if not self._label_hidden:
			try:
				self._label.move(self.width() - 18, 2)
			except:
				pass

	def endGather(self):
		"""Ends the gathering phase and sets up the UI for the user"""
		self.__debug('')
		self._proxy.setSourceModel(self._model)
		if self._label:
			self._label.deleteLater()
		self.setEnabled(True)
		#self.setPlaceholderText('')
		self.setFocus()
		if self._label:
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


from qshot 	import Path
import datetime
class DataLoader(loader.LoaderThread):
	"""Thread to populate the initial file list"""

	__debug = register_logger(_LOGNAME+'.DataLoader').debug

	def __init__(self, root='', mask=None, func=None, parent=None,
	             additional_columns=None, projectname=''):
		super(DataLoader, self).__init__(func, parent)
		self.__debug('init 1')

		self._root = root
		self._projectname = projectname
		self._mask = mask
		self._additional_columns = additional_columns or []

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		self.__debug('')
		from qshot.sql.helpers import execute
		if self._additional_columns:
			shots = execute(("SELECT id, code, %s, cut_duration, title, _thumbnail "
				             "FROM Shot WHERE projectname='%s' and retired=0 "
				             "ORDER BY code") % (self._projectname,
			                                     ', '.join(self._additional_columns)),
			                scoped_session=True)
		else:
			shots = execute(("SELECT id, code, cut_duration, title, _thumbnail "
		                     "FROM Shot WHERE projectname='%s' and retired=0 "
		                     "ORDER BY code")  % self._projectname,
		                    scoped_session=True)

		for s in shots:
			s['entity_type'] = 'Shot'
			thumbnail = ''
			if s['_thumbnail']:
				try:
					s['thumbnail'] = eval(s['_thumbnail'])['thumbnail_path'] % 128
				except:
					s['thumbnail'] = 'error'

##			shortname = s['code'].replace('q00','q').replace('q0','q')\
##			    .replace('s00','s').replace('s0','s').replace('.0','').replace('_','')
			item = QtGui.QStandardItem(s['code'])
			#item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData(s['code'], constants.FILTER_ROLE)
			item.setData(s, constants.LONG_NAME_ROLE)

			self._model.appendRow(item)
		#print 'got %i in %s' % (len(assets), time.time()-tm)


#def setupCompleter(widget):

def main(standalone=True):
	if standalone:
		app = QtGui.QApplication(sys.argv)

	loader = DataLoader()
	omnibar = ShotOmnibar(None, loader)

	omnibar.setMaximumSize(QtCore.QSize(200,20))
	omnibar.setMinimumSize(QtCore.QSize(200,20))
	omnibar._view.setMinimumWidth(250)
	omnibar._view.setMaximumHeight(250)

	omnibar.show()

	if standalone:
		app.exec_()
	else:
		return omnibar


##if __name__ == '__main__':
##	main()
if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	loader1 = DataLoader()
##	omnibar1 = ShotOmnibar(None, loader1, autoClose=False)
	omnibar1 = ShotOmnibar(None, None, autoClose=False)
	omnibar1.setupCompletion(loader1)

##	loader2 = DataLoader()
##	omnibar2 = ShotOmnibar(None, loader2, autoClose=False)

	layout.addWidget(omnibar1)
##	layout.addWidget(omnibar2)
	layout.addWidget(QtGui.QPushButton('hshshs'))
	mainWidget.show()

	app.exec_()
