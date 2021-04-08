from __future__ import print_function
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot.qt.widgets.separator import Separator
import qshot.qt.projexui
import qshot.qt.projexui.widgets.xtreewidget.xtreewidget as xtree
from color import COLORCONFIG_STEP
from qshot.lib import qdebug
import editors_scratch
import qshot.api.cache as cache
from qshot.qsix import long
from qshot.qsix import basestring

COLUMNS = [
    ('preview',     '\nPreview',   ),
   # ('icons',        '\nIcons',   ),
    ('h',         '\nHue',       ),
    ('s',         '\nSaturation',),
    ('v',         '\nBrightness',),
    ('color',     'Preview color\nw light text',   ),
    ('color2',    'Preview color\nw dark text'   ),
    ('textColor', 'Text on\ndark bg'),
    ('on white',  'Text on\nwhite bg' ),
    ('rgb',       '\nRGB',     ),
    ('lightness', 'Lightness\nValue'),
    ('textColorScheme', 'Text\nScheme')]

class Delegate(xtree.XTreeWidgetDelegate):
	def __init__(self, parent):
		super(Delegate, self).__init__(parent)
		self._white = QtGui.QBrush(QtGui.QColor('white'))
		self._grey = QtGui.QBrush(QtGui.QColor('grey'))

		self._gridPen = QtGui.QPen(Qt.SolidLine)
		self._gridPen.setColor(QtGui.QColor(44,44,44))
		self._gridPen.setWidthF(0.8)
		self._columnNumbers = dict((k[0],i) for i,k in enumerate(COLUMNS))

		#self._colorScheme = COLORCONFIG_STEP.stepColors()

##	def getColors2019(self, painter, option, index, columnConfig,
##	                  itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):
##		reload(editors_scratch)
##		args = locals().copy; del(args['self'])
##		editors_scratch.getColors2019(**args)

	def paint(self, painter, opt, index):
		super(Delegate, self).paint(painter, opt, index)
		self._currentScheme = COLORCONFIG_STEP._currentSchemeFucker
		#painter.save()
		tree = self.parent()
		item = tree.itemFromIndex(index)
		index.data(QtCore.Qt.CheckStateRole)
		rect = opt.rect
		x,y,w,h = (opt.rect.x(), opt.rect.y(),
	               opt.rect.width(), opt.rect.height())

		c = self._columnNumbers
		if index.column() in (c['preview'],  c['color'], c['color2'],):
			step = index.data(QtCore.Qt.DisplayRole)
			if step is None or step in ('Asset','Shot','Default'):
				super(Delegate, self).paint(painter, opt, index)
				return

			backgroundRect = QtCore.QRect(x,y,w,h)
			self.drawBackground(painter, opt, backgroundRect,
			                    self._currentScheme[step]['qbrush'])

			if index.column()==0:
				textColor = self._currentScheme[step]['textColor']
			elif index.column()==1:
				textColor = self._white.color()
			else:
				textColor = self._grey.color()

			painter.setBrush(QtCore.Qt.NoBrush)
			painter.setPen(textColor)
			displayRect = QtCore.QRect(x+3,y,w,h)

			if index.column() == c['preview']:
				self.paintIcons(painter, opt, displayRect, step)
			else:
				self.drawDisplay(painter, opt, displayRect, step)

		painter.setPen(self._gridPen)
		line = QtCore.QLine(x, y, x+w, y)
		painter.drawLine(line)

	def paintIcons(self, painter, opt, displayRect, step):
		offset = 0
		for icon in (qicons.qshot.waiting_to_start,
		             qicons.shotgun.rdy, qicons.shotgun.ip,
		             qicons.qshot.handout,
		             qicons.shotgun.apr,
		             qicons.shotgun.rej,
		             qicons.shotgun.hld,
		             qicons.shotgun.omt,
		             qicons.shotgun.fin):
			painter.drawPixmap(displayRect.x()+offset, displayRect.y()+7,
			                   14, 14, icon.QPixmap)
			offset += 16
		displayRect = QtCore.QRect(displayRect.x()+offset,displayRect.y(),
		                           displayRect.width(), displayRect.height())
		self.drawDisplay(painter, opt, displayRect, step)

	def sizeHint(self, option, index):
		return QtCore.QSize(1, 30)



