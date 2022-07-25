from __future__ import print_function
from qshot.qsix import reload
__all__ = ['CreateShotWindow', 'createCamera', 'createShot', 'duplicateCamera',
           'getNewShotValues', 'getSelectedCamera', 'renumberShots']


import qshot.programs.maya.commands as qcm

try:
	import maya.cmds as m
	import pymel.all as p
except:
	p = None

#from qshot import Path
#sq = Path(p.sceneName()).stem.split('_')[0]


def createShot(shotName, camera, cut_in, cut_out, edit_in, edit_out,
               parentCamera=True, **discard):
	nodeName = shotName.replace('.','_')
	currentTime = p.currentTime(q=1)

	if not camera:
		camera = getSelectedCamera()
		if camera:
			camera = duplicateCamera(camera, nodeName+'_camera')
		else:
			camera = createCamera(nodeName+'_camera')

	if parentCamera:
		if p.objExists('_CAMERAS'):
			camGroup = p.PyNode('_CAMERAS')
		else:
			camGroup = p.group(name='_CAMERAS', empty=True)
		p.parent(camera, camGroup)

	# create shot
	SHOT = p.shot(nodeName,
	              sequenceStartTime = edit_in,
	              sequenceEndTime = edit_out,
	              startTime = cut_in,
	              endTime = cut_out,
	              currentCamera = camera)
	SHOT.shotName.set(shotName)
	p.currentTime(currentTime)
	return SHOT



def getNewShotValues(seqName, seqStart=1001, useLocalTime=False, warn=True):
	shots = qcm.getShotNodes()

	sequenceTime = m.sequenceManager(q=1, currentTime=1)
	localTime = m.currentTime(q=1)
	currrentTime = [sequenceTime, localTime][useLocalTime]

	shotName = seqName+'_s%03d.0' % (len(shots)+1)
	nodeName = shotName.replace('.', '_')

	# get shot start
	if shots:
		edit_in = shots[-1].sequenceEndFrame.get() + 1
		cut_in = shots[-1].endFrame.get() + 1
	else:
		edit_in, cut_in = seqStart, seqStart

	if edit_in >= currrentTime and warn:
		p.confirmDialog(m='Go to the frame on which you want the shot to end')

	return {
		'edit_in': edit_in,
		'edit_out': currrentTime,
		'cut_in': cut_in,
		'cut_out': currrentTime,
		'seqName': seqName,
		'shotName': shotName,
		'nodeName': nodeName,
		'sequenceTime': sequenceTime,
		'localTime': localTime,
		'currrentTime': currrentTime,
	    'useLocalTime': useLocalTime
	}


def getSelectedCamera():
	cam = None
	selection = p.ls(sl=True)
	if selection:
		if selection[0].nodeType()=='camera':
			cam = selection[0]
		elif hasattr(selection[0], 'getShape'):
			shape = selection[0].getShape()
			if shape and shape.nodeType()=='camera':
				cam = shape
	return cam

def createCamera(name, aspectRatio=float(os.getenv('ASPECT_RATIO', 1.777777777))):
	cam = p.camera(focalLength=50,
	               horizontalFilmAperture=float(aspectRatio))
	cam = cam[0].rename(name)

def duplicateCamera(cam, name, inputs=True):
	if cam.nodeType()=='camera':
		cam = cam.getParent()
	newCam = p.duplicate(cam, returnRootsOnly=True, upstreamNodes=True)
	newCam = newCam[0].rename(name)
	return newCam

def renumberShots(seqName):
	shotCameras = p.ls('q*_*_s*_*_camera*', type='camera')
	shotCameras = [x.getParent() for x in shotCameras]
	shotCameras = [x for x in shotCameras if not x.name().endswith('_ORPHAN')]

	for cam in shotCameras:
		cam.rename(cam.name()+'_ORPHAN')

	# same with shot nodes
	for shot in shots:
		shot.rename(shot.name()+'_TEMP')


	for i, shot in enumerate(shots):
		newName = '%s_s%03d.0' % (seqName, i+1)
		nodeName = newName.split('_')[1].replace('.', '_')
		nodeName = newName.replace('.', '_')
		renamedShot = shot.rename(nodeName)
		renamedCamera = shot.currentCamera.get().rename(nodeName+'_camera')

		print("Rename '%s' to '%s' - result: %s/%s" % (shot.shotName.get(), newName, renamedShot, renamedCamera))


