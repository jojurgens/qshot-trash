from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.icons2 as qicons
from qshot.qt.widgets.separator import Separator
import qshot.qt.projexui
import projexui.widgets.xtreewidget.xtreewidget as xtree
from color import StepColorConfig as StepColorConfig

class QgridColorDelegate(xtree.XTreeWidgetDelegate):
	def __init__(self, parent):
		super(QgridColorDelegate, self).__init__(parent)
		self._white = QtGui.QBrush(QtGui.QColor('white'))
		self._grey = QtGui.QBrush(QtGui.QColor('grey'))
		self.COLORS3 = StepColorConfig.stepColors()

	def paint(self, painter, opt, index):
		super(QgridColorDelegate, self).paint(painter, opt, index)

		tree = self.parent()
		item = tree.itemFromIndex(index)
		index.data(QtCore.Qt.CheckStateRole)
		rect = opt.rect
		x,y,w,h = (opt.rect.x(), opt.rect.y(),
	               opt.rect.width(), opt.rect.height())
		if index.column() in (0, 1,2):# and tree.selectionModel().isSelected(index):
			step = index.data(QtCore.Qt.DisplayRole)
			bg = self.COLORS3[step]['qbrush']

			backgroundRect = QtCore.QRect(x,y,w,h)
			self.drawBackground(painter, opt, backgroundRect, bg)

			if index.column()==0:
				fg = self._white
			else:
				fg = self._grey
			painter.setBrush(QtCore.Qt.NoBrush)
			painter.setPen(fg.color())
			displayRect = QtCore.QRect(x+3,y,w,h)
			self.drawDisplay(painter, opt, displayRect, step)


	def sizeHint(self, option, index):
		return QtCore.QSize(1, 30)

class QgridColorList(xtree.XTreeWidget):
	def __init__(self, parent, lazy=False):
		super(QgridColorList, self).__init__(parent, delegateClass=QgridColorDelegate)
		self._showHighlights = False
		#self.setMouseTracking(False)
		self._columns = [
		                 ('preview',     '\nPreview',   ),
		                 ('color',     'Preview color\nw light text',   ),
	                     ('color2',    'Preview color\nw dark text'   ),
	                     ('textColor', 'Text on\ndark bg'),
	                     ('on white',  'Text on\nwhite bg' ),
	                     ('rgb',       '\nRGB',     ),
	                     ('h',         '\nHue',       ),
		                 ('s',         '\nSaturation',),
		                 ('v',         '\nBrightness',       ),
	                     ('lightness', 'Lightness\nValue'),

		                 ]
		c = self._columnNumbers = dict((k[0],i) for i,k in enumerate(self._columns))

		self.setColumnCount(len(self._columns))
		self.setColumnWidth(c['preview'], 150)
		self.setColumnWidth(c['color'], 100)
		self.setColumnWidth(c['color2'], 100)
		self.setColumnWidth(c['textColor'], 60)
		self.setColumnWidth(c['on white'], 60)
		self.setColumnWidth(c['rgb'], 80)
		self.setColumnWidth(c['h'], 30)
		self.setColumnWidth(c['s'], 30)
		self.setColumnWidth(c['v'], 30)
		self.setColumnWidth(c['lightness'], 50)
		self.setHeaderLabels([x[1] for x in self._columns])

		if not lazy:
			self.load()

	def load(self, scheme=''):
		self.clear()
		colors = self.colors = StepColorConfig.stepColors(scheme)
		self._currentScheme = StepColorConfig._defaultScheme
		colNums = self._columnNumbers

		for name, data in colors.items():
			color = data['qshotColor']
			lightness = color.qcolor.toHsl().lightness()

			item = QtGui.QTreeWidgetItem(self)
			for k in ('color','color2'):
				item.setBackgroundColor(colNums[k], color.qcolor)
			if lightness < 180:
				item.setForeground(colNums['color'], QtGui.QColor('white'))
			else:
				item.setForeground(colNums['color'], QtGui.QColor('white'))
			item.setForeground(colNums['color2'], QtGui.QColor('grey'))

			item.setForeground(colNums['textColor'], color.qcolor)

			item.setForeground(colNums['on white'], color.qcolor)
			item.setBackgroundColor(colNums['on white'], QtGui.QColor('white'))

			#item.setForeground(colNums['textColor'], Color2(c).qcolor)
			#item.setForeground(3, Color2(c).qcolor)
			#item.setBackgroundColor(colNums['on white'], QtGui.QColor('white'))

