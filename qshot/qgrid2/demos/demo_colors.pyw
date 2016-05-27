# -*- coding: utf-8-*-
import sys, os
from qscripts_config import icondir

from qshot.qt import QtCore, QtGui
from random import randint

# modify sys.path for this Python session, so that this version of qshot will load
if os.name=='posix':
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qpath/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qshot/qshot_1_5_3/')
else:
	here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
	for i, p in enumerate(sys.path):
		if 'qshot' in p and here not in p:
			sys.path[i] = here
			print "sys.path[%i] = '%s'" % (i, here)
			break
	if not any(['qshot' in x for x in sys.path]):
		sys.path.append(here)
		print "sys.path[%i] = '%s'" (i, here)

from qshot.qt.color import Color2



COLUMNS = [{
        'name': 'rgb',
        'datatype': 'str',
        'editable': False,
        'min': 10,
        'max': 20,
        'default': 11,
        'width': 80,
        'textColor': Color2('gray'),
        'tooltip': 'Random color set using Color class - eg Color(12,18,223)',
       # 'backgroundColor': ([(242, 227, 225), (36,50,38)],
       #                     [(237, 219, 216), (33,45,32)])
    },{
        'name': 'hsv',
        'datatype': 'str',
        'editable': False,
        'min': 10,
        'max': 20,
        'default': 11,
        'width': 80,
        'textColor': Color2('gray'),
        'tooltip': 'Random color set using Color class. Same value as previous column, but using hsv instead of rgb. For example, Color(12,18,223, hsv=True)',
       # 'backgroundColor': ([(242, 227, 225), (36,50,38)],
       #                     [(237, 219, 216), (33,45,32)])
    },
##    {
##        'name': 'backgroundColor1',
####        'datatype': 'int',
####        'editable': True,
####        'min': 10,
####        'max': 20,
####        'default': 11,
##        'backgroundColor': ([(228, 228, 240), (36,42,51)],
##                            [(222, 222, 240), (31,37,44)])
##    },
    {
        'name': 'textColor1',
        'datatype': 'text',
        'editable': True,
        'textColor': Color2([(228,242,225), (60,254,254)])
    }, {
        'name': 'textColor2',
        'datatype': 'text',
        'editable': True
    },{
        'name': 'backgroundColor1',
        'datatype': 'str',
        'editable': False,
        'COLOR2': True,
        'backgroundColor': ([(228,242,225), (50,36,48)],
	                         [(219,237,216), (44,32,45)]),

        'tooltip': """Background color set in column config. This way of setting color will be decrepated. For example:<pre>{
    'name': 'int',
    'datatype': 'int',
    'backgroundColor': ([(228,242,225), (50,36,48)],
                        [(219,237,216), (44,32,45)])
}</pre>""",
    },{
        'name': 'backgroundColor2',
        'datatype': 'str',
        'editable': False,
        'COLOR2': True,
        'backgroundColor': Color2([(242, 227, 225), (36,50,38)]),
        'tooltip': """Background color set in column config. For example:<pre>{
    'name': 'int',
    'datatype': 'int',
    'backgroundColor': Color2([(242, 227, 225), (36,50,38)])
}</pre>""",
    },{
        'name': 'qtcolor',
        'datatype': 'str',
        'editable': False,
        'textColor': Color2('gray'),
        'tooltip': """Color set using standard named Qt colors as part of cell data dict. For example:<pre>
{'value': 'darkBlue1',    'backgroundColor': 'darkBlue'}
{'value': 'darkBlue2',    'backgroundColor': Color2('darkBlue')}
{'value': 'darkBlue3',     'backgroundColor': QtCore.Qt.darkBlue}</pre>"""}]


