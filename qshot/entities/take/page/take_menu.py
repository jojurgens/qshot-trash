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
import qshot.entities.take.page.take_actions as take_actions
if CONFIG.debug['reload_menu']:
	reload(qshot.gui.menus)

TAKE_RESIZE = False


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

		if not self.parent_is_subtab():
			self.makeAction("Jump to ShotList",
				            self.jump_to_shotlist,
				            icon = qicons2.arrow.thin_left_12)
		self.addSeparator()

		self.setup_folder_actions()
		self.addSeparator()

		self.makeAction('Refresh Take Data',
		                self.scan_scene,
		                icon = qicons2.actions.search,
		                tooltip = """
Count files on disk and extract the number of frames
currently in the Xsheet. Also generates thumbnail
the first time it is run on a take.

The update process is usually run automatically
every 5 minutes, so you only need to do this if Qshot
isn't updating the take data"""[1:])

		self.makeAction('Refresh Thumbnail',
		                self.refresh_thumbnails,
		                icon = qicons.gui.thumbnail_refresh)

##		self.makeAction('Set as Main Take',
##		                self.set_as_main_take,
##		                icon = qicons.gui.checkbox_12_green)
		self.addSeparator()

		if TAKE_RESIZE:
			self.makeAction('Imagemagick Resize',
				            self.convert_take,
				            icon = qicons2.qshot.processing)
		self.makeAction('Submit Nuke Denoise',
		                self.submit_denoise,
		                icon = qicons2.apps.nuke)
		if TAKE_RESIZE:
			self.makeAction('Compare Resize/Denoise',
			                self.rv_compare,
			                icon = qicons2.apps.rv)
		self.addSeparator()
		self.makeAction('Copy to Server',
		                self.move_to_server,
		                icon = qicons.actions.move_files)

		# BeyondCompare
		tip = """
Compare the contents of the local shoot folder with what's
on the server. You need to install BeyondCompare for this to work."""[1:]
##		if 'qshot-dev' in __file__:
##			tip += '\n\nself.beyond_compare > qshot.sm.footage.move_takes.beyond_compare()'
		self.makeAction('Compare Local/Server',
		                self.beyond_compare,
		                icon = qicons.apps.beyond_compare,
		                tooltip = tip)
		self.addSeparator()

		import qshot.entities.shot.page.shot_actions as shot_actions
		shot_actions.solan_search_for_comp_versions(self)
		
	# moved in 3.0
	def submit_denoise(self, *x):
		takes = [slected.sourcedata for slected in self.selected]
		errors, result = take_actions.submit_denoise(takes)
		text = ''
		if errors:
			text = (errors + '\n\n' + result) if result else errors
			QtGui.QMessageBox.warning(self, 'Submit Denoise', text,
			                          QtGui.QMessageBox.Ok)
		elif result:
			QtGui.QMessageBox.information(self, 'Submit Denoise', result,
			                          QtGui.QMessageBox.Ok)

	if TAKE_RESIZE:
		def rv_compare(self, *x):
			import qshot.programs.dragon.paths as dragpaths
			for slected in self.selected:
				take = slected.sourcedata
				paths = dragpaths.get_paths(**take)
				resized  = paths['exposure_dir']+'_exr/'+paths['frame_name'][:-3]+'.exr'
				denoised = paths['plate_dir'] / paths['plate_name'][:-3]+'.exr'
				cmd = ('"C:/qvisten_pipeline/programfiles/rv/bin/rv.exe" '
			           ' "%s" "%s" -wipe') % (resized, denoised)
				print cmd
				import subprocess
				process = subprocess.Popen(cmd)


	# moved in 3.0
	def beyond_compare(self):
		take = self.first.sourcedata
		import qshot.sm.footage.move_takes as move_takes
		move_takes.beyond_compare(take['projectname'],'',
		                          take['shotname'],
		                          take['machine'])


	def jump_to_shotlist(self, *x):
		sequence_ids = [q.sourcedata['sequence_id'] for q in self.selected]
		shot_ids = [q.sourcedata['Shot>id'] for q in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot',
		                                     'shot_ids': shot_ids,
		                                     'sequences': sequence_ids})
	def get_paths(self):
		take = self.first.sourcedata
		import qshot.programs.dragon.paths as dragpaths
		return dragpaths.get_paths(**self.first.sourcedata)


	def setup_folder_actions(self):
		self.__debug('')
		#paths = self.get_paths()

		makeAction(self, 'Open Shot Folder',
		           lambda: take_actions.open_shot_folder(self, self.selectedEntities()),
		           icon = qicons.filetype_folder_open,
		           tooltip = 'Open the main shot folder on the server, if it exists.')

		ac = makeAction(self, 'Open Take Folder',
		           lambda: self.signal_command.emit('open_dir_signalBanana', {}),
		           #single_selection_only = False,
		                icon = qicons2.apps.dragon_framefolder_16,
		                tooltip = """
Open the DragonFrame dgn folder - from the
shooting folder on the SMunit, or from the
server if the take has been copied/moved there."""[1:])


	if TAKE_RESIZE:
		def convert_take(self, *x):
			self.parent().setCursor(Qt.BusyCursor)
			self._singleShotTimer = QtCore.QTimer.singleShot(5000,
				                    lambda: self.parent().setCursor(Qt.ArrowCursor))
			import qshot.apps.sm_raw_to_exr.convert_frames as conv
			for sel in self.selected:
				conv.main(sel.sourcedata['id'])
			self.parent().setCursor(Qt.ArrowCursor)
			self.parent().showPopupMessage('Submitted conversions jobs to Qube', 2000)


	# moved in 3.0
	def scan_scene(self, *x):
##		if 'qshot-dev' in __file__:
##			import qshot.sm.footage.scan_footage as scan
##		else:
##			import qshot.programs.dragon.scan_scene as scan

		import qshot.sm.footage.scan_footage as scan
		results =  {}
		for row in self.selected:
			take, changed = scan.scan_takedir(row.sourcedata)
			if changed:
				results[take.code] = changed
			self.signal__reload_data.emit()
		if results:
			text = []
			for t, lines in results.items():
				text.append(t)
				text.append('\n'.join(lines))
			QtGui.QMessageBox.information(self, 'Refreshed Takes',
			                              '\n'.join(text),
			                              QtGui.QMessageBox.Ok)
		else:
			QtGui.QMessageBox.information(self, 'Refreshed Takes',
			                              'No Changes',
			                              QtGui.QMessageBox.Ok)



	def refresh_thumbnails(self, *x):
		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		for t in self.selected:
			scan.scan_takedir(t.sourcedata, refresh_thumbnail=True)
			self.signal__reload_data.emit()

	def after_save_callback_hack(self, grid, data, **kwargs):
		self

	def set_as_main_take(self, *x):
		self.emit_save('main', True, after_save_NEW_callback=self.after_save_callback_hack)


	def move_to_server(self, *x):
		import qshot.sm.footage.move_takes as move
		shotnames = set([x['shotname'] for x in self.selectedEntities()])
		projectname = self.selectedEntities()[0]['projectname']
		for shotname in shotnames:
			move.submit_move_job(projectname, shotname)
		QtGui.QMessageBox.information(self, 'Move Takes', 
		                              'Submitted %i move job%s to Qube' \
		                              % (len(shotnames), ['','s'][len(shotnames)>1]),
							  QtGui.QMessageBox.Ok)

