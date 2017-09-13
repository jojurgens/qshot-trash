#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
from functools import partial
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
import qshot.help
import qshot.programs.rv.rv as rv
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
		self.makeAction('Compare Selected', # Compare, not Wipe. Alvaro got nervous
				        lambda *x: take_actions.rv_compare(self, 'wipe_selected'),
				        icon = qicons2.apps.rv,
				        enabled = len(self.selected)==2,
				        actionName = 'take_wipe_selected')
		self.makeAction('Compare Denoise/Cleanup',
				        lambda *x: take_actions.rv_compare(self, 'wipe_denoise_cleanup'),
				        icon = qicons2.apps.rv,
				        enabled = len(self.selected)==1,
				        actionName = 'take_denoise_cleanup')
		self.addSeparator()


		self.makeAction('Refresh Take Data',
				        lambda: self.scan_scene(),
				        icon = qicons2.actions.search,
				        actionName = 'take_refresh_take_data')

		self.makeAction('Force Refresh Take Data',
				        lambda: self.scan_scene(force=True),
				        icon = qicons2.actions.search,
				        actionName = 'take_refresh_take_data')

##		self.makeAction('Refresh Thumbnail',
##				        self.refresh_thumbnails,
##				        icon = qicons.gui.thumbnail_refresh)

		self.makeAction('Check Conform',
				        self.check_conform,
				        icon = qicons.qshot.conform,
				        actionName = 'take_check_conform')

##		self.makeAction('Set as Main Take',
##		                self.set_as_main_take,
##		                icon = qicons.gui.checkbox_12_green)
		self.addSeparator()

		if TAKE_RESIZE:
			self.makeAction('Imagemagick Resize',
						    self.convert_take,
						    icon = qicons2.qshot.processing)


		# Solan 3 hack - Alvaro wanted to make the clipped denoise template default
		# Should have dbconfig for selecting template!
		tpl = r"\\smfile01\feature\solan3\footage\templates\solan3_denoise_template_J_OPS_clip_v001.nk"
		makeAction(self, 'Submit Nuke Denoise (clip)',
	               partial(self.submit_denoise, five_k=False, template=tpl),
	               icon = qicons2.apps.qube_noise,
	               actionName = 'take_submit_denoise_clip')

		menu = QtGui.QMenu('Submit Special Denoise', self)
		self.addAction(menu.menuAction())

		if menu:
			makeAction(menu, 'Submit Nuke Denoise (no clip)',
				           lambda *x: self.submit_denoise(False),
				           icon = qicons2.apps.qube_noise,
				           actionName = 'take_submit_denoise')
			menu.addSeparator()

			makeAction(menu, 'Submit Nuke 5k Denoise (no clip)',
					   lambda *x: self.submit_denoise(five_k=True),
					   icon = qicons2.apps.qube_noise,
					   actionName = 'take_submit_denoise_5k')

			tpl = r"\\smfile01\feature\solan3\footage\templates\solan3_denoise_template_J_OPS_5k_clip_v001.nk"
			makeAction(menu, 'Submit Nuke 5k Denoise (clip)',
			           partial(self.submit_denoise, five_k=True, template=tpl),
					   icon = qicons2.apps.qube_noise,
					   actionName = 'take_submit_denoise_clip')


