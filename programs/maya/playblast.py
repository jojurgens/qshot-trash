TEMPSHIT = False
IMFORMAT = [(32, 'png'), (8,'jpg')][TEMPSHIT]

import os
import time
import socket

import pymel.all as p
import maya.cmds as m

import qscripts_config as qsconfig
from qshot.lib.qpath import Path

import qshot
import apps.maya.scene.sceneState as sceneState
import apps.maya.scene.reference as reference
#reload(sceneState)
#reload(reference)
import qshot.publish.publish3 as pub
reload(publish)
import qshot.programs.maya.hud as qhud
import qshot.programs.maya.commands as qcm
import qshot.programs.maya.commands as qc
import qshot.projectpaths as prp
reload(prp)
from apps.maya.model.commands import setSmoothing
import playblast_qube
reload(playblast_qube)


NUM_FRAMES = 0

#p.setEnv(



def pelleRenderPrep():
	char_roots = p.ls('*:Root', transforms=1)
	for root in char_roots:
		if not p.referenceQuery(root, isNodeReferenced=True):
			p.confirmDialog(t='Error',
			                m=("The node '%s' is not from a reference. "
			                   "You shouldn't have local assets in your scene")%root)
			continue
		if 'pelle/' in p.referenceQuery(root, filename=1):
			root.hiLo.set(1)

		if root.hasAttr('nurbInfluences'):
			root.nurbInfluences.set(0)

	for control in p.ls(['*:facialControls_moveScale', '*:*:facialControls_moveScale']):
		control.v.set(0)

def pelleRenderRestore():
	for control in p.ls(['*:facialControls_moveScale', '*:*:facialControls_moveScale']):
		control.v.set(1)

##self.config = {
##                'smoothing': smoothing,
##                'textures': textures,
##                'light': light,
##                'huds': huds,
##            }

def blastSetup(panel=None, imageFormat='png', hud=True, quality='base',
               smoothing=True, textures=False, light='default',
               loadReferences=True, **swallow): # blastSetup()
	'''Prepare scene for blasting - hide stuff, set layer visibility, smoothing, etc'''
	p.select(cl=True)
	panel = panel or getBlastPanel()

	if hud:
		qhuds = qhud.qHuds() # reload(qhud)
		qhuds.remove()
		qhuds.create(main_only=False, size='large')

	# set output format
	p.SCENE.defaultRenderGlobals.imageFormat.set(IMFORMAT[0])
##	if TEMPSHIT:
##		p.SCENE.defaultRenderGlobals.imageFormat.set(IMFORMAT[0])
##	elif imageFormat=='png' :
##		p.SCENE.defaultRenderGlobals.imageFormat.set(32)
##	else:
##		raise ValueError('Only PNG supported for now')

	# set blast res
	p.SCENE.defaultResolution.width.set(1280)
	p.SCENE.defaultResolution.height.set(720)

	# set shading
	p.modelEditor(panel, e=1,
	              displayAppearance='smoothShaded',
	              displayTextures=textures,
	              displayLights='default')

	# set OpenGl quality
	p.mel.setRendererInModelPanel(quality+'_OpenGL_Renderer', panel)

	# only poly and nurb visible in view
	if not p.mel.exists('updatePlayblastMenus'):
		p.mel.source('createModelPanelMenu')
##	p.modelEditor(panel, e=1, allObjects=False)
##	p.modelEditor(panel, e=1, grid=False)
##	p.modelEditor(panel, e=1, polymeshes=True)

##	p.mel.eval('''
##		optionVar -intValue playblastOverrideViewport true; updatePlayblastMenus("playblastOverrideViewport","overrideViewportItemPB");
##		showAllPlayblastObjects 0;
##		optionVar -intValue playblastShowNURBSSurfaces true; updatePlayblastMenus("playblastShowNURBSSurfaces", "showNurbsSurfacesItemPB");
##		optionVar -intValue playblastShowPolyMeshes true; updatePlayblastMenus("playblastShowPolyMeshes", "showPolymeshesItemPB");''')

	reload(sceneState)
	state = sceneState.SceneState()
	state.get()

	state.hideDisplayTypes()

	sceneState.setLayersHigh()
	if loadReferences:
		reference.loadAllReferences(filePrompt=False)

	sceneState.turnOffCameraDisplay()

	pelleRenderPrep()
	if smoothing:
		setSmoothing(3, True)

	p.mel.eval('doSwitchPanes(1, { "single", "%s"})' % panel)
	#p.mel.eval('panelTearOff scriptedPanel sequenceEditorPanel1')

