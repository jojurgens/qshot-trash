import sys

if 'maya' in sys.executable:
	import maya.cmds as m
	import maya.mel as mel
	import pymel.all as p
else:
	class _MockMayaNode(object):
		"""Mock Pymel attribute objects, in order to test this script in a debugger outside Maya"""
		def __init__(self, *args, **kwargs):
			self.__dict__.update(kwargs)

		def __repr__(self):
			return '<_MockMayaNode object at %s>' % hex(id(self)).upper().replace('X', 'x')

		def __getattr__(self, key):
			return _MockMayaAttr(key)

	class _MockMayaAttr(object):
		"""Mock Pymel objects, in order to test this script in a debugger outside Maya"""
		def __init__(self, name):
			self.name = name
			self.value = None

		def __repr__(self):
			return '<_MockMayaAttr object at %s>' % hex(id(self)).upper().replace('X', 'x')

		def __getattr__(self, key):
			return lambda *x, **xx: x

		def get(self, key):
			return self.value

		def set(self, value):
			self.value = value

	# Funky hack to run this in WingIDE outside Maya
	class _MockMaya(object):
		"""Mock Pymel, in order to test this script in a debugger outside Maya"""
		def __init__(self, what):
			self.what = what

		def __getattr__(self, key):
			self._lastFunctionCalled  = key
			if key in ('ls','listRelatives', 'listAttr', 'getPanel', 'listConnections'):
				return self.fakeFunction_returnsList
			else:
				return self.fakeFunction

		def fakeFunction(self, *args, **kwargs):
			_print_args(self._lastFunctionCalled, args, kwargs, self.what+'.', 4)

		def fakeFunction_returnsList(self, *args, **kwargs):
			_print_args(self._lastFunctionCalled, args, kwargs, self.what+'.', 4)
			if args==('renderCam',):
				return ['renderCam'] # neded by getRenderCam()
			return ['a','b','c']

		def ls23(self, *args, **kwargs):
			return ['a','b','c']

		def shot(self, *args, **kwargs):
			#from UserDict import UserDict
			return _MockMayaNode(**kwargs)


	m = _MockMaya('m')
	p = _MockMaya('p')
	mel = _MockMaya('mel')


import qshot
from qshot import sdict, Path
import qshot.projectpaths.projectpaths as prp


def find(project, seq, shot, version=None):
	"""Get Qshot entities containing all database info"""
	import qshot.api as api
	if not isinstance(project, api.Entity):
		project = api.find_one('Project', code=project)

	if not isinstance(seq, api.Entity):
		seq = api.find_one('Sequence', code=seq,
		                   projectname=project.code)

	if not isinstance(shot, api.Entity):
		shot = api.find_one('Shot', code=shot,
		                    projectname=project.code)

	if not isinstance(version, api.Entity):
		versions = api.find('Version',
		                    project_id = project.id,
		                    shot_id = shot.id,
		                    layer = 'master')

		# There should only be ONE master version ever
		if not versions:
			raise qshot.FindOneError('No matching version found for %s' % shot.code)

		if len(versions)>1:
			print 'WARNING: More than one master version: %s' % ', '.join([v.code for v in versions])
		version = versions[0]

	return project, seq, shot, version