##		self.makeAction('Submit Nuke Denoise',
##				        lambda *x: self.submit_denoise(False),
##				        icon = qicons2.apps.qube_noise,
##				        actionName = 'take_submit_denoise')
##
##		menu = QtGui.QMenu('Submit Special Denoise', self)
##		self.addAction(menu.menuAction())
##
##		if menu:
##
##			makeAction(menu, 'Submit Nuke 5k Denoise',
##					   lambda *x: self.submit_denoise(five_k=True),
##					   icon = qicons2.apps.qube_noise,
##					   actionName = 'take_submit_denoise_5k')
##			menu.addSeparator()
##
##			tpl = r"\\smfile01\feature\solan3\footage\templates\solan3_denoise_template_J_OPS_clip_v001.nk"
##			makeAction(menu, 'Submit Nuke Denoise (clip)',
##			           partial(self.submit_denoise, five_k=False, template=tpl),
##					   icon = qicons2.apps.qube_noise,
##					   actionName = 'take_submit_denoise_clip')
##
##			tpl = r"\\smfile01\feature\solan3\footage\templates\solan3_denoise_template_J_OPS_5k_clip_v001.nk"
##			makeAction(menu, 'Submit Nuke 5k Denoise (clip)',
##			           partial(self.submit_denoise, five_k=True, template=tpl),
##					   icon = qicons2.apps.qube_noise,
##					   actionName = 'take_submit_denoise_clip')

			# Submit rotated denoise. This died at some point
			##menu.addSeparator()
	##
			##makeAction(menu, 'Submit Nuke Denoise - Rotate 90',
			##	       lambda *x: self.submit_denoise(five_k=False, rotate=90),
			##	       icon = qicons2.apps.qube_noise,
			##           actionName = 'take_submit_denoise')
	##
			##makeAction(menu, 'Submit Nuke 5k Denoise - Rotate 90',
			##	       lambda *x: self.submit_denoise(five_k=True, rotate=90),
			##	       icon = qicons2.apps.qube_noise,
			##           actionName = 'take_submit_denoise_5k')
	##

		if TAKE_RESIZE:
			self.makeAction('Compare Resize/Denoise',
						    self.rv_compare,
						    icon = qicons2.apps.rv)
		self.addSeparator()
		self.addSeparator()
		self.makeAction('Copy to Server',
				        self.move_to_server,
				        icon = qicons.actions.move_files,
				        actionName = 'take_copy_take')

		# BeyondCompare
		self.makeAction('Compare Local/Server',
				        self.beyond_compare,
				        icon = qicons.apps.beyond_compare,
				        actionName = 'take_beyond_compare')

		self.makeAction('Import Take',
				        self.import_take,
				        icon = qicons.actions.install,
				        actionName = 'take_import')
		self.addSeparator()


		#import qshot.entities.shot.page.shot_actions as shot_actions
		#shot_actions.solan_search_for_comp_versions(self)

	# moved in 3.0 - but screw that and do it over again
	def submit_denoise(self, five_k=False, force=False, template=''):
		takes = [slected.sourcedata for slected in self.selected]
		take_actions.submit_denoise_guicommand(self, takes, five_k, force, template)
		#result, errors = take_actions.submit_denoise(takes, five_k, force)
		#text = ''
		#if errors:
		#	text = (errors + '\n\n' + result) if result else errors
		#	if '*9898*/*/*/*/The footage has not been copied to the server' in text:
		#		QtGui.QMessageBox.warning(self, 'Submit Denoise', text,
		#		                          QtGui.QMessageBox.Ok)
		#	else:
		#		msg = ("\n\nDo you still want to submit the job? Please be very "
		#		       "careful if you do this - this can easily cause all kinds of grief.")
		#		reply = QtGui.QMessageBox.question(self,
		#			                               'Error',
		#			                               errors + msg,
		#			                               QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		#			                               QtGui.QMessageBox.Yes)
		#		if reply == QtGui.QMessageBox.Yes:
		#			self.submit_denoise(five_k, True)
		#elif result:
		#	QtGui.QMessageBox.information(self, 'Submit Denoise', result,
		#				                  QtGui.QMessageBox.Ok)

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
		try:
			move_takes.beyond_compare(take['projectname'],'',
						              take['shotname'],
						              take['machine'])
		except OSError:
			msgBox = QtGui.QMessageBox(self)
			msgBox.setWindowTitle('Goddamn')
			msgBox.setTextFormat(Qt.RichText)
			msgBox.setText(('Beyond Compare is not installed. Download from '
						    '<a href="http://www.scootersoftware.com/download.php" style="color:lightBlue">'
						    'http://www.scootersoftware.com/download.php</a>'))
			msgBox.exec_()

	def import_take(self):
		self.signal_command.emit('import_take', {'target_take':self.first.sourcedata})

	def jump_to_shotlist(self, *x):
		sequence_ids = [q.sourcedata['sequence_id'] for q in self.selected]
		try:
			shot_ids = [q.sourcedata['Shot>id'] for q in self.selected]
		except:
			# hm, this has changed?
			shot_ids = []
			for x in self.selected:
				shot_ids.extend([s['id'] for s in x.sourcedata['shots']])
		self.signal_command.emit('jump_to2', {'what': 'Shot',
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

		makeAction(self, 'Open Take Folder',
				   lambda: self.signal_command.emit('open_dir_signalBanana', {}),
				   #single_selection_only = False,
				   icon = qicons2.apps.dragon_framefolder_16,
				   tooltip = qshot.help.take_open_dragon_folder)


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
	def scan_scene(self, force=False):
		import qshot.programs.dragon.scan_scene as scan
		errors = []
		results = []
		for t in self.selected:
			if 1:
				result = scan.scan_takedir(t.sourcedata,
								           return_refactor = True,
								           force = force,
								           refresh_thumbnail=['maybe',True][force])
				results.append(result)
				self.signal__reload_data.emit()
##			except Exception as err:
##				errors.append((t.sourcedata['code'], unicode(err)))
##			except BaseException as err:
##				errors.append((t.sourcedata['code'], unicode(err)))

		if errors:
			error_text = '\n\n'.join(['<b>%s</b><br>%s' % (x[0], repr(x[1]))
						              for x in errors])
			QtGui.QMessageBox.critical(self.parent(),
						               'Scan Takes Error',
						               'Errors occurred:<br><br>'+error_text,
						               QtGui.QMessageBox.Ok)


		if results:
			result_dict = {'updated':[], 'missing_folder': [],
						   'no_files_found': [], 'filecount_unchanged':[]}
			for x in results:
				result_dict[x['result']].append(x)

			messages = []
			def makemessage(text, takes):
				count = len(takes)
				s = '' if count == 1 else 's'
				text = (text % count).replace('SSS', s)
				return text

			if result_dict['updated']:
				messages.append(
					makemessage('Refreshed %i takeSSS',  result_dict['updated']))

			if result_dict['missing_folder']:
				messages.append(
					makemessage('Could not find take folder for %i takeSSS',
								result_dict['missing_folder']))

			if result_dict['no_files_found']:
				messages.append(
					makemessage('Found %i empty take folderSSS',
								result_dict['no_files_found']))

			if result_dict['filecount_unchanged']:
				messages.append(
					makemessage(("File count on %i takeSSS hasn't changed, "
								 "so skipped updating. Use 'Force Refresh Take' "
								 "to override this"),
								result_dict['filecount_unchanged']))


##			if result_dict['missing_folder']:
##				message_changed = ('Could not find folder for %i takeSSS'
##				                   % (len(result_dict['updated'])))
##			if result_dict['no_files_found']:
##				message_changed = ('Found %i empty take folders'
##				                   % (len(result_dict['updated'])))
##
##			not_found = [x for x in results if x.get('reason') == 'no_files_found']
##			unchanged = [x for x in results if x.get('reason') == 'filecount_unchanged']
##			changed   = [x for x in results if
##			             x.get('reason') not in ('no_files_found', 'filecount_unchanged')]
##			message_changed, message_unchanged, message_unchanged = '', '', ''
##			if result_dict.get('updated'):
##				message_changed = 'Refreshed %i takes' % (len(changed))
##			if unchanged:
##				message_unchanged = \
##				    ("File count on %i takes hasn't changed, so skipped updating.\n"
##				     "Use 'Force Refresh Take' to refresh these takes anyway") % len(unchanged)

			message = '\n\n'.join(messages).strip()
			QtGui.QMessageBox.information(self.parent(), 'Scan Takes', message,
						                  QtGui.QMessageBox.Ok)

		if errors:
			raise type(err), err, sys.exc_info()[2]

	"""
	def scan_scene(self, refresh_thumbnail):
		import qshot.sm.footage.scan_plate_footage as scan
		errors = []
		for t in self.selected:
			try:
				take, changed = scan.scan_takedir(row.sourcedata,
					                              refresh_thumbnail=False)
				if changed:
					results[take.code] = changed
				self.signal__reload_data.emit()
			except Exception as err:
				errors.append((t.sourcedata['code'], unicode(err)))
		if errors:
			error_text = '\n\n'.join(['<b>%s</b><br>%s' % (x[0], repr(x[1]))
			                          for x in errors])
			QtGui.QMessageBox.critical(self.parent(),
			                              'Scan Takes Error',
			                              'Errors occurred:<br><br>'+error_text,
							  QtGui.QMessageBox.Ok)
		if results:
			text = []
			for t, lines in results.items():
				text.append(t)
				text.append('\n'.join(lines))
			QtGui.QMessageBox.information(self, 'Refreshed %i Takes' % len(results),
			                              '\n'.join(text),
			                              QtGui.QMessageBox.Ok)
		else:
			QtGui.QMessageBox.information(self, 'Refreshed Takes',
			                              'No Changes',
			                              QtGui.QMessageBox.Ok)

		if errors:
			raise type(err), err, sys.exc_info()[2]
	"""

##	def refresh_thumbnails(self, *x):
##		import qshot.programs.dragon.scan_scene as scan
##		reload(scan)
##		for t in self.selected:
##			scan.scan_takedir(t.sourcedata, refresh_thumbnail=True)
##			self.signal__reload_data.emit()

	def check_conform(self):
		take_actions.check_conform(self.parent(), self.selectedEntities())


	def after_save_callback_hack(self, grid, data, **kwargs):
		self

	def set_as_main_take(self, *x):
		self.emit_save('main', True, after_save_NEW_callback=self.after_save_callback_hack)


	def move_to_server(self, *x):
		shotnames = set([x['shotname'] for x in self.selectedEntities()])
		projectname = self.selectedEntities()[0]['projectname']
		take_actions.move_to_server_guicommand(self, projectname, shotnames)