def blastRestore(unloadReferences=True):
	p.progressWindow(ep=True)

	if p.window('PlayblastDiedWarning',q=1, ex=1):
		p.deleteUI('PlayblastDiedWarning')

	p.window('MayaWindow', e=1, t='Autodesk Maya x64: '+p.sceneName())
	setSmoothing(1, True)
	pelleRenderRestore()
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
	imageformat = 'png'
	def __init__(self, shots=None, smoothing=True, textures=True, light=False,
	             rv_play=False, rv_play_after=False,
	             quality='base', hud=True, loadReferences=True, unloadReferences=True,
	             selectedOnly=False, test=False):
		self.blasts = []
		self.TEST = test
		#self.currentScene = Path(p.sceneName())
		self.projectname = 'pelle2'
		self.seqname = str(Path(p.sceneName()).stem.splitstr('_')[0])

		from random import randint
		self.rvpush_tag = str(randint(1000, 9999))
		self.rv_play = rv_play
		self.rv_play_after = rv_play_after

		self.ppaths = prp.GetImageSequence(self.projectname, self.seqname, step='block')

		# get shots from sequencer or use passed
		if not shots:
			raise ValueError('No shots specified')
		self.shots = shots

		self.blasts = []

		# sanity check
		if not loadReferences:
			unloadReferences = False

		self.config = {
		    'smoothing': smoothing,
		    'textures': textures,
		    'light': light,
		    'hud': hud,
		    'quality': quality,
		    'loadReferences': loadReferences,
		    'unloadReferences': unloadReferences
		}


		# TODO register scene refresh event

	def connect(self): # TODO TODO
		# Dispatcher.connect.(self)
		pass


	def run(self, blast=True, rvio=True, mov=True, jpg=True, applyRenderSetup=True):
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

		#SHOTS = shots or self.shots
		for i, shot in enumerate(self.shots):
			self.ppaths.set(shotname=shot['shotName'])
			seqname = self.seqname # seqname = 'q018.0'

			shotname = shot['shotName']
			filepath = self.ppaths.movie_shot #"N:/pelle2/edit/footage/%(seqname)s/shots/block/%(shotname)s" % locals() # todo: use projectpaths
			camera = shot['currentCamera']

			start = shot['startFrame']
			end = shot['endFrame']

			if self.TEST: # test hack: only blast couple of frames
				#start = (end - ((end-start + 1)/2))
				end = start + 1

			paths = self.getPaths(seqname, shotname)
			imseq_temp = paths['imseq_temp']
			imseq_output = paths['imseq_output']
			mov = paths['mov']

			print ('''
			---------------------------------------------------------------------------------------------
				seqname:  %(seqname)s
				shotname: %(shotname)s
				filepath: %(filepath)s
				camera:   %(camera)s
				start:    %(start)s
				end:      %(end)s
				imseq_temp:   %(imseq_temp)s
				imseq_output: %(imseq_output)s
				mov:      %(mov)s''' % locals()).replace('\t', ' ')


			p.progressWindow(progress, e=1, progress=i+1, status='Playblasting %i of %i:\n%s' % (i+1, len(self.shots), shotname))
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

			if self.rv_play:
				self.rvpush(i, seqname, shotname, imseq_temp, start, end)

			if not TEMPSHIT:
				self.submit_rvio(seqname, shotname, filepath, start, end, mov=rvio, jpg=blast)


		blastRestore(unloadReferences=self.config['unloadReferences'])

		import qshot.lib.helpers as h
		tmm = time.time()-TM
		message = 'Finished blasting %s shots in %s' % (len(self.blasts), h.sec2str(tmm))
		p.confirmDialog(t='Playblast done', m=message)
		print message

		return self

	def rvpush(self, i, seqname, shotname, imseq_temp, start, end):
		import subprocess
		import qscripts_config as qconf
