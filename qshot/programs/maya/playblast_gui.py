__all__ = ['PlayblastGui', 'getBlastShots', 'getFileInfo', 'setFileInfo']

import sys, time
if 'maya' in sys.executable:
	import pymel.all as p
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p

import qshot
import qshot.programs.maya.playblast as plb
import qshot.programs.maya.playblast_gui_lib as wdg
import qshot.programs.maya.commands as qcm

reload(plb)
reload(wdg)
reload(qcm)

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))
import logging
##logging.getLogger('').level = 10 # hahaha

QSHOT = True

def refresh():
	reload(plb)
	reload(qcm)
	reload(wdg)

def getFileInfo(key, default=''):
	info = p.FileInfo()
	if info.has_key(key):
		value = info.get(key)
		if value == 'True':
			return True
		if value=='False':
			return False
		if value and all([x.isdigit() for x in value]):
			return int(value)
		# SERIOUSLY? all([]) evaluates to TRUE???
		if '.' in value and all([x.isdigit() for x in value.replace('.','')]):
			return float(value)
		if [value[0],value[-1]] in [('[',']'), ('{','}')]:
			return eval(value)
		return value
	else:
		info[key] = default
		return default

def setFileInfo(key, value):
	info = p.FileInfo()
	info[key] = value
	return info


class PlayblastSettings(object):

	RENDER_QUALITY = {
		        'Default Quality': 'base_OpenGL_Renderer',
		        'High Quality':    'hwRender_OpenGL_Renderer',
		        'ViewPort 2.0':    'viewport20'}
	"""
	shots            = shots,
	step             = step,
	smoothing        = p.checkBox(self.cb_smoothing, q=1, v=1),
	textures         = [0,1][p.checkBox(self.cb_textures, q=1, v=1)],
	lights           = p.checkBox(self.cb_lights, q=1, v=1),
	quality          = self.getQuality(),
	test             = p.checkBox(self.cb_test, q=1, v=1),
	loadReferences   = p.checkBox(self.cb_loadRefs, q=1, v=1),
	unloadReferences = p.checkBox(self.cb_unloadRefs, q=1, v=1),
	hud              = p.checkBox(self.cb_hud, q=1, v=1),
	movie            = p.checkBox(self.cb_rvio, q=1, v=1),
	rvPlay           = p.checkBox(self.cb_play, q=1, v=1),
	rvPlayAfter      = p.checkBox(self.cb_play_after, q=1, v=1),
	updateQshot      = [False,p.checkBox(self.cb_qshot, q=1, v=1)][QSHOT],
	updateThumbnails = [False,p.checkBox(self.cb_thumbnails, q=1, v=1)][QSHOT],
	head             = p.intFieldGrp(self.intf_head, q=1, v=1)[0],
	tail             = p.intFieldGrp(self.intf_tail, q=1, v=1)[0],
	"""
	def __init__(self):
		self.__dict__ = {
			'quality': self.getRenderQuality()[0],
			'step': getFileInfo('step', 'Test'),
			'smoothing': True, # make saveable
			'textures': getFileInfo('displayTextures', 1),
			#getFileInfo('displayTextures', 1)
			'lights': getFileInfo('displayLights', 'default'),
			'loadReferences': False,
			'unloadReferences': True
		}

	@classmethod
	def getRenderQuality(cls):
		saved = getFileInfo('quality', 'ViewPort 2.0')
		return cls.RENDER_QUALITY[saved], saved



