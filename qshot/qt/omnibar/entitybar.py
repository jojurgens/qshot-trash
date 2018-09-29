import os, sys, datetime, time
from fnmatch import fnmatch
from qshot import Path
from qshot.core import extract_thumbnail
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.omnibar.constants as constants
import qshot.qt.omnibar.omnibar as omnibar
import qshot.qt.omnibar.loader as loader

from qshot.api.shot import shot_searchstring
from qshot.loggers import register_logger, get_logname
from qshot import api
import qshot.api.shot as api_shot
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

		if data['entity_type']=='Shot':
			html = (
			'<table><tr>'
			'<td> <img src="{url}" width=64 height=36>'
			'<td><b>{code}</b> - {cut_duration} f<br>'
			'{title}</td></tr></table>')
		else:
			html = (
			'<table><tr>'
			'<td> <img src="{url}" width=64 height=36>'
			'<td><b>{code}</b> (sequence)<br>'
			'{title}</td></tr></table>')
		doc.setHtml(html.format(**data))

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
		self._text = ''
		self._matcher = api_shot._ShotNameMatch()
		#self.setDynamicSortFilter(True) # force re-evaluate

	def filterAcceptsRow(self, sourceRow, sourceParent):
		"""
		Returns true if the item in the row indicated by the given source_row and
		source_parent should be included in the model; otherwise returns false.

		The default implementation returns true if the value held by the relevant
		item matches the filter string, wildcard string or regular expression.
		"""
		if not self._text:
			return True
		if self._text in self._searchStrings:
			text = self._searchStrings[self._text]
		else:
			self._matcher.setSearchText(self._text)
			text = self._matcher.wildcard_text
			self._searchStrings[self._text] = text

		index = self.sourceModel().index(sourceRow, 0, sourceParent)
		data = index.data(constants.FILTER_ROLE)
		return fnmatch(data, text)


class EntityBar(omnibar.Omnibar):
	somethingSelected = QtCore.pyqtSignal(object)
	__debug = register_logger(_LOGNAME+'.EntityBar').debug
	__debug2 = lambda *x: x

	_placeHolderText = 'Loading Shots...'
	_viewMaximumWidth = 250
	_viewMaximumHeight = 350
	_sourceModelClass = QtGui.QStandardItemModel
	_proxyModelClass = ProxyModel
	#_proxyFilterRole = None
	#_completerClass = ShotCompleter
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


class SeqShotLoader(loader.LoaderThread):
	__debug = register_logger(_LOGNAME+'.SeqShotLoader').debug

	def __init__(self, root='', mask=None, func=None, parent=None,
		         additional_columns=None, projectname=''):
		super(SeqShotLoader, self).__init__(func, parent)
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
			columns = (', ' + (', '.join(self._additional_columns))
			           if self._additional_columns else '')
			querystr_shot = ("SELECT id, code, cut_duration, title, _thumbnail %s"
			                 " FROM Shot WHERE projectname='%s' and retired=0"
			                 " ORDER BY code") % (columns, self._projectname)
		else:
			querystr_shot = ("SELECT id, code, cut_duration, title, _thumbnail"
			                 " FROM Shot WHERE projectname='%s' and retired=0 "
			                 " ORDER BY code")  % self._projectname

		shots = api.execute(querystr_shot, scoped_session=True,
		                    inject={'entity_type': 'Shot'})

		querystr_seq = ("SELECT id, code, title, _thumbnail"
		                " FROM Sequence WHERE projectname='%s' and retired=0 "
		                " ORDER BY code")  % self._projectname
		seqs = api.execute(querystr_seq, scoped_session=True,
		                   inject={'entity_type': 'Sequence'})

		for entity in seqs + shots:
			#s['entity_type'] = 'Shot'
			# loader adds items to model (which has been set by EntityBar.setupCompletion)
			# These are then accessed by ShotCompleter.update()
			for k, v in entity.items():
				if v is None:
					entity[k] = ''
			item = QtGui.QStandardItem(entity['code'])
			item.setData(entity['code'], constants.FILTER_ROLE)
			item.setData(entity, constants.DATA_ROLE)
			self._model.appendRow(item)

		self.finished.emit()
		#print 'got %i in %s' % (len(entities), time.time()-tm)


def main(parent, projectname, standalone=True):
	if standalone:
		qapp = QtGui.QApplication(sys.argv)

	loader = SeqShotLoader(projectname=projectname, additional_columns=['description'])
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
	main(0, 'kutoppen', True)