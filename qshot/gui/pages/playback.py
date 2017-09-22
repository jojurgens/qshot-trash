__all__ = ['PlaybackButtons', 'PlaybackMixin', 'PlaybackOptionsMenu', 'StepCombo',
           'do_playlist', 'do_rv', 'export_quicktime_command', 'select_rv_djv']

import time, datetime
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.lib.qpath import Path
import qshot.qt.qthelpers as hlp
import qshot.config_tasks as config_tasks
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.gui.toolbar3 as tb3
from qshot.config import FEATURE, COMMERCIAL

import qshot.icons2 as qicons

import qshot.gui.menus
import qshot.gui.toolbar3 as toolbar
from qshot.gui.pages.entity_page import EntityPage

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
BETA = qshot.__version__.startswith('2.4')


class PlaybackMixin(object):
	_debug = register_logger(_LOGNAME+'.PlaybackMixin').debug

	_rvpush_tag = str(int(time.time()))

	def _mixin__init_slots_after_build(self):
		self._debug('')

		def play(*x):
			self._debug('call play')
			self.cmd_play(False)

		def play_selected(*x):
			self._debug('call play (selected)')
			self.cmd_play(True)

		def play_both_solan_hack(*x):
			self.cmd_play_both_solan_hack(True)

		for bar in ('toolBar', 'sidebar_left', 'sidebar_right', 'bottombar'):
			bar = getattr(self, bar, None)
			if bar is None:
				continue

			if hasattr(bar, 'play'):
				bar.play.connect(lambda: self.cmd_play())

			if hasattr(bar, 'play_selected'):
				bar.play_selected.connect(lambda: self.cmd_play(slectedOnly=True))

			if hasattr(bar, 'play_both_solan_hack'):
				bar.play_both_solan_hack.connect(lambda: self.play_both_solan_hack())

			if hasattr(bar, 'export'):
				bar.export.connect(lambda: self.cmd_export(True))

			if hasattr(bar, 'set_playback_option'):
				bar.set_playback_option.connect(lambda *x: self.set_playback_option(*x))


	def _mixin__on_show_contextmenu(self, menu):
		self._debug('')
		if hasattr(menu, 'signal_play'):
			menu.signal_play.connect(lambda: self.cmd_play(False))
			menu.signal_play_selected.connect(lambda: self.cmd_play(True))

		if hasattr(menu, 'export'):
			menu.export.connect(lambda: self.cmd_export())


	def _mixin_onDoubleClick(self, view, index):
		"""
		``_mixin_onDoubleClick()`` adds functionality when double clicking
		certain cells. Pages that inherit this class will launch playback
		when double clicking thumbnails."""
		self._debug('')
		row, data, column = index.internalPointer().getBoogaBoogers2019(index)
		if column.datatype in ('thumbnail', 'filmstrip')\
		   or 'ListView' in view.__class__.__name__:
				self.cmd_play(slectedOnly=True)
				return True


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
			animatic2 = FEATURE+'solan2/editorial/sequences/%s/shots/animatic2/%s_animatic2.mov' \
				% (slec.sourcedata['seqname'], slec.sourcedata['code'])
			animatic3 = FEATURE+'solan2_animatic3/editorial/sequences/%s/shots/anim/%s_anim_v001.mov' \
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
	             play_neighbors=False):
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
		             step = getattr(self, 'step', None),
		             quicktime_TEMP_HACK2=quicktime_TEMP_HACK2,
	                 playback_settings = self.config_global['playback'],
	                 error_callback = self.show_error) # step arg is 2.4
		if rrvv:
			rrvv.play()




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