class ProjectPaths(sdict):
	def __init__(self, project, seq, shot, version=None):
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		self._paths = prp.ProjectPaths(project=self.project.code,
		                               seqname=self.seq.code,
		                               shotname=self.shot.code)

		self.projectdir = self._paths.get('projectdir')
		self.seqdir     = self._paths.get('seqdir')
		self.shotdir    = self._paths.get('shotdir')

		self.animdir    = self.shotdir / 'anim'

		# Knerten is animated on a shot by shot basis, which is not supported by
		# the default projectpath template, so define tha path manually here
		self.animfile   = self.animdir / (shot.code + '_anim.ma')
		self.track_ma   = self.animdir / (shot.code + '_track.ma')
		self.track_fbx  = self.shotdir / ('track/'+shot.code + '.fbx')

		# Appearently on Knerten 3 we had a master file that we used when
		# setting up the anim scenes. Should probably have that on K4 as well
		self.anim_template = r"N:\knerten4\_projectRoot\default_maya_shot.ma"

		# The take_imseq path is where the original footage from Storyline is located
		# This is in a completely different folder structure
		# eg "N:\knerten4\footage\takes\11\master\SC11S001\SC11S001_%07d.jpg"
		# We get this directly from the Qshot version data
		self.take_imseq   = Path(version.path()).fslash.str

		# Hopefully we can manage to create a 1k version of the plates, for use
		# inside Maya.
		self.take_imseq_lowres = None

		# The plate dir is where we put the denoised exr footage
		# This is the same folder structure as is used on stop motion
		# eg "N:/knerten4/footage/q006.0/shots/q006.0_s105.0/plate"
		# Todo: plate file path
		self.platedir = self._paths.get('platedir')

		# for example self.assetfile % ('char', 'knerten', 'knerten')
		# N:/knerten4/asset/char/knerten/knerten.mb'
		self.assetfile = self.projectdir / 'asset/char/%s/rig/%s_rig.mb'


	def getImageSequence(self):
		if self.take_imseq_lowres:
			return self.take_imseq_lowres
		return self.take_imseq



class SceneSetup(object):
	def __init__(self, project, seq, shot, version=None, suffix=''):
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		# Don't remember what this is for
		##suffix = suffix and (suffix.startswith('_') and suffix or '_' + suffix) or ''
		##self.suffix = suffix

		self.shotStartFrame, self.shotEndFrame   = self.shot.edit_in, self.shot.edit_out
		self.imseqStartFrame, self.imseqEndFrame = self.shot.cut_in,  self.shot.cut_out
		self.shotLength = self.shotEndFrame - self.shotStartFrame + 1

		self.paths = ProjectPaths(self.project, self.seq, self.shot, self.version)

		self.mPanel = getModelPanel()
		if 'modelPanel' not in self.mPanel:
			m.confirmDialog(m='Please click in one of the 3d views first')
			raise Exception, 'Please click in one of the 3d views first'


	def main(self, chars='knerten'):
		if not self.shot:
			print 'Shot data not found'
			return

		# Import the track fbx from SynthEyes or whatever
		self.importFbx(newScene=True)# newScene=False to use currently loaded scene

		# I assume that the track fbx starts on 0, so that we will have
		# to offset the keys to match the start frame of the animation
		# skip this if keys are already offset
		self.offsetTrackKeys()

		# Set up the image sequence as an imagePlane, and offset the framerange
		self.importImagePlane()
		p.saveFile()

		# Create the anim.ma scene. Set playback range and save it
		self.createAnimFile()

		# Reference the track.ma scene, and parent stuff where it belongs
		self.referenceTrackFile()

		# Reference the characters into the scene. This only supports char, not props.
		# Parent reference root to _char group
		# Constrain the asset's root to the corresponding tracking object
		self.referenceAssets(chars)
		p.saveFile()

		p.select(p.ls('track:*_trackingHeadPivot'))
		print 'Happy Monkey'


	def setPlaybackRange(self):
		m.playbackOptions(ast=self.shotStartFrame, aet=self.shotEndFrame, min=self.shotStartFrame, max=self.shotEndFrame)
		m.currentTime(self.shotStartFrame)

	def importFbx(self, newScene=True):
		"""Import the track fbx from SynthEyes or whatever."""
		importFbx(path_fbx = self.paths.track_fbx,
		          path_track_ma = self.paths.track_ma,
		          trackStartFrame = 0,
		          trackEndFrame = self.shotLength,
		          newScene = newScene)

	def offsetTrackKeys(self):
		offsetTrackKeys(0, self.shotStartFrame)

	def importImagePlane(self):
		imageSeq = self.paths.getImageSequence()
		# fuckHack
		for i in range(10):
			imageSeq = imageSeq.replace('%0'+str(i)+'d','%i')
		imageSeq = imageSeq % self.imseqStartFrame
		importImagePlane(path_imseq = imageSeq,
		                 shotStartFrame = self.shotStartFrame,
		                 imseqStartFrame = self.imseqStartFrame)

	def saveTrackFile(self):
		saveTrackFile(self.paths.track_ma)

	def createAnimFile(self):
		createAnimFile(path_anim_template = self.paths.anim_template,
			           path_animfile = self.paths.animfile,
			           shotStartFrame = self.shotStartFrame,
			           shotEndFrame = self.shotEndFrame,
		               save = True)

	def referenceTrackFile(self):
		referenceTrackFile(self.paths.track_ma)

	def referenceAssets(self, chars='knerten'):
		referenceAssets(chars, self.paths.assetfile)

	def saveAnimFile(self):
		saveAnimFile(self.paths.animfile)



