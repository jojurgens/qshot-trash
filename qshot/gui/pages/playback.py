__all__ = [ 'do_playlist' ,
            'do_rv' ,
            'export_quicktime_command' ,
            'PlaybackButtons' ,
            'PlaybackMixin' ,
            'PlaybackOptionsMenu' ,
            'select_rv_djv' ]

import time, datetime
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal
from qshot import constants as c
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as hlp
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.gui.toolbar3 as tb3
from qshot.config import drives

import qshot.icons2 as qicons
import qshot.qgrid.controller

import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
from qshot.gui.pages.entity_page import EntityPage

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class PlaybackMixin(object):
	_log = register_logger(_LOGNAME+'.PlaybackMixin')
	_debug = _log.debug
	_signal = _log.nag

	_rvpush_tag = str(int(time.time()))

	def _mixin__init_slots_after_build(self):
		self._debug('')

		def play(*x):
			self._signal('call play')
			self.cmd_play(False)

		def play_selected(*x):
			self._signal('call play (selected)')
			self.cmd_play(True)

		def play_both_solan_hack(*x):
			self.cmd_play_both_solan_hack(True)

		for bar in ('toolBar', 'sidebar_left', 'sidebar_right', 'bottombar'):
			bar = getattr(self, bar, None)
			if bar is None:
				continue

			if hasattr(bar, 'play'):
				self._signal(self.SIGNALS.connect(
					bar, 'play', self, '_init_slots_after_build', play))

			if hasattr(bar, 'play_selected'):
				self._signal(self.SIGNALS.connect(
			        bar, 'play_selected', self, '_init_slots_after_build', play_selected))

			if hasattr(bar, 'play_both_solan_hack'):
				self._signal(self.SIGNALS.connect(
				    bar, 'play_both_solan_hack', self, '_init_slots_after_build', play_both_solan_hack))

			if hasattr(bar, 'export'):
				self._signal(self.SIGNALS.connect(
			        bar, 'export', self, 'lambda: cmd_export(True)',
			        lambda: self.cmd_export(True)))

			if hasattr(bar, 'set_playback_option'):
				self._signal('connect set_playback_option')
				bar.set_playback_option.connect(self.set_playback_option)


	def _mixin__on_show_contextmenu(self, menu):
		self._signal('')
		if hasattr(menu, 'signal_play'):
			self._signal(self.SIGNALS.connect(
				menu, 'signal_play', self, 'self.cmd_play(False)',
			    lambda: self.cmd_play(False)))

			self._signal(self.SIGNALS.connect(
				menu, 'signal_play_selected', self, 'self.cmd_play(True)',
			    lambda: self.cmd_play(True)))

		if hasattr(menu, 'export'):
			self._signal(self.SIGNALS.connect(
			        menu, 'export', self, 'cmd_export'))


	def _mixin__on_double_clicked(self, view, index):
		self._signal('')
		item = index.internalPointer()
		if item:
			cell = item.cell(index)
			if cell._columnConfig['datatype'] in ('thumbnail', 'filmstrip')\
			   or 'ListView' in view.__class__.__name__:
				self.cmd_play(slectedOnly=True)


	def set_playback_option(self, key, value):
		self._debug('')
		key, value = map(str, (key, value))
		self._debug(key+': '+value)
		if value=='True': value = True
		if value=='False': value = False
		self.config_global['playback'][key] = value


	def cmd_play_both_solan_hack(self, *x):
		slected =self.CONTROLLER.viewManager.getSelected()
		#slec = slected[0]
		for slec in slected:
			code = slec.sourcedata['code']
			animatic2 = drives.feature+'solan2/editorial/sequences/%s/shots/animatic2/%s_animatic2.mov' \
				% (slec.sourcedata['seqname'], slec.sourcedata['code'])
			animatic3 = drives.feature+'solan2_animatic3/editorial/sequences/%s/shots/anim/%s_anim_v001.mov' \
				% (slec.sourcedata['seqname'], slec.sourcedata['code'])
			import qconfig.environment as qenv
			rv = qenv.get_rv()
			cmd = '"%s" "%s" "%s"  -fps 24  -noaudio  -view defaultLayout' % (rv, animatic2, animatic3)
			# "c:/qvisten_pipeline/programfiles/rv/bin/rv.exe"   "N:/solan2/editorial/sequences/q059.0/shots/animatic2/q059.0_s001.0_animatic2.mov"
			# "N:/solan2_animatic3/editorial/sequences/q059.0/shots/anim/q059.0_s001.0_anim_v001.mov"  -fps 24  -noaudio  -view defaultLayout

			import subprocess
			prc = subprocess.Popen(cmd, shell=0)
			print prc.communicate()


	def cmd_play(self, slectedOnly=False, step='', I_MEAN_CONVERT=False,
	             play_neighbors=False, do_play=True, showBusyCursor=True):
		self._debug('PLAY')
		slected = self.get_selected_entities()
		if self.page_type=='Task':
			#if all([x['link_type'] in ('Sequence','Asset') or
			slected = [x for x in slected if x['shot_id']]
			if not slected:
				QtGui.QMessageBox.warning(self.widget, 'Rv Playback',
				                          'No shot tasks selected',
				                          QtGui.QMessageBox.Ok)
				return

		# solan quicktime playback
		if self.projectname == 'solan2'\
		   and self.config_global['playback'].get('play_with') == 'quicktime'\
		   and self.config_page['page_type'] in ('Shot','Sequence'):
			self._solan_play_qucikckc(slected, slectedOnly)
			return

		if not self.ENTITY_LIST2:
			self.show_error('No shots loaded')
			return

		if slectedOnly and not self.get_selected_entities():
			self.show_error('Nothing selected')
			return

		if play_neighbors:
			entities = self.get_selected_entities()
			import qshot.api.shot as api_shot
			neighbors = api_shot.get_neighbours(entities[0], versions=True)
			entities = [neighbors[0], entities[0], neighbors[1]]
		else:
			entities = self.get_selected_entities() \
			    if slectedOnly else self.ENTITY_LIST2

		try:
			if any([x['version_latest'] == 'deferred_load' for x in entities]):
				QtGui.QMessageBox.warning(self.widget, 'No Versions Loaded',
					                      'Please wait until the Versions have loaded',
					                      QtGui.QMessageBox.Ok)
				return
		except:
			pass

		if self.page_type=='Cut':
			quicktime_TEMP_HACK2 = self.toolBar.playQuicktimeCheckBox.isChecked()
		else:
			quicktime_TEMP_HACK2 = False

		rrvv = do_rv(self.page_type, entities,
		             quicktime_TEMP_HACK2=quicktime_TEMP_HACK2,
	                 playback_settings=self.config_global['playback'],
	                 error_callback=self.show_error)
		if rrvv and do_play:
			rrvv.play()
			if showBusyCursor:
				# FIXME: This won't work when called from ToolBar buttons.
				#        We have to set buttton as cursor target then.
				# Maybe we dont want to show cursor when using RvPush?
				self.APP.setBusyCursor(restore=1000,
				                    widget=self.CONTROLLER.views.currentView)

		return rrvv


