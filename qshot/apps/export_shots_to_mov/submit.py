import os, sys
import datetime as dt
import pprint

sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')

import qshot
from qshot import Path
import qshot.programs.qube._qb as qb
from studio.render_settings import RvioBatch as RVBATCH
import templates as tpl
import qshot.programs.rv.rv as qs_rv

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

	[{'command': ('"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe"'
	              ' S:\\pipeline\\qube\\temp\\rv_jo\\2017-03-22\\22\\caff8770-0f4a-11e7-ae77-180373326c4f.rv'
	              ' -outfps 25  -codec "avc1"  -quality 0.9  -outgamma 1.0  -rthreads 6   -v'
	              ' -o "\\\\qfiLe02\\knerten4\\editorial\\sequences\\q001.0\\shots\\shoot\\q001.0_s001.0_shoot.mov"'),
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

	##command_string = (command_string.replace("<COMMAND_END>\'", "'.format(**os.environ.data)")
	##				                .replace("rv {CODEC}", "rv '+\\\n                   '{CODEC}")
	##				                .replace("-o ", "'+\\\n                   '-o "))
	command_string = command_string.replace("<COMMAND_END>\'", "'.format(**FLAGS)")

	text = (tpl.BATCH_TEMPLATE_QUBE.replace('<BATCH_COMMANDS>', command_string)
	                               .replace('<QSHOT_VERSION>', qshot.__version__)
                                   .replace('<THIS_FILE>', __file__.replace('.pyc', '.py'))
	                               .replace('<RV_OUTFPS>', str(entry.get('fps', qshot.constants.FPS_DEFAULT)))
								   .replace('<ENVIRONMENT_VARIABLES>', get_envs(entries[0], as_text=True, indent=4)))
	batchfile.write(text)

	if execute_local:
		#bat = Path(batchfile.replace('.py', '.bat'))
		#bat.write(r'C:\python27\python.exe %s' % batchfile)
		#PRINT('\nExecute bat file: %s' % bat)
		#bat.startfile()
		os.system('start python %s' % batchfile)
		return batchfile, None

	elif qube:
		LOG.debug('Submit job to Qube')
		if len(entries)==1:
			range_str = '0'
		else:
			range_str = '%i-%i' % (0, len(entries)-1)

		if projectname:
			projectname += ': '

		jobname = ('%sqshot_batch_rvio (%s - %s %i versions)'\
	                 % (projectname, qshot.LoggedInUser.name, what, len(entries)))
		LOG.debug('Job name: %s' % jobname)
		ARGS = {
	        'name': str('%sqshot_batch_rvio (%s - %s %i versions)'\
		                % (projectname, qshot.LoggedInUser.name, what, len(entries))),
		    'agenda':    qb.genchunks(1, range_str),
		    'cpus':           [len(entries), 5][len(entries)>5],
		    'env':      get_envs(entry),
		    #'prod_show':     projectname,
	        'notes':         '\n'.join([x['output'] for x in entries]),
		    'requirements': 'host.os=winnt',
	        'package' : {
	            'cmdline':          str('%s %s QB_FRAME_NUMBER'
		                                 % (qshot._PYTHON, batchfile)),
	            'priority':         30,
	            'padding':          0,
	            'range':            range_str,
	            '# SUBMITTED_FROM': str(__file__),
	            '# QSHOT_VERSION':  str(qshot.__version__)
	        }
	    }
		if renderargs:
			LOG.debug('Override Qube args with custom renderargs')
			ARGS['package'].update(renderargs.pop('package', {}))
			ARGS.update(renderargs)
		RVBATCH.add_defaults(ARGS)

		job = qb.submit(ARGS)[0]
		PRINT("Submitted batch file to Qube: '%s'" % batchfile)
		PRINT('Qube job: %i' % job['id'])
		return batchfile, job
	else:
		return batchfile, None

def get_envs(entry, as_text=False, indent=0):
	"""Environment variables are hard coded into the submit.py file - for use
	when running in standalone mode. When jobs are submitted on the farm, we
	pass the vars with the job.

	Note that in standalone mode, movs in one job must all have the same framerate
	"""
	# Environment variables
	envs = {
		# the command that is executed contains env vars that are resolved with these:
		'RVIO':     'C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe',
		'CODEC':    'libx264',
		'OUTPARAMS': 'pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0',
		'QUALITY':   str(qs_rv.RV_DEFAULTS['quality']),
		'OUTFPS':    str(entry.get('fps', qshot.constants.FPS_DEFAULT)),
		'OUTGAMMA':  str(qs_rv.RV_DEFAULTS['outgamma']),
	}
	if as_text:
		return ' %s' % pprint.pformat(envs, indent=indent)[1:-1]
	else:
		return envs

if __name__=='__main__':
	qb.genchunks(1, '1-5')
	entries = [{'command': '"{RVIO}" '+ qshot.STORAGE+'\\animando\\rv\\rv_jo\\2018-10-17\\00\\e07e0b1e-d191-11e8-991d-1860247dfd52.rv {CODEC} {OUTPARAMS} {OUTGAMMA} {QUALITY} {OUTFPS} -rthreads 6   -v  -o "\\\\qfile02.qvisten.no\\pipeline\\pipeline\\test_projects\\qshot_test_project\\dailies\\2018-10-16\\q046.0_s001.0_render.mov"<COMMAND_END>',
	            'delete_existing': False,
	            'movie': 'S:/pipeline/test_projects/qshot_test_project/dailies/2018-10-16/q046.0_s001.0_render.mov',
	            'movie_date': None,
	            'shot_code': u'q046.0_s001.0',
	            'shot_id': 35663L,
	            'version_code': u'q046.0_s001.0_render_main-v009',
	            'version_id': 92467L},
	           {'command': '"{RVIO}" '+ qshot.STORAGE+'\\animando\\rv\\rv_jo\\2018-10-17\\00\\e07fdfe1-d191-11e8-84c0-1860247dfd52.rv {CODEC} {OUTPARAMS} {OUTGAMMA} {QUALITY} {OUTFPS} -rthreads 6   -v  -o "\\\\qfile02.qvisten.no\\pipeline\\pipeline\\test_projects\\qshot_test_project\\dailies\\2018-10-16\\q046.0_s002.0_render.mov"<COMMAND_END>',
	            'delete_existing': False,
	            'movie': 'S:/pipeline/test_projects/qshot_test_project/dailies/2018-10-16/q046.0_s002.0_render.mov',
	            'movie_date': None,
	            'shot_code': u'q046.0_s002.0',
	            'shot_id': 35664L,
	            'version_code': u'q046.0_s002.0_render_main-v006',
	            'version_id': 92470L},]
	submit_batch_command('create', 'hakkebakke', qube=False, entries=entries)

	# C:\qvisten_pipeline\programfiles\rv\src\python\sgtk\bundle_cache\manual\tk-core\v1.0.33\python;c:\qvisten_pipeline\qshot-dev;S:\pipeline\qscripts\studio\studio-dev