def getRenderCam():
	cameras = p.ls('renderCam', type='transform')

	if len(cameras) != 1:
		raise Exception('No renderCam in current scene')
	else:
		return cameras[0]


def getModelPanel():
	if 'maya' not in sys.executable:
		return 'modelPanel1'
	cur = m.getPanel(wf=True)
	curType = m.getPanel(to=cur)

	if curType == "modelPanel":
		return cur

	visPanels = m.getPanel(vis=True)
	for p in visPanels:
		if m.getPanel(to=p) == "modelPanel":
			return p
	return None


def importFbx(path_fbx, path_track_ma, trackStartFrame, trackEndFrame, newScene=True):
	"""Import the ``path_fbx`` file and set playback range.
	If ``newScene`` is True, Maya creates a new scene without saving whatever
	is currently open. If not, the currently open scene will be used"""
	# Create a new svcene, WITHOUT saving whatever is currently open in Maya
	_print_args('importFbx', [], locals(), '\n')

	if newScene:
		m.file(f=True, new=True)

	# Load the fbx file
	if not p.pluginInfo('fbxmaya', q=True,l=True):
		p.loadPlugin('fbxmaya')

	# This suddenly didnt work
	#mel.eval('FBXImport -file "' + path_fbx + '";')

	# So let's try this
	mel.eval(('file -import -type "FBX"  -ignoreVersion -ra true '
	         ' -mergeNamespacesOnClash false '
	          '-namespace "track" -options "fbx" -pr "%s"') % path_fbx);


	''' .. this created a damn dialog
	    m.file(path_fbx,
           i = 1,#           type = "FBX",#
           renameAll = True,
           namespace = "track",
           pr = True,
           loadReferenceDepth = 'all',
           options = "v = 0",
           f = True)'''
	# /frode

	# Set playback range - probably not necessary
	m.playbackOptions(ast=trackStartFrame, aet=trackEndFrame,
	                  min=trackStartFrame, max=trackEndFrame)
	m.currentTime(trackStartFrame)

	# Lock cameras
	for at in m.listAttr('renderCam',k=1):
		m.setAttr('renderCam.'+at, lock=1)

	# Save the track.ma file
	# todo: Check if file exists already before saving
	if newScene:
		Path(path_track_ma).parent.mkdir()
		m.file(rename=path_track_ma)
		m.file(f=1, save=1, options='v=0', type='mayaAscii')


def offsetTrackKeys(trackStartFrame, shotStartFrame):
	"""
	I assume that the track fbx starts on 0, so that we will have
	to offset the keys to match the start frame of the animation"""
	_print_args('offsetTrackKeys', [], locals(), '\n')

	# frode
	# Finding all animated nodes
	animCurves = m.ls(typ='animCurve')
	nodes = []
	for curve in animCurves:
		node = m.listConnections(curve)[0]
		if not node in nodes:
			nodes.append(node)

	# /frode
	if not nodes:
		return

	m.select(nodes)
	mel.eval('keyframe -time "0:" -relative -timeChange %s -option over' \
	         % (shotStartFrame - trackStartFrame))


