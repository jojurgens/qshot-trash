import sys

if 'maya' in sys.executable:
	import maya.cmds as m
	import maya.mel as mel
	import pymel.all as p
else:
	# Funky hack to run this in WingIDE outside Maya
	class FakeMaya(object):
		def __init__(self, what):
			self.what = what

		def __getattr__(self, key):
			self._lastFunctionCalled  = key
			if key in ('ls','listRelatives', 'listAttr', 'getPanel'):
				return self.fakeFunction_returnsList
			else:
				return self.fakeFunction

		def fakeFunction(self, *args, **kwargs):
			_print_args(self._lastFunctionCalled, args, kwargs, self.what+'.', 4)

		def fakeFunction_returnsList(self, *args, **kwargs):
			_print_args(self._lastFunctionCalled, args, kwargs, self.what+'.', 4)
			return ['a','b','c']

	m = FakeMaya('m')
	p = FakeMaya('p')
	mel = FakeMaya('mel')


import qshot
from qshot import sdict, Path
import qshot.projectpaths.projectpaths as prp

BUTT = True

ROOT = 'n:/knerten_03/footage'


def find(project, seq, shot, version=None):
	import qshot.api as api
	"""Get Qshot entities containing all database info"""
	if not isinstance(project, api.Entity):
		project = api.find_one('Project', code=project)

	if not isinstance(seq, api.Entity):
		seq = api.find_one('Sequence', code=seq, projectname=project.code)

	if not isinstance(shot, api.Entity):
		shot = api.find_one('Shot', code=shot, projectname=project.code)

	if not isinstance(version, api.Entity):
		versions = api.find('Version', projectname=project.code,
		                    shotname=shot.code, layer='master')

		# There should only be ONE master version ever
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
		# the deafult projectpath template, so define tha path manually here
		self.animfile   = self.animdir / (shot.code + '_anim.ma')
		self.track_ma   = self.animdir / (shot.code + '_track.ma')
		self.track_fbx  = self.shotdir / ('track/'+shot.code + 'fbx')

		# Appearently on Knerten 3 we had a master file that we used when
		# setting up the anim scenes. Should probably have that on K4 as well
		self.anim_template = 'N:/knerten_03/_projectRoot/knerten_03_shotMaster.ma'

		# The take_imseq path is where the original footage from Storyline is located
		# This is in a completely different folder structure
		# eg "N:\knerten4\footage\takes\11\master\SC11S001\SC11S001_%07d.jpg"
		# We get this directly from the Qshot version data
		self.take_imseq   = version.path()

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
		self.assetfile = self.projectdir / 'asset/%s/%s/%s.mb'


	def getImageSequence(self):
		if self.take_imseq_lowres:
			return self.take_imseq_lowres
		return self.take_imseq



class SceneSetup(object):
	def __init__(self, project, seq, shot, version=None, suffix=''):
		raise NotImplementedError('boo hoo')
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		# Don't remember what this is for
		##suffix = suffix and (suffix.startswith('_') and suffix or '_' + suffix) or ''
		##self.suffix = suffix

		self.start, self.end = self.shot.cut_in, self.shot.cut_out
		print 'start, end =', self.start, self.end, ' - DONT FORGET 25 FPS!'

		self.paths = ProjectPaths(self.project, self.seq, self.shot, self.version)

		self.mPanel = getModelPanel()
		if 'modelPanel' not in self.mPanel:
			m.confirmDialog(m='Please click in one of the 3d views first')
			raise Exception, 'Please click in one of the 3d views first'


	def main(self, chars='knerten'):
		if not self.shot:
			print 'Shot data not found'
			return

		self.importFbx(newScene=True)# newScene=False to use currently loaded sceneimportFbx_into_new_file = True

		# May need to wait until AFTER the fbx file has loaded before you run the rest
		self.offsetTrackKeys() # skip this if keys are already offset
		self.importImagePlane() # this will fail if jpg files have leading zeros
		self.saveTrackFile()

		self.createAnimFile()
		self.referenceTrackFile()
		self.referenceAssets(chars)
		self.saveAnimFile()

		p.select(p.ls('track:*_trackingHeadPivot'))
		print 'Happy Monkey'


	def setPlaybackRange(self):
		m.playbackOptions(ast=self.start, aet=self.end, min=self.start, max=self.end)
		m.currentTime(self.start)

	def importFbx(self, newScene=True):
		importFbx(self.paths.track_fbx, newScene=newScene)

	def offsetTrackKeys(self):
		offsetTrackKeys(self.start, self.shot.edit_in)

	def importImagePlane(self):
		imageSeq = self.paths.getImageSequence()
		importImagePlane(imageSeq, self.start, self.shot.edit_in)

	def saveTrackFile(self):
		saveTrackFile(self.paths.track_ma)

	def createAnimFile(self):
		createAnimFile(self.paths.anim_template, self.paths.animfile,
		               self.start, self.end)

	def referenceTrackFile(self):
		referenceTrackFile(self.paths.track_ma)

	def referenceAssets(self, chars='knerten'):
		referenceAssets(chars, self.paths.assetfile)

	def saveAnimFile(self):
		saveAnimFile(self.paths.animfile)