class PlaybackOptionsMenu(QtGui.QMenu):
	playbackMenuChanged = QtCore.Signal()

	def addFuckAction(self, label, rv_options_key, action_group, callback, enabled=True,
	                  checked=False, tooltip='', parent=None):
		parent = parent or self
		action = qth.makeAction(parent, label, callback, checkable=True,
	                            checked=checked, tooltip=tooltip)
		self.actions[rv_options_key] = action
		if action_group:
			action_group.addAction(action)
		#parent.addAction(action)
		action.setEnabled(enabled)

		return action

	def __init__(self, parent, config_global, config_page):
		super(PlaybackOptionsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self.config_global = config_global
		self.config_page = config_page

		self.actions = {}

		self._actions_rvpush()
		self.addSeparator()

		self._actions_playWithQuicktime(parent)
		self.addSeparator()

		if CONFIG.RV_FULLSCREEN:
			self.addFuckAction('Play Fullscreen', 'fullscreen', None,
				       lambda x: self.set_rv_option('fullscreen', x),
				       tooltip='Gooba gooba gooba.')
			self.addSeparator()

		# audio
		self.addFuckAction('Load Audio', 'play_audio', None,
		           lambda x: self.set_rv_option('play_audio', x),
		           tooltip='Rv will load much faster when audio playback is off.')

		self.actions['set_audio_offset'] = \
		    qth.makeAction(self, 'Set Audio Offset...', self.set_audio_offset,
		                   tooltip='Set audio offset in frames')
		self.addSeparator()

		self._actions_playbackFormat()

		if parent.project['code'] in ("solan2","solan3","hakkebakke"):
			self._actions_dragonTakes()
			self._actions_matte()

##		self._actions_overlay()
		self.addSeparator()
		self._actions_handles(parent)
		self.addSeparator()


		# audio
		self.addFuckAction('Skip Omitted', 'skip_omit', None,
		           lambda x: self.set_rv_option('skip_omit', x),
		           tooltip="Don't play shots with status Omit.",
		           checked = self.config_global.savedQsettings['playback']['skip_omit'])

		self.addFuckAction('Skip SubShots', 'skip_subshots', None,
		           lambda x: self.set_rv_option('skip_subshots', x),
		           tooltip="Don't play subshots.",
		           checked = self.config_global['playback'].get('skip_subshots'))


		# quicktime_in_rv
##		if parent.project['code']=="odd" and 'qshot-dev' in __file__:
##			quicktime = self.addFuckAction('Play Quicktimes in Rv', 'quicktime_in_rv', None,
##				                   lambda x: self.set_rv_option('quicktime_in_rv', x),
##				                   tooltip='Quicktime sucks')
##			quicktime.setChecked(PLAYBACK['quicktime_in_rv'])

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2232')

	def _actions_handles(self, parent):
		actionGroup_range = QtGui.QActionGroup(self, enabled=True)
		actionGroup_range.setExclusive(True)
		projectname = parent.project['code']

		qth.makeAction(self, 'Play Shot In/Out',
	                   lambda *x: self.set_playback_range('cuts', projectname),
	                   actionGroup = actionGroup_range,
	                   checkable = True,
	                   checked = self.get_playback_range(projectname)=='cuts',
		               tooltip = ("Plays the shot's exact frame range - as set in"
		                         " the shots's Cut In/Out fields"))

		qth.makeAction(self, 'Play Whole Range',
	                   lambda *x: self.set_playback_range('all', projectname),
	                   actionGroup = actionGroup_range,
	                   checkable = True,
	                   checked = self.get_playback_range(projectname)=='all',
		               tooltip = ("Play all frames that exist on disk for the"
		                          " currently loaded version (specified by"
		                          " the version's Source In/Source Out values)."))

		if projectname not in ('solan2','solan3','hakkebakke'):
			qth.makeAction(self, 'Play With Handles',
				           lambda *x: self.set_playback_range('handles', projectname),
				           actionGroup = actionGroup_range,
				           checkable = True,
				           checked = self.get_playback_range(projectname)=='handles',
			               tooltip = ("Play the shot's frame range plus a custom number of frames"
			                          " before and after (if they exist). The handle length is set"
			                          " by the 'Set Handle Length' command below."))

			qth.makeAction(self, 'Set Handle Length...',
				           self.set_handles,
				           tooltip='Set number of handle frames to play')

	def _actions_rvpush(self):
		PLAYBACK = self.config_global['playback']
		actionGroup_rvpush = QtGui.QActionGroup(self, enabled=True)
		actionGroup_rvpush.setExclusive(True)

		# rvpush_new
		self.addFuckAction('Play in New Player', 'rvpush_new', actionGroup_rvpush,
	               lambda x: self.set_rv_option('rvpush', ''),
	               checked = PLAYBACK['rvpush'] == '',
	               tooltip = 'Launch a new Rv player every time')

		# rvpush_replace
		self.addFuckAction('Replace in Current Player', 'rvpush_replace', actionGroup_rvpush,
	               lambda x: self.set_rv_option('rvpush', 'set'),
	               checked = PLAYBACK['rvpush'] == 'set',
	               tooltip = 'Replace the footage in the last opened Rv player')

		# rvpush_merge
		self.addFuckAction('Merge with Currently Playing', 'rvpush_merge', actionGroup_rvpush,
	               lambda x: self.set_rv_option('rvpush', 'merge'),
	               checked = PLAYBACK['rvpush'] == 'merge',
	               tooltip = 'Add the footage to the playback in the last opened Rv player. This does not work with audio.')


	def _actions_playWithQuicktime(self, parent):
		PLAYBACK = self.config_global['playback']

		if 1:#parent.config_page['page_type'] in ('Shot','Sequence'):
			actionGroup_proxy_quicktime_rv = QtGui.QActionGroup(self, enabled=True)
			actionGroup_proxy_quicktime_rv.setExclusive(True)

			if PLAYBACK.get('play_with') is None:
				# bug #3786736746 faens meny funkekke
				PLAYBACK['play_with'] = 'rv'
			if parent.project['code']=="solan2":
				quicktime = self.addFuckAction('Play with Quicktime', 'play_quicktime',
		               actionGroup_proxy_quicktime_rv,
		               lambda x: self.set_rv_option('play_with', 'quicktime'),
		               checked=PLAYBACK['play_with'] == 'quicktime')
##			rv = self.addFuckAction('Play in Rv', 'play_rv', actionGroup_proxy_quicktime_rv,
##		               lambda x: self.set_rv_option('play_with', 'rv'),
##		               checked=PLAYBACK['play_with'] == 'rv')
##			# 2.2.8 djv
##			djv = self.addFuckAction('Play in Djv', 'play_djv', actionGroup_proxy_quicktime_rv,
##		               lambda x: self.set_rv_option('play_with', 'djv'),
##		               checked=PLAYBACK['play_with'] == 'djv')
##			djv = self.addFuckAction('Auto Select Djv/Rv', 'play_some_djv', actionGroup_proxy_quicktime_rv,
##		               lambda x: self.set_rv_option('play_with', 'play_some_djv'),
##		               checked=PLAYBACK['play_with'] == 'play_some_djv')
			self.addSeparator()
		else:
			PLAYBACK['play_with'] = 'rv'

	def _actions_matte(self):
		PLAYBACK = self.config_global['playback']
		actionGroup_matte = QtGui.QActionGroup(self, enabled=True)
		actionGroup_matte.setExclusive(True)

		matteMenu = QtGui.QMenu(self)
		if matteMenu:
			matteMenu.setTitle("Matte")
			self.addAction(matteMenu.menuAction())

			self.addFuckAction('No Matte', 'matte', actionGroup_matte,
			                   lambda x: self.set_rv_option('matte', 'none'),
			                   checked=PLAYBACK['matte']=='none',
			                   parent=matteMenu)
			self.addFuckAction('66% Matte', 'matte_185_66', actionGroup_matte,
			                   lambda x: self.set_rv_option('matte', 'matte_185_66'),
			                   checked=PLAYBACK['matte']=='matte_185_66',
			                   parent=matteMenu)
			self.addFuckAction('100% Matte', 'matte_185_100', actionGroup_matte,
			                   lambda x: self.set_rv_option('matte', 'matte_185_100'),
			                   checked=PLAYBACK['matte']=='matte_185_100',
			                   parent=matteMenu)
##			self.addSeparator()
##			self.addFuckAction('Crop', 'crop_185', actionGroup_matte,
##			                   lambda x: self.set_rv_option('matte', 'crop_185'),
##			                   checked=PLAYBACK.get('matte')=='crop_185',
##			                   parent=matteMenu)

##	def _actions_overlay(self):
##		PLAYBACK = self.config_global['playback']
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
##				self.addFuckAction(code.capitalize(), code, actionGroup_fontSize,
##				                   lambda x, c=code: self.set_rv_option('fontSize', c),
##				                   checked=fontSize==code,
##				                   parent=matteMenu)


	def _actions_dragonTakes(self):
		PLAYBACK = self.config_global['playback']
		actionGroup_1k_5k_raw = QtGui.QActionGroup(self, enabled=True)
		actionGroup_1k_5k_raw.setExclusive(True)

		dragonMenu = QtGui.QMenu(self)
		if dragonMenu:
			dragonMenu.setTitle("Dragon Takes")
			self.addAction(dragonMenu.menuAction())

			self.addFuckAction('Dragon Takes: Play 1k jpg', '1k', actionGroup_1k_5k_raw,
		               lambda x: self.set_rv_option('take_version', '1k'),
		               checked=PLAYBACK['take_version']=='1k',
		               parent=dragonMenu)
			self.addFuckAction('Dragon Takes: Play 5k jpg', '5k', actionGroup_1k_5k_raw,
		               lambda x: self.set_rv_option('take_version', '5k'),
		               checked=PLAYBACK['take_version']=='5k',
		               parent=dragonMenu)
			self.addFuckAction('Dragon Takes: Play raw', 'raw', actionGroup_1k_5k_raw,
		                   lambda x: self.set_rv_option('take_version', 'raw'),
		                   checked=PLAYBACK['take_version']=='raw',
		                   parent=dragonMenu)


	def _actions_playbackFormat(self):
		PLAYBACK = self.config_global['playback']
		actionGroup_proxy_fullres = QtGui.QActionGroup(self, enabled=True)
		actionGroup_proxy_fullres.setExclusive(True)

		formatMenu =  QtGui.QMenu(self)
		formatMenu.setTitle("Highres/Proxy")
		label_proxy   = 'Use Proxy (jpg/png)'
		label_fullres = 'Use Fullres (exr/dpx/raw)'

		# proxy
		self.addFuckAction(label_proxy,   'proxy', actionGroup_proxy_fullres,
	           lambda x: self.set_rv_option('format', 'proxy'),
	           checked=PLAYBACK['format']!='fullres',
	               parent=formatMenu)

		# fullres
		self.addFuckAction(label_fullres, 'fullres', actionGroup_proxy_fullres,
	               lambda x: self.set_rv_option('format', 'fullres'),
	               checked=PLAYBACK['format']=='fullres',
	               parent=formatMenu)
		self.addAction(formatMenu.menuAction())

	def set_audio_offset(self, *x):
		text, ok = QtGui.QInputDialog.getText(self, 'Audio Offset',
	                                          'Enter number of frames:')
		if ok:
			self.config_global['playback']['audio_offset'] = int(text)

	def set_handles(self):
		self._handlesDialog = _HandlesDialog(self)
		self._handlesDialog.show()

	def set_playback_range(self, what, projectname):
		playback_range = self.config_global['playback']['playback_range']
		playback_range[projectname] = what

	def get_playback_range(self, projectname):
		playback_range = self.config_global['playback']['playback_range']
		return playback_range.get(projectname, 'cuts')

	def set_rv_option(self, what, value, blockSignals=False):
		self.config_global['playback'][what] = value
		if not blockSignals:
			self.update()
		self.playbackMenuChanged.emit()

	def update(self):
		options = self.config_global['playback']

		if CONFIG.RV_FULLSCREEN:
			self.actions['fullscreen'].setChecked(options['fullscreen'])
		#self.actions['fullscreen'].setEnabled(options['rvpush'] in (None,''))

		self.actions['play_audio'].setChecked(options['play_audio'])

		play_in_rv = options['play_with'] not in ('djv','quicktime')
		for k in ['matte_185_66','rvpush_new', 'set_audio_offset',
	              'rvpush_replace','raw','matte','rvpush_merge',
	              'matte_185_100', 'crop_185',]:
			if k in self.actions:
				self.actions[k].setEnabled(play_in_rv)
		self.actions['play_audio'].setDisabled(options['rvpush']=='merge' or not play_in_rv)

##		if options['play_audio']:
##			self.actions['rvpush_new'].setChecked(True)
##			self.actions['rvpush_replace'].setDisabled(True)
##			self.actions['rvpush_merge'].setDisabled(True)
##			self.set_rv_option('rvpush', '', blockSignals=True)
##		else:
##			self.actions['rvpush_replace'].setEnabled(True)
##			self.actions['rvpush_merge'].setEnabled(True)
##			self.actions['rvpush_new'].setChecked(options['rvpush']=='')
##			self.actions['rvpush_replace'].setChecked(options['rvpush']=='set')
##			self.actions['rvpush_merge'].setChecked(options['rvpush']=='merge')

		self.actions['proxy'].setChecked(options['format']!='fullres')
		self.actions['fullres'].setChecked(options['format']=='fullres')
		self.actions['skip_omit'].setChecked(options.get('skip_omit') is True)
		self.actions['skip_subshots'].setChecked(options.get('skip_subshots') is True)

	def showEvent(self, event):
		self.update()


	def __commands():
		pass


class PlaybackButtons(object):
	_debug = register_logger(_LOGNAME+'._ToolbarButtons').debug
	_signal = register_logger(_LOGNAME+'._ToolbarButtons.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		self.play_button = tb3.make_iconbutton(owner, layout, label,
		                                       qicons2.film.play_darktheme,
		                                       lambda *x: self.play.emit(),
		                                       #iconWidth=18, iconHeight=18,
		                                       objectName = self.objectName()+'/playButton',
		                                       tooltip = 'Play All in Rv (Control+Spacebar)')
		return self.play_button


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_smallArrow_darktheme,
		                                lambda *x: self.play_selected.emit(),
		                                objectName = self.objectName()+'/playSelectedButton',
		                                tooltip = 'Play Selected in Rv (Spacebar)')
		return self.play_selected_button


	def add_play_quicktime_button(self, owner, layout, label='Play Quicktime', w=25, h=20):
		self.play_quicktime_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.filetypes.mov,
		                                lambda *x: self.signal_command.emit('play_quicktime_sjksjk', {}),
		                                tooltip = 'Play Selected in Rv (Spacebar)')
		return self.play_selected_button


