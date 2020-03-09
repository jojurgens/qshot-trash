from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers2 as loggers
import qshot.qt.projexui
import projexui.widgets.xtreewidget.xtreewidget as xtree
import qload.load

class PublishEventList(xtree.XTreeWidget):
	entitySelectionChanged = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.PublishEventList')
	_columns = [
	    {'name': 'Thumbnail', 'code': 'thumbnail', 'width': 40},
	    {'name': 'Type', 'code': 'code', 'width': 30},
	    {'name': 'Date', 'code': 'created_at', 'width': 50},
	    {'name': 'Message', 'code': 'message', 'width': 20}
	    ]

	def __init__(self, parent):
		super(PublishEventList, self).__init__(parent)
		self._log.info('')
		headerItem = QtGui.QTreeWidgetItem([x['name'] for x in self._columns])
		self.setHeaderItem(headerItem)
		try:
			self.header().setResizeMode(1, QtGui.QHeaderView.Stretch)
		except AttributeError:
			print(str(self.header()) + ' - setResizeMode')

		self.setColumnWidth(0, 30)
		self.setMouseTracking(True)
		self._hoverHack = True
		self.setHoverMode(xtree.XTreeWidget.HoverMode.HoverRows)
		#self.setHoverBackground
		self.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		#self.setStyleSheet("QTreeWidget::item:hover{background-color:#999966;}")

		self.setItemDelegateForColumn(0, QCustomDelegate(self))
		self.setItemDelegateForColumn(1, QCustomDelegate(self))
		self.setItemDelegateForColumn(2, QCustomDelegate(self))
		self.setItemDelegateForColumn(3, QCustomDelegate(self))

		self.setContextMenuPolicy(Qt.CustomContextMenu)
		self.customContextMenuRequested.connect(self.contextMenu)
		##self._contextMenu = AssetTocMenu(self)
		##self._contextMenu.requestReload.connect(self.reload)
		##self._contextMenu._runClickTest.connect(self._runClickTest)

	def reload(self):
		self._log.nag('')
		self.load(self.projectname)

	def load(self, rows):
		#self._log.info("PublishEventList.load('%s')" % projectname)
		#return qload.load.load_assetlist(self, projectname)
		return
		columns = {}
		for c, i in enumerate(self._columns):
			columns[c['code']] = i
		self.clear()
		for row in rows:
			item = QtGui.QTreeWidgetItem(self)
			assetItem.setData(1, Qt.DisplayRole, row['code'])
			assetItem.setData(2, Qt.DisplayRole, row['created_at'])
			assetItem.setData(3, Qt.DisplayRole, row['message'])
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



import qshot.config.tasks.status as cnf_status
class QCustomDelegate (QtGui.QItemDelegate):
	def __init__(self, parent):
		assert parent is not None
		super(QCustomDelegate, self).__init__(parent)
		self.status_icons = dict((x.code, x.icon.QPixmap)
		                         for x in cnf_status.get_statuses('Asset',''))
		self.asset_icon = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\shotgun\entities\icon_Asset.png")

	def paint (self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # Avoid selection border
		super(QCustomDelegate, self).paint(painter, option, index)

		m = index.model()

		column = index.column()
		rect = option.rect
		x,y = rect.x(), rect.y()
		if column == 0:
			pass
			#data = m.data(index, QtCore.Qt.EditRole)
		elif column == 1:
			key = index.model().data(index, QtCore.Qt.EditRole)
			if qshot.qt._PYSIDE:
				# PySide/PyQt incmpatibility - tuple is cast to list
				key = tuple(key)

			if key in ('Favorites','Recent','References','Sequences'):
				#painter.drawText(x+5, y+10, key)
				return
			# QLOAD_SHOTS
			if key in self.parent().lazyAssModelHack:
				data = self.parent().lazyAssModelHack[key]
				# Set status icon on each asset representing the status each asset has.
				# Todo: Maybe support showing task/step specific icons
				if key[0] == 'Asset':
					status_icon = None
					if data['status']:
						status_icon = self.status_icons.get(data['status'].lower())
					if not status_icon:
						status_icon = self.status_icons['wtg']

					painter.drawPixmap(x, y, status_icon)      # asset icon
					painter.drawText(x+20, y+12, data['code']) # text
				elif key[0] == 'Shot':
					painter.drawPixmap(x+12, y, qicons.shotgun.Shot.QPixmap)
					painter.drawText(x+27, y+10, data['code'])
				elif key[0] == 'Sequence':
					painter.drawText(x+23, y+10, data['code'])
				else:
					try:
						pixmap = data['step_icon'].QPixmap
					except:
						data['step_icon'].QPixmap

					# paint the step icon
					painter.drawPixmap(x+16, y, pixmap)

					# paint the step text
					painter.drawText(x+34, y+10, data['step'])

					# paint the status icon (to the right)
					offset = 100
					if data['status_icon']:
						painter.drawPixmap(x+offset, y, data['status_icon'].QPixmap)




if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = PublishEventList(-1)
	widget.resize(400, 800)
	widget.load('sabeltann')
	widget.show()
	qapp.exec_()
