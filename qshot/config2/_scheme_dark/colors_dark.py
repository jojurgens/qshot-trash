from qshot.qt import QtGui,QtCore,Qt
import qshot as _qshot
from qshot import odict as _odict

_BASE = 45     # list background, tab stripe, button borders
_WINDOW = 51   # general background color

if _qshot.EXECUTABLE=='rv':
	_BASE = 45
	_WINDOW = 50

# used by grid, not by gui
_COLORS = {
    # Base (QPalette.Window): Used mostly as the background color for text
    # entry widgets, but can also be used for other painting - such as the
    # background of combobox drop down lists and toolbar handles.
    'base': _BASE,
    'window': _WINDOW,


    # Button: The general button background color. This background can be
    # different from Window as some styles require a different background
    # color for buttons. Not sure if this is in use
    'button': 210,
    'text': 220
}

_blueHighlight = {0: '#394a68', # default
                  1: (68,121,186),
                  2: (76,128,191),
                  3: '#39669d', # rgb(57,102,157)
                  4: '#394a68', # (52,74,104) # steven's color
                  5: '#395984', # middle between 3 and 4
                  6: '#376196'} # middle between 3 and 4

grid = _qshot.sdict(**{
    # colors must be tuples or string - if it's just a single int, Qt named colors will be used
    'gridLines':   _WINDOW-10,
    'rowLight':    _WINDOW-4,
    'rowDark':     _WINDOW-7,

    'text':        _COLORS['text'],
    'rowSelected': _blueHighlight[0],
    'rowHover':    (36,50,87),
    'hoverCells':  (62,76,52),

    'groupRowBackground': (33,33,33),
    'groupRowLine': (72,100,178), #(110,192,255),

    'note:rowLight': (255,251,209),
    'note:rowDark':  (218,234,254),

    'light:rowHover': (255,251,209),
    'light:rowSelected': (218,234,254),

    # `colors_updated_by_gui` will be set by the interactive color editor
    # gui when it's used, to force updating the delegates' cached colors
    'colors_updated_by_gui': False,
})
for k,v in grid.items():
	if isinstance(v, int):
		grid[k] = (v,v,v)


class Colors(object):
	_stepColors = {}
	_stepColorsConfig = _odict()
	#_stepColorsConfig['editorial'] = {'rgb': (50, 60, 97),  'text': 'dark'}
	#_stepColorsConfig['layout']    = {'rgb': (39, 56, 80),  'text': 'dark'}
	#_stepColorsConfig['block']     = {'rgb':(66, 74, 93),   'text': 'dark'}
	#_stepColorsConfig['anim']      = {'rgb':(61, 89, 170),  'text': 'dark'}
