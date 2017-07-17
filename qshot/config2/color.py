import qshot.core
from qshot import odict as _odict
from qshot.qt import QtGui,QtCore,Qt
from qshot.qt.color import Color2
SCHEME = qshot.core.SCHEME

if SCHEME=='light':
	import _scheme_light.colors_light as _colorconfig
	import _scheme_light.stylesheet_light as stylesheet
	import qshot.configg.colors.dark_stylesheet as stylesheetOld
	from _scheme_light.colors_light import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_light.colors_light import COLORS3 as _COLORS
	from _scheme_light.colors_light import COLORS3 as COLORS3
else:
	import _scheme_dark.colors_dark as _colorconfig
	import _scheme_dark.stylesheet_dark as stylesheet
	import qshot.configg.colors.dark_stylesheet as stylesheetOld
	from _scheme_dark.colors_dark import (_BASE, _WINDOW, COLORS3, miscColors)
	from _scheme_dark.colors_dark import COLORS3 as _COLORS
	from _scheme_dark.colors_dark import COLORS3 as COLORS
def css_color(color):
	if isinstance(color, (int,long)):
		return 'rgb(%s,%s,%s)' % (color,color,color)
	elif isinstance(color, (tuple, list)):
		return 'rgb(%s,%s,%s)' % (color[0],color[1],color[2])
	else:
		return color


for k in dir(stylesheet):
	value = getattr(stylesheet, k)
	if isinstance(value, basestring):
		setattr(stylesheet, k, value.replace('BASE', css_color(COLORS3['base_rgb'])))

