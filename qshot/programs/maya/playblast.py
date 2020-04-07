""" TODO 2015-08-13:

Should warn if wrong shotname
Warn if shot doesnt exist in Qshot

"""
__all__ = ['PlayBlast', 'blastRestore', 'blastSetup', 'getBlastPanel',
           'remove_redundant_frames', 'rvpush']

IMAGEFORMAT = 'jpeg'
TEMPSHIT = False
IMFORMAT = (32, 'png')
IMFORMAT = (8,'jpg')
_DRY_RUN = False

import os, sys, time
import socket
from random import randint
def ppformat(x):
	from pprint import pformat
	print pformat(x)

if 'maya' in sys.executable.lower():
	import pymel.all as p
	import maya.cmds as m
	import qshot.programs.maya.scene.sceneState as sceneState
##	import apps.maya.scene.reference as reference
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p
	import qshot.programs.maya._fake_pymel.maya.cmds as m

from qshot.lib.qpath import Path


import qscripts
import qshot
import qshot.config as CONFIG
import qshot.programs.maya.hud as qhud
import qshot.programs.maya.commands as commands
try:
	import qshot.programs.maya.playblast_qube as playblast_qube # This is TOTALLY deprecated!
except:
	print 'ERROR: import qshot.programs.maya.playblast_qube'
import qshot.projectpaths.projectpaths as prp
import qshot.projectpaths.resolve_path as resolve_path
import qshot.sql.helpers as sqh

reload(qhud)
reload(commands)
reload(prp)
reload(resolve_path)

PUBLISH = False
NUM_FRAMES = 0

import qshot.loggers2 as loggers
_LOGNAME = loggers.getLogName(__file__)
LOG = loggers.getLogger(_LOGNAME)


