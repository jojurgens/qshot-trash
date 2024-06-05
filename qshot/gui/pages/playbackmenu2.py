__all__ = ['PlaybackSettingsMenu', 'DemoMenu']

import time, datetime
from qshot.qt import QtCore, QtGui, Qt
from qshot import constants as c
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.gui.menus
import qshot.gui.tooltips
import qshot.qt.widgets


from qshot import loggers
from qshot.qsix import basestring
_PREFSLOG = loggers.getLogger('qshot.SETTINGS_GET.playbackmenu')

_TIPS = qshot.gui.tooltips.PlaybackTips


class SettingsMenu(qshot.qt.widgets.MenuWithTips):
	settingChanged = QtCore.Signal(dict)

	def __init__(self, parent, app, project):
		super(SettingsMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.setTearOffEnabled(True)
		self.app18 = qshot.connect_app2018(self, app)
		self.project = project
		self._actions = {}
		self._actionGroups = {}
		self.build()
		if hasattr(self, 'setValue'):
			qshot.RAISE_HELL('setValue method')
		self.hovered.connect(self.showActionToolTip)

	def _menuSettings(self):
		return self.app18.preferences2018[self._what]

	def settings(self):
		return self.app18.preferences2018[self._what]

	def _getSettingsValue(self, key):
		return self.settings()[key]

	def setSettingsValue(self, what, value, blockSignals=False):
		_PREFSLOG.debug("Set %s='%s'" % (what, value))
		self.settings()[what] = value
		if not blockSignals:
			self.updateSettingsMenu()
		self.settingChanged.emit({what: value})

	def showEvent(self, event):
		self.updateSettingsMenu()

	def createAction(self, label, key, callback=None, actionGroup=None,
	                 enabled=True, checkable=True, checked=None,
	                 tooltip='', parent=None):
		parent = parent or self
		assert isinstance(label, basestring)
		assert isinstance(key, str)
		assert actionGroup is None or isinstance(actionGroup, QtGui.QActionGroup)
		assert isinstance(checkable, bool)
		if callback is None:
			callback = lambda x: self.setSettingsValue(key, x)
		else:
			assert(callable(callback))
			assert not isinstance(callback, QtGui.QActionGroup)
		action = qth.makeAction(parent, label, callback,
		                        checkable=checkable, checked=checked,
		                        tooltip=tooltip)
		self._actions[key] = action
		if actionGroup:
			actionGroup.addAction(action)
		#parent.addAction(action)
		action.setEnabled(enabled)
		return action

	def updateSettingsMenu(self):
		_PREFSLOG.debug('')
		settings = self.settings()
		for key, action in self._actions.items():
			value = self.settings().get(key, False)
			action.setChecked(value)

	def setIntDialog(self, key, label, text='Enter a number', default=None):
		self._log.debug('')
		if default is None:
			settings = self._menuSettings()
			default = settings.get(key, -1)
		text, ok = QtGui.QInputDialog.getInt(self, label, text, default)
		if ok:
			try:
				value = int(text)
			except:
				value = 0
			self._menuSettings()[key] = value


class PlaybackSettingsMenu(SettingsMenu):
	_log = loggers.getLogger(__name__+'.PlaybackSettingsMenu')
	_what = 'playPrefs'
	#_what = 'playback'

	def build(self):
		settings = self._menuSettings()
		self._actions_rvpush()
		self.addSeparator()

		##self._actions_playWithQuicktime()
		self.addSeparator()

		# audio
		self.createAction('Play Audio', 'play_audio',
		                  lambda x: self.setSettingsValue('play_audio', x),
		                  tooltip=_TIPS.play_audio)

		self._actions['setAudioOffset'] = \
		    self.createAction('Set Audio Offset...', 'audio_offset',
		                      self.setAudioOffset,
		                      tooltip=_TIPS.audio_offset)

		self.addSeparator()
		self._actions_playbackFormat()

		if self.project['code'] in ("solan2", "solan3", "hakkebakke"):
			self._actions_dragonTakes()
			self._actions_matte()

		self.addSeparator()
		self._actions_handles()
		self.addSeparator()

		# audio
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

	def _actions_handles(self):
		self._actionGroups['range'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['range'].setExclusive(True)
		projectname = self.project['code']
		self.createAction('Play Shot In/Out', 'playback_range:cuts',
		                  lambda *x: self.setPlaybackRange('cuts', projectname),
		                  self._actionGroups['range'],
		                  checkable = True,
		                  checked = self.playbackRange(projectname)=='cuts',
		                  tooltip = _TIPS.playback_range_cuts)

		if projectname in ('solan2','solan3','hakkebakke'): # dbconfig
			self.createAction('Play Whole Range', 'playback_range:all',
							  lambda *x: self.setPlaybackRange('all', projectname),
							  self._actionGroups['range'],
							  checkable = True,
							  checked = self.playbackRange(projectname)=='all',
			                  tooltip = _TIPS.playback_range_all)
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

		# rvpush_merge
		self.createAction('Merge with Currently Playing', 'rvpush_merge',
		                  lambda x: self.setSettingsValue('rvpush', 'merge'),
		                  self._actionGroups['rvpush'],
		                  checked = PLAYBACK['rvpush'] == 'merge',
		                  checkable = True,
		                  tooltip = _TIPS.rvpush_merge)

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
		# proxy
		self.createAction('Use Proxy (jpg/png/mov)', 'proxy',
		                  lambda x: self.setSettingsValue('format', 'proxy'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']!='fullres')

		# fullres
		self.createAction('Use Fullres (exr/dpx/raw)', 'fullres',
		                  lambda x: self.setSettingsValue('format', 'fullres'),
		                  self._actionGroups['proxy_fullres'],
		                  checked=PLAYBACK['format']=='fullres')

		self.createAction('Play Movie when imgseq and mov exist', 'prioritize_mov',
		                  lambda x: self.setSettingsValue('prioritize_mov',
														  not PLAYBACK['prioritize_mov']),
		                  checked=PLAYBACK['prioritize_mov'])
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

		self._actions['play_audio'].setChecked(options['play_audio'])

		play_in_rv = options['play_with'] == 'rv'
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
		##		self._menuSettings()['rvpush'] = 'set'
		##elif not self._actions['rvpush_merge'].isEnabled():
		##	self._actions['rvpush_merge'].setEnabled(True)

		#if options['rvpush']=='merge':
		self._actions['rvpush_new'].setChecked(True)
		self._actions['rvpush_merge'].setChecked(options['rvpush']=='merge')
		self._actions['rvpush_replace'].setChecked(options['rvpush']=='set')
##
##			#self._actions['rvpush_new'].setChecked(options['rvpush']=='')
##			#self._actions['rvpush_replace'].setChecked(options['rvpush']=='set')
##			#self._actions['rvpush_merge'].setChecked(options['rvpush']=='merge')
		self._actions['proxy'].setChecked(options['format']!='fullres')
		self._actions['fullres'].setChecked(options['format']=='fullres')
		self._actions['skip_omit'].setChecked(options.get('skip_omit') is True)
		#self._actions['skip_subshots'].setChecked(options.get('skip_subshots') is True)
		self._actions['audio_offset'].setChecked(options.get('audio_offset') not in (None,'','0',0))
		self._actions['prioritize_mov'].setEnabled(options.get('format')=='proxy')

	def _onParentCloseMakeVeryNiceSave(self):
		self.app18.preferences2018.save_preferences()


class DemoMenu(PlaybackSettingsMenu):
	##def __init__(self, *args, **kwargs):
	##	super(DemoMenu, self).__init__(*args, **kwargs)
	##	self._TEST = _configTest(self)
	##	self._TEST

	def build(self, *args, **kwargs):
		super(DemoMenu, self).build(*args, **kwargs)

		self.addSeparator()

		settings = self._menuSettings()
		self.radioActions()
		self.addSeparator()

		self._actions['demoBool'] = \
			self.createAction('Demo - Boolean', 'demoBool',
							  lambda x: self.setSettingsValue('demoBool', x),
							  checked = settings.get('demoBool', False))
		self._actions['intDemo'] = \
			self.createAction('Demo - Int', 'intDemo',
							  lambda: self.setIntDialog('intDemo', 'IntDemo'))

		qth.makeAction(self, 'SavePrefs',
					   self.app18.preferences2018.save_preferences,
					   qicons.actions.save_grey.QIcon)

	def radioActions(self):
		PLAYBACK = self.settings()
		self._actionGroups['radioActions'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['radioActions'].setExclusive(True)
		actions = []
		entries = (('First Option',  'first', "Do the first thing"),
				('Second Option', 'second', "Do the second thing)"),
				('Third Option', 'third', "Do the third thing)"))
		for label, value, tooltip in entries:
			actions.append(
				self.createAction(label, 'doThing',
								  lambda x, v=value: self.setSettingsValue('doThing', v),
								  self._actionGroups['radioActions'],
								  checkable = True,
								  checked = PLAYBACK.get('doThing')==value,
								  tooltip = tooltip))
		if not any([PLAYBACK.get('doThing')==value
					for label, value, tooltip in entries]):
			actions[0].setChecked(True)



def _configTest(parent):
	entries = [
			{'type': 'radioCollection',
			 'key': 'rvpush',
			 'default': 'rvpush_new',
			 'children': [
				 {'label': 'Play in New Player',           'value': '',      'tooltip': _TIPS.rvpush_new},
				 {'label': 'Replace in Current Player',    'value': 'set',   'tooltip': _TIPS.rvpush_replace},
				 {'label': 'Merge with Currently Playing', 'value': 'merge', 'tooltip': _TIPS.rvpush_merge}
				 ]
			},
			'-',
			{'label': 'Play Audio',          'key': 'play_audio'},
			{'label': 'Set Audio Offset...', 'key': 'audio_offset', 'callback': parent.setAudioOffset},
			'-',
			{'type': 'radioCollection',
			 'key': 'format',
			 'default': 'proxy',
			 'children': [
				 {'label': 'Use Proxy (jpg/png/mov)',   'value': 'proxy'},
				 {'label': 'Use Fullres (exr/dpx/raw)', 'value': 'fullres'}]
			},
			{'label': 'Play Movie when imgseq and mov exist',
			 'key': 'prioritize_mov',
			 'disableIf': ('format', 'is', 'fullres')
			 },
			'-',
			{'type': 'radioCollection',
			 'key': 'range',
			 'default': 'cuts',
			 'children': [
				 {'label': 'Play Shot In/Out',
				  'value': 'cuts',
				  'tooltip': _TIPS.playback_range_cuts},
				 {'label': 'Play Whole Range',
				  'value': 'all',
				  'tooltip': _TIPS.rvpush_replace,
				  'hideIf': ['projectname', 'not_in', ('solan2','solan3','hakkebakke')]},
				 {'label': 'Play With Handles',
				  'value': 'handles',
				  'tooltip': _TIPS.playback_range_handles},
				 ]
			 },
			'-',
			{'label': 'Skip Omitted', 'key': 'skip_omit'},
			{'label': 'Only Show Selected Step', 'key': 'show_selected_step_only'}
			]
	return entries


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	from qshot.application import QshotApp
	from qshot.qt.style import applyStyle

	app = QshotApp(id_2018=[qshot.__id2__,'Demo/TagDialog'])
	applyStyle()

	def onClicked(*x):
		print("selected '%s'" % x)

	def closeEvent(*x):
		menu._onParentCloseMakeVeryNiceSave()

	menu = DemoMenu(None, app, {'code': 'kardemommeby'})
	button = QtGui.QPushButton('MenuTest')
	button.closeEvent = closeEvent
	button.setMenu(menu)
	button.show()
	menu.show()
	qapp.exec_()