##			if lightness > 180:
			#item.setData(0, Qt.DisplayRole, k)
			item.setData(colNums['preview'], Qt.DisplayRole, name)
			item.setData(colNums['color'], Qt.DisplayRole, name)
			item.setData(colNums['color2'], Qt.DisplayRole, name)
			item.setData(colNums['textColor'], Qt.DisplayRole, name)
			item.setData(colNums['on white'], Qt.DisplayRole, name)
			item.setData(colNums['rgb'], Qt.DisplayRole, '{0}, {1}, {2}'.format(*color.rgb))
			item.setData(colNums['h'], Qt.DisplayRole, str(color.hsv[0]))
			item.setData(colNums['s'], Qt.DisplayRole, str(color.hsv[1]))
			item.setData(colNums['v'], Qt.DisplayRole, str(color.hsv[2]))
			item.setData(colNums['lightness'], Qt.DisplayRole, str(lightness))
			item.setFlags( Qt.ItemIsEditable|Qt.ItemIsSelectable|Qt.ItemIsEnabled)

##		def edit(self, index, trigger, event):
##			return
##
	def isColumnEditingEnabled(self, column):
		return self._columns[column] == 'rgb'

	def mouseDoubleClickEvent(self, event):
		item = self.itemAt(event.pos())
		col  = self.columnAt(event.pos().x())
		if not self._columns[col] == 'rgb':
			step = item.data(0,0)
			color = self.colors[step]
			#newColor = QtGui.QColorDialog.getColor()
			stepColor = QtGui.QColor(*color['rgb']).rgba()
			newColor = QtGui.QColorDialog().getColor(QtGui.QColor(*color['rgb']), self)
			newColor = newColor.red(),newColor.green(),newColor.blue()
			if newColor != (0, 0, 0):
				StepColorConfig.setStepColor(step, newColor)
			self.load(self._currentScheme)
			#StepColorConfig.stepColors(refresh=True)
			QtGui.QApplication.processEvents()
		#self.colorDialog.setCustomColor(0, stepColor)
		return super(QgridColorList, self).mouseDoubleClickEvent(event)


import qshot.qt.qtwidgets as qtw
class ColorEditor(QtGui.QMainWindow ):
	def __init__(self, parent):
		super(ColorEditor, self).__init__(parent)
		self.setWindowIcon(qicons.icons.colorwheel.QIcon)
		self.setWindowTitle('Color Editor')
		set_windows_app_id('ColorEditor')
		self.DICT = self.__dict__

		self.build()

	def build(self):
		self.centralwidget = QtGui.QWidget(self)
		self.setCentralWidget(self.centralwidget)


		self.colorList = QgridColorList(self)
		self.commandPanel = ColorCommandPanel(self)

		self.lay = QtGui.QVBoxLayout(self.centralwidget)
		colors = StepColorConfig.stepColors()

		self.lay2 = QtGui.QHBoxLayout()
		self.comboLabel = qtw.Label(parent=self,
		                            text='Select Scheme:',
		                            parentLayout=self.lay2)

		self.combo = qtw.ComboBox(self, parentLayout=self.lay2)

		for name in StepColorConfig.schemeOrder:
			self.combo.addItem(name)
		self.combo.currentIndexChanged.connect(self.switchScheme)

		self.saveSchemeButton = qtw.PushButton(self, text='Save Scheme',
		                                       enabled=False,
		                                       parentLayout=self.lay2)

		self.restorSchemeButton = qtw.PushButton(parent=self,
		                                         text='Restore Scheme',
		                                         enabled=False,
		                                         clicked=self.restoreScheme,
		                                         parentLayout=self.lay2)
		self.lay2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                    QtGui.QSizePolicy.Minimum))

		#self.lay.addWidget(self.combo)
		self.lay.addLayout(self.lay2)
		self.lay.addWidget(Separator(self))
		self.lay.addWidget(self.commandPanel)

		self.lay.addWidget(self.colorList)
		self.centralwidget.setLayout(self.lay)

		self.resize(700,600)

	def switchScheme(self):
		self.colorList.load(scheme=self.combo.currentText())

	def restoreScheme(self):
		scheme = self.colorList._currentScheme
		self.colorList._currentScheme = None
		self.colorList.load(scheme=scheme)

class ColorCommandPanel(QtGui.QWidget):
	def __init__(self, parent):
		super(ColorCommandPanel, self).__init__(parent)
		import qshot.ui.colorEditor_ui as ui
		self.ui = ui.Ui_Form()
		self.ui.setupUi(self)

if __name__=='__main__':
	app = QtGui.QApplication([])
	dlg = ColorEditor(None)
	dlg.show()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(dlg)
	app.exec_()