##		if self.projectname in ('solan2_animatic','solan2_animatic2')\
##		   and not self.config_global['playback'].get('quicktime_in_rv'):
##			# QVISTEN HACK 2014-04 --- DEPRECATE
##			print 'SOLAN HACK: Playing Quicktimes'
##			entities = self.get_selected_entities()
##			options, playlist = rv.get_playlist_from_shotlist(self, entities, quicktime_TEMP_HACK=True)
##
##			#if options.get('quicktime_in_rv'):
##			if len(playlist)>10:
##				self.show_error("You can have a good time or a Quicktime.\n"
##				                "But you CAN'T open more than 10 movies simultaneously",
##				                'Way too much, man')
##				return
##			import os
##			for clip in playlist:
##				os.startfile(clip['source'])
##			return
##		else:


	def _solan_play_qucikckc(self, slected, slectedOnly):
		if self.config_page['page_type'] == 'Sequence'\
	       or not slectedOnly:
			# play sequence quicktime
			if self.config_page['page_type'] == 'Sequence':
				if not slected:
					return self.show_error("Nothing selected")
				else:
					seqname = slected[0]['code']
			else:
				if not slected:
					slected = self.ENTITY_LIST2
				seqname = slected[0]['seqname']
			quicktime = r"C:\QVISTEN\solan2\editorial\sequences\%s\%s_animatic.mov" % (seqname,seqname)
		else:
			if not slected:
				slected = self.ENTITY_LIST2
			seqname, shotname = slected[0]['code'].split('_')[0], slected[0]['code']
			quicktime = r"C:\QVISTEN\solan2\editorial\sequences\%s\shots\animatic\%s_animatic_v001.mov" % (seqname,shotname)

		import os
		if os.path.exists(quicktime):
			os.startfile(quicktime)
		else:
			self.show_error("Cannot find\n"+quicktime+'\nTry changing playback settings to Rv')

	def cmd_export(self, *x): # deprecated
		self._debug('')
		import qshot.scratch as scratch
		scratch.SCRATCH_EXPORT(self)



