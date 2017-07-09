import os, sys, time, imp, uuid

if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

_QSCRIPTS =  r'S:\pipeline\qscripts\qScripts_beta\qscripts'
sys.path.insert(0, _QSCRIPTS)
sys.path.insert(1, _QSCRIPTS + r'\packages\qrender\qrender_2_3')
import apps.qube as qb
sys.path.pop(0)

"""
# import newer api version
# this doesnt work: job submission denied - license resource nuke doesn't exist.
# sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
# import qb
# sys.path.pop(0)
"""
# FIX THIS, YOU MORON
sys.path.insert(0, _QSCRIPTS+'\packages\qrender\qrender_2_3')
import qrender
import qrender.config as rconfig
sys.path.pop(0)
#qrender = imp.load_source('qrender', _QSCRIPTS+'\packages\qrender\qrender_2_3\qrender\__init__.py')
#rconfig = imp.load_source('rconfig', _QSCRIPTS+'\packages\qrender\qrender_2_3\qrender\config.py')

import qshot
import qshot as _qshot
import qshot.programs.dragon.paths as take_paths
from qshot import Path

UUID     = str(uuid.uuid1())
CHUNKS  = 1
BLACK_FRAME = Path(r"\\smfile01\feature\solan2\black_hole\black_frame-dont_move.cr2")


