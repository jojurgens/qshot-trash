from cutlist import *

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


