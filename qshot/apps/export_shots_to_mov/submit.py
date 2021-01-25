from __future__ import print_function as _print_function
import os, sys
import pprint

sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')

import qshot
from qshot import Path
import qshot.programs.qube._qb as qb
from studio.render_settings import RvioBatch as RVBATCH
import qshot.programs.rv.rv as qs_rv

import qshot.loggers2 as lg
LOG = lg.getLogger(lg.getLogName(__file__))
import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.apps.export_movie')
loggers.setLevel(1)

TEMPLATE_PATH =  __file__.replace('.pyc', '.py').replace('submit.py', '_template.py')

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
						 execute_local=False, execute_local_main_thread=False,
						 renderargs=None, dry_run=False):
	"""
	Write a batch file for rendering multiple movies with just one Qube job.

	[{'command': ('"rvio session.rv'
	              ' -outfps 25  -codec "avc1"  -quality 0.9  -outgamma 1.0 -rthreads 6 -v'
	              ' -o "/production/movie.mov"'),
	  'movie': '/production/movie.mov',
	  'movie_date': datetime.datetime(2017, 3, 22, 22, 57, 46, 2),
	  'shot_code': u'q001.0_s001.0',
	  'shot_id': 30446,
	  'version_code': u'q001.0_s001.0_shoot_SC1A_2S001',
	  'version_id': 67498}

	With the exception of `command` and `movie`, nothing in the dict is actually in use at this point
	"""
	# export_quicktime > do_submit  > submit_batch_command
	msg = ("submit_batch_command('{what}',` '{projectname}', qube={qube}, entries=<{num} commands>)"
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
			entry['output'] = entry.pop('movie') # yes it is, 2020-01-21

	batchfile = Path(r'S:\pipeline\qube\qube_batch\quicktime_export.py')\
		            .append_date(now=True, format='%Y-%m-%d_%H.%M.%S-%f')
	PRINT('batchfile: %s' % batchfile)

	command_string = pprint.pformat(entries)

	##command_string = (command_string.replace("<COMMAND_END>\'", "'.format(**os.environ.data)")
	##				                .replace("rv {CODEC}", "rv '+\\\n                   '{CODEC}")
	##				                .replace("-o ", "'+\\\n                   '-o "))
	command_string = command_string.replace("<COMMAND_END>\'", "'.format(**FLAGS)")

	with open(TEMPLATE_PATH, 'r') as f:
		template_text = f.read()

	text = template_text.format(BATCH_COMMANDS = command_string,
								QSHOT_VERSION  = qshot.__version__,
								THIS_FILE      = __file__.replace('.pyc', '.py'),
								RV_OUTFPS      = str(entry.get('fps', qshot.constants.FPS_DEFAULT)),
								ENVIRONMENT_VARIABLES = get_envs(entries[0], as_text=True, indent=4))
	batchfile.write(text)

	if execute_local:
		if execute_local_main_thread:
			print('.'*100)
			if dry_run:
				print('DRY RUN: Would have run the movie conversion here')
				output = []
			else:
				print('Running movie conversion. This may take a while...')
				import subprocess
				process = subprocess.Popen('python '+batchfile, stdout=subprocess.PIPE)
				output = []
				##while 1:
				##	stdout = process.stdout.readline().strip()
				##	if stdout:
				##		output.append(stdout)
				##		print(stdout) # this doesnt show up until process is done
				##		sys.stdout.flush()
				##	else:##		break

				for ln in process.stdout:
					output.append(ln)
					print(ln.strip())
					sys.stdout.flush()
				print(process.communicate())
##
##
##			result = subprocess.check_output('python '+batchfile)
			return batchfile, '\n'.join(output)
		else:
			if dry_run:
				print('DRY RUN: Would have run batchfile here')
			else:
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
		    'cpus':      [len(entries), 5][len(entries)>5],
		    'env':       get_envs(entry),
	        'notes':     '%s\n\n%s' % ('\n'.join([x['output'] for x in entries]),
		                               batchfile),
		    'requirements': 'host.os=winnt',
	        'package' : {
	            'cmdline':          str('%s %s QB_FRAME_NUMBER' % (qshot._PYTHON, batchfile)),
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

		if dry_run:
			print('DRY RUN: Would have submitted the Qube job here:')
			pprint.pprint(ARGS)
			return batchfile, None
		else:
			job = qb.submit(ARGS)[0]
			PRINT("Submitted batch file to Qube: '%s'" % batchfile)
			PRINT('Qube job: %i' % job['id'])
			return batchfile, job
	else:
		return batchfile, None

def get_envs(entry, as_text=False, indent=0):
	"""
	Environment variables are hard coded into the submit.py file - for use
	when running in standalone mode. When jobs are submitted on the farm, we
	pass the vars with the job.

	Note that in standalone mode, movs in one job must all have the same framerate

	The command that is executed contains env vars that are resolved with
	these values. The original command string looks something like this: ::

	   "{RVIO}" session.rv {CODEC} {OUTPARAMS} {OUTGAMMA} {QUALITY} {OUTFPS} -rthreads 6 -v -o "movie.mov"

	"""
	envs = {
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