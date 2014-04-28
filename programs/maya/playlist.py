VERSION = '1.5.3'

import os
import pymel.all as p
import qshot.programs.maya.commands as qcm
import qshot.qt.icons as qicons

import apps.maya.debug.refresh_modules as rfr
reload(qcm)


def refresh():
	pass

BALLS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/ball/%s.png'

def qPlayList(junior=True):
	if not p.mel.exists('qPlaylistWindow'):
		p.mel.source(os.path.dirname(__file__).replace('\\','/')+'/shotPlaylistPanel.mel')
	p.mel.qPlaylistWindow(junior)


def playlistTimeChanged_callback():
	print "playlistTimeChanged_callback"

	shots = p.sequenceManager(listShots=1) or []
	localShots = qcm.getCurrentShots(False)
	globalShots = qcm.getCurrentShots(True)

	seqManager = p.mel.getSequenceManager()
	localRange = p.playbackOptions(q=1, min=True), p.playbackOptions(q=1, max=True)
	globalRange = p.getAttr(seqManager+'.rangeMin'),  p.getAttr(seqManager+'.rangeMax')
	#prinxt 'local:', qcm.getCurrentShots(False, name_range=True)
	#prinxt 'global:',qcm.getCurrentShots(True, name_range=True)
	offColor = 0.3
	for s in shots:
		#try:
		#prinxt s, __file__
		if s in localShots:
			#prinxt 'enable', s, 'localTimeHighlight_'+str(s)
			p.symbolButton('localTimeHighlight_'+s, e=True, image=str(qicons.balls.green))
			#prinxt "p.symbolButton('localTimeHighlight_%s'+, e=True, image='%s')" % (s, qicons.balls.green)
		else:
			#prinxt s, s.startFrame.get() >= localRange[0], s.startFrame.get() <= localRange[1]
			if s.startFrame.get() >= localRange[0] and s.startFrame.get() <= localRange[1]:
				p.symbolButton('localTimeHighlight_'+str(s), e=True, image=str(qicons.balls.grey))
				#prinxt "p.symbolButton('localTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.grey)
			else:
				p.symbolButton('localTimeHighlight_'+str(s), e=True, image=str(qicons.balls.greyDark))
				#prinxt "p.symbolButton('localTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.greyDark)

		if s in globalShots:
			#prinxt 'enable', s, 'globalTimeHighlight_'+str(s)
			p.symbolButton('globalTimeHighlight_'+str(s), e=True, image=str(qicons.balls.yellow))
		else:
			if globalRange == (0.0, 0.0) or s.sequenceStartFrame.get() >= globalRange[0] and s.sequenceStartFrame.get() <= globalRange[1]:
				p.symbolButton('globalTimeHighlight_'+str(s), e=True, image=str(qicons.balls.grey))
				#prinxt "p.symbolButton('globalTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.grey)
			else:
				p.symbolButton('globalTimeHighlight_'+str(s), e=True, image=str(qicons.balls.greyDark))
				#prinxt "p.symbolButton('globalTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.greyDark)
		#except:
		#	pass

def _updateRightAway(shot):
	#prinxt '_updateRightAway', shot
	#try:
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, vis=False)
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, vis=False)
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, image=str(qicons.balls.green))
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, image=str(qicons.balls.yellow))#yellow
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, vis=True)
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, vis=True)
	#except:
	#	pass


def timeline_popup(which, shot, popup, widget):
	shot = p.PyNode(shot)
	p.popupMenu(popup, e=1, dai=True)
	p.setParent(popup, menu=True)
	#if which=='timeline':

	start, end = shot.startFrame.get(), shot.endFrame.get()

	def setTimelineStart(*x):
		p.playbackOptions(min=start, ast=start)
		playlistTimeChanged_callback()
	def setTimelineEnd(*x):
		p.playbackOptions(max=end, aet=end)
		playlistTimeChanged_callback()

	p.menuItem(l='Set timeline start frame (%s)'%start, c=setTimelineStart)
	p.menuItem(l='Set timeline end frame (%s)'%end, c=setTimelineEnd)

	'''p.menuItem(separator=True)
	p.menuItem(l='Set timeline start frame (%s)'%start,
			   c=lambda x: p.playbackOptions(min=start, ast=start))
	p.menuItem(l='Set timeline end frame (%s)'%end,
			   c=lambda x: p.playbackOptions(max=end, aet=end))'''
#prinxt 'global:',p.sequenceManager(q=True, currentTime=True), qcm.getCurrentShots(True, name_range=True)
#prinxt 'local:', p.currentTime(q=True),                       qcm.getCurrentShots(False, name_range=True)



