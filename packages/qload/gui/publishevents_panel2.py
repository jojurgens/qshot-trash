# Qload uses publishevents_panel2
# QSnap and Snapshot history window uses publishevents_panel

from __future__ import print_function, division
from qshot.qt import QtGui, QtCore, Qt
from qshot import loggers
import qshot.qt.projexui
import qshot.thumbnail
import qshot.qgrid.formatters

import qshot.qt.projexui.widgets.xtreewidget.xtreewidget as xtree
import qload.load
from qload import publish_scratch
import qload.gui.publishevents_panel
from qshot.qsix import range2

class PublishEventList(xtree.XTreeWidget):
	entitySelectionChanged = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.PublishEventList')
	_columns = [
	    {'name': 'Thumbnail', 'code': 'thumbnail', 'width': 40},
	    {'name': 'Info', 'code': 'code', 'width': 630},
	    #{'name': 'Date', 'code': 'created_at', 'width': 50},
	    #{'name': 'Message', 'code': 'message', 'width': 20}
	    ]

	def __init__(self, parent, app):
		super(PublishEventList, self).__init__(parent)
		self._log.info('')
		self.app = qshot.core.connect_app2018(self, app, 'PublishEventList')
		prefs = self.app.preferences2018

		headerItem = QtGui.QTreeWidgetItem([x['name'] for x in self._columns])
		self.setHeaderItem(headerItem)
		try:
			self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		except AttributeError:
			print(str(self.header()) + ' - setResizeMode')

		self.setColumnWidth(0, prefs.publishevents_thumbnail_width)
		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.header().setStretchLastSection(True)

		self.setItemDelegateForColumn(0, ThumbnailDelegate(self))
		self.setItemDelegateForColumn(1, PublishSummaryDelegate(self))
		self.header().sectionResized.connect(lambda *x: self.model().layoutChanged.emit())

		self._contextMenu = ContextMenu(self)
		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)

		##self._contextMenu.requestReload.connect(self.reload)
		##self._contextMenu._runClickTest.connect(self._runClickTest)

	def reload(self):
		self._log.nag('')
		self.load(self.projectname)

	def load(self, rows):
		self._rows = dict((x['id'], x) for x in rows)
		columns = {}
		for i, c in enumerate(self._columns):
			columns[c['code']] = i
		self.clear()
		rows = sorted(rows, key=lambda x: x['created_at'])
		rows.reverse()

		for i, row in enumerate(rows):
			item = QtGui.QTreeWidgetItem(self)
			for i in range2(len(self._columns)):
				item.setData(i, Qt.UserRole, row['id'])
		self.expandToDepth(0)

	def selectionChanged(self, *selection):
		self._log.debug('')
		items = self.selectedItems()
		entities = []
		for it in items: # it = items[0]
			key = it.data(1, QtCore.Qt.EditRole)
			if key in ('Favorites', 'Recent', 'References'):
				self.entitySelectionChanged.emit([key])
				return
			if not key:
				continue
			if qshot.qt._PYSIDE:
				# PySide/PyQt incompatibility - tuple is cast to list
				key = tuple(key)

			entities.append(self.lazyAssModelHack[key])

		self.entitySelectionChanged.emit(entities)
		super(PublishEventList, self).selectionChanged(*selection)

	def contextMenu(self, position):
		self._log.debug('')
		globalPosition = self.viewport().mapToGlobal(position)
		self._contextMenu.exec_(globalPosition)

	def _runClickTest(self, visibleOnly=True):
		import qshot.gui._qt_tests as qt_tests
		qt_tests.clickXlistWidgetTest(self, visibleOnly)

class ContextMenu(qload.gui.publishevents_panel.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ContextMenu')

	def __init__(self, parent):
		QtGui.QMenu.__init__(self, parent)
		self.makeAction('Open Snapshot Folder',
		                None,
		                icon = None)

	def showEvent(self, e):
		super(ContextMenu, self).showEvent(e)
		self.clear()
		self.add_items()

	def selectedEntities(self):
		items = self.parent().selectedItems()
		ids = [it.data(0, Qt.UserRole) for it in items]
		entities = [self.parent()._rows[idx] for idx in ids]
		return entities

	def entities(self):
		return list(self.parent()._rows.values())



class ThumbnailDelegate(QtGui.QItemDelegate):
	def paint(self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border
		super(ThumbnailDelegate, self).paint(painter, option, index)

		rowId = self.parent().model().data(index, Qt.UserRole)
		data = self.parent()._rows[rowId]

		# Draw thumbnail
		if data.get('thumbnail', None):
			pth = data['thumbnail']['thumbnail_path']
		elif '_thumbnail' in data and data['_thumbnail']:
			qshot.thumbnail.extract_thumbnail(data, inject=True)
			pth = data['thumbnail']['thumbnail_path']
		else:
			pth = publish_scratch._DEFAULT_THUMBNAIL['thumbnail_path']

		with qshot.qt.PainterSaveRestore(painter):
			if pth.lower().endswith('.png'):
				pixmap = QtGui.QPixmap(pth, 'wat_da_foook')
			else:
				pixmap = QtGui.QPixmap(pth)
			painter.drawPixmap(option.rect, pixmap)

	def sizeHint(self, option, index):
		w = self.parent().columnWidth(0)
		ratio = 320 / w
		h = 180 / ratio
		return QtCore.QSize(w, h)


import qshot.config.tasks.status as cnf_status
class PublishSummaryDelegate (QtGui.QItemDelegate):
	def __init__(self, parent):
		assert parent is not None
		super(PublishSummaryDelegate, self).__init__(parent)
		self.status_icons = dict((x.code, x.icon.QPixmap)
		                         for x in cnf_status.get_statuses('Asset',''))
		self.asset_icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png")

	def paint(self, painter, option, index):
		super(PublishSummaryDelegate, self).paint(painter, option, index)
		option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border

		m = index.model()
		column = index.column()
		rowId = self.parent().model().data(index, Qt.UserRole)
		data = self.parent()._rows[rowId]
		doc = QtGui.QTextDocument(self)
		doc.setDefaultFont(option.font)

		message = data['message']
		if message=='Publish':
			icon = 'qload/qpublish'
		elif message.startswith('Publish:'):
			message = message.replace('Publish:', '')
			icon = 'qload/qpublish'
		elif message=='Registered existing file' or message.startswith('Save as of'):
			icon = 'qload/database_add'
		else:
			icon = 'qload/save_grey'
		#<img src=":/icons/transparent.png">

		html = """
		<img src=":/{icon}">  {message}<br>
		 <font color=#A9A9A9><b>{created_by_str}</b>, {created_at_pretty}</font><br>

		""".format(icon = icon,
				   message = data['message'],
				   created_at_pretty = qshot.qgrid.formatters.prettyDate('created_at', data['created_at']),
				   created_by_str = data['created_by_str'].capitalize())
		doc.setHtml(html)
		#({created_at})


		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		leftPoint = QtCore.QPoint(option.rect.x(),  option.rect.y()+1)

		with qshot.qt.PainterSaveRestore(painter):
			#painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
			painter.setClipRect(option.rect)
			doc.setTextWidth(option.rect.width())
			painter.translate(leftPoint)

			doc.documentLayout().draw(painter, ctx)



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = PublishEventList(-1, None)
	widget.resize(400, 800)
	widget.load('sabeltann')
	widget.show()
	qapp.exec_()
