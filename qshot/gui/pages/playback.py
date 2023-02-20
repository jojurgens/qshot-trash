from __future__ import print_function
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import map2

s__all__ = ['PlaybackButtons', 'PlaybackMixin', 'PlaybackOptionsMenu', 'PlaybackStepCombo',
           'do_playlist', 'do_rv', 'export_quicktime_command', 'select_rv_djv']

import time, datetime

from qshot.qt import QtCore, QtGui, Qt
from qshot import constants as c
from qshot import Path
from qshot import api
import qshot.qt.qthelpers as qth
import qshot.qt.widgets as widgets
from qshot.gui.main_config import SettingsMenu
import qshot.config.tasks as config_tasks
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.qt.style as qtstyle
import qshot.gui.toolbar3 as tb3
import qshot.gui.menus
import qshot.gui.tooltips
import qshot.sm
from qshot import loggers
LOG = loggers.getLogger(__name__)

class PlaybackMixin(object):
	_log = loggers.getLogger(__name__+'.PlaybackMixin')

	_rvpush_tag = str(int(time.time()))

	def _mixin__init_slots_after_build(self):
		self._log.debug('')

		for bar in ('toolBar', 'sidebar_left', 'sidebar_right', 'bottombar'):
			bar = getattr(self, bar, None)
			if bar is None:
				continue

			if hasattr(bar, 'play'):
				bar.play.connect(lambda: self.cmd_play())

			if hasattr(bar, 'play_selected'):
				bar.play_selected.connect(lambda: self.cmd_play(slectedOnly=True))

			if hasattr(bar, 'quickPlay'):
				bar.quickPlay.connect(lambda: self.cmd_play(quickPreview=True))

			if hasattr(bar, 'export'):
				qshot.RAISE_HELL('export command')
				bar.export.connect(lambda: self.cmd_export(True))

				if hasattr(bar, 'set_playback_option'):
					bar.set_playback_option.connect(lambda *x: self.set_playback_option(*x))

	def _mixin__on_show_contextmenu(self, menu):
		if hasattr(menu, 'signal_play'):
			menu.signal_play.connect(lambda: self.cmd_play(False))
			menu.signal_play_selected.connect(lambda: self.cmd_play(True))

	def _mixin_onDoubleClick(self, view, index):
		"""
		``_mixin_onDoubleClick()`` adds functionality when double clicking
		certain cells. Pages that inherit this class will launch playback
		when double clicking thumbnails."""
		colConfig = index.internalPointer().columnConfig(index)
		if colConfig.datatype in ('thumbnail', 'filmstrip')\
		   or 'ListView' in view.__class__.__name__:
			self.cmd_play(slectedOnly=True)
			return True

	def set_playback_option(self, key, value):
		self._log.debug('%s=%s' % (key, value))
		key, value = map2(str, (key, value))
		self._log.debug(key+': '+value)
		if value=='True': value = True
		if value=='False': value = False
		self.app18.preferences2018.playPrefs[key] = value

	def _play_animatic_hack(self):
		# hack fix to get an alternative way of playing animatic movs,
		# because Rv is completely useless
		from qshot.sql.model import Version
		from qshot.projectpaths import fix_paths

		shot_ids = [x['id'] for x in self.ENTITY_LIST2]
		version = Version.find(Version.step=='animatic',
								Version.shot_id.in_(shot_ids),
								order_by='newest', limit=1)[0]

		path = Path(version.path_root, version.path_base % 'mov')
		path = Path(fix_paths.join_projectdir(version['project']['path_root'], path))

		if not Path(path).exists():
			path = path.replace('_mjpeg', '_h264') # screw it - some kardemomme thing
		if Path(path).exists():
			from qshot.actions.run_script import play_in_vlc
			play_in_vlc(path)
		else:
			self.app18.show_warning('Could not find movie (%s)' % path)

	def play(self, slectedOnly=False, step='', play_neighbors=False,
				 do_play=True, showBusyCursor=True, play_all_shots_in_sequence=False,
				 quickPreview=False, play_animatic_hack=False, ):
		if quickPreview:
			self.widget.signal_command.emit('_showPlayerPopup',
											{'entities': self.entities(),
											 'selected': self.selectedEntities()})
			return
		if play_animatic_hack:
			self._play_animatic_hack()
			return

		self._log.debug('PLAY')
		slected = self._pageSelectedEntities()
		if self.page_type=='Task':
			slected = [x for x in slected if x['shot_id']]
			if not slected:
				self.showAppMessage('warn', 'Rv Playback',
				                    'No shot tasks selected')
				return

		if not self.ENTITY_LIST2:
			self.showAppMessage('warn', 'Rv Playback', 'No shots loaded')
			return

		if slectedOnly and not self._pageSelectedEntities():
			self.showAppMessage('warn', 'Rv Playback', 'Nothing selected')
			return

		if play_all_shots_in_sequence:
			import qshot.actions.playback as pl
			rrv = pl.play_shots_in_sequence(self, self.selectedEntities()[0])
			return rrv

		if play_neighbors:
			entities = self._pageSelectedEntities()
			import qshot.api.shot as api_shot
			neighbors = api_shot.get_neighbors(entities[0], versions=True)
			entities = [neighbors[0], entities[0], neighbors[1]]
		else:
			entities = self._pageSelectedEntities() \
			    if slectedOnly else self.ENTITY_LIST2

		if all([x.get('version_latest') == 'deferred_load' for x in entities]): # not None, you idiot - this isn't just shots
			self._log.debug('Cancel playback')
			self.showAppMessage('warn', 'No Versions Loaded',
		                        'Please wait until the Versions have loaded')
			return

		rrvv = do_rv(self.page_type, entities,
		             step = step or getattr(self, 'step', None),
	                 playback_settings = self.app18.preferences2018.playPrefs,
	                 error_callback = self.app18.gui.show_error)

		if rrvv and do_play:
			rrvv.play()
			if showBusyCursor:
				# FIXME: This won't work when called from ToolBar buttons.
				#        We have to set buttton as cursor target then.
				# Maybe we don't want to show cursor when using RvPush?
				qgrid = getattr(self, 'CONTROLLER', getattr(self, 'pageGrid'))
				self.app18.gui.setBusyCursor(restore=1000,
				                             widget=qgrid.viewManager.currentView)

		return rrvv
	cmd_play = play

	def getRvSession(self, slectedOnly=True):
		rv = self.cmd_play(slectedOnly=slectedOnly, do_play=False)
		try:
			session = rv.playlist.get_input(rvpush=False)
			return rv, session
		except Exception as err:
			self.app18.show_error(err.__class__.__name__, unicode(err))
			return None, None

