import os, sys, datetime, time
from fnmatch import fnmatch
import qshot
from qshot import Path
from qshot.core import extract_thumbnail
from qshot.qt import QtGui, QtCore, Qt
from qshot.api.shot import shot_searchstring
from qshot.loggers import register_logger, get_logname
from qshot import api
import qshot.api.shot as api_shot

import constants
import omnibar
import loader

HTML_TEMPLATES = {
    'Shot': (
        u'<table><tr>'
        u'<td> <img src="{url}" width=64 height=36>'
        u'<td><b>{code}</b> - {cut_duration} f<br>'
        u'{title}</td></tr></table>'),
    'Sequence': (
        u'<table><tr>'
        u'<td> <img src="{url}" width=64 height=36>'
        u'<td><b>{code}</b> (sequence)<br>'
        u'{title}</td></tr></table>'),
    'Asset': (
        u'<table><tr>'
        u'<td> <img src="{url}" width=36 height=36>'
        u'<td><b>{code}</b><br><font color=grey>{type}</font>'
        u'</td></tr></table>'),
    'User': (
        u'<table><tr>'
        u'<td> <img src="{url}" width=36 height=36>'
        u'<td><b>{name}</b><br>'
        'Login Name: {name_os}<br>'
        'Shortname: {shortname}'
        u'</td></tr></table>'),
    'Project': (
        u'<table><tr>'
        u'<td> <img src="{url}" width=64 height=36>'
        u'<td><b>{name}</b><br>'
       ' {project_type}/{technique} - {year}'
        u'</td></tr></table>')
    }

DEFAULT_COLUMNS = {
	    'default': ('id', 'code', '_thumbnail'),
	    'Asset': ('type',),
	    'Project': ('name', 'project_type', 'technique', 'year'),
	    'User': ('name_os', 'name', 'shortname', 'active', 'long_gone')
	}

ORDER_BY = {
	    'default': 'code',
	    'Asset': 'type, code',
	    'User': 'active DESC, name, long_gone DESC'
	}
MAIN_COLUMN = {
	    'default': 'code',
	    'User': 'name',
	    'Project': 'name'
	}

_LOGNAME = get_logname('ShotGroup')

class EntityDelegate(omnibar.OmnibarDelegate):
	pixmaps = {}

	def paint(self, painter, option, index):
		self.initStyleOption(option, index)

		painter.save()

		doc = QtGui.QTextDocument(self)
		doc.setDefaultStyleSheet(constants.STYLE)

		srcindex = index.model().mapToSource(index)
		data = srcindex.data(constants.DATA_ROLE).copy()

		# ---------------------------------------------------------------------
		if 'thumbnail' not in data:
			try:
				data['thumbnail'] = extract_thumbnail(data)['thumbnail_path']
				if '%' in data['thumbnail']:
					data['thumbnail'] =  data['thumbnail'] % 128
			except:
				data['thumbnail'] = ''
		if not data['thumbnail']:
			data['thumbnail'] = qshot.STORAGE + '/misc/placeholders/square_163.png'

		url = data['url'] = 'file:///' + data['thumbnail']
		if url not in self.pixmaps:
			self.pixmaps[url] = QtGui.QPixmap(data['thumbnail'])
		doc.addResource(QtGui.QTextDocument.ImageResource,
				        QtCore.QUrl(url), self.pixmaps[url])

		# ---------------------------------------------------------------------
		key = 'name' if data['entity_type'] in ('User', 'Project') else 'code'
		try:
			if self._TYPED_TEXT in data[key].lower():
				start = data[key].lower().index(self._TYPED_TEXT)
				textRange = [start, len(self._TYPED_TEXT)]
				boogers = {
					'start': data[key][:start],
					'match': data[key][start : start+len(self._TYPED_TEXT)],
					'end':   data[key][start + len(self._TYPED_TEXT):]}
				#print boogers

				highlighted =  (u'{start}<font color=lightblue>{match}</font>{end}'
					            .format(**boogers))
				data[key] = highlighted
		except:
			pass

		html = HTML_TEMPLATES[data['entity_type']]
		# Custom hack
		if data['entity_type']=='User' and not data['active']:
			html = '<font color=grey>%s</font>' % html
		doc.setHtml(html.format(**data))

		option.text = '' # dont show text in  thumbnail area
		QtGui.QApplication.style().drawControl(QtGui.QStyle.CE_ItemViewItem, option, painter)

		painter.translate(option.rect.left(), option.rect.top())
		clip = QtCore.QRectF(0, 0, option.rect.width(), option.rect.height())
		doc.drawContents(painter, clip)
		painter.restore()


class EntityBar(omnibar.Omnibar):
	#somethingSelected = QtCore.pyqtSignal(object)
	_delegateClass = EntityDelegate

