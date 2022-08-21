from __future__ import print_function
import os
from .cutlist import *
from qshot.qsix import reload

def apply_sequences(seqlist, shotlist):
	'''Given a CutList with a list of shots belonging to different sequences,
	*and* one containing shots, applies the corresponding sequence to each shot
	object, by matching on edit in/out.

	For example, two sequences with the following in/out: ::

	   seq1: 1-1000
	   seq2: 1001-2000

	And a bunch of shots: ::

	  shot1: 1-300
	  shot2: 309-1000
	  shot3: 1001-1500
	  shot4: 1501-2000

	Will result in: ::

	  seq1: shot1, shot2
	  seq2: shot3, shot4

	The relevant sequence object is applied to each shot, and each shots is
	assigned to the corresponding sequence.shots: ::

	  seq1.shots > shot1, shot2
	  shot1.sequence > seq1

	Raises ``ValueError`` if any shot in list overlaps between two different sequences'''

	for seq in seqlist.shots:
		if seq['edit_in'] == 19791:#19791 # HACKETY HACK SHIT solan animatic 1
			1
		if int(seq['name'])>160:
			1

		seq['shots'] = []
		#seq_time_ranges[(seq['edit_in'], seq['edit_out'])] = seq
		seq['code'] = 'q%03d.0' % float(seq['name'])
		prev = seq

	seq_shots = {}
	for shot in shotlist.shots:
		start,end = shot['edit_in'],shot['edit_out']
		for seq in seqlist.shots:
			# 51     <=           52        71 <=   72
			if start==19791 and seq['edit_in'] == 19791:#19791
				# HACK FIX ME
				# transition between shots on seq break
				seq['edit_out'] = end
				1
			if seq['edit_in'] <= start and end <= seq['edit_out'] >= end:
				shot['sequence'] = seq
				#shot['code'] = seq['code'] + '_q%03d.0' % int(seq['name'])
				seq['shots'].append(shot)
				seq_shots[seq['code'], shot['name'], start] = shot
	del(seq, start, end, shot)

	shots_renamed = {}
	for seq in seqlist.shots:
		if seq['shots']:
			for i, shot in enumerate(seq['shots']):
				shot['code'] = seq['code'] + '_s%03d.0' % (i+1)
				shots_renamed[shot['code'], shot['edit_in']] = shot
	del(seq, i, shot)

	ERRORS = {}
	for shot in shotlist.shots:
		if not 'sequence' in shot:
			ERRORS[shot['edit_in']] = shot

	if len(shotlist.shots) != len(shots_renamed):
		raise ValueError('Failed to match all shots to sequences. Look out for overlaps and shit')
	return True


#The rest has been moved from wip.py
try:
	import pymel.all as p
except:
	p = None



def apply_final_maya_cleanup_2016():
	import qshot.programs.maya.scene.sceneState as sceneState
	import qshot.programs.maya.commands as qcmd
	reload(sceneState)
	reload(qcmd)

	sceneState.setupCameras()
	qcmd.setAspectRatio(1.85)

	p.mel.source('setMayaSoftwareFrameExt')
	p.mel.setMayaSoftwareFrameExt(3,0) # name.#.ext
	imageFormat = {'png': 32, 'jpeg': 8}
	p.SCENE.defaultRenderGlobals.imageFormat.set(imageFormat['jpeg'])

	p.setAttr('defaultRenderGlobals.imageFormat', 32) # png:32, jpeg:8
	p.setAttr('defaultRenderGlobals.extensionPadding', 5)
	p.setAttr('defaultResolution.width', 1440)
	p.setAttr('defaultResolution.height', 778)

	p.PyNode('persp').getShape().renderable.set(False)



def parentAndRenameCameras():
	if 1:
		camGroup = p.ls('_CAMERAS')
		if camGroup:
			camGroup = camGroup[0]
		else:
			camGroup = p.group(em=True, name='_CAMERAS')

		for camShape in p.ls(type='camera'):
			camShape.renderable.set(1)
			cam = camShape.getParent()
			if str(cam) not in ('top','persp','front','side'):
				cam.setParent(camGroup)
				cam.rename(cam.replace('_cam1','_cam'))
	#except:
	#	print 'Camera Shot Failed'


def lockShotNodes():
	for node in p.ls(type='shot'):
		try:
			node.shotName.lock()
			node.sequenceStartFrame.lock()
			node.startFrame.lock()
			node.endFrame.lock()
			node.scale.lock()
			node.preHold.lock()
			node.postHold.lock()
		except Exception as err:
			print('Error on %s: %s' % (node, str(err)))


##def setCameraSettings():
##	return
##	import qshot.programs.maya.commands as qcmd
##	import qshot.programs.maya.sequencer_setup as setup
##	import qshot.programs.maya.scene.sceneState as sceneState
##
##	sceneState.setupCameras()
##	qcmd.setAspectRatio(1.777777777) # olsenbanden
##	#qcmd.setClipTransparency(0.99)# olsenbanden
##	#setup.setImagePlaneCache()# olsenbanden


def saveScene(projectName, seqName):
	from qshot import Path
	audio = Path('%s/editorial/sequences/%s/audio/%s_v001.wav'
	             % (os.getenv('PROJECTDIR'), seqName, seqName))

##	if audio.exists(): # this is a fucking absurd place to do this
##		p.sequenceManager(addSequencerAudio=str(audio))

	filePath = Path('%s/footage/%s/anim/%s_anim.ma' %
	                (os.getenv('PROJECTDIR'), seqName, seqName))
	print(filePath)
	if filePath.exists():
		p.confirmDialog(t='Error',
		                m=('A file named %s already exists. '
		                   'Please save the scene manually')%filePath)
		return
	filePath.parent.mkdir()
	# WHATTHEFUCK 2018-09-10
	filePath2 = str(filePath).replace('\\','/')
	print('WHATTHEFUCK 2018-09-10:', filePath2)
	p.mel.eval('file -rename "%s"' % filePath2)
	p.mel.eval('file -f -save  -options "v=0" -type "mayaAscii";')
	filePath.parent.startfile()

##	import qshot
##	svn_py = qshot.ROOT +  r"/programs/subversion/svn.py"
##	cmd = '%s "Qshot add" %s' % (svn_py, filePath)
##
##	bat = Path().tempfile(suffix='.bat').write(cmd)
##	print bat
##	print cmd
##	bat.startfile()