class CreateShotWindow(object):
	ann = {
		'use_globalTime': "Set the current frame in the Sequence Manager as the shot's last frame",
		'use_localTime': "Set the current frame in the standard timeline as the shot's last frame"
	}
	def __init__(self):
		if p.window('CreateShotWindow', q=1, ex=1):
			p.deleteUI('CreateShotWindow')
		self.window = p.window('CreateShotWindow')
		self.window.setWidth(137)
		self.window.setHeight(237)
		with p.columnLayout(columnOffset=('left',5)) as col:
			p.separator(h=10)
			self.f_seqname = p.textFieldGrp(label='Sequence', cw2=(50,100),
			                                tx='SEQ', cc=lambda x:self.refresh())
			#with p.rowLayout(nc=2):
			self.f_name = p.text(label='Name')

			p.separator(h=4)
			self.f_seq_start  = p.intFieldGrp(label='Seq Start',  numberOfFields=1,
			                                  cw2=(50,50), v1=1001, cc=lambda x:self.refresh())

			p.separator(h=10)
			self.f_edit_in  = p.intFieldGrp(numberOfFields=1, label='Edit In', cw2=(40,50))
			self.f_edit_out = p.intFieldGrp(numberOfFields=1, label='Edit Out', cw2=(40,50))
			self.f_cut_in   = p.intFieldGrp(numberOfFields=1, label='Cut In', cw2=(40,50))
			self.f_cut_out  = p.intFieldGrp(numberOfFields=1, label='Cut Out', cw2=(40,50))
			p.separator(h=5)

			self.radio_timeLine = p.radioCollection()
			self.f_use_globalTime = p.radioButton('use_globalTime',
			                                      l='Use Sequence time',
			                                      cc=lambda x:self.refresh(),
			                                      ann=self.ann['use_globalTime'])
			self.f_use_localTime  = p.radioButton('use_localTime',
			                                      l='Use TimeLine time',
			                                      cc=lambda x:self.refresh(),
			                                      ann=self.ann['use_localTime'])
			self.radio_timeLine.setSelect(self.f_use_globalTime)

			p.separator(h=10)
			self.radio = p.radioCollection()
			self.f_camera_create    = p.radioButton('camera_create', l='Create new camera')
			self.f_camera_duplicate = p.radioButton('camera_duplicate', l='Duplicate selected camera')
			self.f_camera_reuse     = p.radioButton('camera_reuse', l='Use selected camera')
			self.radio.setSelect(self.f_camera_create)

			p.separator(h=10)
			p.button('Sync Timeline>SeqManager', c=self.syncTimelineToSeqmanCB, w=153, h=25)
			p.button('renumber Shots', c=self.renumberShotsCB, w=153, h=25)
			self.goButton = p.button('Go Baby!', c=self.goBaby, w=153, h=25)

		self.refresh()

		p.scriptJob(parent=self.window, event=('timeChanged', lambda: self.refresh()))
		self.window.show()


	def getValues(self, warn=False):
		seqName = p.textFieldGrp(self.f_seqname, q=1, tx=1)
		seqStart = p.intFieldGrp(self.f_seq_start, q=1, v=1)[0]
		whichTime = self.radio_timeLine.getSelect()
		values = getNewShotValues(seqName, seqStart,
				                  useLocalTime=whichTime=='use_localTime',
				                  warn=warn)
		return values

	def refresh(self, *x):
		values = self.getValues()
		if values:
			self.f_edit_in.setValue([values['edit_in'],-1,-1,-1])
			self.f_edit_out.setValue([values['edit_out'],-1,-1,-1])
			self.f_cut_in.setValue([values['cut_in'],-1,-1,-1])
			self.f_cut_out.setValue([values['cut_out'],-1,-1,-1])
			#p.textFieldGrp(self.f_name, e=1, tx=values['shotName'])
			self.f_name.setLabel('  Shot Name: '+values['shotName'])
		else:
			for f in (self.f_edit_in, self.f_edit_out, self.f_cut_in, self.f_cut_out):
				f.setValue([-666, 1,-1,-1])
				p.textFieldGrp(self.f_name, e=1, tx='')


	def goBaby(self, *x):
		selection = p.ls(sl=1)
		seqName = p.textFieldGrp(self.f_seqname, q=1, tx=1)
		if not seqName or seqName=='SEQ':
			p.confirmDialog(m='Please enter a sequence name', b='Sorry')
			return

		values = self.getValues()
		import pprint
		print(pprint.pformat(values))

		if values['cut_in']>=values['cut_out']:
			m = ("Can't create shot. Please make sure that you go to \n"
			     "the frame you want the shot to end on, that this is after\n"
			     "the sequence start frame, and after any existing shot")
			p.confirmDialog(m=m)
			return

		camera = self.radio.getSelect()
		currentCamera = None
		if camera in ('camera_duplicate', 'camera_reuse'):
			currentCamera = getSelectedCamera()
			if not currentCamera:
				p.confirmDialog(m='No camera selected', b='Oops')
				return
			if camera=='camera_duplicate':
				currentCamera = duplicateCamera(currentCamera, values['nodeName']+'_camera')

		shot = createShot(camera=currentCamera, **values)

		p.select(selection)


	def syncTimelineToSeqmanCB(self, *x):
		m.sequenceManager(currentTime=m.currentTime(q=1))

	def renumberShotsCB(self, *x):
		pass



if __name__=='__main__':
	import qshot.programs.maya.create_shot as create_shot
	reload(create_shot)
	create_shot.CreateShotWindow()