import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons

from qshot.gui.main_config import SettingsMenu
class PlaybackSettingsMenu(SettingsMenu):
	def build(self):
		self._actions_rvpush()
		self.addSeparator()

		self._actions_playWithQuicktime()
		self.addSeparator()

##		if CONFIG.devoptions.RV_FULLSCREEN:
##			self.createAction('Play Fullscreen', 'fullscreen', None,
##				       lambda x: self.setSettingsValue('fullscreen', x),
##				       tooltip='Gooba gooba gooba.')
##			self.addSeparator()

		# audio
		self.createAction('Load Audio', 'play_audio',
		                  lambda x: self.setSettingsValue('play_audio', x),
		                  tooltip='Rv will load much faster when audio playback is off.')

		self._actions['setAudioOffset'] = \
		    self.createAction('Set Audio Offset...', 'audio_offset',
		                      self.setAudioOffset,
		                      tooltip='Set audio offset in frames')
		self.addSeparator()

		self._actions_playbackFormat()

		if self.config_page['project'] in ("solan2","solan3","hakkebakke"):
			self._actions_dragonTakes()
			self._actions_matte()

##		self._actions_overlay()
		self.addSeparator()
		self._actions_handles()
		self.addSeparator()

		# audio
		self.createAction('Skip Omitted', 'skip_omit',
		                  lambda x: self.setSettingsValue('skip_omit', x),
		                  tooltip="Don't play shots with status Omit.",
		                  checked = self.config_global.playback.get('skip_omit'))

		self.createAction('Skip SubShots', 'skip_subshots',
		                  lambda x: self.setSettingsValue('skip_subshots', x),
		                  tooltip="Don't play subshots.",
		                  checked = self.config_global.playback.get('skip_subshots'))

		self.createAction('Only Show Selected Step', 'show_selected_step_only',
		                  lambda x: self.setSettingsValue('show_selected_step_only', x),
		                  tooltip = "If no version exists for selected step, show latest version with any other step.",
		                  checked = self.config_global.playback.get(c.show_selected_step_only, False))
		self.addSeparator()

		# quicktime_in_rv
##		if self.config_page['project']=="odd" and 'qshot-dev' in __file__:
##			quicktime = self.createAction('Play Quicktimes in Rv', 'quicktime_in_rv', None,
##				                   lambda x: self.setSettingsValue('quicktime_in_rv', x),
##				                   tooltip='Quicktime sucks')
##			quicktime.setChecked(PLAYBACK['quicktime_in_rv'])
		self._actions_handles()
		self.addSeparator()

		# @we093ye30 Playback from alternative server. Deprecated, but keep it
		# in case we need to test something w different servers
