import os, sys
import datetime as dt
import pprint

sys.path.append(r'S:\pipeline\qscripts\qrender\qrender_2.7')
sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')

import qshot
import qshot.programs.qube._qb as qb
from studio.render_settings import RvioBatch as RVBATCH
from qshot import Path
import templates as tpl

import qshot.loggers2 as lg
LOG = lg.getLogger(lg.getLogName(__file__))
import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.apps.export_movie')
loggers.setLevel(1)

def PRINT(x):
	print(x)
	LOG._log(loggers.INFO, x, ())
	sys.stdout.flush()

def add_timeout(args):
	LOG.nag('Add timeout')
	args.update({
		'callbacks': [{'language': 'qube',
		               'triggers': 'timeout-work-self-*',
		               'code': 'fail-work-self'}],
		'agendatimeout': 1
	})

def submit_batch_command(what='create', projectname='', qube=True, entries=None,
                         execute_local=False, renderargs=None):
	"""
	Write a batch file for rendering multiple movies with just one Qube job.

	[{'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2017-03-22\\22\\caff8770-0f4a-11e7-ae77-180373326c4f.rv  -outfps 25  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\knerten4\\editorial\\sequences\\q001.0\\shots\\shoot\\q001.0_s001.0_shoot.mov"',
	  'movie': 'N:/knerten4/editorial/sequences/q001.0/shots/shoot/q001.0_s001.0_shoot.mov',
	  'movie_date': datetime.datetime(2017, 3, 22, 22, 57, 46, 2),
	  'shot_code': u'q001.0_s001.0',
	  'shot_id': 30446L,
	  'version_code': u'q001.0_s001.0_shoot_SC1A_2S001',
	  'version_id': 67498L},
	"""
	# export_quicktime > do_submit  > submit_batch_command
	msg = ("submit_batch_command('{what}', '{projectname}', qube={qube}, entries=<{num} commands>)"
	       .format(num=len(entries), **locals()))
	LOG.notice(msg); print(msg)
	if not entries:
		print('No jobs defined. Aborting.')
		LOG.warn('No jobs defined. Aborting.')
		return None, None, None

	# backw compatibility fix
	for entry in entries:
		if 'movie' in entry:
			LOG.nag('movie argument in entry')
			entry['output'] = entry.pop('movie')

	batchfile = Path(r'S:\pipeline\qube\qube_batch\quicktime_export.py').append_date(now=True)
	PRINT('batchfile: %s' % batchfile)

	command_string = pprint.pformat(entries)
	command_string = command_string.replace("<<<COMMAND_END>>>\'", "'.format(**FLAGS)")

	if qube:
		batchfile.write(template)
	else:
		raise NotImplemented('Local Rvio submit is currently disabled')
		batchfile.write(template)

	if len(entries)==1:
		range_str = '0'
	else:
		range_str = '%i-%i' % (0, len(entries)-1)
	##instances = [len(entries), 5][len(entries)>5]
	if execute_local:
		bat = Path(batchfile.replace('.py', '.bat'))
		bat.write(r'C:\python27\python.exe %s' % batchfile)
		PRINT('\nExecute bat file: %s' % bat)
		#bat.startfile()
		return batchfile, bat

	if projectname:
		projectname += ': '

	if qube:
		_LOG.debug('Submit job to Qube')
	text = (tpl.BATCH_TEMPLATE_QUBE.replace('<<<BATCH_COMMANDS>>>', command_string)
	                               .replace('<<<QSHOT_VERSION>>>', qshot.__version__)
                                   .replace('THIS_FILE', __file__))
		ARGS = {
	        'name': ('%sqshot_batch_rvio (%s - %s %i versions)'\
	                 % (projectname, qshot.LoggedInUser.name, what, len(entries))),
		    'agenda':    qb.genchunks(1, range_str),
		    'cpus':           [len(entries), 5][len(entries)>5],
		    'env': {
		        'RVIO': 'C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe',
		        'RV_CODEC': 'libx264',
		        'RV_OUTPARAMS': 'pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0',
		        'RV_QUALITY': '0.9',
		        'RV_OUTFPS': '24',
		        'RV_OUTGAMMA': '0.8',
		    },
		    #'prod_show':     projectname,
	        'notes':         '\n'.join([x['output'] for x in entries]),
	        'package' : {
	            'cmdline':          str(('%s %s QB_FRAME_NUMBER extra_argument_test'
	                                     % (qshot._PYTHON,batchfile))),
	            'priority':         30,
	            'padding':          0,
	            'range':            range_str,
	            '# SUBMITTED_FROM': str(__file__),
	            '# QSHOT_VERSION': str(qshot.__detailed_version__)
	        }
	    }
		if renderargs:
			LOG.debug('Override Qube args with custom renderargs')
			ARGS['package'].update(renderargs.pop('package', {}))
			ARGS.update(renderargs)
		RVBATCH.add_defaults(ARGS)

		job = qb.submit(ARGS)[0]
		PRINT("Submitted batch file to Qube: '%s'" % batchfile, lg.INFO)
		PRINT('Qube job: %i' % job['id'])
		return batchfile, job
	else:
		return batchfile, None