def submit_denoise(take, paths, exposure=1, default_args=None,
                   five_k=False, dependencies=None):
	frameranges = _get_frameranges(take, paths)
	nuke_exe = r"S:\pipeline\programfiles\applications\Nuke9.0v9\Nuke9.0.exe"
	nukefile = paths['nuke_denoise_template']
	output = paths['plate_dir'] / paths['plate_name'][:-3]
	if five_k:
		# quick'n easy 5k hack
		nukefile = paths['nuke_denoise_template_5k']
		output = output.replace('/plate/', '/plate_5k/')
		if 'plate_5k' not in output:
			raise Exception("'plate_5k' not in output")
	output.parent.mkdir()

	jobs = []
	for framerange in frameranges:
		cmd = str((r'"%(nuke_exe)s" -t -x '
	           '-- "%(nukefile)s"  '
	           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals())
		jobname = str('solan3: denoise %s_x%s (nuke, %s)' % (take['code'],exposure, USERNAME))

		chunks = 1
		if len(framerange)==1:
			framerange_str = str(framerange[0])
		else:
			framerange_str = '%i-%i' % (framerange[0], framerange[-1])

		if len(frameranges) > 1:
			jobname += ' frames %s' % framerange_str

		args = {
		    'name':           jobname,
		    'agenda':         qb.genchunks(chunks, framerange_str),
		    ##'cpus':           6,
		    'prototype':        'cmdrange',
		    'priority':       51,
		    #'groups':         'nuke',
		    'hostorder':        '+host.comprank',
		    'reservations':   rconfig.reservations['nuke'],
		    #'notes':    'Submitted from %s\nQshot version %s' % (__file__, qshot.__detailed_version__),
		    'package': {
		        'executable':     nuke_exe,
		        'cmdline':        cmd,
		        'simpleCmdType':  'Nuke (cmdline)',
		        'useAllCores ':   1,
		        'script':         nukefile,
		        'rangeChunkSize': chunks,
		        'rangeExecution': 'chunks:%i'%chunks,
		        'range':          framerange_str,
		        'allNodes_Write': 'WriteEXR,WriteJPEG',
		        #'regex_outputPaths': r'Writing (.*).(jpg|jpeg|png) took [0-9.\-]+ seconds',
		        'regex_outputPaths': r'Writing (.*.(jpg|jpeg|png|SwedishIT)) took [0-9.\-]+ seconds',
		        ##'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds',
		        },
		    'env': {
		        #'NAP_TIME': '600', Make job run long enough for it to be killed by Qube
		        'NUKE_EXECUTE_ON_STARTUP': 'solan2_denoise',
		        'NUKE_INPUT':         str(paths['frame'].replace('%s','cr2')).replace('X%i', 'X%i'%exposure),
		        'NUKE_STARTFRAME':    str(framerange[0]),
		        'NUKE_ENDFRAME':      str(framerange[-1]),
		        'NUKE_OUTPUT_EXR':    str(output)+'.exr',
		        'NUKE_OUTPUT_JPEG':   str(output)+'.jpeg',
		        'NUKE_ROTATE':        ['0','1'][take['rotate']==180],
		        'NUKE_PATH':         'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke',
		        'NUKE_ENABLE_NODES':  ['', 'TURN'][0], # not implemented, but should work in hakke template
		        ##'NUKE_DISABLE_NODES': ['','Reformat1'][five_k],
		        'FOUNDRY_LICENSE':    '\\\\qlicense\\license\\foundry_client.lic',
		        'qshot_version':      qshot.__detailed_version__,
		        },
		}
		if 'rotate90' in take['comment']:
			args['env'].update({'NUKE_ROTATE': '1',
			                    'NUKE_ENABLE_NODES': 'TURN'})

		args['notes'] = ('{NUKE_INPUT}\n\n'
		                 'OUTPUT:\n{NUKE_OUTPUT_EXR}\n\n'
		                 'FRAMERANGE: {NUKE_STARTFRAME}-{NUKE_ENDFRAME}').format(**args['env'])
		args['notes'] += '\n\nSubmitted from %s\nQshot version %s' % (__file__, qshot.__detailed_version__)
		_add_to_args('denoise_nuke', args, default_args)

		if dependencies:
			args['dependency'] =  'link-complete-job-%s' % dependencies

		job = qb.submit(args)[0]
		jobs.append(job)
	return jobs
# G:/hakkebakke/footage/q006.5/shots/q006.5_s034.0/take/q006-5_s034-0.dgn/q006-5_s034-0_Take_anim1-t1/q006-5_s034-0_anim1-t1_X1



def submit_knerten_denoise(version):
	from qshot.api._base import resolve
	take = version = resolve('Version', version)
	framerange = [version.source_in, version.source_out]

	nuke_exe = "S:/pipeline/programfiles/applications/Nuke9Current/Nuke9.0.exe"
	nuke_exe = r'S:\pipeline\programfiles\applications\Nuke10Current\Nuke10.0.exe'
	nukefile = 'N:/knerten4/footage/templates/knerten4_denoise_template_v003_sel.nk'
	output = Path(version.pathXX()).parent+'_denoise' + '/' + Path(version.pathXX()).splitext()[0].name
	#output = paths['plate_dir'] / paths['plate_name'][:-3]
	#if five_k:
	#	# quick'n easy 5k hack
	#	nukefile = paths['nuke_denoise_template_5k']
	#	output = output.replace('/plate/', '/plate_5k/')
	#	if 'plate_5k' not in output:
	#		raise Exception("'plate_5k' not in output")
	output.parent.mkdir()

	jobs = []
	#for framerange in frameranges:
	cmd = str((r'"%(nuke_exe)s" -t -x '
           '-- "%(nukefile)s"  '
           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP') % locals())
	jobname = str('knerten4: denoise %s %s (nuke, %s)' % (version['shotname'],version['code'], 'bobby.bang'))

	chunks = 10
	if len(framerange)==1:
		framerange_str = str(framerange[0])
	else:
		framerange_str = '%i-%i' % (framerange[0], framerange[-1])

	#if len(frameranges) > 1:
	#	jobname += ' frames %s' % framerange_str

	args = {
            'name':           jobname,
            'agenda':         qb.genchunks(chunks, framerange_str),
            'prototype':      'cmdrange',
            'priority':       10,
            #'groups':         'nuke',
            'hosts':            ','.join(['stasjon%i'%i for i in (82,83,60,57,77,72,61,58,73,69,76)]),
            'hostorder':        '+host.comprank',
            'reservations':   'license_host.nuke_r=1,host.processors=1+',
            #'notes':    'Submitted from %s\nQshot version %s' % (__file__, qshot.__detailed_version__),
            'package': {
                'executable':     nuke_exe,
                'cmdline':        cmd,
                'simpleCmdType':  'Nuke (cmdline)',
                'useAllCores ':   1,
                'script':         nukefile,
                'rangeChunkSize': chunks,
                'rangeExecution': 'chunks:%i'%chunks,
                'range':          framerange_str,
                'allNodes_Write': 'WriteEXR,WriteJPEG',
                #'regex_outputPaths': r'Writing (.*).(jpg|jpeg|png) took [0-9.\-]+ seconds',
                'regex_outputPaths': r'Writing (.*.(jpg|jpeg|png|SwedishIT)) took [0-9.\-]+ seconds',
                ##'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds',
                },
            'env': {
                #'NAP_TIME': '600', Make job run long enough for it to be killed by Qube
                'NUKE_EXECUTE_ON_STARTUP': 'knerten4_denoise',
                'NUKE_INPUT':         str(version.pathXX(fullres=True)),
                'NUKE_STARTFRAME':    str(framerange[0]),
                'NUKE_ENDFRAME':      str(framerange[-1]),
                'NUKE_OUTPUT_EXR':    str(output)+'.exr',
                'NUKE_OUTPUT_JPEG':   str(output)+'.jpeg',
                'NUKE_ROTATE':        ['0','1'][take['rotate']==180],
                'NUKE_PATH':         'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke3',
                'NUKE_ENABLE_NODES':  ['', 'TURN'][0], # not implemented, but should work in hakke template
                ##'NUKE_DISABLE_NODES': ['','Reformat1'][five_k],
                'FOUNDRY_LICENSE':    '\\\\qlicense\\license\\foundry_client.lic',
                'qshot_version':      qshot.__detailed_version__,
                },
    }
	if dependencies:
		args['dependency'] =  'link-complete-job-%s' % dependencies

	args['notes'] = ('{NUKE_INPUT}\n\n'
                     'OUTPUT:\n{NUKE_OUTPUT_EXR}\n\n'
                     'FRAMERANGE: {NUKE_STARTFRAME}-{NUKE_ENDFRAME}').format(**args['env'])
	args['notes'] += '\n\nSubmitted from %s\nQshot version %s' % (__file__, qshot.__detailed_version__)
	#_add_to_args('denoise_nuke', args, default_args)

	job = qb.submit(args)
	return job
# G:/hakkebakke/footage/q006.5/shots/q006.5_s034.0/take/q006-5_s034-0.dgn/q006-5_s034-0_Take_anim1-t1/q006-5_s034-0_anim1-t1_X1


def submit_movie(take_name, exr_path, movie_path, audio, audio_offset,
                 dependencies=None, exposure=1, renderargs=None):
	audio_string = ''
	if audio:
		audio_string = ' %s -ao %s ' % (audio, audio_offset)
	rvio_command = (r'"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" '
	                r'[ "{exr_path}"  -crop 0 131 2102 1267 {audio_string} ] '
	                r'-outfps 24  -codec "avc1"  -quality 1.0  -outgamma 0.8  '
	                '-rthreads 6 -overlay frameburn .4 1 15 -resize 1280 720 -v '
	                r'-o "{movie_path}"').format(**locals())
	print 'rvio command:\n%s\n' % rvio_command
	Path(movie_path).parent.mkdir()

	jobname = str('solan3: denoise %s_x%s (rvio, %s)' % (take_name, exposure, USERNAME))

	args = {
	    'name':           jobname,
		##'cpus':           1,
		##'prototype':      'cmdline',
	    ##'priority':       30,
	    ###'groups':         'sm',
		##'reservations':  'host.processors=1+,global.rvio=1',
	    'package': {'cmdline': str(rvio_command),
	                '-v': 1,  # verbose
		            'executable':        'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe',
		            'rangeExecution':    'individual',
		            'simpleCmdType':     'RV (rvio)',
	                'regex_errors':      rconfig.get_regex_errors('rvio'),
		            'regex_highlights':  rconfig.regex_highlights['rvio'],
		            'regex_outputPaths': r'^(W|w)riting (.*mov)$',
	                'qshot_version':     qshot.__detailed_version__,
		        },
	    'notes': ('{exr_path}\n\n'
	              'OUTPUT:\n{movie_path}\n\n'
	              'COMMAND:\n{rvio_command}').format(**locals())
	    }
	if dependencies:
		args['dependency'] =  'link-complete-job-%s' % dependencies
		args['notes'] += '\n\ndependency: %i' % dependencies

	_add_to_args('denoise_rvio', args, renderargs)

	return qb.submit(args)[0]


def submit_qshot(projectname, take_name, step='denoise',
                 dependencies=None, exposure=1, renderargs=None,
                 parent_jobs=None):
	uuid = UUID

	cmdline = ('"%s"' % qshot.PYTHON +\
	           r' "c:\qvisten_pipeline\qshot_64\qshot\sm\footage\scan_footage.py"' +\
	           " denoise {projectname} x {take_name} {uuid}/{parent_jobs}").format(**locals())
	jobname = str('solan3: denoise %s_x%s (qshot, %s)' % (take_name, exposure, USERNAME))

	args = {
	    'name':      jobname,
		'cpus':      1,
		'prototype': 'cmdline',
	    'priority':  20,
	    'groups':    'sm',
	    #'notes':     cmdline,
	    'env': {'qshot_version': qshot.__detailed_version__},
		'package':   {'cmdline': str(cmdline),
	                  '-v': 1,  # verbose
	                  'rangeExecution': 'individual'
		        }}
	if dependencies:
		if not isinstance(dependencies, list):
			dependencies = [dependencies]
		args['dependency'] = ''
		for dep in dependencies:
			args['dependency'] +=  'link-complete-job-%s,' % dep
		#args['notes'] += '\n\ndependency: %s' % dependencies

	_add_to_args('denoise_qshot', args, renderargs)

	return qb.submit(args)[0]



def _add_to_args(what, args, default_args):
	"""
	Add default render parameters to ``args``.

	First default_args - which usually contains prod_custom/dept/seq etc.
	Then ``rconfig.qube_defaults[what]`` - eg *denoise_nuke*, *denoise_rvio*.

	Also converts all unicode strings to string"""
	for k,v in default_args.items():
		if k!='package_defaults' and k not in args:
			args[k] = v

	for k,v in default_args['package_defaults'].items():
		if k not in args['package']:
			args['package'][k] = v
			args[k] = v # stupid man, where does prod_show etc go?

	# S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_3\qrender\config.py
	if what in rconfig.qube_defaults:
		for k,v in rconfig.qube_defaults[what].items():
			if k not in args:
				args[k] = v

	for argdict in (args, args['package'], args.get('env',{})):
		for k, v in argdict.items():
			if isinstance(v, unicode):
				argdict[k] = str(v)
			if isinstance(k, unicode):
				argdict[str(k)] = argdict.pop(k)


def _get_frameranges(take, paths):
	"""
	If this is a X2/X3/etc take, check the real frame range on disk, as the
	DOP may have chosen to only shoot a subrange of the take with multiple
	exposures"""
	import qshot.lib.helpers as h
	files = paths['exposure_dir'].files('*.cr2')
	framenums = map(int, [f.splitnum()[1] for f in files])
	frameranges = h.group_ranges(framenums)
	return frameranges



def submit(take,
           nuke = True, rvio = True, qshot = True,
           exposures = None, five_k = False,
           dependencies = None,
           local_take = True):
	take = _qshot.compatibility.entity_dict(take)
	if not exposures:
		if take['exposures']:
			exposures = [x+1 for x in range(take['exposures'])]
		else:
			exposures = [1]

	default_render_args = {
##	    'omitgroups':     'hq',
##	    'agenda_timeout': 120,
##	    'retrysubjob':     -1,
##	    'retrywork_delay':  5,
##	    'retrywork':       -1,
##	    'callbacks': [{'code': 'fail-subjob-self',
##	                   'language': 'qube',
##	                   'triggers': 'timeout-subjob-self-*'},
##	                  {'code': 'fail-work-self',
##	                   'language': 'qube',
##	                   'triggers': 'timeout-work-self-*'}],
	    'package_defaults': {
	        'prod_show':      str(take.get('projectname','')),
	        'prod_seq':       str(take.get('seqname','')),
	        'prod_shot':      str(take.get('shotname','')),
	        'prod_dept':      'denoise',
	        'prod_custom3':   'Take:%i' % take.get('id',''),
	        'prod_custom4':   'Shot:%s' % take.get('Shot>id', '')}}

	jobs = []
	for exposure in exposures:
		args = take.copy()
		args['exposure_num'] = exposure
		if not local_take:
			# Take.moved may currently be False - meaning it resides on the local
			# shoot machine. But the denoise jobs are preceeded by a move job, so
			# by the time the job runs, it has already been moved to the server.
			args['moved'] = True
		paths = take_paths.get_paths(**args)
		movie_path = paths['editorial_dir'] / 'shots/comp/%s_comp.mov' % paths['shotname']

		# Add audio. This doesnt work when using default gui command,
		# but guess we dont need it anyway
		##try:
		##	audio = take['shots'][0]['audio']
		##	if ':' not in audio:
		##		audio = '%s/%s' % (take['project']['path_root'], take['shots'][0]['audio'])
		##	audio = audio.replace('[Vo|VoMu]', 'VoMu')
        ##
		##	audio_offset = take['shots'][0]['audio_offset'] or 0
		##	audio_offset = audio_offset / -24
		##except:
		##	audio, audio_offset = '', 0
        ##
		##if not Path(audio).exists():
		##	audio, audio_offset = '', 0
		audio, audio_offset = '', 0

		if nuke:
			# SUBMIT NUKE JOB
			jobs_nuke = submit_denoise(take, paths, exposure, default_render_args,
			                           five_k=five_k, dependencies=dependencies)
			if jobs_nuke in (False, []):
				continue
			jobs.extend([j['id'] for j in jobs_nuke])
			job_nuke = jobs_nuke[0]
			nuke_job_id = job_nuke['id']
		else:
			nuke_job_id = None

		if exposure == 1:
			if rvio and 'anim1' in take['code'] and not five_k:
				# SUBMIT RVIO JOB
				exr_frame = paths['plate_dir'] / paths['plate_name'].replace('%s','jpeg')
				job_rvio  = submit_movie(take['code'], exr_frame, movie_path,
			                             audio, audio_offset,
				                         dependencies = nuke_job_id,
			                             renderargs = default_render_args)
				rvio_job_id = job_rvio['id']
				jobs.append(rvio_job_id)
			else:
				rvio_job_id = None

			if qshot:
				# SUBMIT QSHOT JOB
				job_qshot = submit_qshot(take['projectname'], take['code'],
			                             dependencies = nuke_job_id,
			                             exposure = exposure,
			                             renderargs = default_render_args,
				                         parent_jobs = ('nuke:%s/rvio:%s'
				                                        % (nuke_job_id,rvio_job_id)))
				jobs.append(job_qshot['id'])
	return jobs



##if __name__=='__main__':
##	"""
##	import qshot.api as api
##	takes = api.find('Take', id=[4310, 4334])
##	for take in takes.data:
##		submit(take, nuke=True, rvio='anim' in take['code'], qshot=True)
##	"""
##
##	TAKE = {'id': 4357,
##	        'code': 'q006.5_s048.0_anim1_t1',
##	        'exposures': 1,
##	        'rotate': 0,
##	        'project': {'code': u'hakkebakke',
##	                    'path_root': 'G:/hakkebakke',
##	                    'id': 958,},
##	        'projectname': u'hakkebakke',
##	        'seqname': u'q007.0',}
##
##	submit(TAKE, nuke=True, rvio=False, qshot=False)#rvio='anim' in take['code'], qshot=True)
##if __name__=='__main__':
##	import qshot.api.find as api_find
##	takes = api_find.fancyfind('Take', id=[4310, 4334])
##	for take in takes.data:
##		submit(take, nuke=True, rvio='anim' in take['code'], qshot=True)
##
####	takes = api_find.fancyfind('Take',
####                               projectname='hakkebakke',
####                               status = ['Resized','Denoised'],
####                               joinedload=['shots'])
####	for take in takes.data:
####		if take['code'].startswith('q002.0') or take['code'].startswith('q009.0'):
####			continue
####		#if take['code'] in CLEAN or take['code'] in ANIM:
####		#	continue
####		print '-*-'*50
####		print take['code']
####		submit(take, nuke=True, rvio='anim' in take['code'], qshot=True)
####		#submit(takes.data[0], nuke=True, rvio='anim' in take['code'], qshot=False)



# to execute inside Nuke:
"""
# 3.0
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

qshot.USERNAME = os.getenv('USER',os.getenv('qshot.USERNAME'))
UUID = str(uuid.uuid1())
CHUNKS = 10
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


if __name__=='__main__':
	submit_knerten_denoise(59373)
