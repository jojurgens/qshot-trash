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


import qshot.qt.icons as qicons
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

		self.makeAction("Retire Take", self.retire_take, qicons2.actions.kill)

	def retire_take(self, *x):
		import qshot.api.retire as retire
		reply = QtGui.QMessageBox.question(self,
		                                   'Retire Take',
		                                   retire.retire_message('Take', self.first.sourcedata['code']),
		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                   QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.Yes:
			retire.retire_take(self.first.sourcedata)
			self.signal__reload_data.emit()




##	def setup_version_actions(self):
##		versions = [row['sourcedata']['version_latest'] \
##		            for row in self.selected if row['sourcedata']['version_latest']]
##
##		def open_version_folders(versions):
##			if len(versions)>10:
##				self.signal_show_message.emit('warn', 'Too many folders selected',
##				                              'Can\'t open more than 10 folders at a time')
##				return
##				versions = versions[:4]
##
##			for version in versions:
##				pth = Path(version['path_root'],
##					       version['path_base']).parent
##				if pth.exists():
##					pth.startfile()
##
##		def scan_versions():
##			import qshot.gui.misc
##			qshot.gui.misc.scan_versions(self.selected)
##			self.signal_show_message.emit('info', 'Searching',
##			                ('Searching for renders. \n'
##			                 'Refresh the shotlist when the command window closes'))
##
##		self.makeAction('Open Version Folder',
##		                lambda: open_version_folders(versions),
##	                    qicons.filetype_folder_open,
##		                enabled=len(versions))
##
##		self.makeAction('Search for new versions',
##		                scan_versions,
##	                    qicons.actions.search)
##		def export_quicktime(self):
##			import qshot.gui.thumbnail.thumbnail as thumb
##			reload(thumb)
##			thumb.SHOT_export_quciktime(self, [x.sourcedata for x in self.selected])
##
##		self.makeAction("Export Quicktime",
##	                    lambda x: export_quicktime(self),
##	                    icon = qicons.apps.quicktime)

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
		takedir = Path(d['path_root'] or self.get_paths()['take'])
		ff(self, 'Open Main Take Folder', takedir,
		   icon = qicons2.apps.dragon_scenefolder_16)