_TIPS = qshot.gui.tooltips.PlaybackTips

class PlaybackSettingsMenu(SettingsMenu):
	_log = loggers.getLogger(__name__+'.PlaybackSettingsMenu')
	_what = 'playback'

	def __init__(self, parent, project):
		self.project = project
		super(PlaybackSettingsMenu, self).__init__(parent)

	def build(self):
		settings = self._menuSettings()

		self.createAction(
		    'Playback 2023 beta', 'PLAYBACK_BETA_2023',
		    lambda x: self.setSettingsValue(
		        what = 'PLAYBACK_BETA_2023',
		        value = settings['PLAYBACK_BETA_2023']
		        ),
		    checked = settings['play_mov_2022'],
		    parent = self
		)

		self.addSeparator()
		self._actions_rvpush()
		self.addSeparator()

		self._actions_audio()
		self.addSeparator()
		self._actions_playbackFormat() # choose between mov, exr, jopg etc

		if self.project['code'] in qshot.sm._GRINI_MOVIES: # dbconfig
			self._actions_dragonTakes()
			self._actions_matte()

		self.addSeparator()

		self.createAction('Play with Handles', 'play_handles',
		                  lambda x: self.setSettingsValue('play_handles', x),
		                  tooltip=_TIPS.skip_omit,
		                  checked = settings['play_handles'])
		self.createAction('Skip Omitted', 'skip_omit',
		                  lambda x: self.setSettingsValue('skip_omit', x),
		                  tooltip=_TIPS.skip_omit,
		                  checked = settings['skip_omit'])
		# old solan3 subshot thing. Not supported in Qshot 3
		##self.createAction('Skip SubShots', 'skip_subshots',
		##                  lambda x: self.setSettingsValue('skip_subshots', x),
		##                  tooltip="Don't play subshots.",
		##                  checked = settings['skip_subshots'])

		self.createAction('Only Show Selected Step', 'show_selected_step_only',
		                  lambda x: self.setSettingsValue('show_selected_step_only', x),
		                  tooltip =_TIPS.show_selected_step_only,
		                  checked = settings.get(c.show_selected_step_only, False))

	# The old handles system. Depreacted
	"""
	def _actions_handles(self):
		self._actionGroups['range'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['range'].setExclusive(True)
		projectname = self.config_page['project']['code']
		self.createAction('Play Shot In/Out', 'playback_range:cuts',
		                  lambda *x: self.setPlaybackRange('cuts', projectname),
		                  self._actionGroups['range'],
		                  checkable = True,
		                  checked = self.playbackRange(projectname)=='cuts',
		                  tooltip = _TIPS.playback_range_cuts)

		if projectname in qshot.sm._GRINI_MOVIES: # dbconfig
			self.createAction('Play Whole Range', 'playback_range:all',
							  lambda *x: self.setPlaybackRange('all', projectname),
							  self._actionGroups['range'],
							  checkable = True,
							  checked = self.playbackRange(projectname)=='all',
			                  tooltip = _TIPS.playback_range_cuts)
		else:
			self.createAction('Play With Handles', 'playback_range:handles',
			                  lambda *x: self.setPlaybackRange('handles', projectname),
			                  self._actionGroups['range'],
			                  checkable = True,
			                  checked = self.playbackRange(projectname)=='handles',
			                  tooltip = _TIPS.playback_range_handles)

			#self.createAction('Set Handle Length...',
			#                  'handle_length_dialog',
			#                  self.setHandles,
			#                  checkable = False,
			#                  tooltip='Set number of handle frames to play')
	"""
	def _actions_rvpush(self):
		PLAYBACK = self._menuSettings()
		self._actionGroups['rvpush'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['rvpush'].setExclusive(True)

		# rvpush_new
		self.createAction('Play in New Player', 'rvpush_new',
		                  lambda x: self.setSettingsValue('rvpush', ''),
		                  self._actionGroups['rvpush'],
		                  checkable = True,
		                  checked = PLAYBACK['rvpush'] == '',
		                  tooltip = _TIPS.rvpush_new)

		# rvpush_replace
		self.createAction('Replace in Current Player', 'rvpush_replace',
		                  lambda x: self.setSettingsValue('rvpush', 'set'),
		                  self._actionGroups['rvpush'],
		                  checked = PLAYBACK['rvpush'] == 'set',
		                  checkable = True,
		                  tooltip = _TIPS.rvpush_replace)

		# rvpush_merge - broken
		#self.createAction('Merge with Currently Playing', 'rvpush_merge',
		#                  lambda x: self.setSettingsValue('rvpush', 'merge'),
		#                  self._actionGroups['rvpush'],
		#                  checked = PLAYBACK['rvpush'] == 'merge',
		#                  checkable = True,
		#                  tooltip = _TIPS.rvpush_merge)


		#self.createAction('Fast Load Movs', 'fastloadmov',
		#                  lambda x: self.setSettingsValue('fastloadmov', x),
		#                  #self._actionGroups['fastloadmov'],
		#                  checked = PLAYBACK['fastloadmov'],
		#                  checkable = True)
		#self.createAction('Animatic Image Sequence', 'animatic_imseq',
		#                  lambda x: self.setSettingsValue('animatic_imseq', x),
		#                  #self._actionGroups['fastloadmov'],
		#                  checked = PLAYBACK['animatic_imseq'],
		#                  checkable = True)
		#self.createAction('Big Fix (beta)', 'fuck_mov_playback',
		#                  lambda x: self.setSettingsValue('fuck_mov_playback', x),
		#                  #self._actionGroups['fastloadmov'],
		#                  checked = PLAYBACK['fuck_mov_playback'],
		#                  checkable = True)
	def _actions_audio(self):
		self.createAction('Load Audio', 'play_audio',
		                  lambda x: self.setSettingsValue('play_audio', x),
		                  tooltip=_TIPS.play_audio)

		self._actions['setAudioOffset'] = \
		    self.createAction('Set Audio Offset...', 'audio_offset',
		                      self.setAudioOffset,
		                      tooltip=_TIPS.audio_offset)

	# Matte settings - Stop motion only
	def _actions_matte(self):
		PLAYBACK = self._menuSettings()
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

	def _actions_dragonTakes(self):
		PLAYBACK = self._menuSettings()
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
		PLAYBACK = self._menuSettings()
		self._actionGroups['proxy_fullres'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['proxy_fullres'].setExclusive(True)

		formatMenu = self##QtGui.QMenu(self)
		##formatMenu.setTitle("Highres/Proxy/Mov")
		#tip_proxy   = 'Play compressed proxy/lowres version (usually jpg/png)'
		self.addSeparator()

		#if self.project['code'] in qshot._RV_MOV_BETA:


		self.createAction(
		    'Play Movie version (beta)', 'play_mov_2022',
		    lambda x: self.setSettingsValue(
		        what = 'play_mov_2022',
		        value = not PLAYBACK['play_mov_2022']
		        ),
		    checked = PLAYBACK['play_mov_2022'],
		    parent = self
		)

		self.addSeparator()
		"""
		#elif self.project['code'] == 'kardemommeby':
		#	# Evil old poop
		#	self.createAction('Play Movie version', 'prioritize_mov',
		#					  lambda x: self.setSettingsValue('prioritize_mov',
		#													  not PLAYBACK['prioritize_mov']),
		#					  checked=PLAYBACK['prioritize_mov'],
		#					  parent=formatMenu)
		"""
		self.createAction('Use Proxy (jpg/png/mov)', 'proxy',
		                  lambda x: self.setSettingsValue('format', 'proxy'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']!='fullres',
						  parent=formatMenu)

		# fullres
		self.createAction('Use Fullres (exr/dpx/raw)', 'fullres',
		                  lambda x: self.setSettingsValue('format', 'fullres'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']=='fullres',
		                  parent=formatMenu)
		##self.addAction(formatMenu.menuAction())
		self.addSeparator()


	def setAudioOffset(self, *x):
		self._log.debug('')
		text, ok = QtGui.QInputDialog.getInt(self, 'Audio Offset',
		                                     'Enter number of frames:',
		                                     self._menuSettings()['audio_offset'] or 0)
		if ok:
			try:
				value = int(text)
			except:
				value = 0
			self._menuSettings()['audio_offset'] = value

	def setHandles(self):
		""" Set custom handle length. Currently disabled - there may be some
		unusual case where we want to use this - like if we have very lomh
		background plates, but it's disabled for now to make the gui less
		cluttered"""
		self._log.debug('')
		self._handlesDialog = _HandlesDialog(self)
		self._handlesDialog.show()

	def setPlaybackRange(self, what, projectname):
		self._log.debug('')
		playback_range = self._menuSettings()['playback_range']
		playback_range[projectname] = what

	def playbackRange(self, projectname):
		self._log.debug('')
		playbackRange = self._menuSettings()['playback_range'].get(projectname, 'cuts')
		if (playbackRange=='all'
			and projectname not in ('solan2', 'solan3', 'hakkebakke')):
			playbackRange = 'cuts'
		return playbackRange

	def updateSettingsMenu(self):
		options = self._menuSettings()
		play_in_rv = options['play_with'] == 'rv'
		play_mov = options['play_mov_2022']

		#if self.project['code'] in qshot._RV_MOV_BETA:
		play_mov = options['play_mov_2022']
		for option in ('play_audio', 'proxy', 'fullres',
	                   'audio_offset', 'play_handles', 'setAudioOffset'):
			if option in self._actions:
				self._callActionMethod(option, 'setDisabled', play_mov)

		if 'play_audio' in self._actions:
			self._actions['play_audio'].setChecked(options['play_audio'])
			if not play_mov:
				self._actions['play_audio'].setDisabled(
					options['rvpush']=='merge' or not play_in_rv)

		# DJV playback
		#for k in ['matte_185_66','rvpush_new', 'setAudioOffset',
	    #          'rvpush_replace','raw','matte','rvpush_merge',
	    #          'matte_185_100', 'crop_185',]:
		#	if k in self._actions:
		#		self._actions[k].setEnabled(play_in_rv)

		# 'Merge w currently playing' is broken
		#self._actions['rvpush_merge'].setDisabled(True)
		##if options['play_audio']:
		##	if self._actions['rvpush_merge'].isEnabled():
		##		self._actions['rvpush_merge'].setDisabled(True)
		##	if options['rvpush']=='merge':
		##		self._menuSettings()['rvpush'] = 'set'
		##elif not self._actions['rvpush_merge'].isEnabled():
		##	self._actions['rvpush_merge'].setEnabled(True)

		#if options['rvpush']=='merge':
		for ac in ('rvpush_new', 'rvpush_replace'): # 'rvpush_merge',
			if ac in self._actions:
				self._actions[ac].setDisabled(options['fastloadmov'])

		self._callActionMethod('rvpush_new',     'setChecked', True)
		self._callActionMethod('rvpush_merge',   'setChecked', options['rvpush']=='merge')
		self._callActionMethod('rvpush_replace', 'setChecked', options['rvpush']=='set')
		self._callActionMethod('proxy',         'setChecked', options['format']!='fullres')
		self._callActionMethod('fullres',       'setChecked', options['format']=='fullres')
		self._callActionMethod('skip_omit',     'setChecked', options.get('skip_omit') is True)
		self._callActionMethod('skip_subshots', 'setChecked', options.get('skip_subshots') is True)
		self._callActionMethod('audio_offset',  'setChecked', options.get('audio_offset') not in (None,'','0',0))
		self._callActionMethod('prioritize_mov','setEnabled', options.get('format')=='proxy')

	def _callActionMethod(self, name, methodName, *args, **kwargs):
		method = getattr(self._actions, methodName, None)
		if method:
			method(*args, **kwargs)



class PlaybackButtons(object):
	_log = loggers.getLogger(__name__+'.PlaybackButtons')

	def addPlayButton(self, owner, layout, label='Play', w=25, h=20): # w 60
		self.play_button = widgets.createIconButton(
		                                       owner, layout, label,
		                                       qicons2.film.play_darktheme,
		                                       lambda *x: self.play.emit(),
		                                       #iconWidth=18, iconHeight=18,
		                                       objectName = self.objectName()+'/playButton',
		                                       tooltip = 'Play All in Rv (Control+Spacebar)')
		return self.play_button

	def addPlaySelectedButton(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = widgets.createIconButton(
		                                owner, layout, label,
		                                qicons2.film.play_smallArrow_darktheme,
		                                lambda *x: self.play_selected.emit(),
		                                objectName = self.objectName()+'/playSelectedButton',
		                                tooltip = 'Play Selected in Rv (Spacebar)')
		return self.play_selected_button


	def addQuickPlayButton(self, owner, layout, label='QuickPlay', w=25, h=20):
		command = lambda *x: self.signal_command.emit ('_showPlayerPopup',
													   {'entities': self.page.selectedEntities()})
		self.quickPlayButton = widgets.createIconButton(owner, layout, 'Q', None, command,
		                                objectName = self.objectName()+'/quickPlayButton',
		                                tooltip = 'Play Selected in VLC popup window (Shotcut: Q)',
										width=w, height=h, flat=False)
		return self.quickPlayButton


class PlaybackStepCombo(QtGui.QComboBox):
	selectedStepSignal = QtCore.Signal(unicode)
	tip = 'Select pipeline step to use for image sequence paths and Rv playback'

	_stepCollectionLabels = {
		'date': 'Newest',
		'step': 'Highest Step',
		'animsteps': 'All Anim Steps',
		'rendersteps': 'All Render Steps'
	}

	def __init__(self, owner, layout=None, steps=None, page_type=''):
		super(PlaybackStepCombo, self).__init__(owner)
		self.DICT = self.__dict__
		self.page_type = page_type

		self.setStyleSheet(qtstyle.STYLESHEET.noChromeCombo)
		self.setToolTip(self.tip)
		self.setStatusTip(self.tip)
		self.setMinimumWidth(90)
		self.setMaximumWidth(90)
		self.view().setFocusPolicy(QtCore.Qt.NoFocus)
		self.view().setMinimumWidth(120)
		self.view().setMinimumHeight(55 + len(steps)*15)

		if layout:
			layout.addWidget(self)

		self.fill(steps)
		self.currentIndexChanged.connect(self.onChanged)

	def fill(self, steps):
		self.steps = steps

		if len(steps)>1:
			self.addItem(qicons2.view.calendar.getQIcon(),   self._stepCollectionLabels['date']),
			self.addItem(qicons2.arrow.thin_up_8.getQIcon(), self._stepCollectionLabels['step']),
			self.addItem(qicons2.tasks.anim_12.getQIcon(),   self._stepCollectionLabels['animsteps']),
			self.addItem(qicons2.tasks.render_12.getQIcon(), self._stepCollectionLabels['rendersteps']),
			self.addItem('')
			for i, step in enumerate(steps):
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
		LOG.debug('')
		tip = self.tooltips.get(step, '')
		self.setToolTip(tip)
		self.setStatusTip(tip)

		if step.lower() in self._stepCollectionLabels:
			qth.setComboValue(self, self._stepCollectionLabels[step.lower()], True)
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
				self.setCurrentIndex(i+5)
				self.blockSignals(False)
				return
		self.setCurrentIndex(0)
		self.blockSignals(False)

	def getValue(self):
		labelsSteps = {v:k for k,v in self._stepCollectionLabels.items()}
		text = self.currentText()
		if text in labelsSteps:
			return labelsSteps[text]
		else:
			return text.lower()

	def onChanged(self, idx):
		value = self.getValue()
		if value:
			self.selectedStepSignal.emit(value)


#------------------------------------------------------------------------------


RV_PUSH_TAG = None
import types

def do_playlist(entity_type,        # type: str
                entities,           # type: list[dict]
                step,               # type: str
                playback_settings,  # type: dict
                error_callback      # type: types.FunctionType
                ):
	LOG.debug('Get playlist for %i %s%s' % (len(entities), entity_type, ''
	                                        if len(entities)==1 else ''))
	"""
	import qshot.programs.rv as qsrv
	if qsrv.playlist_version(entities[0]['projectname'],
							 playback_settings)=='legacy':
		import qshot.programs.rv.qshot_playlist_legacy as pl
	else:
		import qshot.programs.rv.qshot_playlist as pl
	"""
	if playback_settings['PLAYBACK_BETA_2023']:
		import qshot.programs.rv.qshot_playlist_2023_MEGA_REFACTOR as pl
	else:
		import qshot.programs.rv.qshot_playlist as pl
	options = {}
	playlist = []

	if entity_type=='Sequence':
		seq_ids = list({e['id'] for e in entities})
		entities = api._fnd('Shot', sequence_id=seq_ids, map_entity=False)
		entities.fetch_master_versions(step or 'date')  # type: ignore

	if entity_type in ('Note', 'Task'):
		options = playback_settings.copy()
		options.pop('playback_format', None)
		options = dict((str(k), v) for k,v in options.items())
		LOG.nag('Call get_playlist_from_tasks()')
		playlist = pl.get_playlist_from_tasks(entities,
	                                          options['format']=='proxy',
		                                      error_callback=error_callback)
	else:
		LOG.nag('Call get_playlist_from_tasks()')
		options, playlist = pl.get_playlist_from_shotlist(entities, playback_settings)

	if playlist in (None, (None,None), False, (False, False)):
		LOG.debug('Nothing to play')
		return False, False

	if not playlist and entity_type == 'Sequence':
		error_callback('None of the selected sequences appear to have any shots.')
		LOG.debug('Abort playback')
		return options, None

	elif not any([e['source'] for e in playlist]):
		if entity_type == 'Sequence':
			message = ('None of the shots belonging to the selected sequences have\n'
					   'associated image sequences. ')
		elif entity_type == 'Take'\
			 and not any([x['source']['length_real'] for x in playlist]):
			message = ("The selected Take has no frames. If you know that it "
					   "does, right click it and run 'Refresh Take Data', then "
					   "reload this page and try again")
			error_callback(message, 'No footage found')
			LOG.debug('Abort playback')
			return options, None
		else:
			message = 'None of the current shots have associated image sequences. '

		message += '\nChanging to a different pipeline step may help.'

		if options['format'] == 'fullres':
			message += ('\n\nAlso, playback is set to fullres, which will not work if no \n'
						'dpx/exr footage exists for this shot. Try switching to Proxy.')
		error_callback(message, 'No footage found')
		LOG.debug('Abort playback')
		return options, None

	return options, playlist

'''
def select_rv_djv(entity_type, playlist, playback_settings):
	"""
	Currently unsupported!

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
		LOG.debug('Use DJV for playback')
		return 'djv'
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
'''

def do_rv(entity_type, entities, playback_settings, error_callback, step=''):
	LOG.debug('Do Rv playback')
	import qshot.programs.rv.rv as rv
	global RV_PUSH_TAG
	if not isinstance(entities, (list, tuple,set)):
		entities = [entities]

	options, playlist = do_playlist(entity_type, entities, step,
	                                playback_settings, error_callback)
	if not playlist:
		return False

	rvpush_operation = options.pop('rvpush')
	if rvpush_operation=='':
		rvpush_operation = 'set'
		RV_PUSH_TAG = str(int(time.time()))
	outfps = 24

	##play_with = select_rv_djv(entity_type, playlist, playback_settings)
	##if play_with == 'djv':
	##	# Currently unsupported
	##	import subprocess
	##	if Path(playlist[0]['source']).ext == '.mov':
	##		#imseq = playlist[0]['source']
	##		import os
	##		os.startfile(playlist[0]['source'])
	##	else:
	##		imseq = playlist[0]['source'] % playlist[0]['cut_in']
	##		subprocess.Popen(r'C:\qvisten_pipeline\programfiles\djv\bin\djv_view.exe "%s"' % imseq)
	##	return

	LOG.nag('playback.do_rv() - got playlist - now init rv.Rv() instance')
	rrvv = rv.Rv(playlist,
                 rvpush = True,
                 rvpush_operation = rvpush_operation,
                 rvpush_tag = RV_PUSH_TAG,
                 outfps = outfps,
                 **options)
	return rrvv


class _HandlesDialog(QtGui.QDialog):
	"""
	Set custom handle length. Currently disabled - there may be some
	unusual case where we want to use this - like if we have very lomh
	background plates, but it's disabled for now to make the gui less
	cluttered"""
	def __init__(self, parent):
		super(_HandlesDialog, self).__init__(parent)
		self.setWindowTitle("Handles")
		app = qshot.core.get_app_from_parent(self)
		config_page, playPrefs = parent.config_page, parent.app18.preferences2018.playPrefs
		prj = config_page['projectname']
		handle_length_setting = playPrefs['handle_length']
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
		config_page, playPrefs = self.parent().config_page, self.parent().app18.preferences2018.playPrefs
		prj = config_page['projectname']
		handle_length_setting = playPrefs['handle_length']
		handle_length_setting.setdefault(prj, {})
		handle_length_setting[prj]['default'] =  (self.framesBeforeSpinBox.value(),
		                                          self.framesAfterSpinBox.value())
		LOG.debug('Handles: %s' % handle_length_setting)
		super(_HandlesDialog, self).accept()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	from qshot.application import QshotApp
	from qshot.qt.style import applyStyle

	app = QshotApp(id_2018=[qshot.__id2__,'Demo/TagDialog'])
	applyStyle()

	menu = PlaybackSettingsMenu(None)


	def onClicked(*x):
		print("selected '%s'" % x)

	from qshot.qt import qtwidgets2 as qtw
	with qtw.Widget() as widget:
		with qtw.VBoxLayout(objectName='1') as lay1:
			b1 = qtw.PushButton('a1', objectName='a1',
								styleSheet='background:yellow',
								width=30, height=20,
								clicked=onClicked)
			b1.setMenu(menu)

		from qshot.config.tasks.step import get_steps
		steps = get_steps('Shot', playable=True)

		stepCombo = PlaybackStepCombo(None, lay1, steps, 'Shot')
		stepCombo.setValue('animsteps')
		stepCombo.selectedStepSignal.connect(onClicked)
		lay1.addWidget(stepCombo)
	widget.show()
	qapp.exec_()
