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


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	export = QtCore.pyqtSignal()
	export_data = QtCore.pyqtSignal(str)
	send_mail = QtCore.pyqtSignal(unicode)
	show_panel = QtCore.pyqtSignal(unicode)
	switch_to = QtCore.pyqtSignal(unicode)

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.__debug('')
		self.setup_rv_actions()
		self.addSeparator()

		self.setup_folder_actions()
		self.addSeparator()
		self.makeAction("Rotate",
	                lambda *x: self.signal_command.emit('ROTATE:180', {}),
	                icon = qicons2.actions.undo_grey_16)
		self.makeAction('Refresh Take Data',
		                self.scan_scene,
		                icon = qicons2.actions.search)
		self.addSeparator()

	def get_paths(self):
		take = self.first.sourcedata
		import qshot.programs.dragon.paths as dragpaths
		reload(dragpaths)
		return dragpaths.get_paths(**self.first.sourcedata)

	def setup_folder_actions(self):
		self.__debug('')
		ff = self.make_folder_action3
		d = self.first['sourcedata']
		try:
			paths = self.get_paths()
		except:
			ff(self, 'Path error', None, None, icon=qicons.firebug, enabled=False)
			return
		#shotfolder = d['path_root'] or self.get_paths()['take']
		takedir = Path(d['path_base'] or self.get_paths()['take_dir'])

		ff(self, 'Open Main Take Folder', takedir,
		   single_selection_only = False,
		   icon = qicons2.apps.dragon_framefolder_16)

	def scan_scene(self, *x):
		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		for t in self.selected:
##			d = t.sourcedata
##			if d['local_shoot'] and d['machine'] != gethostname():
##				QtGui.QMessageBox.critical(self, 'Local shoot',
##				                           'Cannott refresh blablabla\,
##		                           QtGui.QMessageBox.Ok)
			scan.scan_takedir(t.sourcedata,
			                  refresh_thumbnail=True)
			self.signal__reload_data.emit()


