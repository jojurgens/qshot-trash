IMAGEFORMAT = 'jpeg'
TEMPSHIT = False
IMFORMAT = (32, 'png')
IMFORMAT = (8,'jpg')

import os, sys, time
import socket

if 'maya' in sys.executable:
	import pymel.all as p
	import maya.cmds as m
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p
	import qshot.programs.maya._fake_pymel.maya.cmds as m

from qshot.lib.qpath import Path

import qshot
import apps.maya.scene.sceneState as sceneState
import apps.maya.scene.reference as reference
import qshot.programs.maya.hud as qhud
import qshot.programs.maya.commands as commands
import qshot.projectpaths as prp
from apps.maya.model.commands import setSmoothing

PUBLISH = False
NUM_FRAMES = 0

#import qshot.programs.loggers as loggers
import qshot.loggers as loggers
reload(loggers)
_LOGNAME = loggers.get_logname(__file__)
LOG = loggers.register_logger(_LOGNAME).debug



def blastSetup(panel=None,
               imageFormat=IMAGEFORMAT,
               hud=True,
               quality='base',
               smoothing=True,
               textures=False,
               light='default',
               loadReferences=True,
               **swallow): # blastSetup()
	'''Prepare scene for blasting - hide stuff, set layer visibility, smoothing, etc'''
	LOG('')
	p.select(cl=True)
	panel = panel or getBlastPanel()

	# save scene state (visibility settings, viewport rendererer etc)
	# we'll apply a lot of changes before blasting, then use the sceneState
	# instance to reset afterwards
	#reload(sceneState)
	state = sceneState.SceneState()
	state.get()

	# set up huds
	if hud:
		reload(qhud)
		qhuds = qhud.qHuds() # reload(qhud)
		qhuds.remove()
		qhuds.create(main_only=False, size='large')

	# set output format
	imageFormat = {'png': 32, 'jpeg': 8}[imageFormat]
	p.SCENE.defaultRenderGlobals.imageFormat.set(imageFormat)

	# set blast res
	p.SCENE.defaultResolution.width.set(1332) # make config
	p.SCENE.defaultResolution.height.set(720)

	# set shading
	p.modelEditor(panel, e=1,
	              displayAppearance='smoothShaded',
	              displayTextures=textures,
	              displayLights='default')

	# set OpenGl quality
	p.setFocus(panel)
	p.mel.setRendererInModelPanel(quality, panel)

	if quality == 'viewport20':
		p.mel.ActivateViewport20() # sources everything needed, so Maya doesnt crash

		# enable ambient occlusion
		p.setAttr("hardwareRenderingGlobals.ssaoEnable", 1)

		# anti alias
		p.setAttr("hardwareRenderingGlobals.lineAAEnable", 1)
		p.setAttr("hardwareRenderingGlobals.multiSampleEnable", 1)

		# gamma correction (little bit lighter)
		p.setAttr("hardwareRenderingGlobals.gammaCorrectionEnable", 1)
		p.setAttr("hardwareRenderingGlobals.gammaValue", 1.2)
	else:
		p.mel.setRendererInModelPanel(quality, panel)


##	else:
##		p.mel.setRendererInModelPanel('ogsRenderer', panel)

	# only poly and nurb visible in view
	if not p.mel.exists('updatePlayblastMenus'):
		p.mel.source('createModelPanelMenu')

##	p.mel.eval('''
##		optionVar -intValue playblastOverrideViewport true; updatePlayblastMenus("playblastOverrideViewport","overrideViewportItemPB");
##		showAllPlayblastObjects 0;
##		optionVar -intValue playblastShowNURBSSurfaces true; updatePlayblastMenus("playblastShowNURBSSurfaces", "showNurbsSurfacesItemPB");
##		optionVar -intValue playblastShowPolyMeshes true; updatePlayblastMenus("playblastShowPolyMeshes", "showPolymeshesItemPB");''')


	state.hideDisplayTypes()
	sceneState.setLayersHigh()
	sceneState.turnOffCameraDisplay()

	if loadReferences:
		reference.loadAllReferences(filePrompt=False)