def submit_rvio_to_qube(projectname, cmd):
	"""Submit individual Rvio jobs to Qube:"""
	from qrender import config as rconfig
	output = cmd.split('"')[-2]
	name = Path(output).stem
	Path(output).parent.mkdir()

	command = str(cmd)
##    if '.dpx' in cmd:
##        # solan dpx hack
##        command = command.replace('\\','/')
##        command = command.replace('.mov', '-dpx.mov')
##        #command = command.replace('/sequences/','/dpx/')

	ARGS = {
	    'name': '%s-%s-(rvio)' % (projectname, name),
	    'cpus':         1, # ?
	    'groups':       'rvio',
	    'omitgroups':   'sm',#['sm','hq'][projectname=='solan2'],# yeah yeah watev
	    'prototype':    'cmdline',
	    'priority':     20,
	    'reservations': 'host.processors=1+,global.rvio=1',
	    'callbacks':    [{'language': 'qube',
	                      'triggers': 'timeout-work-self-*',
	                      'code': 'fail-work-self'}],
	    'agendatimeout': 1,
	    'prod_show': projectname,
	    #'agenda':   None, # qb.genchunks(1, '1'), # don't split job
	    'package': {'-o':         cmd.split('"')[-2],
	                '-codec':     cmd.codec,
	                '-quality':   cmd.quality,
	                '-outfps':    cmd.outfps,
	                #'-overlay':   self._get_overlay(frameburn),# temp hack
	                '-rthreads':  cmd.rthreads,
	                '-outgamma':  cmd.outgamma,
	                #'-outres':    cmd.outres,
	                '-v': 1,  # verbose
	                'cmdline': command,
	                'executable':        cmd.executable,
	                #'input':             '[%s]' % cmd.split('[ ')[1].split(' ]')[0],
	                'rangeExecution':    'individual',
	                'simpleCmdType':     'RV (rvio)',
	                'regex_errors':      rconfig.get_regex_errors('rvio'),
	                'regex_highlights':  rconfig.regex_highlights['rvio'],
	                'regex_outputPaths': rconfig.regex_outputPaths['rvio'],
	                #'agendatimeout': 44,
	                }}
	# retrysubjob retrywork retrywork_delay
	try:
		# eventually we'll make it possible to resubmit these jobs in qube, but it
		# doesnt work yet
		ARGS['resize'] = cmd.outres.strip()[8:]
	except:
		pass
	for k, v in ARGS.items():
		if isinstance(v, unicode):
			ARGS[k] = str(v)
	for k, v in ARGS['package'].items():
		if isinstance(v, unicode):
			ARGS['package'][k] = str(v)
	LOG.debug('Do submit job to Qube')
	job = qb.submit(ARGS)[0]

	return job

if __name__=='__main__':
	entries = [{'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_jo\\2015-09-07\\13\\a58041f0-5557-11e5-b998-d4bed993c8ff.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6   -v  -o "\\\\qfiLe01\\feature\\hakkebakke\\editorial\\sequences\\q022.0\\shots\\animatic\\q022.0_s007.0_animatic.mov"',
		        'output': 'N:/hakkebakke/editorial/sequences/q022.0/shots/animatic/q022.0_s007.0_animatic.mov',
		        'movie_date': None,
		        'shot_code': u'q022.0_s007.0',
		        'shot_id': 25643L,
		        'version_code': u'q022.0_animatic1_v001',
		        'version_id': 38640L},]
	submit_batch_command('create', 'hakkebakke', True, entries)