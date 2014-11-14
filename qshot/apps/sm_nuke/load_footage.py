import nuke
from qshot import Path
import qshot.api.find as api_find
import qshot.programs.dragon.paths as take_paths

"""
import qshot.apps.sm_nuke.load_footage as load
reload(load)
load.load_footage()
"""

def load_footage(comp=True, specific_qreads=None):
	filepath = nuke.root().knob('name').value()
	shotname = Path(filepath).name[:13]
	takes = api_find.fancyfind('Take', projectname='solan2',
	                           shotname=shotname, joinedload=['versions'])
	take = takes.data[0]
	anim_take = [t for t in takes.data if t['layer']=='anim1']

	ok = []
	qreads = {}
	for n in nuke.allNodes('qRead2'):
		# key qreads by layer/take/exposure
		# each entry is a list, in case we have duplicate qreads for some
		# layer/take/exposures, so that all are loaded
		key = '%s/t%i/x%i' % (n['q_layer'].value(),
		                      n['q_take'].value(),
		                      n['q_exposure'].value())
		qreads.setdefault(key, [])
		qreads[key].append(n)

	errors = []
	for take in takes.data:
		paths = take_paths.get_paths(**take) # sorted(paths.keys())
		if take['exposures']:
			exposures = [x+1 for x in range(take['exposures'])]
		else:
			exposures = [1]
		for exposure in exposures:
			key = '%s/t%i/x%i' % (take['layer'], take['takenum'], exposure)
			if key not in qreads:
				errors.append('No matching qRead node for take %s (X%i)' % (take['code'], exposure))
				continue
			for qread in qreads[key]:
				load_qread(qread, take, exposure, ok)

	if not specific_qreads:
		nuke.root()['first_frame'].setValue(1)
		nuke.root()['last_frame'].setValue(anim_take[0]['length_real'])

		qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
		qWrite_jpeg = [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg']
		output = (paths['output_comp']%1)+'/'+shotname+'_comp_v001.####.'
		qWrite_master[0]['file'].setValue(output+'dpx')
		qWrite_jpeg[0]['file'].setValue(output+'jpeg')

	if errors:
		message = 'Errors ocurred while loading takes:\n\n'
		message += '\n'.join(errors)
		errorMessage(message)
	message = ''
	if ok:
		message = 'Loaded footage for %i take%s:\n\n' % (len(ok),['','s'][len(ok)>1])
		message += '\n\n'.join(ok)
		template = [n for n in nuke.allNodes('BackdropNode') if n.name()=='qshot_template']
		if template:
			template[0]['q_footage_loaded'].setValue(True)
	#else:
	#    message = 'No takes found'

	nuke.message(message)

def load_qread(qread, take, exposure, ok):
	if qread['q_footage_loaded'].value():
		return

	args = take.copy()
	args['exposure_num'] = exposure
	paths = take_paths.get_paths(**args)

	paths  = take_paths.get_paths(**take) # sorted(paths.keys())
	plate_path = paths['plate_dir'] / paths['plate_name']

	path = paths['plate_dir'] / paths['plate_name']
	ok.append('%s: %s\n(%s)' % (qread.name(), take['code'], path))
	print ok[-1]

	qread['file'].setValue(path.replace('%s','exr'))
	qread['proxy'].setValue(path.replace('%s','exr'))
	qread['first'].setValue(1)
	qread['last'].setValue(take['length_real'])
	qread['postage_stamp'].setValue(True)
	qread['q_footage_loaded'].setValue(True)

load_comp = load_footage

def errorMessage(text):
	class LongMessagePanel:
		'''
		Wrapper class for Nuke dialog that displays long messages with 2 buttons
		@author Paul Hudson
		@date 2008-12-08
		'''

		def __init__(self, title, message, acceptButtonText="OK", cancelButtonText="Cancel"):

			self.messagePanel = nuke.Panel(title)
			self.messagePanel.addMultilineTextInput("Message", message)
			#self.messagePanel.addButton(cancelButtonText)
			self.messagePanel.addButton(acceptButtonText)
			self.messagePanel.setWidth(300)

		def show(self):
			return self.messagePanel.show()

	LongMessagePanel('Error', text).show()

"""
set cut_paste_input [stack 0]
version 8.0 v6
push $cut_paste_input
NoOp {
name qshot_template_settings1
selected true
xpos 2620
ypos -244
addUserKnob {20 User}
addUserKnob {6 q_footage_loaded l "Footage Loaded" +STARTLINE}
addUserKnob {1 q_qread_version l "Qread Version"}
q_qread_version qRead2
addUserKnob {1 q_template_version l "Template Version"}
q_template_version 1
addUserKnob {1 q_template_path l "Template Path"}
q_template_path C:/QVISTEN/solan2/footage/q002.0/shots/q002.0_s003.0/comp/q002.0_s003.0_comp_v001.nk
}
"""