##	pelleRenderPrep()
##	if smoothing:
##		setSmoothing(3, True)

	p.mel.eval('doSwitchPanes(1, {"single", "%s"})' % panel)


def blastRestore(unloadReferences=True):
	LOG('')
	p.progressWindow(ep=True)

	if p.window('PlayblastDiedWarning',q=1, ex=1):
		p.deleteUI('PlayblastDiedWarning')

	p.window('MayaWindow', e=1, t='Autodesk Maya x64: '+p.sceneName())
	#setSmoothing(1, True)
##	pelleRenderRestore()
	huds = qhud.qHuds()
	huds.remove()

	state = sceneState.SceneState()
	state.restore(references=unloadReferences)

	p.mel.eval('doSwitchPanes(1, { "@goBack", "" })')


def getBlastPanel(silent=False):
	panel = p.getPanel(wf=1)
	if 'modelPanel' not in panel:
		panels = [panel for panel in p.mel.getVisiblePanels() if 'modelPanel' in panel]
		if not panels:
			if silent:
				return
			message = 'Could not find a 3d view to use for blasting. Make sure one is visible'
			p.confirmDialog(t='Error', m=message)
			raise Exception(message)
		panel = panels[0]
	return panel



class PlayBlast(object):
	__debug = loggers.register_logger(_LOGNAME+'.PlayBlast').debug
	__critical = loggers.register_logger(_LOGNAME+'.PlayBlast').critical
	def __init__(self,
	             shots=None,
	             seqname='',
	             smoothing=True,
	             textures=True,
	             light=False,
	             quality='base',
	             hud=True,
	             loadReferences=True,
	             unloadReferences=True,
	             selectedOnly=False,
	             step = None,
	             test=False,
	             rvPlay=False,
	             rvPlayAfter=False,
	             updateQshot=True,
	             updateThumbnails=True,
	             **swallow):
		self.__critical('')
		self.blasts = []
		self.TEST = test
		self.step = step
		#self.currentScene = Path(p.sceneName())
		if 'rulletrappen' in p.sceneName():
			self.projectname = 'rulletrappen'
		elif 'knutsen' in p.sceneName():
			self.projectname = 'knutsen'
		else:
			raise Exception('Unknown project')

		self.seqname = seqname or str(Path(p.sceneName()).stem.split('_')[0])

		from random import randint
		self.rvpush_tag = str(randint(1000, 9999))
		#self.rvPlay = rvPlay
		#self.rvPlayAfter = rvPlayAfter

		#SEQNAME = shots[0]['shotName'].split('_')[0]

		self.ppaths = prp.ProjectPaths(self.projectname, self.seqname,
		                               projectdir='N:/'+self.projectname)

		# get shots from sequencer or use passed
		if not shots:
			raise ValueError('No shots specified')
		self.shots = shots

		self.blasts = []

		# sanity check
		if not loadReferences:
			unloadReferences = False

		self.config = {
		    'smoothing':        smoothing,
		    'textures':         textures,
		    'light':            light,
		    'hud':              hud,
		    'quality':          quality,
		    'loadReferences':   loadReferences,
		    'unloadReferences': unloadReferences,
		    'rvPlay':           rvPlay,
		    'rvPlayAfter':      rvPlayAfter,
		    'updateQshot':     updateQshot,
		    'updateThumbnails':         updateThumbnails,
		}

		# temp hack
		shots = p.sequenceManager(listShots=True)
		for s in shots:# s = shots[0]; s.select()
			if not 'version' in [a.split('.')[-1] for a in s.listAttr()]:
				s.addAttr('version', at='long', k=True, dv=1)



	def get_shot_output_path(self, shot):
		shotname = shot['shotName']
		step = self.step
		version = 'v%03d' % shot.get('version',1)
		filepath = self.ppaths.get('output_anim', shotname=shotname) #"N:/pelle2/edit/footage/%(seqname)s/shots/block/%(shotname)s" % locals() # todo: use projectpaths
		filepath = filepath.replace('_anim', '_'+step)
		filepath += '/{version}/{shotname}_{step}_{version}'.format(**locals())
		return version, filepath

	def run(self, blast=True, rvio=True, mov=True, jpg=True, applyRenderSetup=True):
		self.__critical('')
		if PUBLISH:
			self.publish = publish.MayaPublish()
			if self.publish.reject:
				print 'Playblast cancelled'
				return
		self.panel = getBlastPanel()
		self.runConfig = {
		    'blast':blast, 'rvio':rvio, 'mov':mov, 'jpg':jpg}

		if applyRenderSetup:
			blastSetup(self.panel, **self.config)

		TM = time.time()

		progress = p.progressWindow(
						title="Playblasting",
						minValue = 0,
						maxValue = 66,
         				progress = 0,
         				status = "Playblasting                                  \n                                 ",
         				isInterruptable = True)
		p.mel.evalDeferred('progressWindow -ep')

		for i, shot in enumerate(self.shots):
			seqname = self.seqname # seqname = 'q018.0'

			version, filepath = self.get_shot_output_path(shot)
			camera = shot['currentCamera']

			start = shot['startFrame']
			end = shot['endFrame']

			if self.TEST: # test hack: only blast couple of frames
				#start = (end - ((end-start + 1)/2))
				end = start + 1

			shotname = shot['shotName']
			p.mel.trace('''
---------------------------------------------------------------------------------------------
	seqname:  {seqname}
	shotname: {shotname}
	step:     anim
	version:  {version}
	filepath: {filepath}
	camera:   {camera}
	start:    {start}
	end:      {end}'''.format(**locals()))


			p.progressWindow(progress, e=1, progress=i+1,
			                 status='Playblasting %i of %i:\n%s' % (i+1, len(self.shots), shotname))
			if p.progressWindow(progress, q=1, isCancelled=True):
				return self.onCancel(True)

			tits = 'Blast %s of %s: %s' % (i+1, len(self.shots), shotname)
			p.window('MayaWindow', e=1, t=tits)
			p.currentTime(p.currentTime(q=1))

			if blast:
				blasted = self.doBlast(seqname, shotname, camera, start, end, filepath)
				if not blasted:
					return self.onCancel(True)

				self.blasts.append(blasted)

			#self.rvPlay = False
			if self.config['rvPlay']:
				rvpush(self.rvpush_tag, i, blasted, start, end)

		p.mel.trace('blast done - call blastRestore')
		blastRestore(unloadReferences=False)#$self.config['unloadReferences'])
		p.mel.trace('blastRestore done')

		import qshot.lib.helpers as h
		tmm = time.time()-TM
		message = 'Finished blasting %s shots in %s' % (len(self.blasts), h.sec2str(tmm))
		p.confirmDialog(t='Playblast done', m=message)
		print message
		p.mel.trace(message)
		return self


	def onCancel(self, shitfuckerReturnedNada=False):
		self.__debug('')

		# Blast may have been been cancelled by user, but may also have been
		# cancelled by accident. Ask if user wants to resubmit remaining shots
		# (including current, cancelled one).
		num_blasted_so_far = len(self.blasts)
		remaining_shots = self.shots[num_blasted_so_far:]

		if num_blasted_so_far == 0:
			message_1 = 'before any shots were finished'
			message_2 = 'all %s shots' % len(self.shots)
		else:
			message_1 = 'after blasting %s of %s shots'  % (num_blasted_so_far, len(self.shots))
			message_2 = 'the remaining %s shots' % len(remaining_shots)

		message = ('Playblasting was cancelled %s.\n'
		           'If this happened by accident, you can restart blasting of %s.')\
		           % (message_1, message_2)
		print message

		if p.window('PlayblastDiedWarning',q=1, ex=1):
			p.deleteUI('PlayblastDiedWarning')

		godamn = p.window('PlayblastDiedWarning', t='Playblast cancelled', titleBar=False)
		p.window(godamn, e=1, wh=(400,130))
		p.columnLayout(columnOffset=('left', 10))
		p.separator(st='none', h=10)
		p.text(l=message)
		p.separator(st='none', h=10)
		p.button(l='Restart Blast',  w=370,
		         c = lambda x, w=godamn, rs=remaining_shots: self._restartBlast(rs, w))
		p.separator(st='none', h=10)
		p.button(l='Cancel',         w=370,
		         c = lambda x, w=godamn: self._cancelBlast(w))
		p.showWindow()

		return self


	def _restartBlast(self, remaining_shots, window):
		self.__debug('')
		p.deleteUI(window)
		self.reblast = self.__class__(shots=remaining_shots, **self.config)
		self.initialBlast = self
		self.reblast.run(applyRenderSetup=False, **self.runConfig)

	def _cancelBlast(self, window):
		self.__debug('')
		p.deleteUI(window)
		blastRestore()

	def getBlastCommand(self, start, end, output, imgformat):
		self.__debug('')
		padding = [4,5][self.projectname!='rulletrappen']
		return ('''
		playblast
		    -format iff
			-startTime %(start)s
			-endTime %(end)s
			-useTraxSounds
			-sequenceTime 0
			-forceOverwrite
		    -filename "%(output)s"
		    -clearCache 1
		    -showOrnaments 1
			-percent 100
			-wh 1280 720
			-offScreen
			-viewer 0
			-fp %(padding)s
		    -quality 100
		    -compression "%(imgformat)s";
		''' % locals())


	def doBlast(self, seqname, shotname, camera, start, end, filepath):
		print "PlayBlast.doBlast('%(seqname)s', '%(shotname)s', %(start)s, %(end)s)" % locals()
		tm = time.time()
		filepath.parent.mkdir()

		cmd = self.getBlastCommand(start, end, filepath.str, IMFORMAT[1])

		#if test:
		#	prinxt cmd
		#else:
		p.mel.eval('lookThroughModelPanel %s %s' % (camera, self.panel))
		p.setFocus(self.panel)
		BLAST = p.mel.eval(cmd)

		print '// result:', BLAST
		message = "Blasted '%s' to '%s' in %s seconds" % (shotname, filepath, round(time.time()-tm))
		print message
		p.mel.trace(message)

		self.updateQshot(shotname)
		return BLAST


	def updateQshot(self, shotname):
		return
		if self.config['updateQshot']:
			import qshot.entities.version.scan_folders3 as scan_folders3
			import qshot.lib.error_handling as error_handling
			if 'jj' in __file__:
				reload(scan_folders3)
				scan_folders3.scan_shot('knutsen', self.step, shotname,
					                    create_thumbnails=self.config['updateThumbnails'])
			else:
				try:
					reload(scan_folders3)
					scan_folders3.scan_shot('knutsen', self.step, shotname,
						                    create_thumbnails=self.config['updateThumbnails'])
				except Exception as err:
					error_handling.ERROR(err, 'warn', mail=False)