class QgridColorList(xtree.XTreeWidget):
	listSelectionChanged = QtCore.Signal(object, object)

	def __init__(self, parent, lazy=False):
		super(QgridColorList, self).__init__(parent, delegateClass=Delegate)
		self.DICT = self.__dict__

		self._showHighlights = False
		#self.setMouseTracking(False)
		self._columns = COLUMNS
		c = self._columnNumbers = dict((k[0],i) for i,k in enumerate(self._columns))

		self.setColumnCount(len(self._columns))
		self.setColumnWidth(c['preview'], 250)
		self.setColumnWidth(c['color'], 100)
		self.setColumnWidth(c['color2'], 100)
		self.setColumnWidth(c['textColor'], 60)
		self.setColumnWidth(c['on white'], 60)
		self.setColumnWidth(c['rgb'], 80)
		self.setColumnWidth(c['h'], 30)
		self.setColumnWidth(c['s'], 30)
		self.setColumnWidth(c['v'], 30)
		self.setColumnWidth(c['lightness'], 50)
		self.setColumnWidth(c['textColorScheme'], 50)
		self.setHeaderLabels([x[1] for x in self._columns])

	def loadScheme(self, scheme=None):
		self.clear()

		self._currentScheme = scheme
		colNums = self._columnNumbers

		parentRows = {}
		for parentRow in ('Default', 'Asset','Shot'):
			item = QtGui.QTreeWidgetItem(self)
			item.setData(0, Qt.DisplayRole, parentRow)
			item.setExpanded(True)
			item.setFirstColumnSpanned(True)
			parentRows[parentRow] = item

		for name, data in self._currentScheme.items():
			if name is None:
				name = ''
			color = data['qshotColor']
			lightness = color.qcolor.toHsl().lightness()

			if data['entity_type']:
				parent = parentRows[data['entity_type']]
			else:
				parent = parentRows['Default']

			item = QtGui.QTreeWidgetItem(parent)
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
			item.setData(colNums['textColorScheme'], Qt.DisplayRole, data.textColorScheme)
			item.setFlags( Qt.ItemIsEditable|Qt.ItemIsSelectable|Qt.ItemIsEnabled)


	def isColumnEditingEnabled(self, column):
		return self._columns[column] == 'rgb'

	def mouseDoubleClickEvent(self, event):
		item = self.itemAt(event.pos())
		col  = self.columnAt(event.pos().x())
		if not self._columns[col] == 'rgb':
			step = item.data(0,0)
			color = self._currentScheme[step]
##			newColor = QtGui.QColorDialog.getColor()
##			stepColor = QtGui.QColor(*color['rgb']).rgba()
			newColor = QtGui.QColorDialog().getColor(QtGui.QColor(*color['rgb']), self)
			newColor = newColor.red(),newColor.green(),newColor.blue()
			if newColor != (0, 0, 0):
				COLORCONFIG_STEP.setStepColor(step, newColor)
			self.loadScheme(self._currentScheme)
			##COLORCONFIG_STEP.stepColors(refresh=True)
			QtGui.QApplication.processEvents()
		##self.colorDialog.setCustomColor(0, stepColor)
		return super(QgridColorList, self).mouseDoubleClickEvent(event)

	def selectionChanged(self, deselected, selected):
		self.listSelectionChanged.emit(deselected, selected)

	def selected(self):
		items = self.selectedItems()
		if items:
			step = items[0].data(0,0)
			if step and step not in ('Asset','Shot'):
				return self._currentScheme[step]



