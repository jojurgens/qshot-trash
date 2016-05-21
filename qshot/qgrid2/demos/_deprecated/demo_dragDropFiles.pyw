#!/usr/bin/python
# -*- coding: utf-8-*-

import sys
import random

from qshot.qt import QtCore, QtGui

from qshot.lib.qpath import Path
sys.path.insert(0, Path(__file__).parent.parent.str)
from gui import *
import ui.editabletreemodel_ui as demoUi
sys.path.pop(0)


COLUMNS = []
for col in 'source destdir destname framerange outfps format quality width gamma threads'.split(' '):
	COLUMNS.append({
        'name': col,
        'name': col,
        'visibility': True
	    # 'width': column_widths.get(col)
    })


class Gugge(TreeGui, demoUi.Ui_MainWindow):
	_app_id = ('qScripts','qTreeDemo3')
	name = 'Icons'

	def __init__(self, parent=None, **kwargs):

		self.window = QtGui.QMainWindow(parent)
		self.gui = demoUi.Ui_MainWindow()
		self.gui.setupUi(self.window)

		super(self.__class__, self).__init__(parent, **kwargs)



def main():

	return Gugge.launch(
	                data =None,
	                dark=True,
	                columns = COLUMNS)

if __name__=='__main__':
	main()