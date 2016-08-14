__all__ = ['playlistTimeChanged_callback', 'qPlayList', 'selectAudio', 'setSequenceAudio',
           'setTimelineEnd', 'setTimelineStart', 'shotPlaylistSetCameraField', 'timeline_popup']

import os, sys

if 'maya' in sys.executable.lower():
	import pymel.all as p
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p

import qshot
VERSION = qshot.__version__
import qshot.programs.maya.sequencer_setup as sequencer_setup
import qshot.icons2 as qicons

import qshot.programs.maya.commands as qmc
reload(qmc)
import apps.maya.debug.refresh_modules as rfr

import qshot.loggers as _loggers
_logger = _loggers.register_logger('qshot.maya.playlist')
INFO, DEBUG, WARN   = _logger.info, _logger.debug, _logger.warn

def refresh():
	pass

BALLS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/ball/%s.png'

def qPlayList(junior=True):
	WARN('qshot.programs.maya.playlist.qPlayList()')
	if not p.mel.exists('qPlaylistWindow'):
		p.mel.source(os.path.dirname(__file__).replace('\\','/')+'/shotPlaylistPanel.mel')
	p.mel.qPlaylistWindow(junior)


def playlistTimeChanged_callback():
	DEBUG('')

	shots = p.sequenceManager(listShots=1) or []
	localShots = qmc.getCurrentShots(False)
	globalShots = qmc.getCurrentShots(True)

	seqManager = p.mel.getSequenceManager()
	localRange = p.playbackOptions(q=1, min=True), p.playbackOptions(q=1, max=True)
	globalRange = p.getAttr(seqManager+'.rangeMin'),  p.getAttr(seqManager+'.rangeMax')
##	prinxt 'local:', qmc.getCurrentShots(False, name_range=True)
##	prinxt 'global:',qmc.getCurrentShots(True, name_range=True)
	offColor = 0.3
	for s in shots:
		localButtonExists = p.symbolButton('localTimeHighlight_'+s, q=True, ex=True)
		globalButtonExists = p.symbolButton('globalTimeHighlight_'+s, q=True, ex=True)
		if s in localShots:
##			DEBUG('enable %s %s' % (s, 'localTimeHighlight_'+str(s))
			if localButtonExists:
				p.symbolButton('localTimeHighlight_'+s,
					           e=True, image=str(qicons.balls.green))
		else:
##			prinxt s, s.startFrame.get() >= localRange[0], s.startFrame.get() <= localRange[1]
			if s.startFrame.get() >= localRange[0] and s.startFrame.get() <= localRange[1]:
				if localButtonExists:
					p.symbolButton('localTimeHighlight_'+str(s), e=True, image=str(qicons.balls.grey))
##				prinxt "p.symbolButton('localTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.grey)
			else:
				if localButtonExists:
					p.symbolButton('localTimeHighlight_'+str(s), e=True, image=str(qicons.balls.greyDark))
##				prinxt "p.symbolButton('localTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.greyDark)

		if s in globalShots:
##			prinxt 'enable', s, 'globalTimeHighlight_'+str(s)
			if globalButtonExists:
				p.symbolButton('globalTimeHighlight_'+str(s), e=True,
					           image=str(qicons.balls.yellow))
		elif globalButtonExists:
			if globalRange == (0.0, 0.0) or s.sequenceStartFrame.get() >= globalRange[0] and s.sequenceStartFrame.get() <= globalRange[1]:
				p.symbolButton('globalTimeHighlight_'+str(s), e=True, image=str(qicons.balls.grey))
##				prinxt "p.symbolButton('globalTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.grey)
			else:
				p.symbolButton('globalTimeHighlight_'+str(s), e=True, image=str(qicons.balls.greyDark))
##				prinxt "p.symbolButton('globalTimeHighlight_%s'+, e=True, image='%s')" % (str(s), qicons.balls.greyDark)


def _updateRightAway(shot):
	DEBUG(str(shot))
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, vis=False)
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, vis=False)
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, image=str(qicons.balls.green))
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, image=str(qicons.balls.yellow))#yellow
	p.symbolButton('localTimeHighlight_'+str(shot), e=True, vis=True)
	p.symbolButton('globalTimeHighlight_'+str(shot), e=True, vis=True)