qtcolors = [
    {'value': 'darkBlue',    'backgroundColor': 'darkBlue'},
    {'value': 'darkCyan',    'backgroundColor': 'darkCyan'},
    {'value': 'darkGray',    'backgroundColor': Color2('darkGray')},
    {'value': 'darkGreen',   'backgroundColor': Color2('darkGreen')},
    {'value': 'darkMagenta', 'backgroundColor': Color2('darkMagenta')},
    {'value': 'darkRed',     'backgroundColor': QtCore.Qt.darkRed},
    {'value': 'darkYellow',  'backgroundColor': QtCore.Qt.darkYellow},
    {'value': 'gray',        'backgroundColor': QtCore.Qt.gray,      },#'textColor': QtCore.Qt.white},
    {'value': 'black',       'backgroundColor': QtCore.Qt.black},
    {'value': 'cyan',        'backgroundColor': QtCore.Qt.cyan},
    {'value': 'blue',        'backgroundColor': QtCore.Qt.blue},
    {'value': 'green',       'backgroundColor': QtCore.Qt.green,     },#'textColor': QtCore.Qt.white},
    {'value': 'lightGray',   'backgroundColor': QtCore.Qt.lightGray, },#'textColor': QtCore.Qt.white},
    {'value': 'magenta',     'backgroundColor': QtCore.Qt.magenta,   },#'textColor': QtCore.Qt.white},
    {'value': 'red',         'backgroundColor': QtCore.Qt.red,       },#'textColor': QtCore.Qt.white},
    {'value': 'transparent', 'backgroundColor': QtCore.Qt.transparent},
    {'value': 'white',       'backgroundColor': Color2(QtCore.Qt.white)},
    {'value': 'yellow',      'backgroundColor': Color2(QtCore.Qt.yellow)},
    {'value': 'darkBlue',    'backgroundColor': Color2(QtCore.Qt.darkBlue)},
    {'value': 'darkCyan',    'backgroundColor': Color2(QtCore.Qt.darkCyan)},
    {'value': 'darkGray',    'backgroundColor': Color2(QtCore.Qt.darkGray)},
    {'value': 'darkGreen',   'backgroundColor': Color2(QtCore.Qt.darkGreen)},
    {'value': 'darkMagenta', 'backgroundColor': Color2(QtCore.Qt.darkMagenta)},
]

_data = []
for i in range(len(qtcolors)):
	randColor = (randint(1,255), randint(1,255), randint(1,255))
	_data.append({
	    'rgb': {'value': randColor,
	            'backgroundColor': Color2(randColor)},
	    'hsv': {'value': randColor,
	                   'backgroundColor': Color2(randColor, hsv=True)},
	    'QColor': {'value': qtcolors[i],
	               'backgroundColor': qtcolors[i]},
	    'qtcolor': qtcolors[i],
	    'textColor1': 'Color2([(228,242,225), (60,254,254)])',
	    'textColor2': {'value': qtcolors[i]['value'],
	                  'textColor': Color2(qtcolors[i]['value'])}
	    #'textColor': {'value': qtcolors[i]['value'],
	    #              'textColor': qtcolors[i]['backgroundColor']},
	    #'textColor': {'value': qtcolors[i]['value'], 'textColor': qtcolors[i]['backgroundColor']}
	})

from copy import deepcopy
DATA = []
for i in range(10):
	data = deepcopy(_data)
	DATA.extend(data)
# ------------------------------------------------------------------------------

from qshot.qgrid.controller import Controller

class DemoWindow(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(DemoWindow, self).__init__(parent)

		self.centralwidget = QtGui.QWidget(self)
		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.setCentralWidget(self.centralwidget)

		self.grid = Controller(
		    name = 'qGrid Demo',
			app_id = ['demo', '1'],
			data = DATA,
		    globalGridConfig = {
		        'showGridLines': True,
		        'hoverCells': True
		    },
			columnConfig = COLUMNS)

		self.verticalLayout.addWidget(self.grid.VIEW)
		self.resize(1100, 800)


if __name__=='__main__':
	app = QtGui.QApplication([])
	from qshot.qgrid._dependencies.window2 import launch, applyScheme, DarkScheme
	DarkScheme().generateScheme()
	launch(DemoWindow, dark=True)