class PlayblastGui():
	__log = LOG

	def __init__(self):
		self.__log.debug('DEBUG qshot.programs.maya.PlayblastGui()')
		self.__log.info('INFO qshot.programs.maya.PlayblastGui()')
		w = 180

		self.saved_settings = {
		    'step':            getFileInfo('step', 'Test'),
		    'renderer':        getFileInfo('renderer', 'ViewPort 2.0'),
		    'displayTextures': getFileInfo('displayTextures', 1),
		    'displayLights':   getFileInfo('displayLights', 'default'),
		    'head':            getFileInfo('head', 2),
		    'tail':            getFileInfo('tail', 2),
		}
		if self.saved_settings['step'] == 'Test':
			self.saved_settings['step'] = ''

		if p.window('qPlayBlastOptions', ex=1):
			p.deleteUI('qPlayBlastOptions')

		with p.window('qPlayBlastOptions', title='Submit Qshot Blast', toolbox=True) as self.window:
			with p.columnLayout(columnOffset=('left',5)) as col:
				p.separator(st='none', h=5)
				self.opmn_step = wdg.Field2('optionMenu',
                        ('',
				         'Layout',
                         'Block                     ',
                         'Anim'),
                        cc = self.onSetStep,
				        default = self.saved_settings['step'],
				        width = w,
                        ann = 'Select Playblast Quality')
				p.separator(st='none', h=5)

				self.cb_smoothing = p.checkBox(l='Smoothing', v=0, en=0)

				self.cb_textures  = p.checkBox(l='Textures',
				                               v=self.saved_settings['displayTextures'],
				                               cc=self.onSetTextures)

				self.cb_lights    = p.checkBox(l='Lights',
				                               v=self.saved_settings['displayLights']=='all',
				                               cc=self.onSetLights)

				self.cb_hud       = p.checkBox(l='Heads Up Display', v=1)
				self.cb_wireframe = p.checkBox(l='Show Wireframe', v=0)

				p.separator(st='none', h=5)

				self.opmn_quality = wdg.Field2('optionMenu',
										('Default Quality',
				                         'High Quality           ',
				                         'ViewPort 2.0'),
				                        default = self.saved_settings['renderer'],
				                        cc = self.onSetQuality,
				                        width = w,
				                        ann = 'Select Playblast Quality')

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				self.cb_loadRefs      = p.checkBox(l='Load all References', v=0, en=0)
				self.cb_unloadRefs    = p.checkBox(l='Unload References', v=0, en=0)
				p.text(l='      when Done', en=0)

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				p.text(l='Handles:')
				p.rowLayout(nc=2, cw2=(60,75))
				self.intf_head = p.intFieldGrp(numberOfFields=1, label='Head',
				                               value1=self.saved_settings['head'],
				                               cc = lambda *x: self.onSetHandles('head'),
				                               cw2=(30,35))
				self.intf_tail = p.intFieldGrp(numberOfFields=1, label='Tail',
				                               value1=self.saved_settings['tail'],
				                               cc = lambda *x: self.onSetHandles('tail'),
				                               cw2=(30,30))
				p.setParent('..')

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				self.cb_play    = p.checkBox(l='Play in Rv (each shot)', v=False)
				self.cb_play_after = p.checkBox(l='Play in Rv when Done', v=False, vis=0)
				self.cb_rvio    = p.checkBox(l='Submit Movie to Qube', v=True, vis=0)
				self.cb_test    = p.checkBox(l='Test Mode', v=False,
				                             ann="Only submit first two frames of each shot, with the word 'test' added to the name of each file")

				p.separator(st='none', h=5)
				self.cb_qshot      = p.checkBox(l='Update Qshot', v=1, vis=QSHOT)
				self.cb_qshot_standalone = p.checkBox(l='Separate process (beta)', v=0, vis=qshot.DEBUGMODE)
				self.cb_thumbnails = p.checkBox(l='Update thumbnails', v=1, vis=QSHOT)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				self.butt_go = p.button('PlayBlast', w=w, c=self.go)
				p.separator(st='none', h=5)
				self.butt_go = p.button('PlayBlast Selected',  w=w, c = lambda x: self.go(selectedOnly=True))
				p.separator(st='none', h=5)
				p.text('                               '+str(qshot.__version__), align='right')
				p.separator(st='none', h=2)

			self.onSetQuality()
			self.onSetTextures()


	def onSetHandles(self, what):
		values = {'head': self.intf_head.getValue()[0],
		         'tail': self.intf_tail.getValue()[0]}
		setFileInfo(what, values[what])


	def onSetQuality(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			quality = self.getQuality()
			if quality in ('base_OpenGL_Renderer','hwRender_OpenGL_Renderer'):
				p.mel.setRendererInModelPanel(quality, panel)
			else:
				p.mel.setRendererInModelPanel('vp2Renderer', panel)
		setFileInfo('renderer', self.opmn_quality.getValue())


	def onSetTextures(self, *x):
		displayTextures = [0,1][p.checkBox(self.cb_textures, q=1, v=1)]
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.modelEditor(panel, e=1, displayTextures=displayTextures)
		setFileInfo('displayTextures', displayTextures)


	def onSetLights(self, *x):
		displayLights = ['default','all'][p.checkBox(self.cb_lights, q=1, v=1)]
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.modelEditor(panel, e=1, displayLights=displayLights)
		setFileInfo('displayLights', displayLights)


	def onSetStep(self, *x):
		setFileInfo('step', x[0])


	def getQuality(self):
		quality = {
			'Default Quality': 'base_OpenGL_Renderer',
			'High Quality':    'hwRender_OpenGL_Renderer',
			'ViewPort 2.0':    'viewport20'}
		return quality[self.opmn_quality.getValue().strip()]


	def go(self, selectedOnly=False):
		shots = getBlastShots(selectedOnly=selectedOnly)
		if selectedOnly and not shots:
			message = 'No shots selected in Camera Sequencer'
			p.confirmDialog(t='Error',
			                m='No shots selected in Camera Sequencer',
			                b='Oops')
			#raise RuntimeError('No shots selected in Camera Sequencer')
			return
		step = self.opmn_step.getValue().strip().lower()
		if not step:
			p.confirmDialog(t='Error',
			                m='Please select pipeline step (from the first menu)',
			                b='Sorry')
			return

		TEST_SETTINGS_REFACTOR = PlayblastSettings()
		reload(plb)

		args = dict(
				shots            = shots,
				step             = step,
				smoothing        = p.checkBox(self.cb_smoothing, q=1, v=1),
				textures         = [0,1][p.checkBox(self.cb_textures, q=1, v=1)],
		        lights           = p.checkBox(self.cb_lights, q=1, v=1),
		        wireframe        = p.checkBox(self.cb_wireframe, q=1, v=1),
				quality          = self.getQuality(),
				test             = p.checkBox(self.cb_test, q=1, v=1),
				loadReferences   = p.checkBox(self.cb_loadRefs, q=1, v=1),
				unloadReferences = p.checkBox(self.cb_unloadRefs, q=1, v=1),
				hud              = p.checkBox(self.cb_hud, q=1, v=1),
		        movie            = p.checkBox(self.cb_rvio, q=1, v=0),
		        rvPlay           = p.checkBox(self.cb_play, q=1, v=1),
		        rvPlayAfter      = p.checkBox(self.cb_play_after, q=1, v=1),
				updateQshot      = [False,p.checkBox(self.cb_qshot, q=1, v=1)][QSHOT],
				qshotStandalone  = [False,p.checkBox(self.cb_qshot_standalone, q=1, v=1)][QSHOT],
		        updateThumbnails = [False,p.checkBox(self.cb_thumbnails, q=1, v=1)][QSHOT],
		        head             = p.intFieldGrp(self.intf_head, q=1, v=1)[0],
		        tail             = p.intFieldGrp(self.intf_tail, q=1, v=1)[0],
		)
		self.blaster = plb.PlayBlast(**args)

		import pprint
		pprint.pprint(self.blaster.config)

		rvio = p.checkBox(self.cb_rvio, q=1, v=1)
		self.blaster.run(blast=True, rvio=rvio)



def getBlastShots(shots=None, selectedOnly=False): # getShots() # merge this with something
	'''Return list of shots to blast - selected shots
	if any are selected in the sequencer; otherwise, returns all shots
	'''
	# TODO: Enabled shots only
	if selectedOnly:
		return [qcm.getShotData(s) for s in qcm.getSelectedShots()]
	else:
		return qcm.getAllShotData(skipMuted=True)

def main():
	PlayblastGui()

if __name__=='__main__':
	import qshot.programs.maya.playblast_gui as plb
	reload(plb)
	self = plb.PlayblastGui()