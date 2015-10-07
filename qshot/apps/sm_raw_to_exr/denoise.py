"""
Contains scripts for converting raw frames to exr, using Adobe DNG
Converter and ImageMagick. This is deprecated, as doing the whole thing with
Nuke is more practical, now that Nuke supports raw.
"""

import os, sys, time, imp, uuid, socket
if socket.gethostname()=='knut' and '-dev' in __file__:
	class FakeQube:
		def submit(self, args):
			args = args.copy()
			args['id'] = -1
			return [args]
		def genchunks(self, *args, **kwargs):
			return 'XXX'
	qb = FakeQube()
else:
	sys.path.insert(0, r'S:\pipeline\qscripts\qScripts_beta\qscripts')
	import apps.qube as qb
	sys.path.pop(0)

try:
	from qrender import config as rconfig
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	from qrender import config as rconfig

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
import qshot.programs.dragon.paths as take_paths
from qshot import Path

USERNAME = os.getenv('USERNAME',os.getenv('USER'))
UUID = str(uuid.uuid1())
CHUNKS = 10

"""
GUI DENOISE

from qshot.api.find import fancyfind
take = fancyfind('Take', code='q200.0_s005.0_anim1_t2', projectname='hakkebakke').data[0]
import qshot.programs.dragon.paths as take_paths


args = take.copy()
args['exposure_num'] = 1
paths = take_paths.get_paths(**args)
exr_frame = paths['plate_dir'] / paths['plate_name'].replace('%s','jpeg')
output = paths['plate_dir'] / paths['plate_name'][:-3]
q200 = 'q200' in take['code']
print {
    'NUKE_EXECUTE_ON_STARTUP': 'solan2_denoise',
    'NUKE_INPUT':       str(paths['frame'].replace('%s','cr2')),
    'NUKE_STARTFRAME':  '1',
    'NUKE_ENDFRAME':    str(take['length_real']),
    'NUKE_OUTPUT_EXR':  str(output)+'.exr',
    'NUKE_OUTPUT_JPEG': str(output)+'.jpeg',
    'NUKE_ROTATE':      ['0','1'][take['rotate']==180],
    'NUKE_ENABLE_NODES': ['', 'TURN'][q200],
    'NUKE_DISABLE_NODES': ''
}

nuke.scriptClear()
nuke.scriptOpen('C:/qvisten/solan2/footage/templates/solan2_denoise_template_v002.nk')

"""
BLACK_FRAME = Path(r"\\smfile01\feature\solan2\black_hole\black_frame-dont_move.cr2")

def get_framerage(take, paths):
	"""If this is a X2/X3/etc take, check the real frame range on disk, as the
	DOP may have chosen to only shoot a subrange of the take with multiple
	exposures"""
	import qshot.lib.helpers as h
	files = paths['exposure_dir'].files('*.cr2')
	framenums = map(int, [f.splitnum()[1] for f in files])
	framerages = h.group_ranges(framenums)
	return framerages

# G:/hakkebakke/footage/q006.5/shots/q006.5_s034.0/take/q006-5_s034-0.dgn/q006-5_s034-0_Take_anim1-t1/q006-5_s034-0_anim1-t1_X1