##	def add_play_both_button(self, owner, layout, label='Play Selected', w=25, h=20):
##		self.play_selected_button = tb3.make_iconbutton(
##		                                owner, layout, label,
##		                                qicons2.film.play_versions_darktheme_16,
##		                                lambda *x: self.play_both_solan_hack.emit(),
##		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
##		return self.play_selected_button


class StepCombo(QtGui.QComboBox):
	changed = QtCore.pyqtSignal(unicode)
	tip = 'Select pipeline step to use for image sequence paths and Rv playback'

	__logname = 'qgui.widgets.StepCombo'
	__debug = qshot.loggers.register_logger(__logname).debug

	_steps = config_tasks.Steps3()

	def __init__(self, owner, layout=None, steps=None, page_type=''):
		super(StepCombo, self).__init__(owner)
		self.DICT = self.__dict__
		self.__debug('')
		self.page_type = page_type

		self.setStyleSheet(CONFIG.look['stylesheets']['noChromeCombo'])
		self.setToolTip(self.tip)
		self.setStatusTip(self.tip)
		self.setMinimumWidth(78)
		self.setMaximumWidth(78)
		self.view().setFocusPolicy(QtCore.Qt.NoFocus)
		self.view().setMinimumWidth(84)
		self.view().setMinimumHeight(45 + len(steps)*15)

		if layout:
			layout.addWidget(self)

		self.fill(steps)

	def fill(self, steps):
		self.steps = steps

		if len(steps)>1:
			self.addItem(qicons2.qshot.sg_task.getQIcon(), 'Date')
			self.addItem(qicons2.shotgun.Task.getQIcon(), 'Step')
			self.addItem('')
		#self.addSe
		for i, step in enumerate(steps):
			#step = self._steps[self.page_type][step['code']]
			self.addItem(step.qicon, step.name)
			if step.code=='date':
				self.setItemData(i, ("Always play the newest version. If an anim blast "
				                     "is newer than a render, for example, the anim "
				                     "blast will be played."), Qt.ToolTipRole)
			if step.code=='step':
				self.setItemData(i, ("Always play the version that exists for the highest step. "
				                     "If there's a new, approved Anim blast, and an old, "
				                     "rejected render, the render will still be played."), Qt.ToolTipRole)


	tooltips = {
	    'date': ("Always play the newest version. If an Anim blast "
	             "is newer than a render, for example, the anim "
	             "blast will be played."),
	    'status': ("Always play the version that has the highest status. "
	               "If the Anim task is Approved, and a Lighttask is "
	               "In Progress, the blast will be played."),
	    'step': ("Always play the version that exists for the highest step. "
	             "If there's a new, approved Anim blast, and an old, "
	             "rejected render, the render will still be played.")
	}

	def setValue(self, step, blockSignals=True):
		self.__debug('')
		tip = self.tooltips.get(step, '')
		self.setToolTip(tip)
		self.setStatusTip(tip)

		if step.lower() in ('date','status', 'step'):
			qth.setComboValue(self, step.capitalize(), True)
			return

		if isinstance(step, basestring):
			step = {'code': step}
		if step:
			text = step['code']
		else:
			text = ''
		self.blockSignals(blockSignals)
		for i, comboStep in enumerate(self.steps):
			if comboStep['code'].lower() == step['code']:
				self.setCurrentIndex(i+3)
				self.blockSignals(False)
				return
		self.setCurrentIndex(0)
		self.blockSignals(False)

	def getValue(self):
		return str(self.currentText()).lower()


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

def do_rv(entity_type, entities, playback_settings, error_callback, step='',
          quicktime_TEMP_HACK2=False):
	import qshot.programs.rv.rv as rv
	global RV_PUSH_TAG
	if not isinstance(entities, (list, tuple,set)):
		entities = [entities]

	if BETA and entity_type=='Shot':
		# We only load the most important fields for display in shot grid.
		# Rv playback needs more, so feth all version data now
		import qshot.reader_new as read
		tm = time.time()
		read.add_master_version_to_shot(entities, step, inject=True)
##			                            inject=True, all_columns=True)
		print 'RV>add_master_version_to_shot: %s sec' % round(time.time()-tm, 3)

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
	qapp = QtGui.QApplication([])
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
	qapp.exec_()
