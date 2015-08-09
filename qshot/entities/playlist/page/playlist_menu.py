#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
import qshot
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
from qshot import Path
QtCore, QtGui = Qc, Qu


import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.config as CONFIG
import qshot.gui.menus
if CONFIG.debug['reload_menu']:
	reload(qshot.gui.menus)

TAKE_RESIZE = False


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	#def add_items(self):