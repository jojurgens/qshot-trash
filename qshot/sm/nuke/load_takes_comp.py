# -*- coding: utf-8-*-
import os
import nuke
from qshot import Path
import qshot.api as api
import qshot.programs.dragon.paths as take_paths

IS_GUI = os.getenv('QUBE', False)
if not IS_GUI:
	def prnt(x):
		print x
	nuke.message = prnt


import qshot.loggers as _loggers
_logname = _loggers.get_logname(__file__)
_logger = _loggers.register_logger(_logname)
DEBUG = _logger.debug
INFO  = _logger.info

def main(projectname='hakkebakke', shotname='',
         comp=None, specific_qreads=None, autoload=False, force=False):
	"""Auto executed when a Solan cleanup or comp file is loaded.
	If footage hasnt already been loaded into default readNodes; loads takes and
	sets the output paths on the writeNodes
	"""
	DEBUG('CLEAR_LOGVIEW')
	print '-'*100
	print '\n[QSHOT] Executing qshot.apps.sm_nuke.load_footage.load_footage() (%s)' % __file__
	filepath = Path(os.getenv('NUKE_FILENAME',
	                          nuke.root().knob('name').value()))

	shotname = shotname or filepath.name[:13]

	if comp is None: # BUG: comp variable isnt used!
		comp = 'comp' in filepath.name

	for k,v in os.environ.items():
		if k.startswith('NUKE'):
			print k,v
	INFO('    Nuke filepath:' + filepath)

	# Fetch takes and versions for current shot
	takes = api.find('Take', projectname=projectname, shotname=shotname)
	versions = takes.versions

	# weed out omitted takes and such
	takes_cleaned = []
	takes = [t for t in takes \
	         if str(t['status']).lower() != 'planned'\
	         and t['status'] != 'omt' \
	         and t.versions]

##	# for each take, get the latest master version
##	takes_versions = {}
##	for take in takes:
##		# sort versions by step
##		# todo: maybe check if latest is indeed master
##		versions = api.version.sort_by_step(take.versions)
##		key = '%s/t%i' % (take.layer, take.takenum, take
##		takes_versions[key] = versions
##
##		versions = take.versions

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

	# for each take, try to find matching readonode
	del(n)
	clear_all()

	errors = []
	warnings = []
	message = ''
	take, exposures, x, qread = None,None,None,None
	INFO('    Doing %i takes' % len(takes))
	for i, take in enumerate(takes):
		DEBUG('takes[%i]: %s' % (i, take))

		paths, errors = get_paths(take, errors)
		if not paths:
			INFO('    Failed to get paths for %s' % take)
			continue

		if take['exposures']:
			exposures = [x+1 for x in range(take['exposures'])]
		else:
			exposures = [1]
		INFO('    t %i exposures' % len(exposures))

		for exposure in exposures:
			key = '%s/t%i/x%i' % (take['layer'], take['takenum'], exposure)
			if key not in qreads:
				INFO('    No matching qRead node for take %s (X%i)' % (take['code'], exposure))
				errors.append('No matching qRead node for take %s (X%i)' % (take['code'], exposure))
				continue
			for qread in qreads[key]:
				load_qread(qread, take, exposure, ok, force)
	del(take, exposures, x, qread)

	write_path = ''
	if not specific_qreads:
		write_path = set_write_paths(comp, takes, shotname)

	if errors:
		err_message = 'Errors ocurred while loading takes:\n\n'
		err_message += '\n'.join(errors)
		errorMessage(err_message)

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

	if os.getenv('NUKE_LUT', ''):
		gradeNode = [n for n in nuke.allNodes() if n.name()=='solan_grade_v001_1'][0]
		gradeNode['Grade'].setValue(os.getenv('NUKE_LUT'))


def find_higher_version(plate_path):
	# FUCK UGLY HACKSHIT - path template just gives us v001; look for higher versions
	# bug? this looks for highest version even when loading cleanup template, but maybe we want that
	highest_version = plate_path
	for i in range(2,10):
		higher_version = plate_path.replace('v001', 'v%03d'%i).replace('X1','X1_v002')
		frame = Path(higher_version.replace('%s','exr') % 1)
		if not frame.exists():
			break
		else:
			highest_version = plate_path.replace('v001', 'v%03d' % i).replace('X1','X1_v002')
	return highest_version