def rvpush(tag, i, filepath, start, end):
	LOG('')
	import subprocess

	rvpush = r"C:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe"
	cmd = r'%(rvpush)s -tag %(tag)s %(set/merge)s [ %(path)s -in %(start)i -out %(end)i "N:\pelle2\edit\sequences\q001.0\audio\q001_0.wav" ]' \
        % {
            'rvpush': r"C:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe",
            'set/merge': i==0 and 'set' or 'merge',
            'tag': tag,
            'path': filepath,
            'start': start,
            'end': end
        }

	print '*'*80
	subprocess.Popen(cmd, creationflags=0x08000000)
	print cmd
	print '*'*80

if __name__=='__main__':
	PlayBlast(**{'hud': True,
	             'light': False,
	             'loadReferences': True,
	             'quality': 'ogsRenderer',
	             'rvPlay': False,
	             'rvPlayAfter': False,
	             'selectedOnly': False,
	             'shots': [{'a':1},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s001_0:cameraShape->q003_0_s001_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 0.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s001_0:camera'),
	                        u'customAnim': 0.0,
	                        u'endFrame': 1116.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 115.0,
	                        u'sequenceStartFrame': 0.0,
	                        u'shotName': u'q003.0_s001.0',
	                        'shotNode': nt.Shot(u'q003_0_s001_0:q003_0_s001_0'),
	                        u'startFrame': 1001.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s002_0:cameraShape->q003_0_s002_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 116.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s002_0:camera'),
	                        u'customAnim': 0.0,
	                        u'endFrame': 1379.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 194.0,
	                        u'sequenceStartFrame': 116.0,
	                        u'shotName': u'q003.0_s002.0',
	                        'shotNode': nt.Shot(u'q003_0_s002_0:q003_0_s002_0'),
	                        u'startFrame': 1301.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s003_0:cameraShape->q003_0_s003_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 195.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s003_0:camera'),
	                        u'customAnim': 1.0,
	                        u'endFrame': 1590.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 284.0,
	                        u'sequenceStartFrame': 195.0,
	                        u'shotName': u'q003.0_s003.0',
	                        'shotNode': nt.Shot(u'q003_0_s003_0:q003_0_s003_0'),
	                        u'startFrame': 1501.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s004_0:cameraShape->q003_0_s004_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 285.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s004_0:camera'),
	                        u'customAnim': 0.0,
	                        u'endFrame': 1812.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 396.0,
	                        u'sequenceStartFrame': 285.0,
	                        u'shotName': u'q003.0_s004.0',
	                        'shotNode': nt.Shot(u'q003_0_s004_0:q003_0_s004_0'),
	                        u'startFrame': 1701.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s005_0:cameraShape->q003_0_s005_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 397.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s005_0:camera'),
	                        u'customAnim': 0.0,
	                        u'endFrame': 2119.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 515.0,
	                        u'sequenceStartFrame': 397.0,
	                        u'shotName': u'q003.0_s005.0',
	                        'shotNode': nt.Shot(u'q003_0_s005_0:q003_0_s005_0'),
	                        u'startFrame': 2001.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024},
	                       {u'audio': None,
	                        u'binMembership': None,
	                        u'cameras': [],
	                        u'clip': nt.Transform(u'q003_0_s006_0:cameraShape->q003_0_s006_0:imagePlane1'),
	                        u'clipDuration': 0.0,
	                        u'clipPostHold': 0.0,
	                        u'clipPreHold': 0.0,
	                        u'clipScale': 1.0,
	                        u'clipValid': False,
	                        u'clipZeroOffset': 516.0,
	                        u'currentCamera': nt.Transform(u'q003_0_s006_0:camera'),
	                        u'customAnim': 0.0,
	                        u'endFrame': 2559.0,
	                        u'favorite': False,
	                        u'flags': 0,
	                        u'hResolution': 778,
	                        u'hasIncomingStt': False,
	                        u'hasOutgoingStt': False,
	                        u'members': None,
	                        u'message': nt.Sequencer(u'q003_0_s001_0:sequencer1'),
	                        u'postHold': 0.0,
	                        u'preHold': 0.0,
	                        u'scale': 1.0,
	                        u'sequenceEndFrame': 774.0,
	                        u'sequenceStartFrame': 516.0,
	                        u'shotName': u'q003.0_s006.0',
	                        'shotNode': nt.Shot(u'q003_0_s006_0:q003_0_s006_0'),
	                        u'startFrame': 2301.0,
	                        u'track': 1,
	                        u'trackState': 0,
	                        u'transitionInLength': 0.0,
	                        u'transitionInType': 0,
	                        u'transitionOutLength': 0.0,
	                        u'transitionOutType': 0,
	                        u'wResolution': 1024}],
	             'smoothing': True,
	             'test': False,
	             'textures': False,
	             'unloadReferences': True})