##	def completionSelected(self, index):
##		"""Slot, called when selecting item in the completer's view.
##		This is *not* called when just hitting enter in the lineEdit."""
##		self.__debug('')
##		data = index.data(constants.DATA_ROLE)
##		self.somethingSelected.emit(data)
##
##		#print 'FITTERUD', constants.LONG_NAME_ROLE, index.data(constants.LONG_NAME_ROLE)
##		#self.setText(index.data(constants.LONG_NAME_ROLE))
##
##		QtGui.QApplication.processEvents()
##
####		# cheap hack:
####		# The completer is using the sourceModel when setting lineEdit text, which
####		# gives us the wrong result (original list rather than filtered one).
####		# Setting the completer's model to be the proxyModel, which some sources
####		# reccomend, doesn't seem to work.
####		# http://stackoverflow.com/questions/5129211/qcompleter-custom-completion-rules)
####		# Instead, just temporarily block all completer signals. It seems
####		# the completer emits `activated` before setting the text on parent.
####		# But this is one really ugly hack that is bound to fail at some point.
####		self._completer.blockSignals(True)
####		QtCore.QTimer.singleShot(500, lambda: self._completer.blockSignals(False))


class EntityLoader(loader.LoaderThread):
	_log = register_logger(_LOGNAME+'.EntityLoader')
	DEFAULT_COLUMNS = DEFAULT_COLUMNS
	ORDER_BY = ORDER_BY
	MAIN_COLUMN = MAIN_COLUMN

	def __init__(self, root='', mask=None, func=None, parent=None,
		         entity_type='', project=None, columns=None):
		super(EntityLoader, self).__init__(func, parent)

		self._root = root
		self._project = project
		self._entity_type = entity_type
		self._mask = mask

		self._columns = list(columns or \
		    self.DEFAULT_COLUMNS.get(entity_type, self.DEFAULT_COLUMNS['default']))

		if self._columns:
			for x in self.DEFAULT_COLUMNS['default']:
				if x not in self._columns:
					self._columns.append(x)

	def run(self):
		entities = self.fetch()
		for entity in entities:
			for k, v in entity.items():
				if v is None:
					entity[k] = ''

			mainColumn = self.MAIN_COLUMN.get(self._entity_type,
			                                  self.MAIN_COLUMN['default'])
			item = QtGui.QStandardItem(entity[mainColumn])
			item.setData(entity[mainColumn], constants.FILTER_ROLE)
			item.setData(entity, constants.DATA_ROLE)
			item.setData(entity[mainColumn], constants.LONG_NAME_ROLE)
			self._model.appendRow(item)

		self._log.debug('Loading done - emit finished')
		self.finished.emit()

	def fetch(self):
		self._log.debug('Fetching entities from database')
		tm = time.time()

		prj = self._project
		if prj:
			projectClause = (" projectname='%s'" % prj if isinstance(prj, basestring)
				             else ("project_id='%s'" if isinstance(prj, (int,long))
				                   else "project_id='%s'" % prj['code']))
			projectClause += ' AND'
		else:
			projectClause = ''

		orderBy = self.ORDER_BY.get(self._entity_type,
		                            self.ORDER_BY['default'])
		querystr = ("SELECT {columns} FROM {table} WHERE{projectClause} retired=0 "
		            " ORDER BY {orderBy}").format(
		                columns = ', '.join(self._columns),
		                table = self._entity_type,
		                projectClause = projectClause,
		                orderBy = self.ORDER_BY.get(self._entity_type,
		                                           self.ORDER_BY['default'])
		            )
		result = api.execute(querystr, scoped_session=True,
		                    inject={'entity_type': self._entity_type})

		self._log.debug('Fetched {0} entities in {1:.2f} sec'
		                .format(len(result), time.time()-tm))
		return result

#------------------------------------------------------------------------------



class AssetProxyModel(omnibar.ProxyModel):
	def filterAcceptsRow(self, sourceRow, sourceParent):
		"""
		Use 'char', 'prop' etc at start of search text to limit results
		to given asset type
		"""
		index = self.sourceModel().index(sourceRow, 0, sourceParent)
		itemText = index.data(constants.FILTER_ROLE)
		itemData = index.data(constants.DATA_ROLE)

		assetTypes = ('prop','char','set','setdress','vehicle')
		lineEditText = self._text.lower()

		if lineEditText in assetTypes:
			self.DELEGATE_HACK._TYPED_TEXT = ''
			return lineEditText==itemData['type'].lower()

		elif any([lineEditText.startswith(x+' ') for x in assetTypes]):
			tokens = lineEditText.split(' ')
			assType, code = tokens[0], ' '.join(tokens[1:])
			self.DELEGATE_HACK._TYPED_TEXT = code
			return code in itemData['code'] and assType==str(itemData['type']).lower()

		self.DELEGATE_HACK._TYPED_TEXT = lineEditText
		return lineEditText in itemText.lower()