##	_stepColorsConfig['editorial'] = {'rgb': (65, 63, 84),  'text': 'dark'}
##	_stepColorsConfig['layout']    = {'rgb': (87, 78, 142),  'text': 'dark'}
##	_stepColorsConfig['block']     = {'rgb':(64, 71, 175),   'text': 'dark'}
##	_stepColorsConfig['anim']      = {'rgb':(55, 99, 156),  'text': 'dark'}
##
##	_stepColorsConfig['cache_anim']= {'rgb': (92, 89, 100),  'text': 'light'}
##	_stepColorsConfig['water']     = {'rgb': (104, 98, 100), 'text': 'dark'}
##
##	_stepColorsConfig['light']     = {'rgb': (110, 87, 84), 'text': 'dark'}
##	_stepColorsConfig['render']    = {'rgb': (100, 85, 58), 'text': 'light'}
##	_stepColorsConfig['comp']      = {'rgb': (113, 108, 76),'text': 'dark'}
##	_stepColorsConfig['vfx']       = {'rgb': (100, 79, 57), 'text': 'dark'}

	_stepStyle = 'muted'
	if _stepStyle=='muted':
		_stepColorsConfig['animatic']  = {'rgb': (52, 60, 60),  'text': 'dark'}
		_stepColorsConfig['editorial'] = {'rgb': (55, 60, 66),  'text': 'dark'}
		_stepColorsConfig['layout']    = {'rgb': (65, 61, 86),  'text': 'dark'}
		_stepColorsConfig['block']     = {'rgb':(73, 73, 100),   'text': 'dark'}
		_stepColorsConfig['anim']      = {'rgb':(68, 85, 110),  'text': 'dark'}
		_stepColorsConfig['shoot']     = _stepColorsConfig['anim'].copy()

		_stepColorsConfig['cache_anim']= {'rgb': (93, 79, 99),  'text': 'light'}
		_stepColorsConfig['water']     = {'rgb': (92, 89, 104), 'text': 'dark'}

		_stepColorsConfig['vfx']       = {'rgb': (63, 96, 92), 'text': 'dark'}
		_stepColorsConfig['light']     = {'rgb': (72, 104, 77), 'text': 'dark'}
		_stepColorsConfig['cleanup']    = {'rgb': (107, 108, 75), 'text': 'light'}
		_stepColorsConfig['render']    = {'rgb': (107, 108, 75), 'text': 'light'}
		_stepColorsConfig['comp']      = {'rgb': (114, 89, 72),'text': 'dark'}
	else: # darkSaturated
		# slightly more saturated
		_stepColorsConfig['editorial'] = {'rgb': (61, 60, 76),  'text': 'dark'}
		_stepColorsConfig['layout']    = {'rgb': (87, 78, 141), 'text': 'dark'}
		_stepColorsConfig['block']     = {'rgb':(54, 99, 156),  'text': 'dark'}
		_stepColorsConfig['anim']      = {'rgb':(64, 71, 175),  'text': 'dark'}

		_stepColorsConfig['cache_anim']= {'rgb': (92, 106, 81), 'text': 'light'}
		_stepColorsConfig['water']     = {'rgb': (92, 106, 81),  'text': 'dark'}

		_stepColorsConfig['vfx']       = {'rgb': (79, 104, 84), 'text': 'dark'}
		_stepColorsConfig['light']     = {'rgb': (108, 72, 92), 'text': 'dark'}
		_stepColorsConfig['render']    = {'rgb': (111, 71, 72), 'text': 'light'}
		_stepColorsConfig['comp']      = {'rgb': (108, 86, 66),'text': 'dark'}

	_stepColorsConfig['default']   = _stepColorsConfig['anim']

	##for k, v in self._colors._stepColorsConfig.items():
	##	print "_stepColorsConfig['%s']       = {'rgb': %s}" % (k,v['rgb'])

	miscColors = {'splitterHandle': (180,180,180)}

	@classmethod
	def stepColors(self, refresh=False):
		if not self._stepColors or refresh:
			from qshot.qt.color import Color2
			self._stepColors = self._stepColorsConfig.copy()

			for k, data in self._stepColors.items():
				c = Color2(data['rgb']).hsvChange(0, 10, 10)
				data.update({'code':  k,
					         'color': c,
					         'hsv':   c.hsv,
					         'colorDarker':        c.hsvChange(0, 0, -5),
					         #'colorBrighter':      c.hsvChange(0, 0, 5),
				             'colorHover':         c.hsvChange(0, 10, 10),
					         'colorSelected':      c.hsvChange(0, 20, 20),
					         'colorSelectedDark':  c.hsvChange(0, 20, 15),
					         #'colorSelectedHoverDark': c.hsvChange(0, 30, 15),
					         #'colorSelectedHover': c.hsvChange(0, 30, 25),
					         'qbrush':   c.qbrush})
				data['colorSelectedHover']     =  data['colorSelected'].hsvChange(0, 10, 10)
				data['colorSelectedHoverDark'] =  data['colorSelectedDark'].hsvChange(0, 10, 10)
				for k in ('colorDarker',  'colorHover',
				          'colorSelected', 'colorSelectedHover',
				          'colorSelectedDark', 'colorSelectedHoverDark'):
					data[k.replace('color','qbrush')] = data[k].qbrush
		return self._stepColors

def showColorConfigGui(parent=None):
	import qshot.qt.projexui
	import projexui.widgets.xtreewidget.xtreewidget as xtree

	class QgridColorDelegate(xtree.XTreeWidgetDelegate):
		def __init__(self, parent):
			super(QgridColorDelegate, self).__init__(parent)
			self._white = QtGui.QBrush(QtGui.QColor('white'))
			self._grey = QtGui.QBrush(QtGui.QColor('grey'))
			self._colors = Colors.stepColors()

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
				bg = self._colors[step]['qbrush']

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
			self._colors = colors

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
				color = self._colors[step]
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
	app = QtGui.QApplication([])
	dlg = showColorConfigGui()
	app.exec_()


task_status = dict(
    wtg  = (180,180,180),
    #ip   = (194,235,197),#beta2
    #ip   = (143,246,132),# strong
    ip   = (180,237,174),
    #hld  = (231,226,181),beta2
    #hld  = (255,247,125),
    hld  = (253,247,145),
    fin  = (185,209,243),
    show_text_color = True,
    show_wtg  = True,
    show_ip   = True,
    show_hld  = True,
    show_fin  = True,
    show_separate_ip_hld = True,
    show_apr_as_fin = True,
    show_status_icons = True
)