def clear_all():
	for n in nuke.allNodes('qRead2'):
		n['file'].setValue('')
		n['proxy'].setValue('')
		n['q_footage_loaded'].setValue(0)
		n['postage_stamp'].setValue(0)
	for n in [n for n in nuke.allNodes() if n.name()=='qWrite_master']:
		n['file'].setValue('')
	for n in [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg']:
		n['file'].setValue('')


def load_qread(qread, take, exposure, ok, force=False):
	INFO('    Load qread %s, take: %s' % (qread.name(), take))
	if qread['q_footage_loaded'].value():
		if force:
			INFO('       q_footage_loaded is True on %s; replacing' % take)
			print 'Footage already loaded on %s; replacing' % take
		else:
			INFO('      q_footage_loaded is True on %s; aborting' % take)
			print 'Footage already loaded on %s; aborting' % take
			return

	plate_path = get_plate_path(take, exposure)
	plate_path = find_higher_version(plate_path)

	ok.append('%s: %s\n%s' % (qread.name(), take['code'], plate_path.replace('%04d.%s','#.exr')))
	print ok[-1]

##	if exposure == 2 and 'v001' not in plate_path:
##		# check if theres actually an x2 file in the
##		frame = plate_path.replace('%s','exr')
##		if not Path(frame).exists():
##			plate_path = plate_path.replace('v002', 'v001')
##			plate_path = plate_path.replace('v003', 'v001')
##			plate_path = plate_path.replace('v004', 'v001')
##			plate_path = plate_path.replace('v005', 'v001')



	qread['file'].setValue(plate_path.replace('%s','exr'))
	INFO("       qread['file'] = "+plate_path.replace('%s','exr'))

	qread['proxy'].setValue(plate_path.replace('%s','jpeg'))
	INFO("       qread['proxy'] = "+plate_path.replace('%s','jpeg'))

	qread['first'].setValue(1)
	qread['last'].setValue(take['length_real'])
	INFO("       qread['last'] = %s" % take['length_real'])

	qread['postage_stamp'].setValue(True)
	qread['q_footage_loaded'].setValue(True)


def get_paths(take, errors):
	try:
		paths = take_paths.get_paths(**take.copy_data()) # sorted(paths.keys())
	except Exception as err:
		errors.append(u'Failed to resolve file paths on take %s.\nThe error was:\n%s'\
		              % (take['code'], repr(err)))
		return None, errors
	return paths, errors


def set_write_paths(comp, takes, shotname):
	# get the master anim take and set writeNode length to same
	anim_take = [t for t in takes if t['layer']=='anim1']
	if not anim_take:
		anim_take = [t for t in takes if t['layer']=='anim2']
	if not anim_take:
		nuke.message('Could not find any animation takes. Can\t set write node paths.')
		return False
	anim_take = anim_take[0]

	nuke.root()['first_frame'].setValue(1)
	nuke.root()['last_frame'].setValue(anim_take['length_real'])

	qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
	qWrite_jpeg   = [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg']

	# get all file and folder paths with take_paths.get_paths
	paths, errors = get_paths(anim_take, [])
	if not paths:
		return None


	if comp:
		# set shot/output_comp paths
		output = (paths['output_comp']%1)+'/'+shotname+'_comp_v001.####.'
		qWrite_master[0]['file'].setValue(output+'dpx')
		qWrite_jpeg[0]['file'].setValue(output+'jpeg')
	else:
		# set shot/plate paths (for cleanup renders)
		# todo: what if no anim take
		plate_path = get_plate_path(anim_take, 1)
		output = plate_path.replace('v001','v002')\
		                   .replace('X1.','X1_v002.')\
		                   .replace('.%04d','.####')\
		                   .replace('.%s','')
		qWrite_master[0]['file'].setValue(output+'.exr')
		qWrite_jpeg[0]['file'].setValue(output+'.jpeg')
	return output + ' exr/jpeg'


def get_plate_path(take, exposure):
	args = take.copy_data()
	args['exposure_num'] = exposure
	paths = take_paths.get_paths(**args)
	plate_path = paths['plate_dir'] / paths['plate_name']
	return plate_path


### 2.37 pushCrop
##def load_pushcrop(args):
##	# get the main readnode in template
##	qread = [n for n in nuke.allNodes('qRead2') if n.name()=='qread_anim1'][0]
##
##	# get the write nodes
##	qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master'][0]
##	qWrite_jpeg   = [n for n in nuke.allNodes() if n.name()=='qWrite_jpeg'][0]
##
##		# set in/out on root
##	nuke.root()['first_frame'].setValue(args['NUKE_STARTFRAME'])
##	nuke.root()['last_frame'].setValue(args['NUKE_ENDFRAME'])
##
##	# set input footage on readNode
##	qread['file'].setValue(args['NUKE_INPUT'])
##	qread['first'].setValue(args['NUKE_STARTFRAME'])
##	qread['last'].setValue(args['NUKE_ENDFRAME'])
##
##	# set output paths
##	qWrite_master['file'].setValue(args['NUKE_OUTPUT_EXR'])
##	qWrite_jpeg['file'].setValue(args['NUKE_OUTPUT_JPEG'])
##
##	# select lut
##	if args['NUKE_LUT']:
##		gradeNode = [n for n in nuke.allNodes() if n.name()=='solan_grade_v001_1'][0]
##		gradeNode['Grade'].setValue(args['NUKE_LUT'])




def log(message):
	import inspect
	stack = inspect.stack()
	frameinfo = inspect.getframeinfo(stack[1][0])
	filename = frameinfo.filename.replace('\\','/')
	if 'qshot' in filename:
		filename = 'qshot/' + filename.split('/qshot/')[-1]
	if 'qload' in filename:
		filename = 'qload/' + filename.split('/qload/')[-1]
	elif 'qscripts_beta' in filename:
		filename = 'qscripts_beta/' + filename.split('qscripts_beta/qscripts/')[-1]
	elif 'qscripts_current' in filename:
		filename = 'qscripts_current/' + filename.split('qscripts_current/qscripts/')[-1]
	return '%s, line %i  - %s' % (filename, frameinfo.lineno, message)


def errorMessage(text):
	if not IS_GUI:
		print text
	else:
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

"""
import qshot.apps.sm_nuke.load_footage as load
reload(load)
load.load_footage()
"""