class PlayBlast(object):
	__log = LOG

	def __init__(self,
	             shots = None,
	             seqname = '',
	             smoothing = True,
	             textures = True,
	             lights = False,
	             wireframe = False,
	             quality = 'base',
	             hud = True,
	             loadReferences = True,
	             unloadReferences = True,
	             selectedOnly = False,
	             step  =  None,
	             test = False,
	             movie = False,
	             rvPlay = False,
	             rvPlayAfter = False,
				 updateQshot = True,
				 qshotStandalone = True,
	             updateThumbnails = True,
	             head = 0,
	             tail = 0,
	             **swallow):
		self.__log.info('INIT PLAYBLAST CLASS')

		if not qshot.DEBUGMODE:
			sqh.replace_sessions(caller=__name__+'.PlayBlast') # Reconnect before showing playblast gui

		self.rvpush_tag = str(randint(1000, 9999))
		self.blasts = []
		self.TEST = test
		self.step = step

		self.projectname = os.getenv('PROJECTNAME',os.getenv('PROJECT_CODE'))
		projectdir = os.getenv('PROJECTDIR', '')
		if not self.projectname or not projectdir:
			p.confirmDialog(t='Ehhh...',
			                m=('Not sure which project this is. Please restart'
			                   ' Maya with the correct project settings'))
			return
		sceneNameLower = p.sceneName().lower().replace('\\','')
		resolved_projectname = resolve_path.project(sceneNameLower)

		if resolved_projectname != self.projectname:
			from  qshot.qt import QtGui, getWindowParent
			msg =  ("It looks like Maya isn't set to the project that this file"
			        " belongs to.\n\n'"
			        "The files will be saved in the project '%s'."
			        "\nIPlease restart Maya with the correct project settings."
			        "\nDo you want to continue playblasting?") % self.projectname
			reply = QtGui.QMessageBox.question(getWindowParent(), 'Project Name?',
			                                   msg, QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			                                   QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		self.seqname = seqname or str(Path(p.sceneName()).stem.split('_')[0])


		self.ppaths = prp.ProjectPaths(self.projectname, self.seqname,
		                               projectdir=projectdir)

		# get shots from sequencer or use passed
		if not shots:
			raise ValueError('No shots specified')

		self.shots = shots
		self.blasts = []
		self.config = {
		    'seqname':          seqname,
		    'step':             self.step,

		    'projectname':      self.projectname,
		    'smoothing':        smoothing,
		    'wireframe':        wireframe,
		    'textures':         textures,
		    'lights':           lights,
		    'hud':              hud,
		    'quality':          quality,
		    'loadReferences':   loadReferences or False,
		    'unloadReferences': unloadReferences,
		    'movie':            movie,
		    'rvPlay':           rvPlay,
		    'rvPlayAfter':      rvPlayAfter,
		    'updateQshot':      updateQshot,
			'qshotStandalone':  qshotStandalone,
		    'updateThumbnails': updateThumbnails,
		    'resolution':       [(1280,720),(1332,720)][self.projectname=='knutsen'],
		    'head':             head or 0,
		    'tail':             tail or 0,
		}

		# compatibility hack - set version number on each shot node if it hasn't been set
		shots = p.sequenceManager(listShots=True)
		for s in shots:# s = shots[0]; s.select()
			if not 'version' in [a.split('.')[-1] for a in s.listAttr()]:
				s.addAttr('version', at='long', k=True, dv=1)


	def get_shot_output_path(self, shot):
		shotName = shot['shotName']
		step = self.step
		# The version number to blast to is stored on the shot node
		version = 'v%03d' % shot.get('version', 1)

		filepath = self.ppaths.get('output_anim', shotname=shotName) #"N:/pelle2/edit/footage/%(seqname)s/shots/block/%(shotName)s" % locals() # todo: use projectpaths
		filepath = filepath.replace('_anim', '_'+step)
		filepath += '/{version}/{shotName}_{step}_{version}'.format(**locals())
		self.__log.debug('%s > %s' % (shot, filepath))

		# testing new system
		##import qshot.projectpaths.shotpath as sp
		##shotpaths = sp.ShotPath(self.projectname, self.seqname, shotName)
		##filepath2 = shotpaths.imgpath(self.step,
		##                              force_outputdir = True,
		##                              version = shot.get('version', 1))
		##filepath2 = Path(filepath2.split('.%0')[0])
		return version, filepath


	def run(self, blast=True, rvio=True, mov=True, jpg=True, applyRenderSetup=True):
		self.__log.info('Playblast.run()')
		currentSelection = m.ls(sl=1) # restore selection after blasting
		currentTimeRange = (p.playbackOptions(q=True, ast=True), p.playbackOptions(q=True, aet=True),
				            p.playbackOptions(q=True, min=True), p.playbackOptions(q=True, max=True))

		if PUBLISH:
			self.publish = publish.MayaPublish()
			if self.publish.reject:
				print 'Playblast cancelled'
				return
		self.panel = getBlastPanel()
		self.runConfig = {
            'blast':blast, 'rvio':rvio, 'mov':mov, 'jpg':jpg} # this is used if resubmitting blast - I think

		if applyRenderSetup:
			blastSetup(self.panel, **self.config)

		TM = time.time()

		progress = p.progressWindow(title="Playblasting",
		                            minValue = 0,
		                            maxValue = len(self.shots),
		                            progress = 0,
		                            status = "Playblasting                                  \n                                 ",
		                            isInterruptable = True)
		p.mel.evalDeferred('progressWindow -ep')

		for i, shot in enumerate(self.shots):
				# blast a single shot. This should be refactored to separate method
			seqname = self.seqname

			version, filepath = self.get_shot_output_path(shot)
			camera = shot['currentCamera']

			start = int(shot['startFrame'])
			end = int(shot['endFrame'])

			if self.TEST: # test hack: only blast couple of frames
##				start = (end - ((end-start + 1)/2))
				end = start

			shotName = shot['shotName']
			p.mel.trace('''
---------------------------------------------------------------------------------------------
	seqname:  {seqname}
	shotName: {shotName}
	step:     anim
	version:  {version}
	filepath: {filepath}
	camera:   {camera}
	start:    {start}
	end:      {end}'''.format(**locals()))

			p.progressWindow(progress, e=1, progress=i+1,
			                 status='Playblasting %i of %i:\n%s' % (i+1, len(self.shots), shotName))
			if p.progressWindow(progress, q=1, isCancelled=True):
				return self._onCancel(True, currentSelection, currentTimeRange)

			tits = 'Blast %s of %s: %s' % (i+1, len(self.shots), shotName)
			p.window('MayaWindow', e=1, t=tits)
			p.currentTime(p.currentTime(q=1))

			if blast:
				blasted = self.doBlast(seqname, shotName, camera, start, end,
				                       filepath.replace('\\','/'))
				if not blasted:
					return self._onCancel(True, currentSelection, currentTimeRange)

				self.blasts.append(blasted)

			# ------------------------------------------------------------------
			# rv stuff
			# temp hack: use correct number of hashes
			blasted = blasted.replace('#####', '%05d').replace('####', '%05d')\
			    .replace('###', '%05d').replace('##', '%05d').replace('#', '%05d')

			if self.config['rvPlay']:
# rvpush merge w audio no good
##				audio, audioOffset = None, None
##				audioNodes = p.sequenceManager(listSequencerAudio=True)
##				if audioNodes:
##					audio = audioNodes[0].filename.get()
##					audioOffset = shot['sequenceStartFrame'] - self.config['head']

				rvpush(self.rvpush_tag, i, blasted, start, end)#, audio, audioOffset)

##			if self.config['movie']:
##				self.submitQube(self.projectname, shot, seqname, shotName,
##					            start, end, self.step, version, blasted)

			if self.config['updateQshot']:
				self.updateQshot(self.projectname, shotName)

		p.mel.trace('blast done - call blastRestore')
		blastRestore(unloadReferences=False)
		p.mel.trace('blastRestore done')

		import qshot.lib.helpers as h
		tmm = time.time()-TM
		message = 'Finished blasting %s shots in %s' % (len(self.blasts), h.sec2str(tmm))
		p.confirmDialog(t='Playblast done', m=message)
		print message
		p.mel.trace(message)

		self._restoreAfterBlast(currentSelection, currentTimeRange)
		return self


	def doBlast(self, seqname, shotName, camera, start, end, filepath):
		msg = ("PlayBlast.doBlast('{seqname}', '{shotName}', '{camera}', "
		       "{start}, {end}, '{filepath}')").format(**locals())
		self.__log.info(("PlayBlast.doBlast > {shotName} {camera} {start}-{end}").format(**locals()))
		print msg
		tm = time.time()
		filepath.parent.mkdir()

		real_start, real_end = start, end
		start -= self.config['head']
		end += self.config['tail']

		"""try:
			remove_redundant_frames(filepath, start, real_end, end, real_start)
		except Exception as err:
			qscripts.REPORTER.report_exception()
			print 'ERROR 309i30 remove_redundant_frames: %s' % repr(err)
			self.__log.error('309i30 '+ repr(err))"""

		cmd = self.getBlastCommand(start, end, filepath.str, IMFORMAT[1])

		p.mel.eval('lookThroughModelPanel %s %s' % (camera, self.panel))
		try:
			p.mel.eval('isolateSelect -state 0 '+self.panel)
		except Exception as err:
			qscripts.REPORTER.report_exception()
			print 'isolate select error:', repr(err)
		p.setFocus(self.panel)

		# DO THE BLAST
		p.playbackOptions(ast=start, aet=end, min=start, max=end)
		if _DRY_RUN:
			BLAST = 'blasted'
		else:
			BLAST = p.mel.eval(cmd)

		print '// result:', BLAST
		message = "Blasted '%s' to '%s' in %s seconds" % (shotName, filepath, round(time.time()-tm))
		print message
		p.mel.trace(message)
		self.__log.debug(message)
		return BLAST


	def getBlastCommand(self, start, end, output, imgformat):
		self.__log.debug('start=%s, end=%s, output=%s, imgformat=%s' % (start, end, output, imgformat))
		padding = [4,5][self.projectname!='rulletrappen']
		#x, y = 1280, 720
		# -wh %(x)s %(y)s
		"""
		playblast  -format image
		           -filename "q016"
					-sequenceTime 0
					-clearCache 1
					-viewer 1
					-showOrnaments 1
					-fp 4 -percent 50 -compression "jpg"
					-quality 70 -widthHeight 1440 778;
		"""
		resolution = '%i %i' % (p.SCENE.defaultResolution.width.get(),
		                        p.SCENE.defaultResolution.height.get())
		command =  ('''
		playblast
		    -format image
		    -filename "%(output)s"
			-sequenceTime 0
		    -clearCache 1
			-viewer 0
			-startTime %(start)s
			-endTime %(end)s
			-useTraxSounds
			-forceOverwrite
		    -showOrnaments 1
			-percent 100
			-offScreen
			-fp %(padding)s
		    -quality 100
		    -widthHeight %(resolution)s
		    -compression "%(imgformat)s";
		''' % locals())
		return command

	def updateQshot(self, projectname, shotName):
		if self.config['qshotStandalone']:
			return self.updateQshotStandalone(projectname, shotName)

		self.__log.debug("PlayBlast.updateQshot('%s')" % shotName)
		print ("PlayBlast.updateQshot('%s')") % shotName

		print '-'*80
		print 'UPDATE QSHOT VERSION'

		if not qshot.DEBUGMODE:
			import qshot.sql.helpers as sqh
			sqh.replace_sessions(caller='PLAYBLAST REPLACE SESSIONS', print_=True) # Reconnect before updating Qshot while playblasting

		if qshot.USERNAME == 'jo':
			import qshot.entities.version.scan_folders4 as scan_folders4
			scan_folders4.scan_shot(projectname, shotName, self.step,
		                            refresh_thumbnail=self.config['updateThumbnails'])
		else:
			try:
				import qshot.entities.version.scan_folders4 as scan_folders4
				scan_folders4.scan_shot(projectname, shotName, self.step,
					                    refresh_thumbnail=self.config['updateThumbnails'])
			except:
				print 'UPDATE QSHOT FAILED'
				print repr(err)
		print 'UPDATE QSHOT DONE'
		print '-'*80

	def updateQshotStandalone(self, projectname, shotName):
		import qshot.entities.version.scan_folders_command_4 as pyscript
		pyscript = pyscript.__file__.replace('.pyc', '.py')
		#pyscript = r"C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\entities\version\scan_folders_command_4.py"
		cmd = 'python {pyscript} {projectname} {step} {shotName}'.format(step=self.step, **locals())
		##os.system('start '+cmd)
		##print(cmd)
		##bat = Path().tempfile(prefix='playblast_%s', suffix='.bat').write(cmd)
		##print('WHAT THE FUCK: %s' % bat)
		print('Run standalone: %s' % cmd)
		##print('WHAT THE FUCK3: %s' % 'fuck')
		##os.system('start '+bat)
		import subprocess
		SHELL = True
		##print("EXECUTE FUCKING SHIT BAT", SHELL, bat)
		tm = time.time()
		process = subprocess.Popen(cmd,
								   shell=SHELL,
								   stdin=subprocess.PIPE,
								   stdout=subprocess.PIPE,
								   stderr=subprocess.STDOUT,
								   creationflags=0x08000000)
		##stdout, stderr = process.communicate()
		##print stderr
		##print('thumbnail done in %s sec' % (time.time()-tm))
		####print stdout
		##print stderr
		##stdout, stderr

	@qshot.catch_errors
	def submitQube(self, projectname, shot, seqname, shotName, start, end, step, version, blasted):
		# This wasnt supposeed to be called, and it fails in any case
		return
		print ("PlayBlast.submitQube('{projectname}', SHOT, '{seqname}', '{shotName}', "
		       "{start}, {end}, '{step}', '{version}', '{blasted}')").format(**locals())

		version_name = '{shotName}_{step}_{version}'.format(**locals())
		reload(playblast_qube)

		# 2014-06-24 audio refactor
		audio, audioOffset = None, None
		audioNodes = p.sequenceManager(listSequencerAudio=True)
		if audioNodes:
			audio = audioNodes[0].filename.get()
			audioOffset = shot['sequenceStartFrame']

		print '-'*80
		print 'SUBMIT MOVIE'
		args = dict(
		    jobname     = projectname + ': playblast ' + version_name,
		    source      = blasted,
		    output_dir  = (drives.feature+'%s/editorial/sequences/%s/shots/%s'
		                   % (projectname, seqname, step)),
		    output_name = version_name + '.mov',
		    cut_in      = start,
		    cut_out     = end,
		    audio       = audio,
		    audio_offset= audioOffset)
		playblast_qube.submit_rvio(**args)
		print 'SUBMIT MOVIE DONE'
		print '-'*80


	def _onCancel(self, deprecatedArg=False, selection=None, timeRange=None):
		"""
		Blast may have been been cancelled by user, but may also have been
		cancelled by accident. Ask if user wants to resubmit remaining shots
		(including current, cancelled one).
		"""
		self.__log.info('')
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

		self._restoreAfterBlast(selection, timeRange)
		return self

	def _restoreAfterBlast(self, selection, timeRange):
		try:
			# Restore selection and timeRange from before blasting
			if selection:
				m.select(selection)
			if timeRange:
				p.playbackOptions(ast=timeRange[0], aet=timeRange[1],
					              min=timeRange[2], max=timeRange[3])
		except:
			qscripts.REPORTER.report_exception()


	def _restartBlast(self, remaining_shots, window):
		self.__log.info('')
		p.deleteUI(window)
		config = self.config.copy()
		del(config['resolution'])
		self.reblast = self.__class__(shots=remaining_shots, **self.config)
		self.initialBlast = self
		self.reblast.run(applyRenderSetup=False, **self.runConfig)

	def _cancelBlast(self, window):
		self.__log.info('')
		p.deleteUI(window)
		blastRestore()

# temp hack - yhis hould be hooked up with db and probably be set somewhere else - DBCONFIG
RESOLUTIONS = {'knerten4': (1980,1080),
               'elias':(1440,778),
               'default': (1440,778),}

def blastSetup(panel=None,
               imageFormat=IMAGEFORMAT,
               hud=True,
               quality='base',
               smoothing=True,
               wireframe=False,
               textures=False,
               lights=False,
               loadReferences=True,
               resolution = None, projectname='',
               **swallow):
	'''Prepare scene for blasting

	 * Set huds
	 * output format (jpeg or png)
	 * blast resolution
	 * shading (smoothShading, textures)
	 * OpenGL quality
	 * Only polys and nurbs visible in view
	 * sceneState.hideDisplayTypes()
	 * sceneState.setLayersHigh()
	 * sceneState.turnOffCameraDisplay()
	 * reference.loadAllReferences(filePrompt=False)
	 modelEditor -edit -wireframeOnShaded $val $editor;
	 '''
	LOG.debug('')
	p.select(cl=True)
	panel = panel or getBlastPanel()

	# save scene state (visibility settings, viewport rendererer etc)
	# we'll apply a lot of changes before blasting, then use the sceneState
	# instance to reset afterwards
	state = sceneState.SceneState()
	state.get()

	# set up huds
	if hud:
		qhuds = qhud.qHuds()
		qhuds.refresh()
		qhuds.remove(restoreDefaults=False)
		qhuds.create(main_only=False, size='large')

	# set output format
	imageFormat = {'png': 32, 'jpeg': 8}[imageFormat]
	p.SCENE.defaultRenderGlobals.imageFormat.set(imageFormat)

##	resolution = RESOLUTIONS.get(projectname)#, RESOLUTIONS['DEFAULT'])
##	if 'elias' in p.sceneName().lower(): resolution =
##	resolution = resolution or (1332, 720) # make config
	if projectname in RESOLUTIONS:
		p.SCENE.defaultResolution.width.set(RESOLUTIONS[projectname][0])
		p.SCENE.defaultResolution.height.set(RESOLUTIONS[projectname][1])

	# set shading
	state.WOS = p.modelEditor(panel, q=1, wireframeOnShaded = True) # deal with this later
	if wireframe:
		p.modelEditor(panel, e=1,
			          displayAppearance = 'wireframe')
	else:
		p.modelEditor(panel, e=1,
			          displayAppearance = 'smoothShaded',
			          displayTextures = textures,
			          displayLights = ['default','all'][lights])
	# set OpenGL quality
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
	elif quality:
		p.mel.setRendererInModelPanel(quality, panel)


	# only polys and nurbs visible in view
	if not p.mel.exists('updatePlayblastMenus'):
		p.mel.source('createModelPanelMenu')

##	p.mel.eval('''
##		optionVar -intValue playblastOverrideViewport true; updatePlayblastMenus("playblastOverrideViewport","overrideViewportItemPB");
##		showAllPlayblastObjects 0;
##		optionVar -intValue playblastShowNURBSSurfaces true; updatePlayblastMenus("playblastShowNURBSSurfaces", "showNurbsSurfacesItemPB");
##		optionVar -intValue playblastShowPolyMeshes true; updatePlayblastMenus("playblastShowPolyMeshes", "showPolymeshesItemPB");''')


	state.hideDisplayTypes()
	sceneState.setLayersHigh()

	# `setFilmFit` is a temporary 2019 hack to avoid problems on Knerten 5 -
	# don't set filmFit & overscan while blasting. Problem is I can't
	# remember why this is done, and don't want to risk breaking anything by
	# disabling it on Sabeltann
	filmFit = 'knerten' not in p.sceneName() and 'reven' not in p.sceneName()
	sceneState.turnOffCameraDisplay(setFilmFit=filmFit)

##	if loadReferences:
##		reference.loadAllReferences(filePrompt=False)

	p.mel.eval('doSwitchPanes(1, {"single", "%s"})' % panel)


def blastRestore(unloadReferences=True):
	LOG.debug('')
	p.progressWindow(ep=True)

	if p.window('PlayblastDiedWarning',q=1, ex=1):
		p.deleteUI('PlayblastDiedWarning')

	p.window('MayaWindow', e=1, t='Autodesk Maya x64: '+p.sceneName())
	huds = qhud.qHuds()
	huds.remove()

	state = sceneState.SceneState()

	filmFit = 'knerten' not in p.sceneName() and 'reven' not in p.sceneName()
	state.restore(references=unloadReferences,
	              cameras=filmFit)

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
	LOG.debug(str(panel))
	return panel


def rvpush(tag, i, filepath, start, end, audioPath=None, audioOffset=None, fps=24):
	LOG.debug('rvpush %s' % tag)
	import subprocess

	rvpush = r"C:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe"

	if audioPath:
		audio = ' "%s" -ao %s ' % (audioPath, audioOffset)
	else:
		audio = ''

# audio fail
##	fps = 24 # haha
##	cmd = r'%(rvpush)s -tag %(tag)s %(set/merge)s [ %(path)s -in %(start)i -out %(end)i %(audio)s -ao %(audioOffset)s ]' \
	cmd = r'%(rvpush)s -tag %(tag)s %(set/merge)s [ %(path)s -in %(start)i -out %(end)i ]' \
        % {
            'rvpush': r"C:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe",
            'set/merge': i==0 and 'set' or 'merge',
            'tag': tag,
            'path': filepath.replace('\\','/'),
            'start': start,
            'end': end,
# audio fail
##	        'audio': audio,
##	        'audioOffset': audioOffset / (fps * -1)
        }

	print '*'*80
	subprocess.Popen(cmd, creationflags=0x08000000)
	print cmd
	print '*'*80




def remove_redundant_frames(filepath, start, real_end, end, real_start):
	"""Remove frames that fall outside the current playblast range"""
	# (this really shouldnt be done down here in this method)
	LOG.debug('remove_redundant_frames')
	files_outside_range = []
	for f in filepath.parent.images():
		splat = f.splitnum()
		try:
			framenum = int(splat[1])
		except Exception as err:
			qscripts.REPORTER.report_exception()
			print 'ERROR', f
			print err
			continue
		if framenum < start:
			print 'Remove frame before in point:', framenum, '- cut in/out:', real_start, real_end, '- w handles:', start,end
			files_outside_range.append(f)
		if framenum > end:
			print 'Remove frame after out point:', framenum, '- cut in/out:', real_start, real_end, '- w handles:', start,end
			files_outside_range.append(f)
	if files_outside_range:
		move_to = filepath.parent / '.trash'
		for f in files_outside_range:
			if Path(move_to, f.name).exists():
				Path(move_to, f.name).remove()
			f.move_to(move_to)
			Path.move_to