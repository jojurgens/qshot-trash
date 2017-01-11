#from pypipe.projects.knerten_02.sceneSetup import *
#petersButt()

'''
import maya.cmds as m
import pymel.all as p
import qbrain.projects.knerten_03.scene_setup as scn
reload(scn)
scn.PetersButt()
'''
# N:\knerten_03\footage\q047.0\s004.0\anim
import qshot
MAYA = qshot.EXECUTABLE == 'maya'

if MAYA:
	import maya.cmds as m
	import maya.mel as mel
	import pymel.all as p
	#from jmaya.anim.animQuery_old import AnimQuery
	import maya.mel as mel
	mel.eval('python "import pymel.all as p;import maya.cmds as m;import maya.mel as mel"')
else:
	m = None
	mel = None


import qshot.api as api
from qshot import sdict, Path
#from qbrain import Project
#from qbrain import sdict
#from qpath import Path
#from qpath_lib.exceptions import PathMissing
#import qbrain.projects.knerten_03.util as ut
#pp = Project('k3')
BUTT = True

'''
# FIRST EXECUTE THE WHOLE THING IN THE MAYA SCRIPTEDITOR (python tab)
# THEN RUN THE CODE BELOW TO EXECUTE ONE COMMAND AT THE TIME
# Replace seq/shot number with whatever seq/shot you're working on

#########################################################################

#from jmaya.debug import wingdbstub4
# import wing4
import maya.cmds as m
import pymel.all as p
import os
"""
sys.path.append('s:/scripts/python/site-packages')
sys.path.append('c:/python26/lib/site-packages')
from qbrain import Project
pp=Project('k3')
self.shot.cut_in, self.shot.cut_out
"""
import qbrain.projects.knerten_03.scene_setup as scn
reload(scn)

ROOT = 'c:/knerten_03/footage'
# delete existing test files
if os.path.exists('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_anim.ma'):
    os.remove('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_anim.ma')
    os.remove('c:/knerten_03/footage/q006.0/s002.0/anim/q006.0_s002.0_track.ma')

seq = 6 # replace this
shot = 2 # replace this

self = scn.SceneSetup(seq, shot, projectObject=pp)
self.track_importFbx(newScene=True)# newScene=False to use currently loaded sceneimportFbx_into_new_file = True

#-------------------------------------------------------------------------------

# wait until AFTER the fbx file has loaded before you run the rest
self.track_offsetKeys(initial_offset=0) # skip this if keys are already offset
self.track_imagePlane() # this will fail if jpg files have leading zeros
self.track_save()

self.anim_createFile()
self.anim_referenceTrackFile()
self.anim_reference('knerten') # replace with 'karoline' to ref her
self.anim_save()
print 'happy monkey'

#########################################################################
'''


ROOT = 'n:/knerten_03/footage'


def find(project, seq, shot, version=None):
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