##		self.createAction('Load from Qfile02', c.RV_FAST,
##		                  lambda x: self.setSettingsValue(c.RV_FAST, x),
##		                  tooltip = "Sabeltann only: Play footage from new server",
##		                  checked = self.config_global.playback.get(c.RV_FAST, False))


		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2232')

	def _actions_handles(self):
		self._actionGroups['range'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['range'].setExclusive(True)
		projectname = self.config_page['project']['code']

		self.createAction('Play Shot In/Out', 'playback_range:cuts',
		                  lambda *x: self.setPlaybackRange('cuts', projectname),
		                  self._actionGroups['range'],
		                  checkable = True,
		                  checked = self.playbackRange(projectname)=='cuts',
		                  tooltip = ("Plays the shot's exact frame range - as set in"
		                            " the shots's Cut In/Out fields"))

		self.createAction('Play Whole Range', 'playback_range:all',
		                  lambda *x: self.setPlaybackRange('all', projectname),
		                  self._actionGroups['range'],
		                  checkable = True,
		                  checked = self.playbackRange(projectname)=='all',
		                  tooltip = ("Play all frames that exist on disk for the"
		                             " currently loaded version (specified by"
		                             " the version's Source In/Source Out values)."))

		if projectname not in ('solan2','solan3','hakkebakke'):
			self.createAction('Play With Handles', 'playback_range:handles',
			                  lambda *x: self.setPlaybackRange('handles', projectname),
			                  self._actionGroups['range'],
			                  checkable = True,
			                  checked = self.playbackRange(projectname)=='handles',
			                  tooltip = ("Play the shot's frame range plus a custom number of frames"
			                             " before and after (if they exist). The handle length is set"
			                             " by the 'Set Handle Length' command below."))

			self.createAction('Set Handle Length...',
			                  'handle_length_dialog',
			                  self.setHandles,
			                  checkable = False,
			                  tooltip='Set number of handle frames to play')

	def _actions_rvpush(self):
		PLAYBACK = self.settings()
		self._actionGroups['rvpush'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['rvpush'].setExclusive(True)

		# rvpush_new
		self.createAction('Play in New Player', 'rvpush_new',
		                  lambda x: self.setSettingsValue('rvpush', ''),
		                  self._actionGroups['rvpush'],
		                  checkable = True,
		                  checked = PLAYBACK['rvpush'] == '',
		                  tooltip = 'Launch a new Rv player every time')

		# rvpush_replace
		self.createAction('Replace in Current Player', 'rvpush_replace',
		                  lambda x: self.setSettingsValue('rvpush', 'set'),
		                  self._actionGroups['rvpush'],
		                  checked = PLAYBACK['rvpush'] == 'set',
		                  checkable = True,
		                  tooltip = 'Replace the footage in the last opened Rv player')

		# rvpush_merge
		self.createAction('Merge with Currently Playing', 'rvpush_merge',
		                  lambda x: self.setSettingsValue('rvpush', 'merge'),
		                  self._actionGroups['rvpush'],
		                  checked = PLAYBACK['rvpush'] == 'merge',
		                  checkable = True,
		                  tooltip = 'Add the footage to the playback in the last opened Rv player. This does not work with audio.')


	def _actions_playWithQuicktime(self):
		PLAYBACK = self.settings()

		if 1:#self.config_page['page_type'] in ('Shot','Sequence'):
			self._actionGroups['proxy_quicktime_rv'] = QtGui.QActionGroup(self, enabled=True)
			self._actionGroups['proxy_quicktime_rv'].setExclusive(True)

			if not PLAYBACK.get('play_with'):
				PLAYBACK['play_with'] = 'rv' # probly dont need
			if self.config_page['project']['code']=="solan2":
				quicktime = self.createAction('Play with Quicktime', 'play_quicktime',
				                              lambda x: self.setSettingsValue('play_with', 'quicktime'),
				                              self._actionGroups['proxy_quicktime_rv'],
				                              checked=PLAYBACK['play_with'] == 'quicktime')
##			rv = self.createAction('Play in Rv', 'play_rv', self._actionGroups['proxy_quicktime_rv'],
##		               lambda x: self.setSettingsValue('play_with', 'rv'),
##		               checked=PLAYBACK['play_with'] == 'rv')
##			# 2.2.8 djv
##			djv = self.createAction('Play in Djv', 'play_djv', self._actionGroups['proxy_quicktime_rv'],
##		               lambda x: self.setSettingsValue('play_with', 'djv'),
##		               checked=PLAYBACK['play_with'] == 'djv')
##			djv = self.createAction('Auto Select Djv/Rv', 'play_some_djv', self._actionGroups['proxy_quicktime_rv'],
##		               lambda x: self.setSettingsValue('play_with', 'play_some_djv'),
##		               checked=PLAYBACK['play_with'] == 'play_some_djv')
			self.addSeparator()
		else:
			PLAYBACK['play_with'] = 'rv'

	def _actions_matte(self):
		PLAYBACK = self.settings()
		self._actionGroups['matte'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['matte'].setExclusive(True)

		matteMenu = QtGui.QMenu(self)
		if matteMenu:
			matteMenu.setTitle("Matte")
			self.addAction(matteMenu.menuAction())

			self.createAction('No Matte', 'matte',
			                  lambda x: self.setSettingsValue('matte', 'none'),
			                  self._actionGroups['matte'],
			                  checked=PLAYBACK['matte']=='none',
			                  parent=matteMenu)
			self.createAction('66% Matte', 'matte_185_66',
			                  lambda x: self.setSettingsValue('matte', 'matte_185_66'),
			                  self._actionGroups['matte'],
			                  checked=PLAYBACK['matte']=='matte_185_66',
			                  parent=matteMenu)
			self.createAction('100% Matte', 'matte_185_100',
			                  lambda x: self.setSettingsValue('matte', 'matte_185_100'),
			                  self._actionGroups['matte'],
			                  checked=PLAYBACK['matte']=='matte_185_100',
			                  parent=matteMenu)
##			self.addSeparator()
##			self.createAction('Crop', 'crop_185',
##			                   lambda x: self.setSettingsValue('matte', 'crop_185'),
##			                   self._actionGroups['matte'],
##			                   checked=PLAYBACK.get('matte')=='crop_185',
##			                   parent=matteMenu)

##	def _actions_overlay(self):
##		PLAYBACK = self.settings()
##		actionGroup_fontSize = QtGui.QActionGroup(self, enabled=True)
##		actionGroup_fontSize.setExclusive(True)
##
##		matteMenu = QtGui.QMenu(self)
##		if matteMenu:
##			matteMenu.setTitle("Text Overlay")
##			self.addAction(matteMenu.menuAction())
##
##			fontSize = PLAYBACK.get('fontSize', 'medium')
##			for code in ('medium', 'small', 'tiny'):
##				self.createAction(code.capitalize(), code, actionGroup_fontSize,
##				                   lambda x, c=code: self.setSettingsValue('fontSize', c),
##				                   checked=fontSize==code,
##				                   parent=matteMenu)


	def _actions_dragonTakes(self):
		PLAYBACK = self.settings()
		self._actionGroups['1k_5k_raw'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['1k_5k_raw'].setExclusive(True)

		dragonMenu = QtGui.QMenu(self)
		if dragonMenu:
			dragonMenu.setTitle("Dragon Takes")
			self.addAction(dragonMenu.menuAction())

			self.createAction('Dragon Takes: Play 1k jpg', '1k',
			                  lambda x: self.setSettingsValue('take_version', '1k'),
			                  self._actionGroups['1k_5k_raw'],
			                  checked=PLAYBACK['take_version']=='1k',
			                  parent=dragonMenu)
			self.createAction('Dragon Takes: Play 5k jpg', '5k',
			                  lambda x: self.setSettingsValue('take_version', '5k'),
			                  self._actionGroups['1k_5k_raw'],
			                  checked=PLAYBACK['take_version']=='5k',
			                  parent=dragonMenu)
			self.createAction('Dragon Takes: Play raw', 'raw',
			                  lambda x: self.setSettingsValue('take_version', 'raw'),
			                  self._actionGroups['1k_5k_raw'],
			                  checked=PLAYBACK['take_version']=='raw',
			                  parent=dragonMenu)


	def _actions_playbackFormat(self):
		PLAYBACK = self.settings()
		self._actionGroups['proxy_fullres'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['proxy_fullres'].setExclusive(True)

		formatMenu =  QtGui.QMenu(self)
		formatMenu.setTitle("Highres/Proxy")
		label_proxy   = 'Use Proxy (jpg/png)'
		label_fullres = 'Use Fullres (exr/dpx/raw)'
		#tip_proxy   = 'Play compressed proxy/lowres version (usually jpg/png)'

		# proxy
		self.createAction(label_proxy,   'proxy',
		                  lambda x: self.setSettingsValue('format', 'proxy'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']!='fullres',
		                      parent=formatMenu)

		# fullres
		self.createAction(label_fullres, 'fullres',
		                  lambda x: self.setSettingsValue('format', 'fullres'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']=='fullres',
		                  parent=formatMenu)
		self.addAction(formatMenu.menuAction())

	def setAudioOffset(self, *x):
		text, ok = QtGui.QInputDialog.getInt(self, 'Audio Offset',
		                                     'Enter number of frames:',
		                                     self.settings()['audio_offset'] or 0)
		if ok:
			try:
				value = int(text)
			except:
				value = 0
			self.settings()['audio_offset'] = value

	def setHandles(self):
		self._handlesDialog = _HandlesDialog(self)
		self._handlesDialog.show()

	def setPlaybackRange(self, what, projectname):
		playback_range = self.settings()['playback_range']
		playback_range[projectname] = what

	def playbackRange(self, projectname):
		playback_range = self.settings()['playback_range']
		return playback_range.get(projectname, 'cuts')

	def updateSettingsMenu(self):
		options = self.settings()

		if CONFIG.devoptions.RV_FULLSCREEN:
			self._actions['fullscreen'].setChecked(options['fullscreen'])
		#self._actions['fullscreen'].setEnabled(options['rvpush'] in (None,''))

		self._actions['play_audio'].setChecked(options['play_audio'])

		play_in_rv = options['play_with'] not in ('djv','quicktime')
		for k in ['matte_185_66','rvpush_new', 'setAudioOffset',
	              'rvpush_replace','raw','matte','rvpush_merge',
	              'matte_185_100', 'crop_185',]:
			if k in self._actions:
				self._actions[k].setEnabled(play_in_rv)
		self._actions['play_audio'].setDisabled(options['rvpush']=='merge' or not play_in_rv)

		# 'Merge w currently playing' is broken
		self._actions['rvpush_merge'].setDisabled(True)
		##if options['play_audio']:
		##	if self._actions['rvpush_merge'].isEnabled():
		##		self._actions['rvpush_merge'].setDisabled(True)
		##	if options['rvpush']=='merge':
		##		self.settings()['rvpush'] = 'set'
		##elif not self._actions['rvpush_merge'].isEnabled():
		##	self._actions['rvpush_merge'].setEnabled(True)

		#if options['rvpush']=='merge':
		self._actions['rvpush_new'].setChecked(True)
		self._actions['rvpush_merge'].setChecked(options['rvpush']=='merge')
		#elif options['rvpush']=='set':
		self._actions['rvpush_replace'].setChecked(options['rvpush']=='set')
		#else:
##
##			#self._actions['rvpush_new'].setChecked(options['rvpush']=='')
##			#self._actions['rvpush_replace'].setChecked(options['rvpush']=='set')
##			#self._actions['rvpush_merge'].setChecked(options['rvpush']=='merge')
		self._actions['proxy'].setChecked(options['format']!='fullres')
		self._actions['fullres'].setChecked(options['format']=='fullres')
		self._actions['skip_omit'].setChecked(options.get('skip_omit') is True)
		self._actions['skip_subshots'].setChecked(options.get('skip_subshots') is True)
		self._actions['audio_offset'].setChecked(options.get('audio_offset') not in (None,'','0',0))


	def __commands():
		pass

##	def setValue(self, key, value):
##		self.settings()[key] = value
##		self.update()



class PlaybackButtons(object):
	_debug = register_logger(_LOGNAME+'._ToolbarButtons').debug
	_signal = register_logger(_LOGNAME+'._ToolbarButtons.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		self.play_button = tb3.make_iconbutton(owner, layout, label,
		                                       qicons2.film.play_darktheme,
		                                       self._emit_play,
		                                       #iconWidth=18, iconHeight=18,
		                                       tooltip = 'Play All in Rv (Control+Spacebar)')
		return self.play_button


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_smallArrow_darktheme,
		                                self._emit_play_selected,
		                                tooltip = 'Play Selected in Rv (Spacebar)')
		return self.play_selected_button


##	def add_play_both_button(self, owner, layout, label='Play Selected', w=25, h=20):
##		self.play_selected_button = tb3.make_iconbutton(
##		                                owner, layout, label,
##		                                qicons2.film.play_versions_darktheme_16,
##		                                self._emit_play_both_solan_hack,
##		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
##		return self.play_selected_button

	def _emit_play(self, *x):
		self._signal('emit play')
		self.play.emit()
		self.APP.setBusyCursor(restore=1000, widget=self)

	def _emit_play_selected(self, *x):
		self._signal('emit play_selected')
		self.play_selected.emit()
		self.APP.setBusyCursor(restore=1000, widget=self)

	def _emit_play_both_solan_hack(self, *x):
		self._signal('emit play_both_solan_hack')
		self.play_both_solan_hack.emit()




##		add_action('Play Fullscreen', 'fullscreen', None,
##		           lambda x: self.set_rv_option('fullscreen', x),
##		           enabled=True)



##		add_action('Mixed Playback: Date priority', 'play_audio', None,
##                   lambda x: self.set_rv_option('version_priority', 'date'),
##                   tooltip = ("Always play the newest version. If an Anim blast "
##                              "is newer than a render, for example, the anim "
##                              "blast will be played."))
##
##		add_action('Mixed Playback: Status priority', 'play_audio', None,
##                   lambda x: self.set_rv_option('version_priority', 'status'),
##                   tooltip = ("Always play the version that has the highest status. "
##		                      "If the Anim task is Approved, and a Lighttask is "
##		                      "In Progress, the blast will be played."))
##
##		add_action('Mixed Playback: Step priority', 'play_audio', None,
##                   lambda x: self.set_rv_option('version_priority', 'step'),
##                   tooltip = ("Always play the version that exists for the highest step. "
##		                      "If there's a new, approved Anim blast, and an old, "
##		                      "rejected render, the render will still be played."))


#-------------------------------------------------------------------------------


RV_PUSH_TAG = None

def do_playlist(entity_type, entities, playback_settings, error_callback,
                quicktime_TEMP_HACK2=False):
	import qshot.programs.rv.rv as rv
	options, playlist = None, None
	self = 1
	if entity_type in ('Note', 'Task'):
		options = playback_settings.copy()
		options.pop('playback_format', None)
		options = dict((str(k), v) for k,v in options.items())

		playlist = rv.get_playlist_from_tasks(entities,
	                                          options['format']=='proxy',
		                                      error_callback=error_callback)
	else:
		options, playlist = rv.get_playlist_from_shotlist(None, entities,
		                                                  PAGE_TYPE=entity_type,
		                                                  quicktime_TEMP_HACK2=quicktime_TEMP_HACK2,
		                                                  OPTIONS=playback_settings)
	if playlist in (None, (None,None), False, (False, False)):
		return False, False

	if entities[0]['projectname'] not in ('solan2_animatic','solan2_animatic2'):
		if not playlist and entity_type == 'Sequence':
			error_callback('None of the selected sequences appear to have any shots.')
			return options, None

		elif not any([e['source'] for e in playlist]):
			if entity_type == 'Sequence':
				message = ('None of the shots belonging to the selected sequences have\n'
			               'associated image saequences. ')
			#elif slectedOnly:
			#	message = 'None of the selected shots have associated image sequences. '
			elif entity_type == 'Take'\
			     and not any([x['source']['length_real'] for x in playlist]):
				message = ("The selected Take has no frames. If you know that it "
				           "does, right click it and run 'Refresh Take Data', then "
				           "reload this page and try again")
				error_callback(message, 'No footage found')
				return options, None
			else:
				message = 'None of the current shots have associated image sequences. '

			message += '\nChanging to a different pipeline step may help.'

			if options['format'] == 'fullres':
				message += ('\n\nAlso, playback is set to fullres, which will not work if no \n'
			                'dpx/exr footage exists for this shot. Try switching to Proxy.')
			error_callback(message, 'No footage found')
			return options, None

	return options, playlist

# 2.2.8 djv
def select_rv_djv(entity_type, playlist, playback_settings):
	"""
	Since we keep running out of Rv licenses quite often, I have added an option
	to play image sequences with the open source player Djv. While it is a lot
	more basic than Rv - it really ought to be sufficient in a lot of cases. Its
	main limitations are that it can only play one shot at a time, and it doesn't
	play audio.

	You can select whether to use Rv or Djv, or to have Qshot decide for you,
	from the Playback menu on each page.

	'Auto Select Djv/Rv' has been set as the default. This mode will decide which program
	to use based on the following factors.

	    * Whenever multiple shots are selected, they are loaded in Rv.
	    * If a single animatic, layout, block or anim shot is selected, it is loaded in
	    Rv, since people usually would want to hear the audio.
	    The same goes for Solan shots that are currently shooting.
	    * When playing a single Solan shot, it will load.
	    * All other types of shots, as well as vesions and takes, are played in Djv

	Please be considerate and use Djv if all you want to do is to check a single comp
	or render and you don't need any of Rv's advanced functionality.
	"""
	play_with = playback_settings.get('play_with')
	if playback_settings.get('play_with') == 'djv':
		return 'djv'
		#import subprocess
		# damnit, why havent we stored padding on version
		#imseq = Path(playlist[0]['source'] % playlist[0]['cut_in'])
		#if imseq.exists():
		#	subprocess.Popen(r'C:\qvisten_pipeline\programfiles\djv\bin\djv_view.exe "%s"' % imseq)
		#return 'djv'
	elif playback_settings.get('play_with') == 'play_some_djv':
		if len(playlist) > 1:
			return 'rv'
		if entity_type == 'Sequence':
			return 'rv'
		if entity_type == 'Shot':
			steps = [p['_version']['step'] for p in playlist]
			if steps[0] in ('animatic','layout','block','anim','shoot'):
				return 'rv'
		return 'djv'
	return 'rv'

def do_rv(entity_type, entities, playback_settings, error_callback,
          quicktime_TEMP_HACK2=False):
	import qshot.programs.rv.rv as rv
	global RV_PUSH_TAG
	if not isinstance(entities, (list, tuple,set)):
		entities = [entities]

	options, playlist = do_playlist(entity_type, entities, playback_settings,
	                                error_callback, quicktime_TEMP_HACK2=quicktime_TEMP_HACK2)
	if not playlist:
		return False

	rvpush_operation = options.pop('rvpush')
	if rvpush_operation=='':
		rvpush_operation = 'set'
		RV_PUSH_TAG = str(int(time.time()))
	outfps = 24

	play_with = select_rv_djv(entity_type, playlist, playback_settings)
	if play_with == 'djv':
		import subprocess
		if Path(playlist[0]['source']).ext == '.mov':
			#imseq = playlist[0]['source']
			import os
			os.startfile(playlist[0]['source'])
		else:
			imseq = playlist[0]['source'] % playlist[0]['cut_in']
			subprocess.Popen(r'C:\qvisten_pipeline\programfiles\djv\bin\djv_view.exe "%s"' % imseq)
		# damnit, why havent we stored padding on version
		# imseq = Path(playlist[0]['source'] % playlist[0]['cut_in'])
		return

	rrvv = rv.Rv(playlist,
                 rvpush = True,
                 rvpush_operation = rvpush_operation,
                 rvpush_tag = RV_PUSH_TAG,
                 outfps = outfps,
                 **options)
	return rrvv

# 2.2.8
def export_quicktime_command(entity_type, entities, playback_settings, error_callback):
	import datetime as dt
	import qshot.apps.export_movie.output_paths as outpaths

	shits = []
	import qshot.programs.rv.session as rvsession
	dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
	now = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
	commands, exists = [],[]

	import qshot.projectpaths.projectpaths as prp
	prpaths = prp.ProjectPaths('knutsen')
	for i, e in enumerate(entities):
		if not e['version_latest']:
			continue
		version = e['version_latest']
		session = do_rv(entity_type, e, playback_settings, error_callback)
		session.playlist.rv_options.update({
		    'max_width': 1280,
		    'max_height': 720})
		session.playlist.RVIO_HACK_2014 = True

		import qshot.projectpaths.projectpaths as prp
		outpath = prpaths.get('movie_shot', seqname=e['seqname'],
			                  shotname=e['code'], step=version['step'])
		outpath = outpath.parent / version['code'] + '.mov'
		if outpath.exists():
			exists.append(outpath)
			continue
		cmd = session.get_command(outpath, max_width=1280, max_height=720)
		commands.append(cmd)
		print '%i of %i: %s' % (i+1, len(entities), cmd)

	if commands:
		import qshot.programs.rv.session as sessionfile
		sessionfilepath = sessionfile._session_path()
		sessionfilepath = Path(sessionfilepath).up(2) / 'quicktime_export'
		sessionfilepath = sessionfilepath.append_date()
		for i, cmd in enumerate(commands):
			Path(sessionfilepath, 'movie_%05d.bat' % i).write(cmd)
			sessionfilepath


class _HandlesDialog(QtGui.QDialog):
	def __init__(self, parent):
		super(_HandlesDialog, self).__init__(parent)
		self.setWindowTitle("Handles")

		config_page, config_global = parent.config_page, parent.config_global
		prj = config_page['projectname']
		handle_length_setting = config_global['playback']['handle_length']
		handles = handle_length_setting.get(prj, {}).get('default',(0,0))

		self.resize(174, 105)
		self.verticalLayout = QtGui.QVBoxLayout(self)

		self.formLayout = QtGui.QFormLayout()

		self.framesBeforeLabel = QtGui.QLabel(self)

		self.formLayout.setWidget(0, QtGui.QFormLayout.LabelRole, self.framesBeforeLabel)
		self.framesBeforeSpinBox = QtGui.QSpinBox(self)
		self.framesBeforeSpinBox.setMinimum(-1000)
		self.framesBeforeSpinBox.setMaximum(1000)
		self.framesBeforeSpinBox.setValue(handles[0])
		self.framesBeforeLabel.setText("Frames Before (head)")

		self.formLayout.setWidget(0, QtGui.QFormLayout.FieldRole, self.framesBeforeSpinBox)
		self.framesAfterLabel = QtGui.QLabel(self)

		self.formLayout.setWidget(1, QtGui.QFormLayout.LabelRole, self.framesAfterLabel)
		self.framesAfterSpinBox = QtGui.QSpinBox(self)
		self.framesAfterSpinBox.setMinimum(-1000)
		self.framesAfterSpinBox.setMaximum(1000)
		self.framesAfterSpinBox.setValue(handles[1])
		self.framesAfterLabel.setText("Frames After (tail)")

		self.formLayout.setWidget(1, QtGui.QFormLayout.FieldRole, self.framesAfterSpinBox)
		self.verticalLayout.addLayout(self.formLayout)

		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		self.verticalLayout.addWidget(self.buttonBox)

	def accept(self):
		config_page, config_global = self.parent().config_page, self.parent().config_global
		prj = config_page['projectname']
		handle_length_setting = config_global['playback']['handle_length']
		handle_length_setting.setdefault(prj, {})
		handle_length_setting[prj]['default'] =  (self.framesBeforeSpinBox.value(),
		                                          self.framesAfterSpinBox.value())
		print handle_length_setting
		super(_HandlesDialog, self).accept()


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = PlaybackOptionsMenu(None, {'playback':{
            'fullscreen':      False,
	        'quicktime_in_rv': True,
	        'session_beta':    True,
            'format':          'proxy',
            'play_audio':      True,
            'rvpush':          'set',
	        'audio_offset':     0,
	        'take_version':     '1k',
	        'matte':            (None,None),
	        'playback_range':   {},
	        'handle_length':    {'default': (2,2),
	                             'solan':   {'default': (6,6)}}
	        }}, {})
	widget.show()
	app.exec_()