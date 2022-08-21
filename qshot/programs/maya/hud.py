from __future__ import print_function
from __future__ import division
import os, sys, time
import math
from datetime import datetime
import socket
from qshot.qsix import reload

if 'maya' in sys.executable:
	import pymel.all as p
	import maya.cmds as m
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p
	import qshot.programs.maya._fake_pymel.maya.cmds as m


from . import commands as qcm
reload(qcm)

USERNAME = os.getenv('USER',os.getenv('USER', os.getenv('USERNAME')))
MACHINENAME = socket.gethostname()

class Huds(object):
	__shared_state__ = {}
	hudSetters = [
	    ('setSelectDetailsVisibility', 'selectDetailsVisibility'),
		('setObjectDetailsVisibility', 'objectDetailsVisibility'),
		('setPolyCountVisibility', 'polyCountVisibility'),
		('setAnimationDetailsVisibility', 'animationDetailsVisibility'),
		('setHikDetailsVisibility', 'hikDetailsVisibility'),
		('setFrameRateVisibility', 'frameRateVisibility'),
		('setCurrentFrameVisibility', 'currentFrameVisibility'),
		('setSceneTimecodeVisibility', 'sceneTimecodeVisibility'),
		('setCurrentContainerVisibility', 'currentContainerVisibility'),
		('setCameraNamesVisibility', 'cameraNamesVisibility'),
		('setFocalLengthVisibility', 'focalLengthVisibility'),
		('setViewAxisVisibility', 'viewAxisVisibility'),
		('setViewportRendererVisibility', 'viewportRendererVisibility'),
		('ToggleMaterialLoadingDetailsHUDVisibility', 'materialLoadingDetailsVisibility'),
		('setCapsLockVisibility', 'capsLockVisibility'),
		('setHikDetailsVisibility', 'hikDetailsVisibility'),
		('setParticleCountVisibility', 'particleCountVisibility'),
		('setSymmetryVisibility', 'symmetryVisibility'),
		('setXGenHUDVisibility', 'xgenHUDVisibility'),
		('SetEvaluationManagerHUDVisibility', 'evaluationVisibility')]
	hudNames = [x[1] for x in hudSetters]
	del x

	def __init__(self):
		self.__dict__ = self.__shared_state__
		if not self.__shared_state__ or getattr(self, 'sceneName','')!=p.sceneName():
			self.refresh()

	def refresh(self): # Store current hud settings
		for name in self.hudNames:
			setattr(self, name, p.optionVar.get(name))

		##self.axisOrigin = p.toggleAxis(q=True, origin=True)
		##self.axisView   = p.toggleAxis(q=True, view=True)
		##self.viewManip  = p.viewManip(q=True, v=True) # that idiotic box in the corner

		self.sceneName = p.sceneName()

	def restore(self):
		p.mel.source('initHUDScripts')
		for func, name in self.hudSetters:
			try:
				getattr(p.mel, func)(self.__dict__[name])
			except Exception as err:
				print(err)

		p.toggleAxis(origin=self.axisOrigin)
		p.toggleAxis(view=self.axisView)
		p.viewManip(v=self.viewManip)

	def hideDefaultHuds(self):
		p.mel.source('initHUDScripts')
		for func, name in self.hudSetters:
			try:
				getattr(p.mel, func)(False)
			except Exception as err:
				print(err)

		p.toggleAxis(origin=False)
		p.toggleAxis(view=False)
		p.viewManip(v=False)


