import sys
if 'maya' in sys.executable:
	import pymel.all as p
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p

import qshot
import qshot.programs.maya.playblast as plb
import apps.maya.gui.widgets as wdg
import qshot.programs.maya.commands as qcm
QSHOT = True

def refresh():
	reload(plb)
	reload(qcm)
	reload(wdg)

class PlayblastGui():
	def __init__(self):
		w = 120

		if p.window('qPlayBlastOptions', ex=1):
			p.deleteUI('qPlayBlastOptions')

		with p.window('qPlayBlastOptions', title='Submit qShot Blast', toolbox=True) as self.window:
			with p.columnLayout(columnOffset=('left',5)) as col:
				p.separator(st='none', h=5)
				self.opmn_step = wdg.Field2('optionMenu',
                        ('',
				         'Layout',
                         'Block                     ',
                         'Anim'),
                        default = '',
                        cc = self.onSetQuality,
                        ann = 'Select Playblast Quality')
				p.separator(st='none', h=5)

				self.cb_smoothing = p.checkBox(l='Smoothing', v=0, en=0)
				def _setTextures(*x):
					self.onSetTextures(p.checkBox(self.cb_textures, q=1, v=1))
				self.cb_textures  = p.checkBox(l='Textures', v=1,
				                               cc=_setTextures)
				self.cb_lights       = p.checkBox(l='Lights', v=0)
				self.cb_hud       = p.checkBox(l='Heads Up Display', v=1)
				#self.cb_rvio      = p.checkBox(l='Convert to Quicktime', v=1)

				p.separator(st='none', h=5)

				self.opmn_quality = wdg.Field2('optionMenu',
										('Default Quality',
				                         'High Quality           ',
				                         'ViewPort 2.0'),
				                        default = 'ViewPort 2.0',
				                        cc = self.onSetQuality,
				                        ann = 'Select Playblast Quality')

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				self.cb_loadRefs      = p.checkBox(l='Load all References', v=1)
				self.cb_unloadRefs    = p.checkBox(l='Unload References', v=1)
				p.text(l='      when Done')

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				p.text(l='Handles:')
				p.rowLayout(nc=2, cw2=(55,65))
				self.intf_head = p.intFieldGrp(numberOfFields=1, label='Head', cw2=(30,35))
				self.intf_tail = p.intFieldGrp(numberOfFields=1, label='Tail', cw2=(30,30))
				p.setParent('..')

				p.separator(st='none', h=5)
				p.separator(w=w, h=5)
				p.separator(st='none', h=5)

				self.cb_play    = p.checkBox(l='Play in Rv (each shot)', v=0)
				self.cb_play_after = p.checkBox(l='Play in Rv when Done', v=0, vis=0)
				self.cb_rvio    = p.checkBox(l='Submit Movie to Qube', v=1)
				self.cb_test    = p.checkBox(l='Test Mode', v=0, ann="Only submit first two frames of each shot, with the word 'test' added to the name of each file")

				p.separator(st='none', h=5)
				self.cb_qshot      = p.checkBox(l='Update qShot', v=1, vis=QSHOT)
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


	def onSetQuality(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.mel.setRendererInModelPanel(self.getQuality()+'_OpenGL_Renderer', panel)


	def onSetTextures(self, displayTextures=True):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.modelEditor(panel, e=1, displayTextures=displayTextures)

	def onSetQuality(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.mel.setRendererInModelPanel(self.getQuality()+'_OpenGL_Renderer', panel)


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

		reload(plb)
		self.blaster = plb.PlayBlast(
				shots            = shots,
				step             = step,
				smoothing        = p.checkBox(self.cb_smoothing, q=1, v=1),
				textures         = p.checkBox(self.cb_textures, q=1, v=1),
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
		)

		import pprint
		pprint.pprint(self.blaster.config)

		rvio = p.checkBox(self.cb_rvio, q=1, v=1)
		self.blaster.run(blast=True, rvio=rvio)


def getBlastShots(shots=None, selectedOnly=False): # getShots() # merge this with something
	'''Return list of shots to blast - selected shots
	if any are selected in the sequencer; otherwise, returns all shots
	'''
	# TODO: qShot selection
	# TODO: Enabled shots only
	if selectedOnly:
		return [qcm.getShotData(s) for s in qcm.getSelectedShots()]
	else:
		return [qcm.getShotData(s) for s in p.sequenceManager(listShots=1)]

def main():
	PlayblastGui()

if __name__=='__main__':
	import qshot.programs.maya.playblast_gui as plb
	reload(plb)
	self = plb.PlayblastGui()