BUTTON_CSS = {
    'blue': """
        QPushButton {
        padding: 7px;
        font-weight: bold;
        background: #4479BA;
        color: #FFF;
        border: solid 1px #20538D;
        border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
        }""",
    'grey': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(100,100,100);
            color: #FFF;
            border: solid 1px #20538D;
            border-radius: 4px;
        }
        QPushButton::hover {
            background: orange;
            color: black;
        }
        QPushButton::checked {
            background: #4479BA;
            color: white;
         }""",

    'disabled': """
        QPushButton {
            padding: 7px;
            font-weight: bold;
            background: rgb(110,110,110);
            color: rgb(150,150,150);
            border: solid 1px #20538D;
            border-radius: 4px;
         }""",

    'menuIndicator': """
        QPushButton::menu-indicator {{
            subcontrol-origin: padding;
            subcontrol-position: right center;
            left:21px;
            right:21px;
        }}"""}


def buttonStyle(what, radius=2, padding=4, paddingSide=6, color=80):
	BUTTSTYLE = ("""
        QPushButton {{
        	padding-top: {padding}px;
        	padding-bottom: {padding}px;
        	padding-left: {paddingSide}px;
        	padding-right: {paddingSide}px;
        	font-size:11px;
        	background: rgb({color},{color},{color});
        	color: #FFF;
        	border: 1px solid #373737;
        	border-radius: {radius}px;
         }}
        QPushButton::hover {{
        	background: rgb(90,90,90);
        	border-top: 1px solid rgb(57,81,114);
        	border-bottom: 1px solid rgb(57,81,114);
         }}
        QPushButton::pressed {{
        	background: rgb(95,95,95);
        	border: 1px solid rgb(57,81,114);
         }}
        QPushButton::menu-indicator {{
        	subcontrol-origin: padding;
        	subcontrol-position: right center;
        	left:21px;
        	right:21px;
        }}""".format(**locals()))
	return BUTTSTYLE

class ColorConfig(object):
	##for k, v in self.COLORS3._stepColorsConfig.items():
	##	print "_stepColorsConfig['%s']       = {'rgb': %s}" % (k,v['rgb'])
	_qubeHostColors = {}
	_qubeHostColorsConfig = _colorconfig._qubeColorsConfig
	_stepColors = {}
	_stepColorsConfig = _colorconfig._stepColorsConfig
	_accordion = {}


	@classmethod
	def makeConfig(self, k, rgb):
		c = Color2(rgb).hsvChange(0, 10, 10)
		data = {'code':  k,
		        'color': c,
		        'hsv':   c.hsv,
		        'colorDarker':        c.hsvChange(0, 0, -5),
		        #'colorBrighter':      c.hsvChange(0, 0, 5),
		        'colorHover':         c.hsvChange(0, 10, 10),
		        'colorSelected':      c.hsvChange(0, 20, 20),
		        'colorSelectedDark':  c.hsvChange(0, 20, 15),
		        #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
		        #'colorSelectedHover': c.hsvChange(0, 30, 25),
		        'qbrush':   c.qbrush,
		        'qcolor':   c.qcolor}
		data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, 10)
		data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, 10)
		for k in ('colorDarker',  'colorHover',
                  'colorSelected', 'colorSelectedHover',
                  'colorSelectedDark', 'colorSelectedHoverDark'):
			data[k.replace('color','qbrush')] = data[k].qbrush
		return data


	@classmethod
	def stepColors(self, refresh=False):
		if not self._stepColors or refresh:
			self._stepColors = self._stepColorsConfig.copy()

			for k, data in self._stepColors.items():
				_colorconfig = self.makeConfig(k, data['rgb'])
				data.update(_colorconfig)
				##c = Color2(data['rgb']).hsvChange(0, 10, 10)
				##data.update({'code':  k,
				##	         'color': c,
				##	         'hsv':   c.hsv,
				##	         'colorDarker':        c.hsvChange(0, 0, -5),
				##	         #'colorBrighter':      c.hsvChange(0, 0, 5),
				##             'colorHover':         c.hsvChange(0, 10, 10),
				##	         'colorSelected':      c.hsvChange(0, 20, 20),
				##	         'colorSelectedDark':  c.hsvChange(0, 20, 15),
				##	         #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
				##	         #'colorSelectedHover': c.hsvChange(0, 30, 25),
				##	         'qbrush':   c.qbrush})
				##data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, 10)
				##data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, 10)
				##for k in ('colorDarker',  'colorHover',
				##          'colorSelected', 'colorSelectedHover',
				##          'colorSelectedDark', 'colorSelectedHoverDark'):
				##	data[k.replace('color','qbrush')] = data[k].qbrush
		return self._stepColors


	@classmethod
	def qubeHostColors(self, refresh=False):
		if not self._qubeHostColors or refresh:
			self._qubeHostColors = self._qubeHostColorsConfig.copy()

			for k, data in self._qubeHostColors.items():
				_colorconfig = self._makeQubeColorConfig(k, data['rgb'])
				data.update(_colorconfig)
		return self._qubeHostColors

	@classmethod
	def _makeQubeColorConfig(self, k, rgb):
		# Qube page uses bright colors, so we need to do highlight colors differently
		c = Color2(rgb).hsvChange(0, 10, 10)
		brightnessChange = -10
		if k=='idle':
			brightnessChange = -20
		data = {'code':  k,
		        'color': c,
		        'hsv':   c.hsv,
		        'colorDarker':        c.hsvChange(0, 0, -5),
		        #'colorBrighter':      c.hsvChange(0, 0, 5),
		        'colorHover':         c.hsvChange(0, 10, brightnessChange+2),
		        'colorSelected':      c.hsvChange(0, 20, brightnessChange),
		        'colorSelectedDark':  c.hsvChange(0, 20, brightnessChange-8),
		        #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
		        #'colorSelectedHover': c.hsvChange(0, 30, 25),
		        'qbrush':   c.qbrush,
		        'qcolor':   c.qcolor}
		data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, -10)
		data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, -10)
		for k in ('colorDarker',  'colorHover',
                  'colorSelected', 'colorSelectedHover',
                  'colorSelectedDark', 'colorSelectedHoverDark'):
			data[k.replace('color','qbrush')] = data[k].qbrush
		return data

	@classmethod
	def accordion(self, refresh=False):
		if not self._accordion or refresh:
			self._accordion = _colorconfig.accordion
		return self._accordion




def show_colorconfigGui(parent=None):
	import qshot.qt.projexui
	import projexui.widgets.xtreewidget.xtreewidget as xtree

	class QgridColorDelegate(xtree.XTreeWidgetDelegate):
		def __init__(self, parent):
			super(QgridColorDelegate, self).__init__(parent)
			self._white = QtGui.QBrush(QtGui.QColor('white'))
			self._grey = QtGui.QBrush(QtGui.QColor('grey'))
			self.COLORS3 = Colors.stepColors()

		def paint(self, painter, opt, index):
			super(QgridColorDelegate, self).paint(painter, opt, index)

			tree = self.parent()
			item = tree.itemFromIndex(index)
			index.data(QtCore.Qt.CheckStateRole)
			rect = opt.rect
			x,y,w,h = (opt.rect.x(), opt.rect.y(),
			           opt.rect.width(), opt.rect.height())
			if index.column() in (0,1):# and tree.selectionModel().isSelected(index):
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

	class QgridColorList(xtree.XTreeWidget):

		def __init__(self, parent, colors):
			super(QgridColorList, self).__init__(parent, delegateClass=QgridColorDelegate)
			self._showHighlights = False
			#self.setMouseTracking(False)
			self._columns = ['color',
			                 'color2',
			                 'textColor',
			                 'on white',
			                 'rgb',
			                 'h','s','v',
			                 'lightness']
			self._columnNumbers = colNums = \
			    dict((k,i) for i,k in enumerate(self._columns))

			widget = self
			widget.setColumnCount(7)
			widget.setColumnWidth(0, 120)
			widget.setColumnWidth(1, 120)
			widget.setColumnWidth(2, 50)
			widget.setColumnWidth(3, 50)
			widget.setColumnWidth(4, 80)
			widget.setColumnWidth(5, 30)
			widget.setColumnWidth(6, 30)
			widget.setColumnWidth(7, 30)
			widget.setHeaderLabels(self._columns)
			self.COLORS3 = colors

			for name, data in colors.items():
				color = data['color']
				lightness = color.qcolor.toHsl().lightness()

				item = QtGui.QTreeWidgetItem(widget)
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
				color = self.COLORS3[step]
				#newColor = QtGui.QColorDialog.getColor()
				stepColor = QtGui.QColor(*color['rgb']).rgba()
				newColor = QtGui.QColorDialog().getColor(QtGui.QColor(*color['rgb']), self)
				newColor = newColor.red(),newColor.green(),newColor.blue()
				if newColor != (0, 0, 0):
					Colors._stepColorsConfig[step]['rgb'] = newColor
				Colors.stepColors(refresh=True)
				QtGui.QApplication.processEvents()
			#self.colorDialog.setCustomColor(0, stepColor)
			return super(QgridColorList, self).mouseDoubleClickEvent(event)



	dialog = QtGui.QDialog(parent)

	colors = Colors.stepColors()
	widget = QgridColorList(dialog, colors)
	lay = QtGui.QVBoxLayout(dialog)
	lay.addWidget(widget)
	dialog.setLayout(lay)

	dialog.resize(700,250)
	if not parent:
		from qshot.qt.darkscheme import applyScheme
		applyScheme(dialog)
	dialog.show()
	return dialog



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	dlg = show_colorconfigGui()
	qapp.exec_()
