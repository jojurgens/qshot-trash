#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
import qshot
import qshot.qt.all as q
from qshot.qt import Qt

import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.config as CONFIG
import qshot.gui.menus
import qshot.entities.take.page.take_actions as take_actions
import qshot.entities.take.page.take_actions as ac

TAKE_RESIZE = False


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	export = q.Signal()
	export_data = q.Signal(str)
	send_mail = q.Signal(unicode)
	show_panel = q.Signal(unicode)
	switch_to = q.Signal(unicode)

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
		                lambda: ac.scan_scene(self.selectedEntities(), self),
		                icon = qicons2.actions.search)

		self.makeAction('Refresh Thumbnail',
		                self.refresh_thumbnails,
		                icon = qicons.gui.thumbnail_refresh)

##		self.makeAction('Set as Main Take',
##		                self.set_as_main_take,
##		                icon = qicons.gui.checkbox_12_green)
		self.addSeparator()

		self.makeAction('Submit Nuke Denoise',
		                lambda: ac.submit_denoise(self.selectedEntities(), self),
		                icon = qicons2.apps.nuke)
		if TAKE_RESIZE:
			self.makeAction('Imagemagick Resize',
				            self.convert_take,
				            icon = qicons2.qshot.processing)
			self.makeAction('Compare Resize/Denoise',
			                self.rv_compare,
			                icon = qicons2.apps.rv)
		self.addSeparator()
		self.makeAction('Copy to Server',
		                lambda: ac.move_to_server(self.selectedEntities(), self),
		                icon = qicons.actions.move_files)
		self.makeAction('Compare Local/Server',
		                lambda: ac.compare_local_server(self.firstEntity()),
		                icon = qicons.apps.beyond_compare)
		self.addSeparator()

		import qshot.entities.shot.page.shot_actions as shot_actions
		shot_actions.solan_search_for_comp_versions(self)
<<<<<<< HEAD

##	def submit_denoise(self, *x):
##		takes = [slected.sourcedata for slected in self.selected]
##		errors, result = ac.submit_denoise(takes)
##		text = ''
##		if errors:
##			text = (errors + '\n\n' + result) if result else errors
##			q.QMessageBox.warning(self, 'Submit Denoise', text,
##			                          q.QMessageBox.Ok)
##		elif result:
##			q.QMessageBox.information(self, 'Submit Denoise', result,
##			                          q.QMessageBox.Ok)
##		if err:
##			QtGui.QMessageBox.warning(self, 'Error', errors,
##			                          QtGui.QMessageBox.Ok)
##
##		import qshot.apps.sm_raw_to_exr.denoise as denoise
##		ids = []
##		for slected in self.selected:
##			take = slected.sourcedata
##			jobs = denoise.submit(take)
##			ids.extend(map(str, jobs))
##		QtGui.QMessageBox.information(self, 'Happy SeaTurtle',
##		                              'Submitted %i Qube job(s) %s'\
##		                              % (len(ids), ', '.join(ids)),
##							  QtGui.QMessageBox.Ok)
=======
		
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
>>>>>>> compatibility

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


<<<<<<< HEAD
=======
	# moved in 3.0
	def beyond_compare(self):
		take = self.first.sourcedata
		import qshot.programs.dragon.move_takes as move_takes
		reload(move_takes)
		move_takes.beyond_compare(take['projectname'],'',
		                          take['shotname'],
		                          take['machine'])


>>>>>>> compatibility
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
		           icon = qicons.filetype_folder_open)
		makeAction(self, 'Open Take Folder',
		           lambda: self.signal_command.emit('open_dir_signalBanana', {}),
		           #single_selection_only = False,
		           icon = qicons2.apps.dragon_framefolder_16)


	if TAKE_RESIZE:
		def convert_take(self, *x):
			self.parent().setCursor(Qt.BusyCursor)
			self._singleShotTimer = q.QTimer.singleShot(5000,
				                    lambda: self.parent().setCursor(Qt.ArrowCursor))
			import qshot.apps.sm_raw_to_exr.convert_frames as conv
			for sel in self.selected:
				conv.main(sel.sourcedata['id'])
			self.parent().setCursor(Qt.ArrowCursor)
			self.parent().showPopupMessage('Submitted conversions jobs to Qube', 2000)


<<<<<<< HEAD
=======
	# moved in 3.0
	def scan_scene(self, *x):
		import qshot.programs.dragon.scan_scene as scan
		for t in self.selected:
			scan.scan_takedir(t.sourcedata,
			                  refresh_thumbnail=False)
			self.signal__reload_data.emit()


>>>>>>> compatibility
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
		import qshot.programs.dragon.move_takes_qube as move
		shotnames = set([row.sourcedata['code'][:13] \
		                      for row in self.selected])
		for shotname in shotnames:
			move.submit_move_job(shotname)