def importImagePlane(path_imseq, shotStartFrame, imseqStartFrame):
	"""
	Import the imageplane. This ought to be a 1k IFF sequence - have to use
	the 2k jpg for the time being"""
	_print_args('importImagePlane', [], locals(), '\n')

	camera = getRenderCam()
	mel.eval('lookThroughModelPanel %s %s' % (camera, getModelPanel()))

	# I think we need to do this in order to ensure all Mel scripts are sourced
	# correctly. Don't really remember
	mel.eval('openAEWindow')
	mel.eval('source buildImagePlaneMenu')

	try:
		# Comment from k2/3:
		# "wtf, this has been working for months, but the mel command actually
		#  expects an array of cameras"
		command = ('createImportedImagePlane %s "%s" "image"'
		           % (self.mPanel, path_imseq))
		command = str(command).replace('\\', '/')
		print command
		mel.eval(command)
	except:
		command = ('createImportedImagePlane {"%s"} "%s" "image"'
		           % (camera, path_imseq))
		command = str(command).replace('\\', '/')
		print command
		mel.eval(command)

	imPlaneNode = m.ls(type='imagePlane')[0]

	# Hm, sooo we need to figure out how much to offset the image sequence
	# `shotStartFrame` is the same as Edit in in Qshot - for K4 shot 1, this is 900108
	# `imseqStartFrame` is the same as Cut In in Qshot - for K4 shot 1, this is 101169

	# Hopefully the following will work out of the box, but I'm not sure, man
	m.setAttr(imPlaneNode+'.imageName', path_imseq, typ = 'string') # frode
	m.setAttr(imPlaneNode+'.frameOffset', (imseqStartFrame - shotStartFrame))
	m.setAttr(imPlaneNode+'.useFrameExtension', 1)
	m.setAttr(imPlaneNode+'.depth', 1000)


def createAnimFile(path_anim_template, path_animfile, shotStartFrame, shotEndFrame, save=True):
	"""Open the project master file, set playback range and save the new file."""
	_print_args('createAnimFile', [], locals(), '\n')

	m.file(path_anim_template, o=1, f=1, ignoreVersion=1)

	m.playbackOptions(ast=shotStartFrame, aet=shotEndFrame,
	                  min=shotStartFrame, max=shotEndFrame)
	m.currentTime(shotStartFrame)

	# Add group nodes
	[p.group(empty=True, name=name)
	 for name in ('_track','_cameras', '_char') if not p.objExists(name)]

	# todo: Check if file exists already before saving
	if save:
		m.file(rename=path_animfile)
		m.file(f=1, save=1, options='v=0', type='mayaAscii')


def referenceTrackFile(path_track_ma):
	"""Reference the track.ma file into anim.ma"""
	_print_args('referenceTrackFile', [], locals(), '\n')

	m.file(prompt=False)
	m.file(path_track_ma,
	       r=1,
	       type="mayaAscii",
	       namespace="track",
	       options="v=0")
	m.file(prompt=True)

	# parent tracking nodes to _track group (should exist in project template file)
	trackTransforms = m.ls('track:*', type='transform', long=True)
	trackTransforms = [tr for tr in trackTransforms if len(tr.split('|'))<3]
	if trackTransforms:
		m.parent(trackTransforms, '_track')

	if m.objExists('track:renderCam'):
		m.parent('track:renderCam', '_cameras')
		mel.eval('lookThroughModelPanel track:renderCam '+ 'modelPanel3') #
	else:
		m.confirmDialog(m=("No camera named 'renderCam' found in track file"))

	# selecting the imagePlane sometimes helps with displaying it after referencing
	m.evalDeferred('m.select("track:imagePlane1")', lp=True)


def referenceAssets(chars, assetfile):
	"""Reference the characters into the scene. This only supports char, not props.

	``chars`` is name of one char or list of several chars.
	```assetfile` is a path tempplate that takes asset type and name as replacement strings

	Example: ::

	  referenceAssets(['knerten','karoline'], 'N:/knerten4/asset/char/%s/rig/%s_rig')
	"""
	_print_args('referenceAssets', [], locals(), '\n')

	def error(operation, first, second):
		message = ('Failed to %s \n"%s"\nto\n"%s"'\
		           % (operation, first, second)+
		           '. It\'s posssible that the reference wasn\'t loaded properly.\n'+
		           'If the rest of the scene works, create this constraint manually or try again')
		print '\n'+'*'*80+ '\n' + message + '\n' + '*'*80 + '\n'
		m.confirmDialog(t='Error', m=message)

	if isinstance(chars, basestring):
		chars = [chars]

	for char in chars:
		# `assetfile` is a path tempplate that takes asset type and name as
		# replacement strings
		path_asset = assetfile % (char, char)

		m.file('%s' % path_asset,
		       r=1,
		       type="mayaBinary",
		       namespace=char,
		       options="v=0")

		if not m.ls(char+':*'):
			m.confirmDialog(m='Something may have gone wrong while referencing %s' % char)

		# Parent reference root to _char group
		try:
			m.parent(char+':Root', '_char')
		except:
			error('parent', char+':Root', '_char')

		# constrain the asset's root to the corresponding tracking object
		geo_name = 'track:%s_rootPivot' % char
		try:
			m.parentConstraint(geo_name, char+':Root')
		except:
			error('constrain', geo_name, char+':Root')
		m.hide(geo_name)

	#m.file(save=True)

