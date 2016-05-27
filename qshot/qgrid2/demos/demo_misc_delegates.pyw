# -*- coding: utf-8-*-
import sys, os
from random import randint
#from qscripts_config import icondir

from qshot.qt import QtCore, QtGui

from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.icons2  as qicons
#import gui as gui
icons = [(name, icon) for (name, icon) in qicons.filetypes.items()]
COLUMNS = [{
        'name': 'row',
        'delegate': 'rownumber',
        'singleClick': True
    },{
        'name': 'rating',
        'datatype': 'int',
        'delegate': 'rating',
        'editable': True,
        'maximum': 4
    },{
        'name': 'link',
        'datatype': 'link',
        'width': 100
    },{
        'name': 'checkbox',
        'datatype': 'bool',
        #'valign': 'top',
        'iconOn':    r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_on.png',
        'iconOff':   r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_off.png',
        #'hoverImage': iconpath + '/yellow.png',
        'editable': True
    },{
        'name': 'iconCombo',
        'delegate': 'IconCombo',
        'width': 50,
        'datatype': 'list',
        'values': icons
        #'combo':{
        #    'minimumWidth': 50
        #    },
    },{
        'name': 'shotname',
        'datatype': 'text',
        'delegate': 'shot',
        'editable': False
    }]


DATA = []
for i in range(15):
	y = (i+1)
	DATA.append({
	    'row': i,
	    'rating': randint(0,5),
	    'checkbox': randint(0,1),
	    'icons': icons[randint(0, (len(icons)-1))],
	    'link': '<a href="x">s%03d</a> <a href="x">s002</a> <a href="x">s%03d</a><br>' % (y,y),
	    #'iconCombo': qicons.filetypes[qicons.filetypes.keys()[randint(0, len(qicons.filetypes)-1)]],
	    'shotname': '001.0_s%03d' % y
	})

# ------------------------------------------------------------------------------

from qshot.qgrid.controller import Controller
#from qshot.qgrid._dependencies.window2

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
			columnConfig = COLUMNS,
		    #globalGridConfig = {'showGridLines': True, 'hoverCells': True}
		)

		self.verticalLayout.addWidget(self.grid.VIEW)
		self.resize(1100, 800)


	def linkClicked(self, url):
		#url = str(url.toString())
		self.show
		print(url)
		self.setCursor(Qt.ArrowCursor)


if __name__=='__main__':
	#app = QtGui.QApplication([])
	from qshot.qt.launch import launch

	#from qshot.qgrid._dependencies.window2 import launch, applyScheme, DarkScheme
	#DarkScheme().generateScheme()
	launch(DemoWindow, dark=True)