def getCameras():
	camShapes = m.ls(type='camera')
	cams = []
	for shp in camShapes:
		transform = m.listRelatives(shp, p=1)[0]
		if transform not in ('persp', 'top', 'side', 'front'):
			cams.append(transform)
	return cams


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


	# frode
	mel.eval('FBXImport -file "' + path_fbx + '";')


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

	modelPanel = getModelPanel()
	cameras = getCameras()
	mel.eval('lookThroughModelPanel '+cameras[0]+' '+modelPanel)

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
		mel.eval(command)
	except:
		command = ('createImportedImagePlane {"%s"} "%s" "image"'
		           % (cameras[0], path_imseq))
		command = str(command).replace('\\', '/')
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


def createAnimFile(path_anim_template, path_animfile, startFrame, endFrame):
	"""Open the project master file, set playback range and save the new file."""
	_print_args('createAnimFile', [], locals(), '\n')




	m.file( path_anim_template, o=1, f=1,  ignoreVersion=1)

	m.playbackOptions(ast=startFrame, aet=endFrame, min=startFrame, max=endFrame)
	m.currentTime(startFrame)


	# todo: Check if file exists already before saving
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
	m.parent(trackTransforms, '_track')

	if m.objExists('track:renderCam'):
		m.parent('track:renderCam', '_camera')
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

# ------------------------------------------------------------------------------

def cameraSequencerSetup(startFrame, endFrame, shotName):	# frode
	cameras = getCameras()
	camera = 'persp'
	if len(cameras) <= 0:
		print 'No carmeras, so using persp'
	else:
		camera = cameras[0]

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


##def whenFinished(shot):
##	m.file(save=True)
##
##	# Do some QShot stuff here
##	from qshot.sql.model import Activity
##	from qshot.api import resolve
##	shot = resolve('Shot', shot)
##
##	activity = 	Activity('Exported audio %s/%s: %s' % (shot.projectname, shot.code, audio_name),
##                    name='Exported audio',
##                    project_id = shot.project_id,
##                    projectname = shot.projectname,
##                    entity_code = shot.code,
##                    entity_type = 'Shot',
##                    entity_id = shot.id,
##                    shotname = shot.code,
##                    shot_id = shot.id,
##                    text = '',
##                    data = {})




#-----------------------------------------------------------------------------------------

##class PetersButt(object):
##	"""The happy gui with the big magic Thatcher button"""
##	def __init__(self):
##		if p.optionVar['FileDialogStyle']==1:
##			raise Exception("File Dialog must be set to 'Maya default'. "+\
##						    "Please change in Preferences-->Files/Projects")
##
##		self._project = None
##		self.gui()
##
##
##	@property
##	def project(self):
##		if not self._project:
##			self._project = Project('k3')
##		return self._project
##
##
##	def gui(self):
##		if p.window('petersButts', exists=1):
##			p.deleteUI('petersButts')
##		with p.window('petersButts', t='Peter\'s Magic Butt', toolbox=True) as win:
##			with p.columnLayout('pbMain', columnOffset=['left',5]):
##				p.text('Seq:')
##				p.intField('pbSeq')
##				p.text('Shot:')
##				p.intField('pbShot')
##				p.separator(st='none', h=15, w=200)
##				#p.button("Peter's Magic Butt", w=200, h=75, c=main)
##				if BUTT:
##					self.button = p.iconTextButton(image1=r'S:\pipeline\qscripts\qScripts_beta\qscripts\projects\knerten4\butt.jpg',
##										           c = lambda *x: self.buttClick())
##				else:
##					self.button = p.button(l='Do magic thing',
##										   w=190, h=75,
##										   c=lambda *x: self.buttClick())
##				p.popupMenu(parent=self.button)
##				p.menuItem(l='Test', c=lambda *x: self.test())
##				p.separator(st='none', w=200, h=15)
##
##				p.checkBox('knerten', v=1)
##				p.checkBox('karoline')
##				p.checkBox('baby_knerten')
##				p.separator(st='none', w=200, h=15)
##
##				p.rowLayout(nc=2, cw2=(45, 89))
##				p.text('Suffix:')
##				p.textField('pbSuffix')
##		win.show()
##
##	def buttClick(self, *args):
##		seq = m.intField('pbSeq', q=1, v=1)
##		shot= m.intField('pbShot', q=1,v=1)
##		suffix= m.textField('pbSuffix', q=1, tx=1)
##		if not seq or not shot:
##			raise Exception, 'Seq/shot not specified'
##
##		chars = ['knerten', 'karoline', 'baby_knerten']
##		chars = [ch for ch in chars if p.checkBox(ch, q=1, value=1)]
##
##		self.butt = SceneSetup(seq, shot, suffix=suffix, projectObject=self.project)
##		self.butt.main(chars=chars)
##
##	def test(self, *args):
##		seq = m.intField('pbSeq', q=1, v=1)
##		shot= m.intField('pbShot', q=1,v=1)
##		suffix= m.textField('pbSuffix', q=1,t=1)
##		if not seq or not shot:
##			raise Exception, 'Seq/shot not specified'
##
##		chars = ['knerten', 'karoline', 'baby_knerten']
##		chars = [ch for ch in chars if p.checkBox(ch, q=1, value=1)]
##
##		self.butt = SceneSetup(seq, shot, suffix=suffix, projectObject=self.project)
##		#self.butt.main(chars=chars)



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


def save():
	m.file( force = True, save = True, options = "v=0")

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

	# Wait until AFTER the fbx file has loaded before you run the rest
	# At least that was necessary on Knerten 3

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
	               startFrame = startFrame,
	               endFrame = endFrame)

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

m.ls(type = 'shot')

if __name__== '__main__':
	test()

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
