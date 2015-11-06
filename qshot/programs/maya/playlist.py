VERSION = '1.5.3'

import os
import pymel.all as p
import qshot.programs.maya.commands as qmc
import qshot.programs.maya.sequencer_setup as seqSetup
import qshot.icons2 as qicons
from qshot import loggers
LOG = loggers.register_logger('qshot.maya.playlist')

import apps.maya.debug.refresh_modules as rfr
reload(qmc)


def refresh():
	pass

BALLS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/ball/%s.png'

def qPlayList(junior=True):
	script = os.path.dirname(__file__).replace('\\','/')+'/shotPlaylistPanel.mel'
	LOG.debug('Start qPlaylistWindow (%s)' % script)
	
	if not p.mel.exists('qPlaylistWindow'):
		p.mel.source(script)
	p.mel.qPlaylistWindow(junior)


def playlistTimeChanged_callback():
	LOG.info("playlistTimeChanged_callback")

	shots = p.sequenceManager(listShots=1) or []
	localShots = qmc.getCurrentShots(False)
	globalShots = qmc.getCurrentShots(True)

	seqManager = p.mel.getSequenceManager()
	localRange = p.playbackOptions(q=1, min=True), p.playbackOptions(q=1, max=True)
	globalRange = p.getAttr(seqManager+'.rangeMin'),  p.getAttr(seqManager+'.rangeMax')
	#prinxt 'local:', qmc.getCurrentShots(False, name_range=True)
	#prinxt 'global:',qmc.getCurrentShots(True, name_range=True)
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
	LOG.info("_updateRightAway %s" % shot)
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
	LOG.info("_updateRightAway %s" % shot)
	shot = p.PyNode(shot)
	p.popupMenu(popup, e=1, dai=True)
	p.setParent(popup, menu=True)
	#if which=='timeline':

	start, end = shot.startFrame.get(), shot.endFrame.get()

	p.menuItem(l='Select shot node', c=lambda *x: p.select(shot))
	p.menuItem(l='Select audio node', c=lambda *x: selectAudio(shot))
	p.menuItem(d=1)
	p.menuItem(l='Set timeline start frame (%s)'%start, c=setTimelineStart)
	p.menuItem(l='Set timeline end frame (%s)'%end, c=setTimelineEnd)
	p.menuItem(d=1)
	p.menuItem(l='Connect this shot to selected audio', c=lambda *x: connectAudio(shot))
	#p.menuItem(l='Connect selected shot to selected audio', c=connectSelected)
	p.menuItem(l='Set selected as sequence audio', c=setSequenceAudio)



def setTimelineStart(*x):
	LOG.info("setTimelineStart %s" % x)
	p.playbackOptions(min=start, ast=start)
	playlistTimeChanged_callback()


def setTimelineEnd(*x):
	LOG.info("setTimelineEnd %s" % x)
	p.playbackOptions(max=end, aet=end)
	playlistTimeChanged_callback()

def selectAudio(shot):
	LOG.info("selectAudio %s" % shot)
	shotNode = p.PyNode(shot)
	connections = shotNode.audioPath.listConnections()
	if connections:
		p.select(connections[0])

def setSequenceAudio(*x):
	LOG.info("setSequenceAudio %s" % x)
	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	if len(audioNodes) != 1:
		p.confirmDialog(m='Select a single audio node in the Camera Sequencer')
		return
	reload(seqSetup)
	for s in p.sequenceManager(listShots=True):
		seqSetup.connectAudio(s, audioNodes[0], 'Sequence')


def connectAudio(shotName):
	LOG.info("connectAudio %s" % connectAudio)
	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	if len(audioNodes) != 1:
		p.confirmDialog(m='Select a single audio node in the Camera Sequencer')
		return
	reload(seqSetup)
	seqSetup.connectAudio(shotName, audioNodes[0], 'Shot', setOffset=True)


def connectSelected(*x):
	LOG.info("connectSelected")
	selection = p.ls(sl=True)
	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	shotNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	if len(audioNodes) != 1 or len(shotNodes)!=1 or len(selected)!=2:
		p.confirmDialog(m='Select a single audio node and a single shot in the Camera Sequencer')
		return
	reload(seqSetup)
	seqSetup.connectAudio(shotNodes[0], audioNodes[0], 'Shot', setOffset=True)

connectSelected
def shotPlaylistSetCameraField(shot, optionMenu):
	LOG.info("shotPlaylistSetCameraField")
	"""
	WTF, 2014 versionnot working at home. ::

		2012
		global proc shotPlaylistSetCameraField(string $shot, string $optionMenu)
		{
			string $cc = `shot -q -cc $shot`;
			if ($cc == "")
				return;

			string $parent[] = `listRelatives -path -parent $cc`;
			if (size($parent) > 0)
			{
				string $shapes[] = `listRelatives -path -shapes $parent[0]`;
				if (size($shapes) == 1)
					optionMenu -e -value $parent[0] $optionMenu;
				else
					optionMenu -e -value $cc $optionMenu;
			}
			else
				optionMenu -e -value $cc $optionMenu;
		}

		// 2014
		global proc shotPlaylistSetCameraField(string $shot, string $optionMenu)
		{
			string $cc = `shot -q -cc $shot`;
			if ($cc == "")
				return;

			optionMenu -e -value $cc $optionMenu;
		}
	"""
	#print (shot.split('|')[-1], optionMenu)
	cc = p.shot(shot, q=1, currentCamera=True)
	try:
		p.mel.eval('optionMenu -e -value "%s" "%s"' % (cc, optionMenu))
	except:
		#print 'shotPlaylistSetCameraField bizarro error'
		p.mel.eval('optionMenu -e -value "%s" "%s"' % (p.PyNode(cc).getParent(), optionMenu))

