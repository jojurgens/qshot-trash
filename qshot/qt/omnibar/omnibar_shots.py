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
import os, sys, datetime, time
from fnmatch import fnmatch
from qshot import Path
from qshot.core import extract_thumbnail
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

		doc = QtGui.QTextDocument(self)
		doc.setDefaultStyleSheet(constants.STYLE)

		srcindex = index.model().mapToSource(index)
		data = srcindex.data(constants.DATA_ROLE)

		# todo: what if no thumbnail
		if 'thumbnail' not in data:
			try:
				data['thumbnail'] = extract_thumbnail(data)['thumbnail_path'] % 128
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
		print 'filterAcceptsRow', self._path
		if self._path not in self._searchStrings:
			try:
				self._searchStrings[self._path] = shot_searchstring(self._path)
			except:
				return False
		index0 = self.sourceModel().index(sourceRow, 0, sourceParent)
		text = self.sourceModel().data(index0).lower()
		return fnmatch(text, self._searchStrings[self._path])


class ShotCompleter(QtGui.QCompleter):
	def __init__(self, proxy, parent=None):
		assert parent is not None
		super(ShotCompleter, self).__init__(parent)
		self._proxy = proxy
		self.setObjectName('ShotCompleter')

	def splitPath(self, path):
		self._proxy.setFilterFixedString(str(path).lower())
		return []

	#def setModel(self, model):
	#	self._sourceModel = model
	#	self._sourceModel_noReally = model
	#	super(ShotCompleter, self).setModel(model)
    #
	#def splitPath(self, path):
	#	self._proxyModel = ProxyModel(self)
	#	self._proxyModel._path = path
	#	#self.parent()._view.setModel(self._proxyModel)
	#	self._proxyModel.setSourceModel(self._sourceModel_noReally)
	#	#self.setModel(self._proxyModel)
	#	self._proxyModel.setFilterFixedString(str(path).lower())
	#	return path


class EntityBar(omnibar.Omnibar):
	somethingSelected = QtCore.pyqtSignal(object)
	__debug = register_logger(_LOGNAME+'.EntityBar').debug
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
		"""Slot, called when selecting item in the completer's view.
		This is *not* called when just hitting enter in the lineEdit."""
		self.__debug('')
		data = index.data(constants.DATA_ROLE)
		self.somethingSelected.emit(data)
		self.setText(data['code'])
		QtGui.QApplication.processEvents()

##		# cheap hack:
##		# The completer is using the sourceModel when setting lineEdit text, which
##		# gives us the wrong result (original list rather than filtered one).
##		# Setting the completer's model to be the proxyModel, which some sources
##		# reccomend, doesn't seem to work.
##		# http://stackoverflow.com/questions/5129211/qcompleter-custom-completion-rules)
##		# Instead, just temporarily block all completer signals. It seems
##		# the completer emits `activated` before setting the text on parent.
##		# But this is one really ugly hack that is bound to fail at some point.
##		self._completer.blockSignals(True)
##		QtCore.QTimer.singleShot(500, lambda: self._completer.blockSignals(False))



class ShotLoader(loader.LoaderThread):
	#dataLoaded = QtCore.Signal(list)

	__debug = register_logger(_LOGNAME+'.ShotLoader').debug

	def __init__(self, root='', mask=None, func=None, parent=None,
		         additional_columns=None, projectname=''):
		super(ShotLoader, self).__init__(func, parent)
		self.__debug('init 1')

		self._root = root
		self._projectname = projectname
		self._mask = mask
		self._additional_columns = additional_columns or []

	def run(self):
		self.__debug('')
		tm = time.time()
		from qshot.sql.helpers import execute
		if self._additional_columns:
			querystr = ("SELECT id, code, %s, cut_duration, title, _thumbnail "
						"FROM Shot WHERE projectname='%s' and retired=0 "
						"ORDER BY code") % (self._projectname,
						                    ', '.join(self._additional_columns))
		else:
			querystr = ("SELECT id, code, cut_duration, title, _thumbnail "
						"FROM Shot WHERE projectname='%s' and retired=0 "
						"ORDER BY code")  % self._projectname
		entities = execute(querystr, scoped_session=True)

		for s in entities:
			s['entity_type'] = 'Shot'
			# loader adds items to model (which has been set by EntityBar.setupCompletion)
			# These are then accessed by ShotCompleter.update()
			item = QtGui.QStandardItem(s['code'])
			item.setData(s['code'], constants.FILTER_ROLE)
			item.setData(s, constants.DATA_ROLE)
			self._model.appendRow(item)

		self.finished.emit()
		print 'got %i in %s' % (len(entities), time.time()-tm)


def main(parent, projectname, standalone=True):
	if standalone:
		qapp = QtGui.QApplication(sys.argv)

	loader = ShotLoader(projectname=projectname)
	omnibar = EntityBar(parent, loader)

	omnibar.setMaximumSize(QtCore.QSize(200,20))
	omnibar.setMinimumSize(QtCore.QSize(200,20))
	omnibar._view.setMinimumWidth(250)
	omnibar._view.setMaximumHeight(250)

	omnibar.show()

	if standalone:
		qapp.exec_()
	else:
		return omnibar


if __name__=='__main__':
	main(0, 'elias', True)
	#qapp = QtGui.QApplication([])
	#mainWidget = QtGui.QWidget(None)
	#layout = QtGui.QVBoxLayout(mainWidget)
	#
	#loader = ShotLoader(projectname='elias')
	#omnibar1 = EntityBar(mainWidget, loader=loader, autoClose=False)
	#
	#layout.addWidget(omnibar1)
	#mainWidget.show()
	#
	#qapp.exec_()