def save():
	m.file( force = True, save = True, options = "v=0")

# ------------------------------------------------------------------------------

def cameraSequencerSetup(startFrame, endFrame, shotName):	# frode
	camera = getRenderCam()

	# Setting up the camera sequencer with one shot.
	#shot  -startTime 1 -endTime 24 -sequenceStartTime 1 -sequenceEndTime 24 -currentCamera persp -clip "" shot1;

	shotNode = p.shot(shotName.replace('.', '_'),
	                  startTime = startFrame,
	                  endTime = endFrame,
	                  sequenceStartTime = 1,
	                  sequenceEndTime = endFrame - startFrame +1,
	                  currentCamera = camera,
	                  clip = "")

	shotNode.shotName.set(shotName) # Just to get the name right with dots instead of lines
	shotNode.startFrame.lock()
	shotNode.endFrame.lock()
	shotNode.sequenceStartFrame.lock() # since its only one shot, i presume we dont use this for anything
	shotNode.scale.lock()
	shotNode.preHold.lock()
	shotNode.postHold.lock()
	shotNode.shotName.lock()


def createActivityRecord(setup):
	# Do some QShot stuff here
	from qshot.sql.model import Activity
	##from qshot.api import resolve
	shot = setup.shot ## resolve('Shot', setup.shot)

	d = setup.__dict__.copy()
	d['paths'] = setup.paths.__dict__.copy()
	[d['paths'].pop(x,None) for x in ('_paths','project','seq','shot',
	                                  'version','mPanel')]
	for typ in ('seq','shot','project','version'):
		d[typ] = {'id': d[typ]['id'], 'code': d[typ]['code'],
		          'entity_type':d[typ]['entity_type']}

	activity_data = dict(code='Knarken Scene Setup TEST on %s' % setup.shot['code'],
	                     name          = 'Setup Maya Scene',
	                     text          = ("Imported FBX and image sequence into %s" % d['paths']['animfile']),
	                     group         = 'maya_scene_setup',
	                     project_id    = shot.project.id,
	                     projectname   = shot.project.code,
	                     entity_type   = 'Shot',
	                     entity_code   = shot.code,
	                     entity_id     = shot.id,
	                     shotname      = shot.code,
	                     shot_code     = shot.code,
	                     shot_id       = shot.id,
	                     sequence_id   = shot.sequence_id,
	                     sequence_code = shot.seqname,
	                     #user_name     = qshot.LoggedInUser.name,
	                     created_by_id  = qshot.LoggedInUser.id, # BUGFIX ALERT!
	                     data = d)


	#activity = 	Activity(**activity_data)
	#activity.add_to_session()
	#activity.commit()
	#return activity

def registerWorkFile(setup):
	import qshot.api.publish as publish
	ARGS = dict(entity_type = 'Shot',
	            project = setup.project,
	            entity = setup.shot,
	            step = 'anim',
	            commit = False)

	fbx_file   = publish.register_workfile(workfile = setup.paths.track_fbx,
	                                       category = 'sourcefile', **ARGS)
	track_file = publish.register_workfile(workfile = setup.paths.track_ma,
	                                       category = 'sourcefile',
	                                       parent_file=fbx_file, **ARGS)
	anim_file = publish.register_workfile(workfile = setup.paths.animfile,
	                                      category = 'workfile',
	                                      parent_file=track_file, **ARGS)
	anim_file
	wf_record = publish.register_workfile(entity_type = 'Asset',
	                                      project = setup.project,
	                                      entity = setup.shot,
	                                      category = 'workfile',
	                                      step = 'anim',
	                                      workfile = d['paths']['animfile'])
	return wf_record