##			rvpush = (qconf.rv_dir % 64) + r'\bin\rvpush.exe'
##			rvpush = r"S:\pipeline\programfiles\rv\rv-win64-x86-3.12.15\bin\rvpush.exe"
##			set_or_merge = i==0 and 'set' or 'merge'
##			tag = self.rvpush_tag
##			imseqpath =
			#if i==0:
		if TEMPSHIT:
			imseq_temp = Path(self.getPaths(seqname, shotname)['imseq_output'].replace('\\','/')[:-6])+'.#.jpeg'
		else:
			imseq_temp = imseq_temp+'.#.png'

		cmd = '%(rvpush)s -tag %(tag)s %(set/merge)s [ %(path)s -in %(start)i -out %(end)i ]' \
	        % {
	            'rvpush': r"S:\pipeline\programfiles\rv\rv-win64-x86-3.12.15\bin\rvpush.exe",
	            'set/merge': i==0 and 'set' or 'merge',
	            'tag': self.rvpush_tag,
	            'path': imseq_temp,
	            'start': start,
	            'end': end
	        }

		print '*'*80
		subprocess.Popen(cmd, creationflags=0x08000000)
		print cmd
		print '*'*80

	def onCancel(self, shitfuckerReturnedNada=False):

		# Blast may have been been cancelled by user, but may also have been
		# cancelled by accident. This happens a quite a lot by accident, so ask if
		# user wants to resubmit remaining shots (including current, cancelled
		# one).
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
		p.deleteUI(window)
		self.reblast = self.__class__(shots=remaining_shots, **self.config)
		self.initialBlast = self
		self.reblast.run(applyRenderSetup=False, **self.runConfig)
		#doBlast(remaining_shots, applyRenderSetup=False)
		#self.__class__(remaining_shots, restarting=True) # dir(self)
		#self.run(blast=True, rvio=rvio, applyRenderSetup=applyRenderSetup)

	def _cancelBlast(self, window):
		p.deleteUI(window)
		blastRestore()

	def getBlastCommand(self, start, end, output, imgformat):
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
			-wh 1680 945
			-offScreen
			-viewer 0
			-fp 4
		    -quality 100
		    -compression "%(imgformat)s";
		''' % locals())


	def doBlast(self, seqname, shotname, camera, start, end, filepath):
		print "PlayBlast.doBlast('%(seqname)s', '%(shotname)s', %(start)s, %(end)s)" % locals()
		tm = time.time()
		if TEMPSHIT:
			output = Path(self.getPaths(seqname, shotname)['imseq_output'].replace('\\','/')[:-6])
		else:
			output = self.getPaths(seqname, shotname)['imseq_temp'].replace('\\','/')
		output.parent.mkdir()


		cmd = self.getBlastCommand(start, end, output, IMFORMAT[1])

		#if test:
		#	print cmd
		#else:
		p.mel.eval('lookThroughModelPanel %s %s' % (camera, self.panel))
		p.setFocus(self.panel)
		BLAST = p.mel.eval(cmd)

		print '// result:', BLAST
		print "Blasted '%s' to '%s' in %s seconds" % (shotname, filepath, round(time.time()-tm))

		return BLAST

	def submit_rvio(self, seqname, shotname, filepath, start, end, mov=True, jpg=True):
		tm = time.time()
		paths = self.getPaths(seqname, shotname)
		paths['mov'].parent.mkdir()

		#name = shotname + ' playblast'
		start, end = map(int, (start, end))

		if self.TEST:
			end = start + 1

		#imageformat = 'exr' # stupid maya uses jpeg, not jpg!
		#print 'START',start, str(start).zfill(4)
		if self.TEST:
			source = paths['imseq_temp'] # too much magic here
		else:
			source = '%s.%s.%s' % (paths['imseq_temp'], str(start).zfill(4), self.imageformat)
		dest = paths['mov']+ '.mov'


		playblast_qube.submit_rvio(shotname, source, dest, paths['imseq_output'], ('%s-%s' % (start, end)), test=self.TEST, mov=mov, jpg=jpg)

		tm_A = (round(time.time()-tm, 4))
		#print "# A: %s seconds" % tm_A

	def getPaths(self, seqname, shotname, step='block'):
		#from datetime import datetime

		hostname = socket.gethostname()
		server_unc = qsconfig.server
		#datetime.now().strftime('%Y-%m-%d_%H.%M')
		#tempshare = Path(r'\\stasjon41\qvisten_pipeline\playblast_temp\pelle2\%s\%(shotname)s_%(step)s'

		# TODO: use projectpaths, not hardcoded paths
##		reload(prp)
##		self.ppaths = prp.GetImageSequence(self.projectname, self.seqname, step='block')
##		self.ppaths.set(shotname=shotname)
##
##		out1 = Path("N:/pelle2/footage/%(seqname)s/shots/%(shotname)s/output_anim/%(step)s/%(shotname)s_%(step)s.#.jpg" % locals())
##		out2 = self.ppaths.get_image_sequence(cut_in=)
##
##		temp1 = Path('N:/pelle2/edit/playblast_temp/%(shotname)s_%(step)s/%(shotname)s_%(step)s') % locals()
##		temp2 = self.ppaths.playblast_temp
##
##		movie1 = Path(r"\\qfile01\feature\pelle2\edit\sequences\%(seqname)s\shots\%(step)s\%(shotname)s_%(step)s" % locals())
##		movie2 = self.ppaths.movie_shot

		if self.TEST:
			paths = {
			    'imseq_temp': Path('N:/footage/_testRenders/png/%(shotname)s_%(step)s' % locals()),
			    'imseq_output': Path('N:/footage/_testRenders/jpg/%(shotname)s_%(step)s.jpg' % locals()),
				'mov': Path('N:/footage/_testRenders/mov/%(shotname)s_%(step)s' % locals())
			}
		else:
			paths = {
			    'imseq_temp': Path('N:/pelle2/edit/playblast_temp/%(shotname)s_%(step)s/%(shotname)s_%(step)s' % locals()),
			    'imseq_output': Path("N:/pelle2/footage/%(seqname)s/shots/%(shotname)s/output_anim/%(step)s/%(shotname)s_%(step)s.#.jpg" % locals()),
			    'mov':          Path(r"\\%(server_unc)s\feature\pelle2\edit\sequences\%(seqname)s\shots\%(step)s\%(shotname)s_%(step)s" % locals())
			}

##		if self.TEST:
##			paths['imseq_temp'] = 'N:/footage/_testRenders/jpg/%(shotname)s_%(step)s.jpg' % locals()
##			paths['imseq_output'] = 'N:/footage/_testRenders/jpg/%(shotname)s_%(step)s.jpg' % locals()
##			paths['mov'] = 'N:/footage/_testRenders/jpg/%(shotname)s_%(step)s' % locals()

		return paths

if __name__=='__main__':
	PlayBlast()