def timeline_popup(which, shot, popup, widget):
	INFO('')
	shot = p.PyNode(shot)
	p.popupMenu(popup, e=1, dai=True)
	p.setParent(popup, menu=True)

	start, end = shot.startFrame.get(), shot.endFrame.get()

	p.menuItem(l='Select shot node', c=lambda *x: p.select(shot))
	p.menuItem(l='Select audio node', c=lambda *x: selectAudio(shot))


	def connectShotToAudio(audioNode):
		print 'connectShotToAudio', shot, audioNode
		for conn in p.listConnections(shot.startFrame, plugs=True):
			p.disconnectAttr(shot.startFrame, conn)
		p.connectAttr(shot.startFrame, audioNode.offset, force=True)
		qmc.setShot(shot)


	def listAudioNodes(audioMenu):
		p.menu(audioMenu, e=True, deleteAllItems=True)
		for aud in sorted(p.ls(type='audio')):
			p.menuItem(aud.name(), c=lambda x, a=aud: connectShotToAudio(a))

	def importConnect(*x):
		paths = p.fileDialog2(fileFilter='*.wav', dialogStyle=2, fileMode=1)
		node = p.importFile(paths[0], returnNewNodes=True)
		if node:
			from qshot import Path
			node[0].rename(Path(paths[0]).stem.replace('.0',''))
			connectShotToAudio(node[0])


	p.menuItem(d=1)
	p.menuItem(l='Set timeline start frame (%s)' % start,
	           c=lambda x: setTimelineStart(start))
	p.menuItem(l='Set timeline end frame (%s)' % end,
	           c=lambda x: setTimelineEnd(end))
	p.menuItem(d=1)
	p.menuItem(l='Import/connect audio to shot', c=importConnect)
	audioMenu = p.menuItem(l='Connect shot to audio', sm=True)
	p.menuItem(audioMenu, e=True, pmc=lambda *x: listAudioNodes(audioMenu))


##	p.menuItem(d=1)
##	p.menuItem(l='Connect this shot to selected audio', c=lambda *x: connectAudio(shot))
##	#p.menuItem(l='Connect selected shot to selected audio', c=connectSelected)
##	p.menuItem(l='Set selected as sequence audio', c=setSequenceAudio)



def setTimelineStart(start):
	DEBUG('')
	p.playbackOptions(min=start, ast=start)
	playlistTimeChanged_callback()


def setTimelineEnd(end):
	DEBUG('')
	p.playbackOptions(max=end, aet=end)
	playlistTimeChanged_callback()


def selectAudio(shot):
	DEBUG('')
	shotNode = p.PyNode(shot)
	connections = shotNode.startFrame.listConnections()
	if connections:
		p.select(connections[0])


def setSequenceAudio(*x):
	DEBUG('')
	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	if len(audioNodes) != 1:
		p.confirmDialog(m='Select a single audio node in the Camera Sequencer')
		return
	reload(sequencer_setup)
	for s in p.sequenceManager(listShots=True):
		sequencer_setup.connectAudio(s, audioNodes[0], 'Sequence')


##def connectAudio(shotName):
##	DEBUG('')
##	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
##	if len(audioNodes) != 1:
##		p.confirmDialog(m='Select a single audio node in the Camera Sequencer')
##		return
##	reload(sequencer_setup)
##	sequencer_setup.connectAudio(shotName, audioNodes[0], 'Shot', setOffset=True)



def shotPlaylistSetCameraField(shot, optionMenu):
	DEBUG('')
	"""
	WTF, 2014 version not working at home. ::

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
##	print (shot.split('|')[-1], optionMenu)
	cc = p.shot(shot, q=1, currentCamera=True)
	try:
		p.mel.eval('optionMenu -e -value "%s" "%s"' % (cc, optionMenu))
	except:
##		print 'shotPlaylistSetCameraField bizarro error'
		p.mel.eval('optionMenu -e -value "%s" "%s"' % (p.PyNode(cc).getParent(), optionMenu))

