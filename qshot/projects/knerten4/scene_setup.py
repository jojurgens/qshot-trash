import sys

if 'maya' in sys.executable:
	import maya.cmds as m
	import maya.mel as mel
	import pymel.all as p
	import maya.mel as mel
else:
	#import qshot.programs.maya._fake_pymel.pymel as p
	#import qshot.programs.maya._fake_pymel.maya.cmds as m
	#import qshot.programs.maya._fake_pymel.maya.mel as m
	import _fake_maya as m
	import _fake_maya as p



import qshot
from qshot import sdict, Path
import qshot.projectpaths.projectpaths as prp

BUTT = True

'''
# FIRST EXECUTE THE WHOLE THING IN THE MAYA SCRIPTEDITOR (python tab)
# THEN RUN THE CODE BELOW TO EXECUTE ONE COMMAND AT THE TIME
# Replace seq/shot number with whatever seq/shot you're working on

#########################################################################

import maya.cmds as m
import pymel.all as p
import os


ROOT = 'c:/knerten_03/footage'
# delete existing test files
if os.path.exists('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_anim.ma'):
    os.remove('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_anim.ma')
    os.remove('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_track.ma')

seq = 6 # replace this
shot = 2 # replace this

self = scn.SceneSetup(seq, shot, projectObject=pp)
self.importFbx(newScene=True)# newScene=False to use currently loaded sceneimportFbx_into_new_file = True

#-------------------------------------------------------------------------------

# wait until AFTER the fbx file has loaded before you run the rest
self.offsetTrackKeys(initialOffset=0) # skip this if keys are already offset
self.importImagePlane() # this will fail if jpg files have leading zeros
self.saveTrackFile()

self.createAnimFile()
self.referenceTrackFile()
self.referenceAssets('knerten') # replace with 'karoline' to ref her
self.saveAnimFile()
print 'happy monkey'

#########################################################################
'''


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


class AbstractSceneSetup(object):
	"""Abstract class containing the Qshot entity objects, the project paths etc.
	This is inherited by Maya"""
	def __init__(self, project, seq, shot, version=None, suffix='', projectObject=None):
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		# Dont remember what this is for
		suffix = suffix and (suffix.startswith('_') and suffix or '_' + suffix) or ''
		self.suffix = suffix

		self.start, self.end = self.shot.cut_in, self.shot.cut_out
		print 'start, end =', self.start, self.end, ' - DONT FORGET 25 FPS!'

		#self.setPaths()
		self.paths = ProjectPaths(self.project, self.seq, self.shot, self.version)


	def getImageSequence(self):
		if self.paths.take_imseq_lowres:
			return self.paths.take_imseq_lowres
		return self.paths.take_imseq



