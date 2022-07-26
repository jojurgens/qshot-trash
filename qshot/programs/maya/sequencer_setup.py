from __future__ import print_function
from qshot.qsix import map2
from qshot.qsix import reload
__all__ = ['addCustomShotAttrs', 'clearImagePlaneCache', 'connectAudio', 'connectLockedAttr',
           'hasAttr', 'setClipTransparency', 'setImagePlaneCache', 'setLockedAttr']

'''
from qshot import Path
import qshot.programs.maya.sequencer_setup as setup
reload(setup)
"""
shots = p.sequenceManager(listShots=True)
audio = p.PyNode('q005_0_v001')
audioPath = audio.filename.get()
audioVersion = 'v' + Path(audioPath).stem.split('v')[1]
"""

currentSeqAudioOffset = audio.offset.get()
audio.offset.set(-6666)
audio.rename('q005_0_v001_seqAudio')
for s in shots: # s = shots[1]
	if s.audioPath.listConnections():
		continue
	seqName,shotName = s.shotName.get().split('_')
	#s.rename(shotName+'_shot')

	shotAudio = audio.duplicate()[0]
	shotAudio.rename('%s_%s_shotAudio' % (shotName, audioVersion))
	s.sequenceStartFrame.connect(shotAudio.sourceStart)
	s.sequenceEndFrame.connect(shotAudio.sourceEnd)
	s.startFrame.connect(shotAudio.offset)

	#shotAudio.sourceStart.set(s.sequenceStartFrame.get())
	#shotAudio.sourceEnd.set(s.sequenceEndFrame.get())
	#shotAudio.offset.set(s.startFrame.get())
	setup.connectAudio(s, shotAudio, 'Shot', setOffset=False)
audio.offset.set(currentSeqAudioOffset)

# --------------------------------------------------------------------------

import qshot.programs.maya.publish_shots as pub
reload(pub)
pub.mayaPublish()
'''

import sys
if 'maya' in sys.executable.lower():
	import pymel.all as p
else:
	p = None


def addCustomShotAttrs(shotNodes=None):
	if shotNodes:
		shotNodes = map2(p.PyNode, shotNodes)
	else:
		shotNodes = p.sequenceManager(listShots=True)
	if not shotNodes:
		return

	for node in shotNodes:
		if not hasattr(node, 'version'):
			node.addAttr('version', at='long', k=True, dv=1)
		if not hasattr(node, 'step'):
			node.addAttr('step', dt='string')
		if not hasattr(node, 'audioPath'):
			node.addAttr('audioPath', dt='string')
			#node.audioPath.lock()
		if not hasattr(node, 'audioOffset'):
			node.addAttr('audioOffset', at='long', k=True, dv=-1)
		if not hasattr(node, 'audioStart'):
			node.addAttr('audioStart', at='long', k=True, dv=-1)
		if not hasattr(node, 'audioType'):
			node.addAttr('audioType', at='enum', en='Sequence:Shot:', k=True, dv=-1)
			node.audioType.lock()


##def connectSequenceAudio(audioNode, shotNode):
##	addCustomShotAttrs([shotNode])
##
##	audioNode = p.PyNode(audioNode)
##	shotNode = p.PyNode(shotNode)
##
##	connectLockedAttr(audioNode.filename, shotNode.audioPath)
##	#audioNode.offset.connect(shotNode.audioOffset, f=True)
##
##	add = p.createNode('addDoubleLinear', n='%s_addDoubleLinear')
##	audioNode.offset.connect(add.input1, f=True)
##	shotNode.startFrame.connect(add.input2, f=True)
##	shotNode.audioOffset.unlock()
##	connectLockedAttr(add.output, shotNode.audioOffset)
##
##	setLockedAttr(shotNode.isShotAudio, 1)
##	return add

