from __future__ import print_function
from qshot.qsix import reload
__all__ = ['goToEnd', 'goToStart', 'go_to_end', 'play',
           'set_playback_range_to_selected', 'stepFrame', 'step_frame_next',
           'step_frame_previous', 'step_key_or_shot_next', 'step_key_or_shot_previous']

import sys
if 'maya' in sys.executable.lower():
	import pymel.all as p
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p
	import qshot.programs.maya._fake_pymel.maya.cmds as m

def _commands(which):
	commands = {
	    'play':                      [lambda: p.mel.togglePlayback(),
	                                  lambda: p.mel.sequencerPlayForward()],
	    'step_frame_previous':       [lambda: stepFrame(-1),
	                                  lambda: p.mel.sequencerStepOneFrame(-1)],
	    'step_frame_next':           [lambda: stepFrame(1),
	                                  lambda: p.mel.sequencerStepOneFrame(1)],
	    'step_key_or_shot_previous': [lambda: p.mel.eval('currentTime -edit `findKeyframe -timeSlider  -which previous`'),
	                                  lambda: p.mel.sequencerGotoShot(-1)],
	    'step_key_or_shot_next':     [lambda: p.mel.eval('currentTime -edit `findKeyframe -timeSlider  -which next`'),
	                                  lambda: p.mel.sequencerGotoShot(1)],
	    'go_to_start':               [lambda: goToStart(),
	                                  lambda: p.mel.sequencerGotoStart()],
	    'go_to_end':                 [lambda: goToEnd(),
	                                  lambda: p.mel.sequencerGotoEnd()],
	}
	if which=='togglePlaybackSpeed':
		return self.togglePlaybackSpeed()
	if which=='togglePlaybackSpeed':
		return self.togglePlaybackSpeed()

	where = 'sequenceEditor' in p.getPanel(withFocus=True)
	print(where, p.getPanel(withFocus=True))
	commands[which][where]()

def play():
	'''Start/stop playback. Maya will use the timeline or the Sequence Editor,
	depending on which panel has is selected'''
	_commands('play')

def step_frame_previous():
	'''Go to the previous frame. Maya will use the timeline or the Sequence Editor,
	depending on which panel has is selected'''
	_commands('step_frame_previous')

def step_frame_next():
	'''Go to the next frame. Maya will use the timeline or the Sequence Editor,
	depending on which panel has is selected'''
	_commands('step_frame_next')

def step_key_or_shot_previous():
	'''Go to the next shot (if the Sequence Editor is active) OR the next keyframe.'''
	_commands('step_key_or_shot_previous')

def step_key_or_shot_next():
	'''Go to the previous shot (if the Sequence Editor is active) OR the previous keyframe.'''
	_commands('step_key_or_shot_next')

def go_to_start():
	'''Jump to the first frame in the timeline. Playback will continue if it is currently on.'''
	_commands('go_to_start')

def go_to_end():
	'''Jump to the last frame in the timeline.'''
	_commands('go_to_end')

def goToStart(keepPlaying=True):
	"""Jump back to first frame and go on playing."""
	isPlaying = p.play(q=1, state=1)
	p.play(state=False)
	p.currentTime(p.playbackOptions(query=1, min=1),  edit=1)
	if isPlaying:
		p.evalDeferred("p.play(state=1)")

def goToEnd():
	"""Jump to last frame."""
	isPlaying = p.play(q=1, state=1)
	p.play(state=False)
	p.currentTime(p.playbackOptions(query=1, max=1),  edit=1)

##def togglePlaybackSpeed():
##	'''Togggle between playing all frames and real time (24/25/30 fps)
##	while Maya is playing.
##	'''
##	p.mel.eval('''
##        int $isPlaying = `play -q -state`;
##        if ( $isPlaying ) play -state off;
##        playbackOptions -ps ( !`playbackOptions -q -ps` );
##        if ( $isPlaying ) play -state on;''')


def stepFrame(direction=1):
	"""Overrides Maya standard ``NextFrame/PreviousFrame`` command, to make
	hotkey work in all panels."""
	#direction = [-1,1][goToNext]
	currentPanel = p.getPanel(withFocus=True) # -withFocus-withFocus mel2py fail
	panelType = p.getPanel(to=currentPanel)
	if panelType == "scriptedPanel" \
      and p.scriptedPanel(currentPanel, q=1, type=1) == "sequenceEditorPanel":
			p.sequenceManager(ct=(p.sequenceManager(q=1, ct=1) + direction))
	else:
		p.currentTime(p.currentTime(q=1) + direction)


def set_playback_range_to_selected():
	'''Sets the playback range to the area that is selected (highlighted in red)
	in the graphEditor.

	When nothing si selected, the Split Polygon Tool is activated instead. It is
	highly recommended that you assign this command to the alt-s hotkey, since
	that's a pretty obvious place for both commands. ::

	    python("apps.maya.anim.commands.setPlaybackRangeToSelected()")
	'''
	mel.eval(('float $highlight[] = `timeControl -q -rangeArray $gPlayBackSlider`;'+
	          'playbackOptions -min $highlight[0] -max ($highlight[1]-1);'))


def install():
	for cmd in ('play',
	            'step_frame_previous', 'step_frame_next',
	            'step_key_or_shot_previous', 'step_key_or_shot_next',
	            'go_to_start', 'go_to_end', 'set_playback_range_to_selected'):
		if not p.runTimeCommand('qPlayback__%s' % cmd, exists=True):
			p.runTimeCommand('qPlayback__%s' % cmd)
		else:
			p.runTimeCommand('qPlayback__%s' % cmd, edit=True,
		                     category = 'Playback Controls',
		                     annotation = 'Combined playback hotkeys for use in Maya ViewPorts and the Camera Sequencer.',
		                     command = ("import qshot.programs.maya.playback as qplay\n"
		                                "qplay.%s()") % cmd)

		# Opemn HotKeyEditor and select categegory
		p.mel.eval(('hotkeyEditor; '+
	                'textScrollList -e -selectItem "Playback Controls" HotkeyEditorCategoryTextScrollList;'+
	                'hotkeyEditorCategoryTextScrollListSelect;'+
	                'textScrollList -e -selectItem "qPlayback__go_to_end" HotkeyEditorCommandTextScrollList;'+
	                'hotkeyEditorCommandTextScrollListSelect'))

if __name__=='__main__':
	import qshot.programs.maya.playback as qplay
	reload(qplay)
	qplay.install()



'''
qplay.play()

qplay.step_frame_previous()
qplay.step_frame_next()

qplay.step_key_or_shot_previous()
qplay.step_key_or_shot_next()

qplay.go_to_start()
qplay.go_to_end()
'''



