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
import os, sys, datetime
from fnmatch import fnmatch
from qshot 	import Path
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.omnibar.constants as constants
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader

from qshot.api.shot import shot_searchstring

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname('ShotGroup')

class EntityDelegate(omnibar.OmnibarDelegate):
	pixmaps = {}
	def paint(self, painter, option, index):
		self.initStyleOption(option, index)

		painter.save()

		doc = QtGui.QTextDocument()
		doc.setDefaultStyleSheet(constants.STYLE)

		srcindex = index.model().mapToSource(index)
		data = srcindex.data(constants.LONG_NAME_ROLE)

		# todo: what if no thumbnail
		if 'thumbnail' not in data:
			try:
				data['thumbnail'] = eval(data['_thumbnail'])['thumbnail_path'] % 128
			except:
				data['thumbnail'] = ''

		url = data['url'] = 'file:///'+data['thumbnail']
		if url not in self.pixmaps:
			self.pixmaps[url] = QtGui.QPixmap(data['thumbnail'])
		doc.addResource(QtGui.QTextDocument.ImageResource,
	                    QtCore.QUrl(url), self.pixmaps[url])

		html = u"""
			<table><tr>
			<td> <img src="{url}" width=64 height=36>
			<td><b>{code}</b> - {cut_duration} f<br>
			{title}</td></tr></table>""".format(**data)
		doc.setHtml(html)

		option.text = ''
		QtGui.QApplication.style().drawControl(QtGui.QStyle.CE_ItemViewItem, option, painter)

		painter.translate(option.rect.left(), option.rect.top())
		clip = QtCore.QRectF(0, 0, option.rect.width(), option.rect.height())
		doc.drawContents(painter, clip)

		painter.restore()



class ProxyModel(QtGui.QSortFilterProxyModel):
	_searchStrings = {}
	def __init__(self, parent):
		super(ProxyModel, self).__init__(parent)
		self._path = ''
		#self.setDynamicSortFilter(True) # force re-evaluate

	def filterAcceptsRow(self, sourceRow, sourceParent):
		if not self._path:
			return True
		if self._path=='**':
			return True
		if self._path not in self._searchStrings:
			try:
				self._searchStrings[self._path] = shot_searchstring(self._path)
			except:
				return False
		index0 = self.sourceModel().index(sourceRow, 0, sourceParent)
		text = self.sourceModel().data(index0).lower()
		return fnmatch(text, self._searchStrings[self._path])


class ShotCompleter(QtGui.QCompleter):
	def setModel(self, model):
		self._sourceModel = model
		super(ShotCompleter, self).setModel(model)

		def setWords(self, words):
			self._words = words

	def splitPath(self, path):
		self._proxyModel = ProxyModel(self)
		self._proxyModel._path = path
		self.parent()._view.setModel(self._proxyModel)
		self._proxyModel.setSourceModel(self._sourceModel)
		return ""


class ShotOmnibar(omnibar.Omnibar):
	somethingSelected = QtCore.pyqtSignal(object)
	__debug = register_logger(_LOGNAME+'.ShotOmnibar').debug
	__debug2 = lambda *x: x

	_placeHolderText = 'Loading Shots...'
	_viewMaximumWidth = 250
	_viewMaximumHeight = 350
	_sourceModelClass = QtGui.QStandardItemModel
	_proxyModelClass = ProxyModel
	_proxyFilterRole = None
	_completerClass = ShotCompleter
	_delegateClass = EntityDelegate

	def doit(self, index):
		"""Handles executing the proper function based on item selection"""
		self.__debug('')
		self.somethingSelected.emit(index.data(constants.LONG_NAME_ROLE))
		self.close()


class DataLoader(loader.LoaderThread):
	dataLoaded = QtCore.Signal(list)

	__debug = register_logger(_LOGNAME+'.DataLoader').debug

	def __init__(self, root='', mask=None, func=None, parent=None,
	             additional_columns=None, projectname=''):
		super(DataLoader, self).__init__(func, parent)
		self.__debug('init 1')

		self._root = root
		self._projectname = projectname
		self._mask = mask
		self._additional_columns = additional_columns or []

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
			thumbnail = 123
##			if s['_thumbnail']:
##				try:
##					s['thumbnail'] = eval(s['_thumbnail'])['thumbnail_path'] % 128
##				except:
##					s['thumbnail'] = 'error'

			# loader adds items to model (which has been set by ShotOmnibar.setupCompletion)
			# These are then accessed by ShotCompleter.update()
			item = QtGui.QStandardItem(s['code'])
			item.setData(s['code'], constants.FILTER_ROLE)
			item.setData(s, constants.LONG_NAME_ROLE)

			self._model.appendRow(item)
		#print 'got %i in %s' % (len(assets), time.time()-tm)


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


if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	loader = DataLoader(projectname='hakkebakke')
	omnibar1 = ShotOmnibar(None, loader=loader, autoClose=False)

	layout.addWidget(omnibar1)
	mainWidget.show()

	app.exec_()
