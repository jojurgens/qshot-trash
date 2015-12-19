import pymel.all as p
import qshot.programs.maya.playblast as plb
import apps.maya.gui.widgets as wdg
import qshot.programs.maya.commands as qcm
reload(wdg)
#re load(plb)

class OpVarField(wdg.Field2):
	pass

class FileInfoField(wdg.Field2):
	pass


class PlayblastGui(object):
	def __init__(self):
		w = 140
		control_width = 130
		control_width2 = 100

		if p.window('qPlayBlastOptions', ex=1):
			p.deleteUI('qPlayBlastOptions')

		with p.window('qPlayBlastOptions', title='Submit Public Blast', toolbox=True) as self.window:
			with p.columnLayout(columnOffset=('left', 5)) as col:
				p.separator(st='none', h=5)
				self.makeMetaDataFields(control_width2)
				self.doubleSeparator(w)

				self.makeQualityFields(w)
				self.doubleSeparator(w)

				self.makeOptionFields()
				self.doubleSeparator(w)

				self.cb_rvio = p.checkBox(l='Submit Movie', v=1)
				self.cb_test = p.checkBox(l='Test Mode', v=0,
				                          ann="Only submit first frame of each shot, with the word 'test' added to the name of each file")

				self.doubleSeparator(w)

				self.butt_go = p.button('PlayBlast', w=w, c=self.go)
				p.separator(st='none', h=5)
				self.butt_go = p.button('PlayBlast Selected', w=w, c=lambda x: self.go(selectedOnly=True))
				p.separator(st='none', h=5)

			self.onSetQuality()
			self.onSetTextures()


	def makeOptionFields(self):
		self.cb_loadRefs = p.checkBox(l='Load all References', v=1)
		self.cb_unloadRefs = p.checkBox(l='Unload References', v=1)
		p.text(l='      when Done')


	def makeQualityFields(self, w):
		#for label, name in (('Smooting', 'smoothing')
		self.cb_smoothing = wdg.Field2('checkBox',
		                               l='Smoothing',
		                               name='smoothing',
		                               value=1)
		self.cb_textures = p.checkBox(l='Textures', v=1, cc=self.onSetTextures)
		#self.cb_light     = p.checkBox(l='Light', v=0, en=0)
		self.cb_hud = p.checkBox(l='Heads Up Display', v=1)
		#self.cb_rvio      = p.checkBox(l='Convert to Quicktime', v=1)

		p.separator(st='none', h=5)

		self.opmn_quality = wdg.Field2('optionMenu',
		                               ('Default Quality', 'High Quality           '),
		                               default='Default Quality',
		                               cc=self.onSetQuality,
		                               ann='Select Playblast Quality')


	def makeMetaDataFields(self, control_width2):
		with p.rowLayout(nc=2, cw2=(40, 100)) as row:
			p.text('Step  ')
			#p.radioButton('layout')
			self.opm_pipeline_step = wdg.Field2('optionMenu',
			                                    ['', 'Layout', 'Block', 'Anim', 'Tech'],
			                                    width=control_width2,
			                                    changeCommand=lambda x: self.onSetValue('step', x))

		with p.rowLayout(nc=2, cw2=(40, 100)) as row:
			p.text('Status  ')
			#p.radioButton('layout')
			self.opm_status = wdg.Field2('optionMenu',
			                             ['', 'In Progress 25', 'ip 50', 'ip 75', 'To Approval', 'Approved', 'Final'],
			                             width=control_width2,
			                             changeCommand=lambda x: self.onSetValue('status', x))

		with p.rowLayout(nc=2, cw2=(40, 100)) as row:
			p.text('Artist  ')
			self.opm_status = wdg.Field2('optionMenu',
			                             ['', 'Danni', 'Morten', 'Hilde', 'Yaprak', 'Will', 'Jo', 'Frode', 'Raymond'],
			                             width=control_width2,
			                             changeCommand=lambda x: self.onSetValue('status', x))


	def doubleSeparator(self, w):
		p.separator(st='none', h=5)
		p.separator(w=w, h=5)
		p.separator(st='none', h=5)

		# --------------------------------------------------------------------------


	def onSetValue(self, what, whet):
		print what, whet


	def onSetQuality(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.mel.setRendererInModelPanel(self.getQuality() + '_OpenGL_Renderer', panel)


	def onSetTextures(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.modelEditor(panel, e=1, displayTextures=p.checkBox(self.cb_textures, q=1, v=1))


	def onSetQuality(self, *x):
		panel = plb.getBlastPanel(silent=True)
		if panel:
			p.mel.setRendererInModelPanel(self.getQuality() + '_OpenGL_Renderer', panel)


	def getQuality(self):
		quality = {
		'Default Quality': 'base',
		'High Quality': 'hwRender'}
		return quality[self.opmn_quality.getValue().strip()]


	def go(self, selectedOnly=False):
		shots = getBlastShots(selectedOnly=selectedOnly)
		if selectedOnly and not shots:
			message = 'No shots selected in Camera Sequencer'
			p.confirmDialog(t='Error', m='No shots selected in Camera Sequencer', b='Oops')
			#raise RuntimeError('No shots selected in Camera Sequencer')
			return

		reload(plb)
		self.blaster = plb.PlayBlast(
			shots=shots,
			smoothing=p.checkBox(self.cb_smoothing, q=1, v=1),
			textures=p.checkBox(self.cb_textures, q=1, v=1),
			#light = p.checkBox(self.cb_light, q=1, v=1),
			quality=self.getQuality(),
			test=p.checkBox(self.cb_test, q=1, v=1),
			loadReferences=p.checkBox(self.cb_loadRefs, q=1, v=1),
			unloadReferences=p.checkBox(self.cb_unloadRefs, q=1, v=1),
			hud=p.checkBox(self.cb_hud, q=1, v=1),
			metadata={
			'step': self.opm_pipeline_step.getValue(),
			'status': self.opm_status.getValue(),
			'artist': self.opm_artist.getValue()
			})

		import pprint

		pprint.pprint(self.blaster.config)

		self.blaster.run(blast=True, rvio=p.checkBox(self.cb_rvio, q=1, v=1))



def getBlastShots(shots=None, selectedOnly=False): # getShots() # merge this with something
	if selectedOnly:
		return [qcm.getShotData(s) for s in qcm.getSelectedShots()]
	else:
		return [qcm.getShotData(s) for s in p.sequenceManager(listShots=1)]

if __name__=='__main__':
	self = PlayblastGui()