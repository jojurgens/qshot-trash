import pprint
import qshot
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
import qshot.qt.qtwidgets2 as qtw
from qshot.qt.projexui.widgets.xtreewidget import xtreewidget
from qshot.qt.widgets import lineEdit


class ActivityDialog(QtGui.QDialog):
	somethingHappened = QtCore.Signal(str, dict)

	def __init__(self, parent, app, build=True):
		super(ActivityDialog, self).__init__(parent)
		self.setAttribute(Qt.WA_DeleteOnClose)

		self.app = app
		self.app.connect(self)
		if build:
			self.build()

	def build(self):
		self.buildWidgets()
		self.buildLayout()

	def buildWidgets(self):
		self.projectList = ItemList(self, 'projects', 'name')
		self.projectList.setMaximumWidth(250)
		self.activityList = ItemList(self, 'activities', 'label')
		self.activityList.setMaximumWidth(250)

		self.commandPanel = CommandPanel(self)

		self.debugBaby = DebugText(self, self.app)

	def buildLayout(self):
		self.mainLayout = QtGui.QHBoxLayout()
		self.setLayout(self.mainLayout)
		self.mainLayout.addWidget(self.projectList)
		self.mainLayout.addWidget(self.activityList)
		layout2 = QtGui.QVBoxLayout()
		self.mainLayout.addLayout(layout2)
		layout2.addWidget(self.debugBaby)
		layout2.addWidget(self.commandPanel)

class DebugText(QtGui.QTextEdit):
	def __init__(self, parent, app):
		super(DebugText, self).__init__(parent)
		self.setWordWrapMode(QtGui.QTextOption.NoWrap)
		app.connect(self)

	def contextChanged(self, context):
		text = ['<h4>%s</h4>' % repr(context).replace('<', '&lt;').replace('>', '&gt;')]
		if context.active_project:
			text.append(u'PROJECT:<br>'
						' <b>id:</b> {id}, <b>name:</b> {name}, <b>state:</b> {state}'
						'<br><br>'
						.format(**context.active_project))
		if context.active_activity:
			text.append(u'ACTIVITY:<br>'
						' <b>id:</b> {id}, <b>label:</b> {label}, <b>ended_task:</b> {ended_task}'
						'<br><br>'
						.format(**context.active_activity))
		self.setHtml('\n'.join(text))

class CommandPanel(qtw.Widget):
	def __init__(self, parent):
		super(CommandPanel, self).__init__(parent)
		from app import get_app # py3 absolute imports can go to hell
		self.app = get_app(self)
		self.app.connect(self)

		callback = self.app.message_from_child
		with qtw.VBoxLayout():
			qtw.PushButton(self, 'Refresh Projects',
						   clicked = lambda *x: callback('refresh_projectlist', {}))
			qtw.PushButton(self, 'Select Activity',
						   clicked = lambda *x: callback('selected_activity', {}))


class ItemList(QtGui.QWidget):
	def __init__(self, parent, what, columnName):
		super(ItemList, self).__init__(parent)
		self.setObjectName('ItemList-%s' % what)

		from app import get_app # py3 absolute imports can go to hell
		self.app = get_app(self)
		self.app.subscribe(self, what)

		self._what = what
		self._columnName = columnName
		self.props = None

		self.buildWidgets()
		self.buildLayout()
		self.connectSignals()

	def __repr__(self):
		return '<%s %s at %s>' % (self.__class__.__name__, self.objectName(),
								  hex(int(id(self))))

	def buildWidgets(self):
		self.searchLine = lineEdit.ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter %s' % self._what)

		self.listWidget = xtreewidget.XTreeWidget(self)
		header = QtGui.QTreeWidgetItem(['',"Name"])
		self.listWidget.setHeaderItem(header)

		self.listWidget.setColumnWidth(0, 40)
		self.listWidget.header().hide()
		self.listWidget.setMouseTracking(True)
		self.listWidget._hoverHack = True
		self.listWidget.setHoverMode(xtreewidget.XTreeWidget.HoverMode.HoverItems)
		self.listWidget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		self.listWidget.setFilteredColumns([0])

		self.debugLabel = QtGui.QLabel()

	def buildLayout(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.addWidget(self.searchLine)
		self.mainLayout.addWidget(self.listWidget)
		self.mainLayout.addWidget(self.debugLabel)

	def connectSignals(self):
		self.searchLine.textChanged.connect(self.listWidget.filterItems)
		self.listWidget.itemClicked.connect(self.itemClicked)

	def propsChanged(self, props):
		with BlockAppSignals():
			self.props = props
			self.listWidget.clear()
			for entry in self.props[self._what]:
				value = entry[self._columnName]
				item = QtGui.QTreeWidgetItem(self.listWidget, [value])
				item.setData(1, Qt.EditRole, value) # used for filtering
				item.setData(1, Qt.UserRole, entry) # used when calling self.app.message_from_child

				self.listWidget.setFirstItemColumnSpanned(item, True) # meh
			self.debugLabel.setText(str(props['_updated']))

	def itemClicked(self, item):
		self.app.message_from_child('item_clicked', {'what': self._what,
													 'value': item.data(1, Qt.UserRole)})