##def connectShotAudio(audioNode, shotNode):
##	assert isinstance(audioNode, p.PyNode)
##	assert isinstance(shotNode, p.PyNode)
##	addCustomShotAttrs([shotNode])
##	name = shotNode.replace(':','_')
##
##	add = p.createNode('addDoubleLinear', n=name+'_addDoubleLinear')
##	mult = p.createNode('multiplyDivide', n=name+'_multiplyDivide')
##	audioNode.offset.connect(mult.input1X, f=True)
##	mult.input2X.set(-1)
##
##	mult.outputX.connect(add.input1, f=True)
##	shotNode.startFrame.connect(add.input2, f=True)
##	connectAttr(add.output, shotNode.audioOffset)
##
##def connectSequenceAudio(audioNode, shotNode):
##	assert isinstance(audioNode, p.PyNode)
##	assert isinstance(shotNode, p.PyNode)
##	addCustomShotAttrs([shotNode])
##	name = shotNode.replace(':','_')
##
##	add = p.createNode('addDoubleLinear', n=name+'_addDoubleLinear')
##	mult = p.createNode('multiplyDivide', n=name+'_multiplyDivide')
##	audioNode.offset.connect(mult.input1X, f=True)
##	mult.input2X.set(-1)
##
##	mult.outputX.connect(add.input1, f=True)
##	shotNode.sequenceStartFrame.connect(add.input2, f=True)
##	connectLockedAttr(add.output, shotNode.audioOffset)
##	connectLockedAttr(audioNode.fileName, shotNode.audioPath)
##	#add.output, shotNode.audioOffset


def __connectSelected(*x):
	#DEBUG('')
	selection = p.ls(sl=True)
	audioNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	shotNodes = [x for x in p.ls(sl=True) if x.nodeType()=='audio']
	if len(audioNodes) != 1 or len(shotNodes)!=1 or len(selected)!=2:
		p.confirmDialog(m='Select a single audio node and a single shot in the Camera Sequencer')
		return
	reload(sequencer_setup)
	sequencer_setup.connectAudio(shotNodes[0], audioNodes[0], 'Shot', setOffset=True)


def connectAudio(shotNode, audioNode, audioType='Sequence', setOffset=False):
	assert isinstance(audioNode, p.PyNode)
	assert isinstance(shotNode, p.PyNode)
	addCustomShotAttrs([shotNode])

	connectLockedAttr(audioNode.filename, shotNode.audioPath)
	if audioType=='Shot':
		connectLockedAttr(audioNode.offset, shotNode.audioOffset)
		connectLockedAttr(audioNode.sourceStart, shotNode.audioStart)
	else:
		raise NotImplementedError("connectLockedAttr(shotNode.sequenceStartFrame, shotNode.audioOffset)")

	setLockedAttr(shotNode.audioType, [0,1][audioType=='Shot'])

	if setOffset:
		audioNode.offset.set(shotNode.startFrame.get())

	#add.output, shotNode.audioOffset


##def connectAllAudio(audioNode=None, setOffset=False):
##	if not audioNode:
##		if not p.ls(sl=True):
##			raise Exception('Select an audio node in the Camera Sequencer. How hard can it be')
##		audioNode = p.ls(sl=True)[0]
##	for s in p.sequenceManager(listShots=True):
##		connectAudio(audioNode, s, setOffset)

"""
### moved
##def setImagePlaneCache():
##	'''Set the length of the frameCache for each imagePlane to the length of the corresponding shot.'''
##	import qshot.programs.maya.sequencer_setup as setup
##	setup.setImagePlaneCache()
##
### moved
##def clearImagePlaneCache():
##	'''Set the length of the frameCache for each imagePlane to 0.'''
##	import qshot.programs.maya.sequencer_setup as setup
##	setup.setImagePlaneCache()
##
##
### moved
##def setClipTransparency(value=None): # setClipTransparency()
##	'''Sets transparency to some value (default: 0.999). This stops Maya from
##	setting the active panel to isolateSelect when using the SequenceManager.'''
##	import qshot.programs.maya.sequencer_setup as setup
##	setup.setClipTransparency(value)
##
### moved
##def setAspectRatio(value=1.777777777):  # setAspectRatio()
##	'''Sets the aspect ratio. 1.7777 is the correct setting for 16:9; 1.85 for
##	1:1.85 widescreen. Ask your mother about other aspect ratios.'''
##	import qshot.programs.maya.sequencer_setup as setup
##	setup.setClipTransparency(value)
"""