#------------------------------------------------------------------------------

class ShotProxyModel(QtGui.QSortFilterProxyModel):
	_searchStrings = {}
	def __init__(self, parent):
		super(ShotProxyModel, self).__init__(parent)
		self._matcher = api_shot._ShotNameMatch()
		self._text = ''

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
			text = self._matcher.wildcard_text or ''
			self._searchStrings[self._text] = text

		if text:
			index = self.sourceModel().index(sourceRow, 0, sourceParent)
			data = index.data(constants.FILTER_ROLE)
			return fnmatch(data, text)
		else:
			return False

class ShotLoader(EntityLoader):
	def fetch(self):
		self._log.debug('Fetching entities from database')
		tm = time.time()
		prj = self._project
		projectClause = ("projectname='%s'" % prj if isinstance(prj, basestring)
		                 else ("project_id='%s'" if isinstance(prj, (int,long))
		                       else "project_id='%s'" % prj['code']))

		shotColumns = self._columns + ['cut_duration', 'title']
		querystr_shot = ("SELECT %s FROM Shot WHERE %s AND retired=0 "
	                     " ORDER BY code")  % (', '.join(shotColumns), projectClause)

		shots = api.execute(querystr_shot, scoped_session=True,
		                    inject={'entity_type': 'Shot'})

		seqColumns = self._columns + ['title', 'shot_count', 'cut_duration']
		querystr_seq = ("SELECT  %s FROM Sequence WHERE %s AND retired=0 "
		                " ORDER BY code")  % (', '.join(seqColumns), projectClause)

		seqs = api.execute(querystr_seq, scoped_session=True,
		                   inject={'entity_type': 'Sequence'})

		self._log.debug('Fetched {0} entities in {1:.2f} sec'
		                .format(len(seqs + shots), time.time()-tm))
		return seqs + shots


##class ShotBar(EntityBar):
##	_proxyModelClass = ShotProxyModel


class ShotBar(EntityBar):
	"""buildEntityBar is preferred, but ui files and so on"""

# -----------------------------------------------------------------------------

def buildEntityBar(parent, entity_type, project, standalone=False, showSearchIcon=True):
	if standalone:
		qapp = QtGui.QApplication(sys.argv)
	if entity_type=='Shot':
		loader = ShotLoader(entity_type='Shot', project=project)
		#omnibar = EntityBar(parent, loader,
		#                    showSearchIcon = showSearchIcon,
		#                    proxyModelClass = ShotProxyModel)
		proxyModelClass = ShotProxyModel
	else:
		loader = EntityLoader(entity_type=entity_type, project=project)
		proxyModelClass = None
		if entity_type=='Asset':
			proxyModelClass = AssetProxyModel

	bar = EntityBar(parent, loader,
	                proxyModelClass=proxyModelClass,
	                showSearchIcon=showSearchIcon)

	if entity_type in ('User', 'Project'):
		bar.MAIN_COLUMN = 'name'

	#omnibar.setMaximumSize(QtCore.QSize(200,20))
	#omnibar.setMinimumSize(QtCore.QSize(200,30))
	#omnibar.setMinimumHeight(25)
	#omnibar._view.setMinimumWidth(250)
	#omnibar._view.setMaximumHeight(250)

	bar.show()

	if standalone:
		qapp.exec_()
	else:
		return bar

if __name__=='__main__':
	import qshot.qt.qtwidgets2 as qtw
	from qshot.qt.darkscheme import applyScheme
	app = QtGui.QApplication([])

	with qtw.Widget() as mainWidget:
		with qtw.VBoxLayout(mainWidget) as mainLayout:
			for typ in ('Project', 'User'):
				with qtw.HBoxLayout() as lay:
					qtw.Label(mainWidget, typ, fixedWidth=55)
					bar = buildEntityBar('noparent', typ, '', showSearchIcon=False)
					lay.addWidget(bar)
			for typ in ('Shot', 'Asset'):
				with qtw.HBoxLayout() as lay:
					qtw.Label(mainWidget, typ, fixedWidth=55)
					bar = buildEntityBar('noparent', typ, 'sabeltann', showSearchIcon=False)
					lay.addWidget(bar)
	applyScheme(mainWidget)
	mainWidget.show()
	app.exec_()


##if __name__=='__main__':
##	qapp = QtGui.QApplication(sys.argv)
##
##	#main(0, 'Shot', 'kutoppen', standalone=True)
##	#bar = main(0, 'Asset', 'kutoppen', standalone=True)
##	bar = main(0, 'User', '', standalone=True)
##	applyScheme(bar)
##	qapp.exec_()