FIVE_K = False
def submit_denoise(take, paths, exposure=1):
	framerages = get_framerage(take, paths)
	nuke_exe = 'S:/pipeline/programfiles/applications/Nuke8.0v6/Nuke8.0.exe'
	nukefile = "C:/qvisten/solan2/footage/templates/solan2_denoise_template_v002.nk"
	output = paths['plate_dir'] / paths['plate_name'][:-3]
	if FIVE_K:
		# HACK HACK HACK
		output = output.replace('/plate/', '/plate_5k/')
		if 'plate_5k' not in output:
			raise Exception('5k')
	output.parent.mkdir()

	jobs = []
	for framerage in framerages:
		cmd = str((r'"%(nuke_exe)s" -t -x '
	           '-- "%(nukefile)s"  '
	           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals())
		jobname = str('hakke: denoise %s_x%s (nuke, %s)' % (take['code'],exposure, USERNAME))
		q200 = 'q200' in take['code']
		chunks = [CHUNKS,3][q200]
		if len(framerage)==1:
			RAGE = str(framerage[0]) # RAGE is not a typo!
		else:
			RAGE = '%i-%i' % (framerage[0], framerage[-1])

		if len(framerages) > 1:
			jobname += ' frames %s' % RAGE

		args = {
			    'name':           jobname,
			    'agenda':         qb.genchunks(chunks, RAGE),
			    'agenda_timeout': 60,
			    'retrysubjob':    [5,0][q200],
			    'retrywork':      [5,0][q200],
			    'cpus':           6,
			    'prototype':      'cmdrange',
			    'priority':       35,
			    'groups':         'nuke',
			    'omitgroups':     'hq',
			    'label':          UUID,
			    'prod_show':      'hakkebakke',
			    'hostorder':      '+host.cores.avail1',
			    'reservations':  'host.processors=1+,global.nuke=1'
		}
		package =  {
			        'executable':     nuke_exe,
			        'cmdline':        cmd,
			        'simpleCmdType':  'Nuke (cmdline)',
			        'script':         nukefile,
			        'rangeChunkSize': chunks,
			        'rangeExecution': 'chunks:%i'%chunks,
			        'range':          RAGE,
			        'allNodes_Write': 'WriteEXR,WriteJPEG'
			        }
		env = {
            'NUKE_EXECUTE_ON_STARTUP': 'solan2_denoise',
            'NUKE_INPUT':       str(paths['frame'].replace('%s','cr2')),
            'NUKE_STARTFRAME':  str(framerage[0]),
            'NUKE_ENDFRAME':    str(framerage[-1]),
            'NUKE_OUTPUT_EXR':  str(output)+'.exr',
            'NUKE_OUTPUT_JPEG': str(output)+'.jpeg',
            'NUKE_ROTATE':      ['0','1'][take['rotate']==180],
            'NUKE_PATH':       'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke',
            'NUKE_ENABLE_NODES': ['', 'TURN'][q200],
            'NUKE_DISABLE_NODES': ['','Reformat1'][FIVE_K],
            'FOUNDRY_LICENSE': '\\\\qlicense\\license\\foundry_client.lic'}
		package.update(env)
		args['package'] = package
		args['env'] = env
		jobs.append(qb.submit(args)[0])
	return jobs


def submit_movie(take_name, exr_path, movie_path, audio, audio_offset,
                 dependency=None, exposure=1):
	audio_string = ''
	if audio:
		audio_string = ' %s -ao %s ' % (audio, audio_offset)
	RVIO_MOV = (r'"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" '
		         r'[ "{exr_path}"  -crop 0 131 2102 1267 {audio_string} ] '
		         r'-outfps 24  -codec "avc1"  -quality 1.0  -outgamma 0.8  '
	             '-rthreads 6 -overlay frameburn .4 1 15 -resize 1280 720 -v '
		         r'-o "{movie_path}"').format(**locals())
	print 'rvio command:\n%s\n' % RVIO_MOV
	Path(movie_path).parent.mkdir()

	jobname = str('hakke: denoise %s_x%s (rvio, %s)' % (take_name, exposure, USERNAME))
	args = {
	    'name':           jobname,
		'cpus':           1,
	    'agenda_timeout': 120,
	    'retrysubjob':    5,
	    'retrywork':      5,
		'prototype':      'cmdline',
	    'priority':       30,
	    'groups':         'sm',
	    'label':          UUID,
	    'prod_show':      'hakkebakke',
		'reservations':  'host.processors=1+,global.rvio=1',
	    'package': {'cmdline': str(RVIO_MOV),
	                '-v': 1,  # verbose
		            'executable':        'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe',
		            'rangeExecution':    'individual',
		            'simpleCmdType':     'RV (rvio)',
		            'regex_errors':      rconfig.get_regex_errors('rvio'),
		            'regex_highlights':  rconfig.regex_highlights['rvio'],
		            'regex_outputPaths': rconfig.regex_outputPaths['rvio']
		        }}
	if dependency:
		args['dependency'] =  'link-complete-job-%s' % dependency
	return qb.submit(args)[0]


def submit_qshot(projectname, take_name, step='denoise', dependencies=None, exposure=1):
	uuid = UUID
	cmdline = (qshot.QSHOT_SERVER + "qshot/programs/dragon/scan_scene.py "
	           '{projectname} {take_name} denoise {uuid}').format(**locals())
	jobname = str('hakke: denoise %s_x%s (qshot, %s)' % (take_name, exposure, USERNAME))

	args = {
	    'name':          jobname,
		'cpus': 1,
	    'agenda_timeout': 120,
	    'retrysubjob':    5,
	    'retrywork':      5,
		'prototype':     'cmdline',
	    'priority':       20,
	    'groups':         'sm',
	    'label':          UUID,
	    'prod_show':      'hakkebakke',
		'package': { 'cmdline': str(cmdline),
	                '-v': 1,  # verbose
		            'rangeExecution': 'individual'
		        }}
	if dependencies:
		if not isinstance(dependencies, list):
			dependencies = [dependencies]
		args['dependency'] = ''
		for dep in dependencies:
			args['dependency'] +=  'link-complete-job-%s,' % dep
	return qb.submit(args)[0]


def submit(take, nuke=True, rvio=True, qshot=True, exposures=None):
	if not exposures:
		if take['exposures']:
			exposures = [x+1 for x in range(take['exposures'])]
		else:
			exposures = [1]

	jobs = []
	# G:\hakkebakke\footage\q006.5\shots\q006.5_s034.0\take\q006-5_s034-0.dgn\q006-5_s034-0_Take_anim1-t1\q006-5_s034-0_anim1-t1_X1
	# G:\hakkebakke\footage\q006.5\shots\q006.5_s034.0\take\q006-5_s034-0.dgn\q006-5_s034-0.dgn\q006-5_s034-0_Take_anim1-t1\q006-5_s034-0_anim1-t1_X1
	for exposure in exposures:
		args = take.copy()
		args['exposure_num'] = exposure
		paths = take_paths.get_paths(get**args)
		movie_path = paths['editorial_dir'] / 'shots/comp/%s_comp.mov' % paths['shotname']

		audio = '%s/%s' % (take['project']['path_root'], take['shots'][0]['audio'])
		audio = audio.replace('[Vo|VoMu]', 'VoMuFx')

		audio_offset = take['shots'][0]['audio_offset'] or 0
		audio_offset = audio_offset / -24

		exr_frame = paths['plate_dir'] / paths['plate_name'].replace('%s','jpeg')

		if nuke:
			jobs_nuke = submit_denoise(take, paths, exposure=exposure)
			if jobs_nuke in (False, []):
				continue
			jobs.extend([j['id'] for j in jobs_nuke])
			job_nuke = jobs_nuke[0]

			if exposure == 1: # todo: what if x2 s main?
				if rvio and 'anim1' in take['code']:
					job_rvio  = submit_movie(take['code'], exr_frame, movie_path,
						                     audio, audio_offset, job_nuke['id'])
					jobs.append(job_rvio['id'])
				if qshot:
					job_qshot = submit_qshot('hakkebakke', take['code'],
						                     dependencies=job_nuke['id'],
						                     exposure=exposure)
					jobs.append(job_qshot['id'])
		else:
			if rvio and exposure == 1 and 'anim1' in take['code']:
				job_rvio  = submit_movie(take['code'], exr_frame, movie_path,
					                     audio, audio_offset)
				jobs.append(job_rvio['id'])
			if not q200 and qshot:
				job_qshot = submit_qshot('hakkebakke', take['code'],
				                         exposure=exposure)
				jobs.append(job_qshot['id'])
	return jobs

if __name__=='__main__':
	import qshot.api.find as api_find
	takes = api_find.fancyfind('Take', id=[4310, 4334])
	for take in takes.data:
		submit(take, nuke=True, rvio='anim' in take['code'], qshot=True)

##	takes = api_find.fancyfind('Take',
##                               projectname='hakkebakke',
##                               status = ['Resized','Denoised'],
##                               joinedload=['shots'])
##	for take in takes.data:
##		if take['code'].startswith('q002.0') or take['code'].startswith('q009.0'):
##			continue
##		#if take['code'] in CLEAN or take['code'] in ANIM:
##		#	continue
##		print '-*-'*50
##		print take['code']
##		submit(take, nuke=True, rvio='anim' in take['code'], qshot=True)
##		#submit(takes.data[0], nuke=True, rvio='anim' in take['code'], qshot=False)