def _print_args(func, args, kwargs, prefix='', indent=0):
	text = []
	for v in args:
		if isinstance(v, basestring):
			text.append("'%s'" % v)
		else:
			text.append(str(v))

	for k,v in kwargs.items():
		if isinstance(v, basestring):
			text.append("%s='%s'" % (k,v))
		else:
			text.append("%s=%s" % (k,v))

	print  '%s%s%s(%s)' % (' '*indent, prefix, func, ', '.join(text))



def test():
	"""
	Example of how to set up q002.0_s002.0 step by step, without using the
	 SceneSetup class.

	 We havent gotten any shit from Peter yet, so the files that are currently
	 in the s002 folder are from Knerten 3

	 Frame numbers are from Qshot
	   Shot Start (edit_in): 902357
	   Shot End (edit_out):  902500

	   Imseq Start (cut_in): 1435698
	   Imseq End  (cut_out):  1435841
	"""

	SHOTDIR = 'N:/knerten4/footage/q002.0/shots/q002.0_s002.0/'
	startFrame = 902357
	endFrame = 902500
	startImgFrame = 1435698
	endImgFrame = 1435841
	shotName = 'q002.0_s002.0'

	# Import the track fbx from SynthEyes or whatever
	shotLength = endFrame - startFrame + 1 # ehm, orignial: 902500 + 902357 + 1
	importFbx(path_fbx = (SHOTDIR + 'track/q002.0_s002.0.fbx'),
	          path_track_ma = (SHOTDIR + 'anim/q002.0_s002.0_track.ma'),
	          trackStartFrame = 0,
	          trackEndFrame = shotLength)

	# I assume that the track fbx starts on 0, so that we will have
	# to offset the keys to match the start frame of the animation
	offsetTrackKeys(trackStartFrame = 0,
	                shotStartFrame = startFrame)

	#  Set up the image sequence as an imagePlane, and offset the framerange
	importImagePlane(path_imseq = 'N:/knerten4/footage/takes/2C/master/SC2CS001/SC2CS001_' + str(startImgFrame) + '.jpg',
	                 shotStartFrame = startFrame,
	                 imseqStartFrame = startImgFrame)

	# Save the track ma file
	save()

	# Create the anim.ma scene. Set playback range and save it
	createAnimFile(path_anim_template = 'N:/knerten4/footage/anim_template.ma',
	               path_animfile = (SHOTDIR + 'anim/q002.0_s002.0_anim.ma'),
	               shotStartFrame = startFrame,
	               shotEndFrame = endFrame)

	# Reference the track.ma scene, and parent stuff where it belongs
	referenceTrackFile(path_track_ma = (SHOTDIR + 'anim/q002.0_s002.0_track.ma'))

	# Setting up the shot in the camera sequencer
	cameraSequencerSetup(startFrame = startFrame,
	                     endFrame = endFrame,
	                     shotName = shotName)

	# Reference the characters into the scene. This only supports char, not props.
	# Parent reference root to _char group
	# Constrain the asset's root to the corresponding tracking object
	# Save the scene
	referenceAssets('knerten', 'N:/knerten4/asset/char/%s/rig/%s_rig.mb')

	save()

def main(project, seq, shot):
	setup = SceneSetup(project, seq, shot)
	setup.main()
	setup.activity = createActivityRecord(setup)
	setup.workfile = registerWorkFile(setup)
	return setup

if __name__== '__main__':
	main('knerten4', 'q020.0', 'q002.0_s020.0', )

####	#PetersButt()
####	# Get
##	# Get Qshot entities containing all database info
##	project, seq, shot, version =  find('knerten4', 'q002.0', 'q002.0_020.0')
##
##	# Get the project paths
##	paths = ProjectPaths(project, seq, shot, version)
####
####	# Do the magic thing
####	#butt = ProjectPaths('knerten4', 'q006.0', '0105 A054R10R 11/ABCD-315-03')