# moved back
##def setAspectRatio(value=1.777777777):  # setAspectRatio()
##	'''Sets the aspect ratio. 1.7777 is the correct setting for 16:9; 1.85 for
##	1:1.85 widescreen. Ask your mother about other aspect ratios.'''
##	for s in p.sequenceManager(listShots=1): # s = p.sequenceManager(listShots=1)[0]
##		cam = s.currentCamera.get().getShape()
##		cam.horizontalFilmAperture.set(cam.verticalFilmAperture.get() * value)


def setImagePlaneCache():
	'''Set the length of the frameCache for each imagePlane to the length of the
	corresponding shot.'''
	import qshot.programs.maya.commands as qcmd
	yeah = []
	for s in p.sequenceManager(listShots=1):
		imPlane = qcmd.getClip(s)
		shotLength = s.endFrame.get() - s.startFrame.get() + 1
		yeah.append('setAttr "%s" %s;' % (imPlane, shotLength))
		imPlane.frameCache.set(shotLength)
	print('\n'.join(yeah))


def clearImagePlaneCache():
	'''Set the length of the frameCache for each imagePlane to 0.'''
	import qshot.programs.maya.commands as qcmd
	yeah = []
	for s in p.sequenceManager(listShots=1):
		imPlane = qcmd.getClip(s)
		imPlane.frameCache.set(0)
		yeah.append('setAttr "%s" %s;' % (imPlane, 0))
	print('\n'.join(yeah))


def setClipTransparency(value=None): # setClipTransparency()
	'''Sets transparency to some value (default: 0.999). This stops Maya from
	setting the active panel to isolateSelect when using the SequenceManager.'''
	import qshot.programs.maya.commands as qcmd
	value = value or p.optionVar.get('qPlayer_clipTransparency')
	for s  in p.sequenceManager(listShots=1):
		imPlane = qcmd.getClip(s)
		imPlane.alphaGain.set(value)


def hasAttr(node, attr):
	return attr in [a.split('.')[-1] for a in node.listAttr()]

def setLockedAttr(attr, value):
	attr.unlock()
	attr.set(value)
	attr.lock()

def connectLockedAttr(first, second):
	second.unlock()
	first.connect(second, f=True)
	second.lock()


##"""
##from qshot import Path
##reload(qmc2)
##
##def importShotAudio(shotNode, audioFile):
##	shotNode = p.PyNode(shotNode)
##
##	if not p.namespace(ex='tempImportNamespace'):
##		p.namespace(set=':')
##		try:
##			p.namespace(add='tempImportNamespace')
##		except:
##			pass
##	audioNode = None
##	failedImports = p.ls('tempImportNamespace:*')
##	if failedImports:
##		for node in failedImports:
##			node.rename(node.replace('tempImportNamespace:', ''))
##	if Path(audioFile).exists():
##		p.namespace(set='tempImportNamespace')
##		p.importFile(audioFile)
##		p.namespace(set=':')
##		audioNode = p.ls('tempImportNamespace:*')[0]
##		audioNode.rename(Path(wav).stem.replace('_','__').replace('.','_')+'_shotAudio')
##		#audioNode.offset.set(s.startFrame.get())
##		qmc2.con2nectAudio(s, audioNode)
##	return audioNode
##
##
##	#shotAudioDir  = r'N:/knutsen/editorial/sequences/%s/audio/shots/%s_v001.wav'
##
##seqName = 'q015.5'
##shotAudioDir  = r'N:/knutsen/editorial/sequences/%s/audio/shots/%s_v001.wav'
##
##shotNodes = p.sequenceManager(listShots=True)
##for s in shotNodes:
##	shotName = s.shotName.get()
##	audioFile = 'N:/knutsen/editorial/sequences/%s/audio/shots/%s_v001.wav' % (seqName, shotName)
##	importShotAudio(s, audioFile)
##"""