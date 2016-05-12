try:
	import pymel.all as p
except:
	p = None

def fuckYeah(shots): # q20 gap 50 WHATHE FUCK

	gap_before = 0
	for i, s in enumerate(shots):
		if i < len(shots)-1:
			next_shot = shots[i+1]
		else:
			next_shot = {'cut_in_orig': None}

		in_ = s['cut_in_orig'] #= s['cut_in']# source_in
		out = s['cut_out_orig']#= s['cut_out']# source_out

		if gap_before:
			s['audio_in'] = s['cut_in_orig'] - gap_before - 1

		if next_shot['cut_in_orig'] and (next_shot['cut_in'] - s['cut_out']) > 1:
			gap = float(next_shot['cut_in'] - s['cut_out'])
			gap = int(gap / 2) - 1
		else:
			gap = 0
		s['audio_out'] = s['cut_out_orig'] + gap - 1

		s['audio_offset'] = '%s, %s' % (gap_before, gap)
		#'orig: %s-%s; new: %s-%s; pre/post: %s/%s -- %s==%s'\
##	      % (s['cut_in_orig'], s['cut_out_orig'], s['audio_in'], s['audio_out'], gap_before, gap,
##	        s['cut_out_orig']+gap+gap_before,
##		    s['cut_out_orig']+gap+gap_before==next_shot['cut_in_orig'])

		if i < len(shots)-1 and next_shot['cut_in']-s['cut_out']>1: # if there's a gap
			# push gap onto next shot
			gap_before = shots[i+1]['cut_in'] - s['cut_out'] - 1

			gap_before = gap_before - gap - 2

	#for s in shots:
	#	print s['duration_summary']
	return shots

def fixCameras():
	try:
		camGroup = p.ls('_CAMERAS')
		if camGroup:
			camGroup = camGroup[0]
		else:
			camGroup = p.group(em=True, name='_CAMERAS')

		for cam in p.ls(type='camera'):
			cam = cam.getParent()
			if str(cam) not in ('top','persp','front','side'):
				cam.setParent(camGroup)
				cam.rename(cam[7:11])
	except:
		print 'Camera Shot Failed'


def lockShit():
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
			print 'Error on %s: %s' % (node, str(err))


def setCameraSettings():
	import qshot.programs.maya.commands as qcmd
	import qshot.programs.maya.sequencer_setup as setup
	import apps.maya.scene.sceneState as sceneState

	sceneState.setupCameras()
	qcmd.setAspectRatio(1.777777777) # olsenbanden
	#qcmd.setClipTransparency(0.99)# olsenbanden
	#setup.setImagePlaneCache()# olsenbanden


def saveScene(projectName, seqName):

	from qshot import Path

	audio = Path('N:/%s/editorial/sequences/%s/audio/%s_v001.wav'
	             % (projectName, seqName, seqName))

	if projectName=='solan2':
		projectName = 'solan2_animatic3'

	if audio.exists():
		p.sequenceManager(addSequencerAudio=str(audio))

	filePath = Path('N:/%s/footage/%s/anim/%s_anim.ma' %
	                (projectName, seqName, seqName))

	if filePath.exists():
		p.confirmDialog(t='Error',
		                m=('A file named %s already exists. '
		                   'Please save the scene manually')%filePath)
		return
	filePath.parent.mkdir()
	p.mel.eval('file -rename "%s"' % filePath)
	p.mel.eval('file -f -save  -options "v=0" -type "mayaAscii";')
	filePath.parent.startfile()

	import qshot
	svn_py = qshot.rootdir +  r"/programs/subversion/svn.py"
	cmd = '%s "Qshot add" %s' % (svn_py, filePath)

	bat = Path().tempfile(suffix='.bat').write(cmd)
	print bat
	print cmd
	bat.startfile()