class qHuds(Huds):
	def __init__(self):

		#self.sceneName = ''
		super(self.__class__, self).__init__()
		self.timing = {
		    'shotName': 0,
		    'mayaTime': 0,
		    'seqTime':  0,
		    'shotTime': 0
		}

	def refresh(self):
		Huds.refresh(self)

	def doFuck(self, section, block, command, align, size, attachToRefresh=False):
		name=("qHud_" + str(section) + "_" + str(block))
		p.headsUpDisplay(rp=(section, block))
		attachToRefresh = True
		args = dict(command=command,
		            label="",
		            #attachToRefresh=attachToRefresh,
		            #event='timeChanged',
		            decimalPrecision=3,
		            section=section,
		            block=block,
		            blockAlignment=align,
		            labelFontSize=size,
		            dataFontSize=size)

		if attachToRefresh:
			args['attachToRefresh'] = True
		else:
			args['event'] = 'timeChanged'

		p.headsUpDisplay(name, **args)

	def create(self, main_only=True, size='small', **kwargs):
		if kwargs:
			if kwargs.get('userDate'):
				self.doFuck(0, 0, self.hud_userDate, "left", size)
			if kwargs.get('shotName'):
				self.doFuck(4, 0, self.hud_shotName, "right", size)
			if kwargs.get('mayaTime'):
				self.doFuck(4, 1, self.hud_mayaTime, "right", size, True)
			if kwargs.get('seqTime'):
				self.doFuck(4, 2, self.hud_seqTime,  "right", size, True)
			if kwargs.get('shotTime'):
				self.doFuck(4, 3, self.hud_shotTime, "right", size, True)
			if kwargs.get('aspect'):
				self.doFuck(9, 1, self.hud_aspect_ratio,   "right", size)
			if kwargs.get('camera'):
				self.doFuck(9, 0, self.hud_camera,   "right", size)
			if kwargs.get('sceneName'):
				self.doFuck(5, 0, self.hud_sceneName, "right",size)

		elif main_only:
			p.mel.setObjectDetailsVisibility(0)
			self.create(shotName=True, mayaTime=True, seqTime=True, shotTime=True,
			            aspect=True, camera=True, size=size)
		else:
			self.hideDefaultHuds()
			self.remove(restoreDefaults=False)
			self.create(userDate=True, shotName=True, mayaTime=True, seqTime=True,
			            shotTime=True, aspect=True, camera=True, sceneName=True, size=size)
		#p.mel.setFocalLengthVisibility(True)
		return self

	def remove(self, restoreDefaults=True):
		try: # fails on first call if no huds created
			huds = p.headsUpDisplay(listHeadsUpDisplays=True)
			for hud in huds:
				if 'qHud' in hud:
					p.headsUpDisplay(hud, rem=True)

			if restoreDefaults:
				self.restore()
		except Exception as err:
			print(err)

	def hud_sceneName(self):
		tm = time.time()
		if not p.sceneName():
			return ''
		sceneName = p.sceneName().split('/')[-1]
		text = sceneName
		return text

	def hud_userDate(self):
		return '%s (%s), %s' % (USERNAME, MACHINENAME, datetime.now().strftime('%Y-%m-%d %H.%M.%S'))

	def hud_mayaTime(self):
		return 'maya: %s' % str(int(p.currentTime(q=1))).zfill(4)

	def hud_seqTime(self):
		#return 'seq: %s' % str(int(p.sequenceManager(q=1, currentTime=1))).zfill(4)
		currentShot = qcm.getTimelineShot(False)
		if not currentShot:
			return ''

		currentShot = p.PyNode(qcm.getTimelineShot(False))

		#shotTime = self.hud_shotTime(currentShot)
		mayaTime = int(m.currentTime(q=1))
		shotStart = m.getAttr(currentShot + '.startFrame')
		shotTime = mayaTime - shotStart + 1

		seqTime = currentShot.sequenceStartFrame.get() + shotTime - 1

		return 'seq: %i' % seqTime

	def hud_shotTime(self, currentShot=None):
		currentShot = currentShot or qcm.getTimelineShot(False)
		if not currentShot:
			return ''
		mayaTime = int(m.currentTime(q=1))
		shotStart = m.getAttr(currentShot + '.startFrame')
		shotTime = mayaTime - shotStart + 1
		return 'shot: %s' % str(int(shotTime)).rjust(4)

	def hud_shotName(self):
		shot = qcm.getTimelineShot()
		if shot:
			return shot.shotName.get()
		return ''

	def hud_camera(self):
		shot = qcm.getTimelineShot(False)
		if shot:
			camera = m.shot(shot, q=True, currentCamera=True)#+ '.currentCamera', type=True)
			focalLength = m.getAttr(camera +'.focalLength')
			return '%s mm' % int(math.ceil(focalLength))
		return ''

	def hud_aspect_ratio(self):
		shot = qcm.getTimelineShot(False)
		if shot:
			camera = m.shot(shot, q=True, currentCamera=True)#+ '.currentCamera', type=True)
			ratio = (p.getAttr(camera + '.horizontalFilmAperture') //
			         p.getAttr(camera + '.verticalFilmAperture'))
			return str(ratio)[:4]
		return ''

def hud_shotTime():
	currentShot = qcm.getTimelineShot(False)
	if not currentShot:
		return ''
	mayaTime = int(m.currentTime(q=1))
	shotStart = m.getAttr(currentShot + '.startFrame')
	shotTime = mayaTime - shotStart + 1
	return 'shot: %s' % str(int(shotTime)).rjust(4)
"""
global proc string xssdasfqwfw(){
	return python("'maya: %s' % str(int(p.currentTime(q=1))).zfill(4)");
}

headsUpDisplay -section          3
               -block            2
               -blockSize        "medium"
               -label            "Position"
               -labelFontSize    "large"
               -command          "hud_shotTsime"
               -event            "timeChanged"
               fitt2x2e;


global proc string hud_shotTsime(){
	python("import qshot.programs.maya.hud as hud;reload(hud)");
	return python("hud.hud_shotTime()");
}
print `hud_shotTime`
"""


def showHideHuds(create_main, create_all):
	#prinxt 'showHideHuds(%s, %s)' % (create_main, create_all)
##	class Huds(object):
##		__shared_state__ = {}
##		def __init__(self):
##			#self.__dict__ = self.__shared_state__
##			if 'hud' not in self.__dict__:
##				self.huds = qHuds()
##				prinxt self.huds
##
##		#def refresh(self):
##
##
##
##		def create(self, main_only=True, size='small'):
##			self.huds.create(main_only, size)
##			p.optionVar['qPlayer_huds_all'] = (not main_only)
##
##		def remove(self):
##			try:
##				self.huds.remove()
##			except:
##				pass

	if (create_main, create_all) == (None, None):
		create_main, create_all = \
		    p.optionVar.get('qPlayer_huds'), p.optionVar.get('qPlayer_huds_all')

	huds = qHuds()
	if create_main and not create_all:
		huds.create(main_only=True)
		p.optionVar['qPlayer_huds'] = True
		p.optionVar['qPlayer_huds_all'] = False
	elif create_all:
		huds.create(main_only=False)
		#huds2 = qHuds()
		#huds3 = qHuds()
		p.optionVar['qPlayer_huds'] = True
		p.optionVar['qPlayer_huds_all'] = True
	else:
		huds.remove()
		p.optionVar['qPlayer_huds'] = False
		p.optionVar['qPlayer_huds_all'] = False


if __name__=='__main__':
	huds = qHuds()
	huds.create()
	huds.remove()