import qshot.qt.qtwidgets as qtw
class ColorEditor(QtGui.QMainWindow ):
	def __init__(self, parent, project='Default', user_id=0):
		super(ColorEditor, self).__init__(parent)
		if isinstance(project, (int,long,basestring)):
			if isinstance(project, basestring) and project.lower()=='default':
				self.project = 'default'
			else:
				self.project = cache.ProjectCache.get(project)
		else:
			self.project = project_
		self.user_id = user_id

		self.setWindowIcon(qicons.icons.colorwheel.QIcon)
		self.setWindowTitle('Color Editor (this doesnt work at all - sorry)')
		set_windows_app_id('ColorEditor')
		self.DICT = self.__dict__
		self.colorConfig = COLORCONFIG_STEP
		self.buildWindow()

	def buildWindow(self):
		self.centralwidget = QtGui.QWidget(self)
		self.setCentralWidget(self.centralwidget)

		self.colorList = QgridColorList(self)
		self.colorConfig.loadPROJECTSPECIFIC(self.project, self.user_id)
		self.colorList.loadScheme(self.colorConfig._currentSchemeFucker)

		self.colorList.listSelectionChanged.connect(self.listSelectionChanged)
		self.commandPanel = ColorCommandPanel(self)
		self.commandPanel.command.connect(self.command)

		self.lay = QtGui.QVBoxLayout(self.centralwidget)
		#colors = self.colorConfig.stepColors()

		self.lay2 = QtGui.QHBoxLayout()

		# Project combo
		self.comboLabel = qtw.Label(self,
	                                text='Project:',
	                                parentLayout=self.lay2)
		self.projectCombo = qtw.ComboBox(self, parentLayout=self.lay2)
		self.projectCombo.addItem('default')
		for prj in cache.ProjectCache.get_active_projects():
			self.projectCombo.addItem(prj.code)
		if self.project != 'default':
			qth.setComboValue(self.projectCombo, self.project.code,
			                  blockSignals=True, addMissing=True)
		self.projectCombo.currentIndexChanged.connect(self.switchScheme)


		# Scheme combo
		self.comboLabel = qtw.Label(self, text='Select Scheme:',
		                            parentLayout=self.lay2)
		self.combo = qtw.ComboBox(self, parentLayout=self.lay2)
		self.combo.currentIndexChanged.connect(self.switchScheme)


		self.saveSchemeButton = qtw.PushButton(self, text='Save',
		                                       enabled=False,
		                                       clicked=self.saveScheme,
		                                       parentLayout=self.lay2)

		self.saveSchemeAsButton = qtw.PushButton(self, text='Save As',
		                                         clicked=lambda: self.saveScheme(saveAs=True),
		                                         parentLayout=self.lay2)

		self.restorSchemeButton = qtw.PushButton(parent=self,
		                                         text='Restore',
		                                         enabled=False,
		                                         clicked=self.restoreScheme,
		                                         parentLayout=self.lay2)
		self.lay2.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                    QtGui.QSizePolicy.Minimum))
		self.reloadButton = qdebug.widgets.makeReloadButton(self, self.lay2)
		self.wingButton = qdebug.widgets.makeWingButton(self, self.lay2)

		#self.lay.addWidget(self.combo)
		self.lay.addLayout(self.lay2)
		self.lay.addWidget(Separator(self))

		self.lay.addWidget(self.colorList)
		self.centralwidget.setLayout(self.lay)
		self.lay.addWidget(self.commandPanel)

		self.fill()
		self.resize(800,600)

	def fill(self, selectScheme=None):
		self.combo.blockSignals(True)
		self.combo.clear()
		for name in self.colorConfig._scheme_order:
			self.combo.addItem(name)
		if selectScheme:
			qth.setValue(self.combo, selectScheme)
		else:
			qth.setValue(self.combo, self.colorConfig._currentSchemeFucker._code)
		self.combo.blockSignals(False)

	def setProject(self):
		self.project = self.projectCombo.currentText()
		if self.project != 'default':
			self.project = cache.ProjectCache.get(self.project)
		return self.project

	def switchScheme(self, schemeName=''):
		currentProject = self.project
		self.setProject()
		if not schemeName or isinstance(schemeName, int):
			schemeName = qth.getComboValue(self.combo)

		if self.project != currentProject:
			COLORCONFIG_STEP.loadPROJECTSPECIFIC(self.project, self.user_id)
		else:
			# Redundant, except when having savwd a new scheme
			COLORCONFIG_STEP.loadPROJECTSPECIFIC(self.project, self.user_id, schemeName)

		self.colorList.loadScheme(COLORCONFIG_STEP._currentSchemeFucker)
		if self.project != currentProject:
			self.fill(COLORCONFIG_STEP._default_scheme)
		else:
			self.fill()
		QtGui.QApplication.processEvents()

	def restoreScheme(self):
		currentScheme = self.colorList._currentScheme
		self.colorList._currentScheme = None
		#COLORCONFIG_STEP.SCHEMES[currentScheme].FORCE_REFRESH = True
		del(self.colorConfig.SCHEMES[currentScheme])
		self.colorList.loadScheme(scheme=currentScheme)
		self.saveSchemeButton.setEnabled(False)

	def saveScheme(self, saveAs=False):
		class NewNameDialog(QtGui.QDialog):
			def __init__(self, parent, name):
				super(NewNameDialog, self).__init__(parent)
				lay = QtGui.QVBoxLayout(self)
				self.setLayout(lay)

				self.label = QtGui.QLabel('Cannot overwrite the default color schemes.\nPlease use a different name.', self)
				self.idBox = QtGui.QLineEdit(self)
				self.idBox.setText(name)
				lay.addWidget(self.label)
				lay.addWidget(self.idBox)

				self.buttonBox = QtGui.QDialogButtonBox(self)
				#self.buttonBox.setOrientation(Qt.Vertical)
				self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel)
				self.buttonBox.accepted.connect(self.accept)
				self.buttonBox.rejected.connect(self.reject)
				lay.addWidget(self.buttonBox)

			def accept(self):
				name = self.idBox.text()
				doSave(name)
				super(NewNameDialog, self).accept()

		def doSave(newName):
			self.colorConfig.save(self.project, self.user_id,
			                      self.colorConfig._currentSchemeFucker._code, newName)
			self.switchScheme(newName)

		schemeName = self.colorConfig._currentSchemeFucker._code
		if schemeName in self.colorConfig._protected_schemes:
			i = 0
			while 1:
				if schemeName[-1].isdigit():
					num = int(schemeName[-1]) + 1
					schemeName = schemeName[:-1] + str(num)
				else:
					schemeName += ' 1'
				print(i, schemeName)
				if schemeName not in self.colorConfig.schemeOrder:
					break
				i += 1
				if i>100:
					raise Exception('Too many iterations on scheme name')
			dlg = NewNameDialog(self, schemeName)
			dlg.exec_()
		elif saveAs:
			dlg = NewNameDialog(self, schemeName)
			dlg.exec_()
		else:
			doSave(schemeName)


	def command(self, what):
		cl = self.colorList
		slected = cl.selected()
		step = slected.step
		if what=='copy':
			color = cl._currentScheme[step]
			self.COPY = color.rgb, color.textColorScheme
			self.commandPanel.ui.pasteButton.setEnabled(True)
		elif what=='paste':
			COLORCONFIG_STEP.setStepColor(step, self.COPY[0])
			COLORCONFIG_STEP.setTextColor(step, self.COPY[1])
			cl.loadScheme(cl._currentScheme)
		elif what=='darkText':
			COLORCONFIG_STEP.setTextColor(step, 'lightbg')
			cl.loadScheme(cl._currentScheme)
		elif what=='lightText':
			COLORCONFIG_STEP.setTextColor(step, 'darkbg')
			cl.loadScheme(cl._currentScheme)


	def listSelectionChanged(self, deselected, selected):
		self.saveSchemeButton.setEnabled(self.colorList._currentScheme._changed)
		self.restorSchemeButton.setEnabled(self.colorList._currentScheme._changed)
		colorEntry = self.colorList.selected()
		if colorEntry:
			self.commandPanel.setEnabled(True)
			if colorEntry.textColorScheme=='lightbg':
				self.commandPanel.ui.darkTextRB.setChecked(True)
			else:
				self.commandPanel.ui.lightTextRB.setChecked(True)
		else:
			self.commandPanel.setDisabled(True)


class ColorCommandPanel(QtGui.QWidget):
	command = QtCore.Signal(str)
	def __init__(self, parent):
		super(ColorCommandPanel, self).__init__(parent)
		import qshot.ui.colorEditor_ui as ui
		self.ui = ui.Ui_Form()
		self.ui.setupUi(self)
		self.ui.copyButton.clicked.connect(lambda: self.command.emit('copy'))
		self.ui.pasteButton.clicked.connect(lambda: self.command.emit('paste'))
		self.ui.darkTextRB.clicked.connect(lambda: self.command.emit('darkText'))
		self.ui.lightTextRB.clicked.connect(lambda: self.command.emit('lightText'))


if __name__=='__main__':
	app = QtGui.QApplication([])
	dlg = ColorEditor(None)
	dlg.show()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(dlg)
	app.exec_()