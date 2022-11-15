import sys
sys.path.insert(0, r'C:\qvisten_pipeline\qshot')
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.lineEdit import ClearableLineEdit
from qshot.qt.projexui.widgets.xtreewidget import XTreeWidget


class LogWidget(QtGui.QWidget):
	def __init__(self, parent, columns):
		super(LogWidget, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)

		self.searchLine = ClearableLineEdit(self)
		self.searchLine.setPlaceholderText('Filter Items')

		tree = XTreeWidget(self)
		header = QtGui.QTreeWidgetItem(columns)
		tree.setHeaderItem(header)

		tree.setColumnWidth(0, 40)
		tree.setMouseTracking(True)
		tree._hoverHack = True
		tree.setHoverMode(XTreeWidget.HoverMode.HoverRows)
		tree.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))
		tree.setFilteredColumns([1])
		self.tree = tree

		self.searchLine.textChanged.connect(self.filterItems)
		lay.addWidget(self.searchLine)
		lay.addWidget(self.tree)

	def filterItems(self, terms):
		found = self.tree.filterItems(terms)
		if not found and not terms:
			tree.expandToDepth(1)

	def addRow(self, parent, data):
		data = list(data)
		if data[0]=='2':
			data[1] = '   '+data[1]
		if data[0]=='3':
			data[1] = '      '+data[1]
		item = QtGui.QTreeWidgetItem(parent, data)
		#item.setData()
		return item



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	logWidget = LogWidget(None, ['a','b'])

	tree = logWidget.tree
	tree.header().hide()
	tree.setColumnWidth(0, 30)
	tree.setColumnWidth(1, 150)

	data = (['Group1', [('1', 'Level 1 message'),
	                   ('2', 'Level 2 message'),
	                   ('3', 'Level 3 message')]],
	        ['Group2', [['1', 'Make Animals'],
	                       ['2', 'Make Bird'],
	                       ['3', 'Make beak'],
	                       ['3', 'Make wing'],
	                       ['1', 'Make Buildings'],
	                       ['2', 'Make House'],
	                       ['3', 'Make Door'],
	                       ['3', 'Make Window']]])

	for group, rows in data:
		groupItem = logWidget.addRow(tree, [group,'',''])
		tree.setFirstItemColumnSpanned(groupItem, True)
		for row in rows:
			logWidget.addRow(groupItem, row)

	group = logWidget.addRow(tree, ['','Banana'])
	# do thing
	logWidget.addRow(group, ['1','I did something'])
	# do more
	logWidget.addRow(group, ['2','I did more stuff'])

	tree.expandToDepth(1)

	if 'maya' not in sys.executable:
		from qshot.qt.darkscheme import applyScheme
		applyScheme(logWidget)
	logWidget.show()
	qapp.exec_()