class SceneSetup(AbstractSceneSetup):
	def __init__(self, project, seq, shot, version=None, suffix=''):
		super(SceneSetup, self).__init__(project, seq, shot, version, suffix)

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
		# get the imseq in the storyline folder
		# For example "N:\knerten4\footage\takes\11\master\SC11S001\SC11S001_%07d.jpg"
		imageSeq = self.getImageSequence()
		importImagePlane(imageSeq, self.start, self.shot.edit_in)


	def saveTrackFile(self):
		saveTrackFile(self.paths.track_ma)

	def createAnimFile(self):
		createAnimFile(self.paths.anim_master, self.paths.animfile,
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
	cur = m.getPanel(wf=True)
	curType = m.getPanel(to=cur)

	if curType == "modelPanel":
		return cur

	visPanels = m.getPanel(vis=True)
	for p in visPanels:
		if m.getPanel(to=p) == "modelPanel":
			return p
	return None


def importFbx(path_fbx, startFrame, endFrame, newScene=True):
	"""Import the ``path_fbx`` file and set playback range.
	If ``newScene`` is True, Maya creates a new scene without saving whatever
	is currently open"""
	if newScene:
		m.file(f=True, new=True)

	if not p.pluginInfo('fbxmaya', q=True,l=True):
		p.loadPlugin('fbxmaya')
	## file -import -type "FBX" -ra true -namespace "q006.0_s002.0"  -pr -loadReferenceDepth "all"
	## "C:/knerten_03/footage/q006.0/s002.0/track/q006.0_s002.0.fbx";

	m.file(path_fbx,
           i = 1,
           type = "FBX",#
           renameAll = True,
           namespace = "track",
           pr = True,
           loadReferenceDepth = 'all',
           options = "v = 0")

	m.playbackOptions(ast=startFrame, aet=endFrame, min=startFrame, max=endFrame)
	m.currentTime(startFrame)


def offsetTrackKeys(trackStartFrame, shotStartFrame):
	# Do something here to find ALL animated nodes
	nodes = ['ding','dang','dong']

	if not nodes:
		return

	m.select(nodes)
	mel.eval('keyframe -time "0:" -relative -timeChange %s -option over' \
	         % (shotStartFrame - trackStartFrame))


def importImagePlane(imseqPath, shotStartFrame, imseqStartFrame):
	"""Import the imageplane. This ought to be a 1k IFF sequence"""
	modelPanel = getModelPanel()
	cameras = getCameras()
	mel.eval('lookThroughModelPanel '+cameras[0]+' '+modelPanel)

	# I thibk we need to do this in orer to ensure all Mel scripts are sourced
	# correctly. Dont really remember
	mel.eval('openAEWindow')
	mel.eval('source buildImagePlaneMenu')

	try:
		# Comment from k2/3:
		# wtf, this has been working for months, but the mel command actually
		# expects an array of cameras
		command = 'createImportedImagePlane %s "%s" "image"' \
	        % (self.mPanel, imseqPath)
		command = str(command).replace('\\', '/')
		mel.eval(command)
		print command
	except:
		command = 'createImportedImagePlane {"%s"} "%s" "image"' % (cameras[0], imageSeq)
		command = str(command).replace('\\', '/')
		mel.eval(command)

	imPlaneNode = m.ls(type='imagePlane')[0]

	# Hm, sooo we need to figure offset the image sequence
	# `shotStartFrame` is the same as Edit in in Qshot.
	# For K4 shot 1, this is 900108
	# `imseqStartFrame` is the same as Cut In in Qshot
	# For K4 shot 1, this is 101169

	# Hopefully the following will work out of the box, but I'm not sure, man
	m.setAttr(imPlaneNode+'.frameOffset', (imseqStartFrame - shotStartFrame))
	m.setAttr(imPlaneNode+'.useFrameExtension', 1)
	m.setAttr(imPlaneNode+'.depth', 1000)


def saveTrackFile(path_track_ma):
	for at in m.listAttr('renderCam',k=1):
		m.setAttr('renderCam.'+at, lock=1)
	m.file(rename=path_track_ma)
	m.file(f=1, save=1, options='v=0', type='mayaAscii')


def createAnimFile(path_anim_master, path_animfile, startFrame, endFrame):
	m.file(path_anim_master, o=1, f=1,  ignoreVersion=1)

	m.playbackOptions(ast=startFrame, aet=endFrame, min=startFrame, max=endFrame)
	m.currentTime(startFrame)

	m.file(rename=path_animfile)
	m.file(f=1, save=1, options='v=0', type='mayaAscii')


def referenceTrackFile(path_track_ma):
	# reference track file
	m.file(prompt=False)
	m.file(path_track_ma,
	       r=1,
	       type="mayaAscii",
	       namespace="track",
	       options="v=0")
	m.file(prompt=True)

	# parent tracking nodes to _track group
	trackTransforms = m.ls('track:*', type='transform', long=True)
	trackTransforms = [tr for tr in trackTransforms if len(tr.split('|'))<3]
	m.parent(trackTransforms, '_track')

	if m.objExists('track:renderCam'):
		m.parent('track:renderCam', '_camera')
		mel.eval('lookThroughModelPanel track:renderCam '+self.mPanel)
	else:
		m.confirmDialog(m=("No camera named 'renderCam' found in track file"))

	# selecting the imagePlane sometimes helps with displaying it after referencing
	m.evalDeferred('m.select("track:imagePlane1")', lp=True)


def referenceAssets(chars, assetfile):
	def error(operation, first, second):
		message = ('Failed to %s \n"%s"\nto\n"%s"'\
	               % (operation, first, second)+
	               '. It\'s posssible that the reference wasn\'t loaded properly.\n'+
	               'If the rest of the scene works, create this constraint manually or try again')
		print '\n'+'*'*80+ '\n' + message + '\n' + '*'*80 + '\n'
		m.confirmDialog(t='Error', m=message)

	# reference char
	if isinstance(chars, basestring):
		chars = [chars]

	for char in chars:
		# `assetfile` is a path tempplate that takes asset type and name as
		# replacement strings
		path_asset = assetfile % ('char', char, char)
		print (("m.file('%s' " % path_asset) +
	           "r=1, type='mayaBinary', namespace='%s', options='v=0')" % char)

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
		print 'parentConstraint "%s" "%s"' % (geo_name, char+':Root')
		try:
			m.parentConstraint(geo_name, char+':Root')
		except:
			error('constrain', geo_name, char+':Root')
		m.hide(geo_name)


def saveAnimFile(path_amimfile):
	m.file(rename=self.paths.animFile)
	m.file(f=1, save=1, options='v=0', type='mayaAscii')
	# Do Qload/Qshot stuff here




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
		self.anim_master = 'N:/knerten_03/_projectRoot/knerten_03_shotMaster.ma'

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




#-----------------------------------------------------------------------------------------

class PetersButt(object):
	"""The happy gui with the big magic Thatcher button"""
	def __init__(self):
		if p.optionVar['FileDialogStyle']==1:
			raise Exception("File Dialog must be set to 'Maya default'. "+\
						    "Please change in Preferences-->Files/Projects")

		self._project = None
		self.gui()


	@property
	def project(self):
		if not self._project:
			self._project = Project('k3')
		return self._project


	def gui(self):
		if p.window('petersButts', exists=1):
			p.deleteUI('petersButts')
		with p.window('petersButts', t='Peter\'s Magic Butt', toolbox=True) as win:
			with p.columnLayout('pbMain', columnOffset=['left',5]):
				p.text('Seq:')
				p.intField('pbSeq')
				p.text('Shot:')
				p.intField('pbShot')
				p.separator(st='none', h=15, w=200)
				#p.button("Peter's Magic Butt", w=200, h=75, c=main)
				if BUTT:
					self.button = p.iconTextButton(image1=r'S:\pipeline\qscripts\qScripts_beta\qscripts\projects\knerten4\butt.jpg',
										           c = lambda *x: self.buttClick())
				else:
					self.button = p.button(l='Do magic thing',
										   w=190, h=75,
										   c=lambda *x: self.buttClick())
				p.popupMenu(parent=self.button)
				p.menuItem(l='Test', c=lambda *x: self.test())
				p.separator(st='none', w=200, h=15)

				p.checkBox('knerten', v=1)
				p.checkBox('karoline')
				p.checkBox('baby_knerten')
				p.separator(st='none', w=200, h=15)

				p.rowLayout(nc=2, cw2=(45, 89))
				p.text('Suffix:')
				p.textField('pbSuffix')
		win.show()

	def buttClick(self, *args):
		seq = m.intField('pbSeq', q=1, v=1)
		shot= m.intField('pbShot', q=1,v=1)
		suffix= m.textField('pbSuffix', q=1, tx=1)
		if not seq or not shot:
			raise Exception, 'Seq/shot not specified'

		chars = ['knerten', 'karoline', 'baby_knerten']
		chars = [ch for ch in chars if p.checkBox(ch, q=1, value=1)]

		self.butt = SceneSetup(seq, shot, suffix=suffix, projectObject=self.project)
		self.butt.main(chars=chars)

	def test(self, *args):
		seq = m.intField('pbSeq', q=1, v=1)
		shot= m.intField('pbShot', q=1,v=1)
		suffix= m.textField('pbSuffix', q=1,t=1)
		if not seq or not shot:
			raise Exception, 'Seq/shot not specified'

		chars = ['knerten', 'karoline', 'baby_knerten']
		chars = [ch for ch in chars if p.checkBox(ch, q=1, value=1)]

		self.butt = SceneSetup(seq, shot, suffix=suffix, projectObject=self.project)
		#self.butt.main(chars=chars)


def test():
	ARGS = {
	    'shotStart': 100000,
	    'shotEnd': 100123,
	    'imseqStart': 600000,
	    'imseqEnd': 600123,
	    'seqname': 'q000.0',
	    'shotname': 'q000.0_s000.0',
	    'imseqPath': 'N:/knerten4/footage/takes/2C/master/SC2CS001/SC2CS001_%06d.jpg'
	}
	ARGS['shotdir'] = 'N:/knerten4/footage/{seqname}/{shotname}'.format(**ARGS)
	ARGS['length'] = ARGS['shotEnd'] - ARGS['shotStart'] + 1


	# Import the track fbx from SynthEyes or whatever
	importFbx(path_fbx = '{shotdir}track/{shotname}.fbx'.format(**ARGS),
	          startFrame = 0,
	          endFrame = ARGS['length'], newScene=True)

	#I assume that the track fbx starts on 0, so that we will have
	# to offset the keys to match the start frame of the animation
	offsetTrackKeys(trackStartFrame=0,
	                shotStartFrame=ARGS['shotStart'])

	#  Set up the image sequence as an imagePlane, and offset the framerange
	importImagePlane(imseqPath = args['imseqPath'],
	                 shotStartFrame = ARGS['shotStart'],
	                 imseqStartFrame = ARGS['imseqStart'])

	saveTrackFile(path_track_ma = '{shotdir}/anim/{shotname}_track.ma'.format(**ARGS))


	createAnimFile(path_anim_master = 'N:/knerten4/footage/anim_master.ma',
	               path_animfile = '{shotdir}/anim/{shotname}._anim.ma',format(**ARGS),
	               startFrame = ARGS['shotStart'],
	               endFrame = args['shotEnd'])


if __name__== '__main__':
	test()


##	#PetersButt()
##	# Get
##	# Get Qshot entities containing all database info
##	project, seq, shot, version =  find('knerten4', 'q006.0', '0105 A054R10R 11/ABCD-315-03')
##
##	# Get the project paths
##	paths = ProjectPaths(project, seq, shot, version)
##
##	# Do the magic thing
##	#butt = ProjectPaths('knerten4', 'q006.0', '0105 A054R10R 11/ABCD-315-03')

