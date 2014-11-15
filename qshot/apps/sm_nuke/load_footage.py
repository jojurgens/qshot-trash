import nuke
from qshot import Path
import qshot.api.find as api_find
import qshot.programs.dragon.paths as take_paths

"""
import qshot.apps.sm_nuke.load_footage as load
reload(load)
load.load_footage()
"""

def load_footage(comp=None, specific_qreads=None):
	filepath = Path(nuke.root().knob('name').value())

	if comp is None:
		comp = 'comp' in filepath.name

	shotname = filepath.name[:13]
	takes = api_find.fancyfind('Take', projectname='solan2',
	                           shotname=shotname, joinedload=['versions'])
	#take = takes.data[0]

	ok, qreads, n = [], {}, None
	for n in nuke.allNodes('qRead2'):
		# key qreads by layer/take/exposure
		# each entry is a list, in case we have duplicate qreads for some
		# layer/take/exposures, so that all are loaded
		key = '%s/t%i/x%i' % (n['q_layer'].value(),
		                      n['q_take'].value(),
		                      n['q_exposure'].value())
		qreads.setdefault(key, [])
		qreads[key].append(n)
	del(n)

	errors = []
	take, exposures, x, qread = None,None,None,None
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
	del(take, exposures, x, qread)

	write_path = ''
	if not specific_qreads:
		write_path = set_write_paths(comp, takes, shotname)

	if errors:
		message = 'Errors ocurred while loading takes:\n\n'
		message += '\n'.join(errors)
		errorMessage(message)

	message = ''
	if ok:
		message = 'Loaded footage for %i take%s:\n\n' % (len(ok),['','s'][len(ok)>1])
		message += '\n\n'.join(ok)
		template = [n for n in nuke.allNodes('BackdropNode') if n.name()=='qshot_template']
		if not template:
			template = nuke.allNodes('qshot_template.gizmo') or nuke.allNodes('qshot_template')
		if template:
			template[0]['q_footage_loaded'].setValue(True)
	#else:
	#    message = 'No takes found'
	if write_path:
		if message:
			message += '\n\n'
		message += 'Output path set to\n'+write_path

	if message:
		nuke.message(message)


def load_qread(qread, take, exposure, ok):
	if qread['q_footage_loaded'].value():
		return

	plate_path = get_plate_path(take, exposure)

	ok.append('%s: %s\n%s' % (qread.name(), take['code'], plate_path.replace('%04d.%s','#.exr')))
	print ok[-1]

	qread['file'].setValue(plate_path.replace('%s','exr'))
	qread['proxy'].setValue(plate_path.replace('%s','exr'))
	qread['first'].setValue(1)
	qread['last'].setValue(take['length_real'])
	qread['postage_stamp'].setValue(True)
	qread['q_footage_loaded'].setValue(True)


def set_write_paths(comp, takes, shotname):
	anim_take = [t for t in takes.data if t['layer']=='anim1']
	if not anim_take:
		anim_take = [t for t in takes.data if t['layer']=='anim2']
	if not anim_take:
		nuke.message('Could not find any animation takes. Can\t set write node paths.')
		return False
	anim_take = anim_take[0]

	nuke.root()['first_frame'].setValue(1)
	nuke.root()['last_frame'].setValue(anim_take['length_real'])

	qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
	qWrite_jpeg   = [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg']

	paths = take_paths.get_paths(**anim_take)

	if comp:
		output = (paths['output_comp']%1)+'/'+shotname+'_comp_v001.####.'
		qWrite_master[0]['file'].setValue(output+'dpx')
		qWrite_jpeg[0]['file'].setValue(output+'jpeg')
	else:
		# todo: what if no anim take
		plate_path = get_plate_path(anim_take, 1)
		output = plate_path.replace('v001','v002').replace('X1.','X1_v002.')
		qWrite_master[0]['file'].setValue(output+'.exr')
		qWrite_jpeg[0]['file'].setValue(output+'.jpeg')
	return output.replace('.%04d.%s', '.#.exr/jpeg')


def get_plate_path(take, exposure):
	args = take.copy()
	args['exposure_num'] = exposure
	paths = take_paths.get_paths(**args)
	plate_path = paths['plate_dir'] / paths['plate_name']
	return plate_path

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
			self.messagePanel.addButton(acceptButtonText)
			self.messagePanel.setWidth(300)

		def show(self):
			return self.messagePanel.show()

	LongMessagePanel('Error', text).show()