class SceneSetup(object):
	def __init__(self, project, seq, shot, version=None, suffix='', projectObject=None):
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		suffix = suffix and (suffix.startswith('_') and suffix or '_' + suffix) or ''
		self.suffix = suffix

		self.start, self.end = self.shot.cut_in, self.shot.cut_out
		print 'start, end =', self.start, self.end, ' - DONT FORGET 25 FPS!'

		#self.setPaths()
		self._projectpaths = ProjectPaths(self.project, self.seq, self.shot, self.version)

		self.mPanel = getModelPanel()
		if 'modelPanel' not in self.mPanel:
			m.confirmDialog(m='Please click in one of the 3d views first')
			raise Exception, 'Please click in one of the 3d views first'

	def main(self, chars='knerten'):
		if not self.shot:
			print 'Shot data not found'
			return
		self.track_importFbx(newScene=True)# newScene=False to use currently loaded sceneimportFbx_into_new_file = True

		# May need to wait until AFTER the fbx file has loaded before you run the rest
		self.track_offsetKeys(initial_offset=0) # skip this if keys are already offset
		self.track_imagePlane() # this will fail if jpg files have leading zeros
		self.track_save()

		self.anim_createFile()
		self.anim_referenceTrackFile()
		self.anim_reference(chars)
		self.anim_save()
		p.select(p.ls('track:*_trackingHeadPivot'))
		print 'Happy Monkey'


	def __setPaths(self):
		"""DEPRECATED"""
		self._projectpaths = ProjectPaths(self.project, self.seq, self.shot, self.version)

		self.paths = sdict()
		shotname = self.shot.code
		self.paths.shot = Path(ROOT, self.seq.code, self.shot.code)
		self.paths.anim = self.paths.shot / 'anim'

		self.paths.animFile = \
			self.paths.anim / shotname + '_anim%s.ma' % self.suffix
		#self.paths.anim.mkdir()
		self.paths.track_ma = \
			self.paths.anim / shotname + '_track%s.ma' % self.suffix
		self.paths.plateDir =\
			self.paths.shot / 'plate/1k_jpg'

		if not self.paths.plateDir:
			print PathMissing(self.paths.plateDir, locals())

			try:
				self.paths.plateFiles = self.paths.plateDir.files(pattern='*.jpg')
			except:
				self.paths.plateFiles = []

			if not self.paths.plateFiles:
				print PathMissing(self.plateDir, locals())

			self.paths.plateFiles.sort() # kill
			self.paths.plateFile = self.paths.plateFiles[0]
			#mock: self.paths.plateFile = Path('A001_C002_0906PA.0886945.JPG')

			num = self.paths.plateFile.splitnum()[1]
			if num.startswith('0'):
				print Exception('Framenumber starts with 0. Stupid Maya Can\'t handle that')

			splat = self.paths.track_ma.splitall()
			splat = [str(x).replace('\\', '') for x in splat]
			self.paths.fbx = '/'.join(splat)
			self.paths.fbx = self.paths.fbx.replace('.ma', '.fbx').\
				replace('/anim/','/track/').replace(self.suffix,'')

			import os
			if not os.path.exists(self.paths.fbx):
				correctname = Path(self.paths.fbx).name
				self.paths.fbx = self.paths.fbx.replace('_track', '')
				if not os.path.exists(self.paths.fbx):
					raise PathMissing(self.paths.fbx, locals())
				print "Warning: File should have been named '%s', but okay" % correctname

	def setPlaybackRange(self):
		m.playbackOptions(ast=self.start, aet=self.end, min=self.start, max=self.end)
		m.currentTime(self.start)

	def track_importFbx(self, newScene=True):
		if newScene:
			m.file(f=1, new=1)
		print self.paths.track_ma, self.paths.fbx

		if not p.pluginInfo('fbxmaya', q=True,l=True):
			p.loadPlugin('fbxmaya')
		#file -import -type "FBX" -ra true -namespace "q006.0_s002.0"  -pr -loadReferenceDepth "all" "C:/knerten_03/footage/q006.0/s002.0/track/q006.0_s002.0.fbx";

		m.file(self.paths.fbx,
			   i=1,
			   type="FBX",#
			   renameAll=1,
			   namespace="track",
			   pr=True,
			   loadReferenceDepth='all',
			   options="v=0")


	def track_offsetKeys(self, initial_offset=0):
		"""This is something Peter wanted on Knerten 2/3. Dont know if its nee3ded on Knerten4"""
		self.setPlaybackRange()

		# offset keys
		nodes = AnimQuery().nodes

		# Invalid arguments for flag 'time'.  Expected (time, [time]), got str
		# m.keyframe(nodes, time="1:", relative=1, timeChange=100, option='over')

		if not nodes:
			return
		m.select(nodes)
		mel.eval('keyframe -time "0:" -relative -timeChange %s -option over' % (self.start - initial_offset))


	def track_imagePlane(self):
		"""Import the imageplane. This ought to be a 1k IFF sequence"""
		mel.eval('lookThroughModelPanel '+getCameras()[0]+' '+self.mPanel)
		# track: import imageplane
		mel.eval('openAEWindow')
		mel.eval('source buildImagePlaneMenu')

		imageSeq = self.paths.take_lowres
		try:
			# Comment from k2/3wtf, this has been working for months, but the mel command actually expects an array of cameras
			#
			command = 'createImportedImagePlane %s "%s" "image"' % (self.mPanel, self.paths.take_lowres)
			command = str(command).replace('\\', '/')
			mel.eval(command)
			print command
		except:
			command = 'createImportedImagePlane {"%s"} "%s" "image"' % (getCameras()[0], self.paths.plateFile)
			command = str(command).replace('\\', '/')
			mel.eval(command)
			print command


		plate_frameNum = int(self.paths.plateFile.split('.')[-2])

		imPlane = m.ls(type='imagePlane')[0]

		# set keys with offset that matches whatever frame animation starts on
		# (in case anim frame numbers doesn match source frame numbers)
		#print 'plate_frameNum, shot_framenum =', plate_frameNum, self.start
		if plate_frameNum != self.shot.source_in.frame:
			m.confirmDialog(m=("The plate's start frame (%s) " % plate_frameNum +
						       "does not match 'Source In' in Shotgun (%s)'" % self.shot.source_in.frame))

		m.setAttr(imPlane+'.frameOffset', (plate_frameNum - self.start))
		m.setAttr(imPlane+'.useFrameExtension', 1)
		m.setAttr(imPlane+'.depth', 1000)

	def _test_imagePlane(self):
		mel.eval('lookThroughModelPanel '+getCameras()[0]+' '+self.mPanel)
		command = 'createImportedImagePlane %s "%s" "image"' % (self.mPanel, self.paths.plateFile)
		command = str(command).replace('\\', '/')
		print command
		mel.eval('source buildImagePlaneMenu')
		mel.eval(command)

	def track_save(self):
		for at in m.listAttr('renderCam',k=1):
			m.setAttr('renderCam.'+at, lock=1)
		m.file(rename=self.paths.track_ma)
		m.file(f=1, save=1, options='v=0', type='mayaAscii')


	################################################################

	def anim_createFile(self):
		# create anim file
		m.file('N:/knerten_03/_projectRoot/knerten_03_shotMaster.ma',
			   o=1, f=1,  ignoreVersion=1)
		self.setPlaybackRange()
		m.file(rename=self.paths.animFile)#!_anim.ma
		m.file(f=1, save=1, options='v=0', type='mayaAscii')

	def anim_referenceTrackFile(self):
		# reference track file
		m.file(prompt=False)
		m.file(self.paths.track_ma,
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
		#m.select('track:imagePlane1')
		m.evalDeferred('m.select("track:imagePlane1")', lp=True)

	def anim_reference(self, chars='knerten'):
		print 'anim_reference', chars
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
			print ("m.file('N:/knerten_03/asset/char/%s/%s.mb' " % (char, char)+
				   "r=1, type='mayaBinary', namespace='%s', options='v=0')" % char)

			m.file('N:/knerten_03/asset/char/%s/%s.mb' % (char, char),
				   r=1,
				   type="mayaBinary",
				   namespace=char,
				   options="v=0")

			if not m.ls(char+':*'):
				m.confirmDialog(m='Something may have gone wrong while referencing %s' % char)

			try:
				m.parent(char+':Root', '_char')
			except:
				error('parent', char+':Root', '_char')

			geo_name = 'track:%s_rootPivot' % char
			print 'parentConstraint "%s" "%s"' % (geo_name, char+':Root')
			try:
				m.parentConstraint(geo_name, char+':Root')
			except:
				error('constrain', geo_name, char+':Root')
			m.hide(geo_name)


	def anim_save(self):
		# SAVE FILE, ADD TO SUBVERSION
		m.file(rename=self.paths.animFile)
		m.file(f=1, save=1, options='v=0', type='mayaAscii')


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



import qshot.projectpaths.projectpaths as prp

class ProjectPaths(sdict):
	def __init__(self, project, seq, shot, version=None):
		self.project, self.seq, self.shot, self.version = \
		    find(project, seq, shot, version)

		self._paths = prp.ProjectPaths(project=project.code,
		                              seqname=seq.code,
		                              shotname=shot.code)

		self.projectdir = self._paths.get('projectdir')
		self.seqdir     = self._paths.get('seqdir')
		self.shotdir    = self._paths.get('shotdir')

		# Knerten is animated on a shot by shot basis, which is not supported by
		# the deafult projectpath template, so define tha path manually here
		self.animdir    = self.shotdir / 'anim'
		self.animfile   = self.animdir / (shot.code + '_anim.ma')

		# The take_imseq path is where the original footage from Storyline is located
		# This is in a completely different folder structure
		# eg "N:\knerten4\footage\takes\11\master\SC11S001\SC11S001_%07d.jpg"
		# We get this directly from the Qshot version data
		self.take_imseq   = version.path()

		# Hopefully we can manage to create a 1k version of the plates, for use
		# inside Maya. For now, just use the path to the 2k jpg
		self.take_imseq_lowres = self.take_imseq

		# The plate dir is where we put the denoised exr footage
		# This is the same folder structure as is used on stop motion
		# eg "N:/knerten4/footage/q006.0/shots/q006.0_s105.0/plate"
		# Todo: plate file path
		self.platedir = self._paths.get('platedir')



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


if __name__== '__main__':
	#PetersButt()
	# Get
	# Get Qshot entities containing all database info
	project, seq, shot, version =  find('knerten4', 'q006.0', '0105 A054R10R 11/ABCD-315-03')

	# Get the project paths
	paths = ProjectPaths(project, seq, shot, version)

	# Do the magic thing
	butt = SceneSetup('knerten4', 'q006.0', '0105 A054R10R 11/ABCD-315-03')
	pass
