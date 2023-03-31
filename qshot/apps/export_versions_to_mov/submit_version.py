"""::
* **project**:
   Project code or database id

* **steps**:
   List of steps to submit, separated by spaces. For example
   ``submit_version.run(project='MyMovie', steps=['anim', 'render', 'comp']``
   - or ``$python submit_version.py -project MyMovie -steps anim render comp``.
   If empty, all steps are submitted - unless ``exclude_steps`` is passed.

* **steps**:
   List of steps to skip when ``steps`` is empty and we're submitting *all* steps.
   Note that *animatic* and *shoot* are always skipped.

* **seqs**:
   List of sequence codes or ids. When passing codes, project must be passed as well.

* **shots**:
   List of shot codes or ids. When passing codes, project must be passed as well.

* **version**:
   List of shot codes or ids. When passing codes, project must be passed as well.

* **minimum_length:** Don't convert image sequences shorter than this.

* **maximum_length:** Don't convert image sequences shorter than this.

* **overwrite:** Overwrite existing movies - even if they're up to date.

* **ignore_filters:** Don't magically filter which movs don't need to be submitted.
"""

from __future__ import print_function, division
# no qsix imports here, wait til path has been set!
import six

import os, sys, time
from datetime import datetime


if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp


import qshot
from qshot.qsix import long
from qshot import Path, api, NULL, constants
import qshot.projectpaths as pp
import qshot.projectpaths.version_path as vp
import qshot.apps.export_versions_to_mov.deadline_jobtypes as jobtypes # from .
import qshot.apps.export_versions_to_mov.util as util # from .

if qshot.TYPE_CHECKING:
	import qshot.sql.mo

from qshot import loggers
LOG = loggers.getLogger('qshot.apps...submit_versions')

SKIP_STEPS = ['animatic', 'shoot']
MINIMUM_LENGTH = 5
MAXIMUM_LENGTH = 3000
LOOP_SLEEP = 60
MAIN_PROJECTS = ['spermageddon', 'pusling', 'bukkene']

def get_versions(project, versions, shots, seqs, steps, exclude_steps):
	"""Find all versions for project - optionally matching shots, sequences or steps"""
	if versions and all([isinstance(v, (int, long)) for v in versions]):
		filters = [['id', 'is', versions]]
	else:
		filters = []
		if project:
			# add given project to filters
			if isinstance(project, (int, long)):
				filters.append(['project_id', 'is', project])
			else:
				filters.append(['projectname', 'is', project])
		else:
			# No project given - filter by project status
			projects = api.find('Project', status='Active')
			filters.append(['project_id', 'is', [x['id'] for x in projects]])

		# Add filters for seqs, shots, versions if passed
		for code_column, id_column, values in [('seqname', 'sequence_id', seqs),
											   ('shotname', 'shot_id', shots),
											   ('code', 'id', versions)]:
			if values:
				if all([isinstance(x, (int, long)) for x in values]):
					filters.append([id_column, 'is', values])
				else:
					filters.append([code_column, 'is', values])

		# And finally step filters
		if steps:
			filters.append(['step', 'is', steps])
		if exclude_steps:
			filters.append(['step', 'is_not', exclude_steps])

	# Do database query
	versions = api.find('Version', filters)

	LOG.debug('Found %i versions' % len(versions))
	return versions # type: list[api.VersionEntity]

def filter_versions(versions, # type: list[api.VersionEntity]
					minimum_length=MINIMUM_LENGTH, maximum_length=MAXIMUM_LENGTH,
					overwrite=False):
	"""
	Filter out versions that are too short or long, don't have any image
	sequence or movie is newer than image sequence. Prints message stating
	how many versions were skipped and why."""
	submit_versions = []# type: list[api.VersionEntity]
	skipped = {
		'mov': [],
		'mayamov': [],
		'date': [],
		'short': [],
		'long': [],
		'path_base': []
	} # type: dict[str, api.VersionEntity]
	for v in versions:
		if v._filetypes=='mov':
			skipped['mov'].append(v)
			LOG.nag('Skip version with filetype mov: %s' % v.code)
			continue

		if not v.path_base:
			skipped['path_base'].append(v)
			LOG.nag('Skip version with empty path_base: %s' % v.code)

		if (v.path_movie and 'maya' in v.path_movie) \
		   or (v.path_base and v.path_base.endswith('mov')):
			# Old style crap. Fucked up, deprecating
			skipped['mayamov'].append(v)
			continue

		if v.length > maximum_length:
			# Don't bother with audio on single frame or very short renders
			LOG.debug('Skip version shorter than %i frames: %s' % (minimum_length, v.code))
			skipped['long'].append(v)
			continue

		if v.length > maximum_length:
			LOG.debug('Skip version longer than %i frames: %s' % (minimum_length, v.code))
			skipped['short'].append(v)
			continue

		if not overwrite:
			#if (v.date_dnxhd and v.date_dnxhd > v.newest) and (v.date_h264 and v.date_h264 > v.newest):
			if (v.date_dnxhd and v.date_dnxhd > v.newest):
				#if v.movie_date and v.movie_date >= v.newest: # print('\n%s\n%s' % (v.movie_date, v.newest))
				#if check_exists:
				#	if not vp.extract_path(v, mov=True).exists():
				#		qshot._BREAKPOINT
				#		continue
				LOG.nag('Skip version where movie is newer than image sequence: %s' % v.code)
				skipped['date'].append(v)
				#if overwrite:LOG.debug('<ovie is newer than version, but submitting anyway>')
				continue
			##if moviepath:
			##	moviepath = Path(moviepath)
			##else:
			##	moviepath = vp.movie_path(v, 'dnxhd')
			##if moviepath.exists() and not overwrite: # shouldnt need to check on disk
			##	LOG.nag('Skip version where movie exists: %s' % v.code)
			##	continue
			##	#update_version(v, moviepath)
		submit_versions.append(v)

	if any([sk for sk in skipped.values()]):
		msg = ["\nFound nothing to submit."] if not submit_versions else []
		for key, reason in (
			('path_base', {'path_base is empty'}),
			('short', '{it_they} {is_are} less than %i frames' % minimum_length),
			('long', '{it_they} {is_are} more than than %i frames' % maximum_length),
			('date', 'a mov already exist{s} and -overwrite is False'),
			('mov', '{it_they} {is_are}{a} mov version{s} with no image sequence'),
			('mayamov', '{it_they} {is_are}{a} Maya playblast mov version{s} with no image sequence'),
			):
			if skipped[key]:
				count = len(skipped[key])

				msg.append(('{count} version{s} {was_were} ignored because ' + reason)
						   .format(count = count, reason = reason,
								   was_were = 'was' if count==1 else 'were',
								   it_they = 'it' if count==1 else 'they',
								   is_are = 'is' if count==1 else 'are',
								   s = '' if count==1 else 's',
								   a = ' a' if count==1 else ''))
		print('\n'.join(msg))

	return submit_versions

FAILED_SUBMITS = []

def submit_version_movs(
    version,                  # type: api.entities.VersionEntity # The version to submit the jobs for.
    moviepath = '',           # type: str # The path where the movie file will be saved.
    manager = 'deadline',     # type: str # The name of the manager to use.
    batchname = None,         # type: Optional[str] # The name of the Deadline batch to submit the job to.
    force = False,            # type: bool # If True, forces the job to be submitted even if it already exists.
    dry_run = False,          # type: bool # If True, does a dry run and does not submit the job.
    submit_qshot_job = True,  # type: bool # If True, submits a qshot job.
    run_local = False,        # type: bool # If True, runs the jobs locally instead of submitting it to the manager.
    active_jobs = None,       # type: Optional[List[dict]] #  A list of active Rvio jobs in Deadline.
    run_qshot_job = False,    # type: bool # If True, runs the qshot job.
    number = 0,               # type: int # The number of the job in the sequence.
    total_count = 0           # type: int # The total number of jobs in the sequence.
):
	"""
    Submits RVIO and qshot jobs to render the specified version as a QuickTime movie.

    :param version: The version to submit the jobs for.
    :param moviepath: The path where the movie file will be saved.
    :param manager: The name of the manager to use.
    :param batchname: The name of the Deadline batch to submit the job to.
    :param force: If True, forces the job to be submitted even if it already exists.
    :param dry_run: If True, does a dry run and does not submit the jobs.
    :param submit_qshot_job: If True, submits a qshot job.
    :param run_local: If True, runs the jobs locally instead of submitting it to the manager.
    :param active_jobs: A list of active Rvio jobs in Deadline.
    :param run_qshot_job: If True, runs the qshot job.
    :param number: The number of the job in the sequence.
    :param total_count: The total number of jobs in the sequence.
    """ # chatgpt
	LOG.info('Submit jobs for %s' % version)

	# Names of active Rvio jobs in Deadline
	active_jobs_names = [x['Props']['Name'] for x in active_jobs]

	# If the version is a dictionary, resolve it to a VersionEntity
	if isinstance(version, dict):
		version = api.resolve('Version', version)
	v = version

	# If the version path contains 'maya' or ends with '.mov', return
	if (v.path_movie and 'maya' in v.path_movie) \
	   or (v.path_base and v.path_base.endswith('mov')):
		# Old style crap. Fucked up, deprecating
		return

	# Get the image sequence path
	imgseqpath = vp.extract_path(v, fullres=False, movie=False)
	if not imgseqpath:
		imgseqpath = vp.extract_path(v, fullres=True)

	# Replace .%s with file extension
	if imgseqpath.ext2.startswith('%'):
		imgseqpath = imgseqpath.replace(imgseqpath.ext, '.'+imgseqpath.ext2[1:])

	# If the path contains a '%', substitute it with the source_in (start frame) value
	if '%' in imgseqpath:
		sourcepath = os.path.normpath(imgseqpath) % v.source_in
	else:
		sourcepath = os.path.normpath(imgseqpath)

	# Set the output path for the movie file
	outpath = Path(moviepath or vp.movie_path(v, 'dnxhd'))

	# Get the audio information - audio path and audio offset
	audio, audio_offset = _get_audio(v)

	if run_qshot_job:
		#import qshot.apps.export_versions_to_mov.cmd_update_qshot as cmd
		#cmd.update_version(version, os.path.normpath(outpath).replace('dnxhd', '%s'))
		raise DeprecationWarning('run_qshot_job')

	# Set the name of the rvio job
	jobname_rvio = ('{projectname}: version_mov {code} ({length} frame{s}, rvio) - {newest}'
						.format(s='s' if v.length > 1 else '', **v.__dict__))

	# Set the name of the qshot job
	jobname_qshot = ('%s: version_mov %s (qshot)' % (v.projectname, v.code))

	# If a job with the same name is already active in Deadline, skip it
	if not run_local and jobname_rvio + ' dnxhd' in active_jobs_names:
		print('Skip job that is already active in Deadline: ' + jobname_rvio + ' dnxhd')
		return False

	# Print some information about the version
	print('-'*100)
	count = ('%i of %i: ' % (number, total_count)) if number else ''
	print('%s%s (%i-%i) - %s\n%s' % (count, v.code, v.source_in, v.source_out,
									 v.newest, sourcepath))

	result = []

	# Get extra information for the job and plugin data.
	job_extra, plugin_extra = jobtypes._get_extra_info(version)

	visitor = jobtypes.Visitor(v.project, v, 'version_mov')

	# Set up RVIO arguments.
	rvio_args = {
	    'jobname':     jobname_rvio + ' dnxhd',
	    'batchname':   batchname,
	    'source':      sourcepath,
	    'dest':        os.path.normpath(outpath),
	    'start':       v.source_in,
	    'end':         v.source_out,
	    'audio':       audio,
	    #'audio_offset:audio_offset,
	    'fps':         v.project.fps or constants.FPS_DEFAULT,
	    'version_id':  v.id,
	    'jobdata':     job_extra,
	    'plugindata':  plugin_extra,
	    'dry_run':     dry_run,
	    'visitor':     visitor,
	    'delete_when_done': True
	}

	# Process RVIO job locally or submit to the farm.
	if run_local:
		rvio_args['source'] = imgseqpath
		rvio_job = jobtypes.execute_rvio_job(**rvio_args)
		if not rvio_job:
			# Add failed RVIO job to list of failed jobs.
			FAILED_SUBMITS.append(rvio_args)
			return None
	else:
		rvio_job = jobtypes.submit_rvio_job(**rvio_args)
		result.append(rvio_job)

	# Submit Qshot job if specified.
	if submit_qshot_job:
		qshot_args2 = rvio_args.copy()
		for k in ('plugindata', 'end', 'start', 'jobdata'):
			del qshot_args2[k]

		qshot_args2.update({
			'jobname': jobname_qshot,
			'rvio_job': rvio_job,
			'jobdata_override': job_extra,
			'plugindata_override': plugin_extra
		})

		if run_local:
			jobtypes.execute_qshot_job(v.id, outpath)
		else:
			qshot_job = jobtypes.submit_qshot_job(**qshot_args2)
			result.append(qshot_job)

	return result

def _get_active_jobs():
	from Deadline.DeadlineConnect import DeadlineCon
	con = DeadlineCon('deadline.qvisten.no', 8082)
	jobs = con.Jobs.GetJobsInState(state='Active')
	rvio_jobs = [x for x in jobs if 'rvio' in x['Props']['Name']]
	return rvio_jobs
"""

def _get_active_jobs():
	from Deadline.DeadlineConnect import DeadlineCon
	con = DeadlineCon('deadline.qvisten.no', 8082)
	#jobs1 = con.Jobs.GetJobsInState(state='Suspended')
	#jobs2 = con.Jobs.GetJobsInState(state='Active')
	#jobs = jobs1 + jobs2
	jobs = con.Jobs.GetJobs()
	i =  0
	rvio_jobs = []
	for x in jobs:
		if 'version_mov' in x['Props']['Name']:
			i += 1
			rvio_jobs.append(x)
			con.Jobs.DeleteJob(x['_id'])
			print('kill %i, %s - %s' % (i, x['_id'], x['Props']['Name']))

	return rvio_jobs
"""
def _get_audio(v):
	if qshot._SHOTS_USE_VERSION_AUDIO and v.audio:
		audio = v.audio
		audio_offset = v.audio_offset
	elif v.shot:
		audio = v.shot.audio
		audio_offset = v.shot.audio_offset
	else:
		return None, None
	if audio and ':' not in audio and not audio.replace('\\', '/').startswith('//'):
		audio = os.path.normpath(v.project.path_root + '/' + audio)
	##if audio_offset:
	##	fps = v.project.fps or constants.FPS_DEFAULT
	##	audio_offset_seconds = audio_offset / (fps * -1)
	##else:
	##	audio_offset_seconds = 0
	##if audio_offset:
	##	print('Unsupported argument because Deadline sucks: audio_offset')
	return audio, 0



# *****************************************************************************

def run(project, steps=None, seqs='', shots='', versions='',
		exclude_steps = '', jobname='', batch_name='',
		overwrite=False, batch_suffix=None, moviepath='',
		ignore_filters=False, skip_qshot_job=False, run_qshot_job=False,
		minimum_length=MINIMUM_LENGTH, maximum_length=MAXIMUM_LENGTH,
		dry_run=False, force=False, run_local=False, **swallow):
	tm = time.time()

	# Get list of all active Deadline jobs (pending, failed or running).
	# We use this to avoid submitting the same mov over and over again if it is
	# already queued or a previous attempt has failed
	if force:
		active_deadline_jobs = []
		exclude_steps = []
	else:
		active_deadline_jobs = _get_active_jobs()

	# First get all relevant versions from the database, filtered by project, sequence, etc
	versions = get_versions(project, versions, shots, seqs, steps, exclude_steps)
	print('Found %i versions' % len(versions))
	if not versions:
		return

	if ignore_filters or run_qshot_job or force:
		# Mutually exclusive with checking date or checking i mov exists, but fuckit for now
		submit_versions = versions
	else:
		# Filter out versions that are too short or long, don't have any
		# image sequence or movie is newer than image sequence
		submit_versions = filter_versions(versions, minimum_length, maximum_length, overwrite)

	print('Submit jobs for %i versions' % len(submit_versions))
	all_jobs = []
	if submit_versions:
		if not batch_name:
			batch_name = ('{prj}: version_mov ({date}){batch_suffix}'
						 .format(prj = versions[0].projectname,
								 date = datetime.now().strftime('%b %d %H:00'),
								 batch_suffix = (' # %s' % batch_suffix) if batch_suffix else ''))
		print('Submitting %i versions...\n' % len(submit_versions))
		LOG.debug('Submitting %i versions' % len(submit_versions))

		for i, v in enumerate(submit_versions):
			if run_local:
				v = {'id': v.id}
				qshot.sql.helpers.replace_sessions()

			jobs = submit_version_movs(v, batchname=batch_name,
									   dry_run=dry_run,
									   submit_qshot_job=not skip_qshot_job,
									   run_qshot_job=run_qshot_job,
									   active_jobs=active_deadline_jobs,
									   run_local=run_local,
									   number=i+1, total_count=len(submit_versions))
			if jobs:
				all_jobs.extend(jobs)

		print('Submitted %i jobs in %.2f seconds' % (len(all_jobs) * 2, time.time()-tm))
	else:
		print('Found no versions to submit')

	#qshot.report_message('ShitBunny', extra_data={'extra1': 2, 'extra2': 3})
	return all_jobs


def _argparse():
	def str_to_list(value):
		if value:
			if value.endswith(','):
				value = value[:-1]
			if all([x.isdigit() for x in value]):
				return int(value)
		return value

	# Get the default Qshot argparser
	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse('debug,logging')

	# Add some standardized Deadline flags
	util.deadline_default_args(parser)
	pr = parser

	pr.add_argument('-project', default='', type=str_to_list,
					help='Project name or id')
	pr.add_argument('-other_projects', action='store_true',
					help='Submit all active projects except Kardemommeby, Helt Super, Kutoppen 3')
	pr.add_argument('-steps',
					nargs='*', type=str_to_list,
					help=('List of steps to submit. All steps will be submitted'
						  ' if empty, unless listed in `-exclude_steps`'))
	pr.add_argument('-exclude_steps',
					nargs='*', type=str_to_list,
					default=SKIP_STEPS,
					help='Steps to ignore (when submitting all steps)')
	pr.add_argument('-seqs',
					nargs='*', type=str_to_list,
					help='Sequence ids or names')
	pr.add_argument('-shots',
					nargs='*', type=str_to_list,
					help='Comma separated list of shot ids or names')
	pr.add_argument('-versions',
					nargs='*', type=str_to_list,
					help='Version ids or names')
	pr.add_argument('-minimum_length',
					default=MINIMUM_LENGTH, type=int,
					help="Don't convert image sequences shorter than this")
	pr.add_argument('-maximum_length',
					default=MAXIMUM_LENGTH, type=int,
					help="Don't convert image sequences shorter than this")
	pr.add_argument('-overwrite',
					action='store_true',
					help="Overwrite existing movies - even if they're up to date")
	pr.add_argument('-batch_suffix', type=str, default='',
					help='Added to automatic Deadline batch name')
	pr.add_argument('-batch_name', type=str, default='',
					help='Deadline batch name')
	pr.add_argument('-ignore_filters', action='store_true',
					help="Don't magically filter which movs dont need to be submitted")
	pr.add_argument('-skip_qshot_job', action='store_true',
					help='Just say NO to QShot!')
	pr.add_argument('-run_local', action='store_true',
					help='Execute in current Python session, rather than submitting to farm')
	pr.add_argument('-loop', action='store_true',
					help='Run infinitely, sleeping %i seconds between each run' % LOOP_SLEEP)
	##pr.add_argument('-run_qshot_job', action='store_true',
	##				help='Run Shot job immediately in this session, rather than submitting it as a Deadline job')
	return parser


def run_batch():
	args = [x for x in sys.argv[:] if x!= '-loop']
	i = 1
	while i:
		cmd = 'python ' + ' '.join(args)
		print('%i - %s' % (i, cmd))
		os.system(cmd)
		print('%s - Done, sleeping for %i seconds' % (datetime.now(), LOOP_SLEEP))
		time.sleep(LOOP_SLEEP)


if __name__=='__main__':
	print(' '.join(sys.argv))
	miserable_failure = False
	try:
		parser = _argparse()
		args = parser.parse_args()
		if args.loop:
			run_batch()
		else:
			# DO IT:
			if args.other_projects:
				args2 = args.__dict__.copy()
				del args2['project'], args2['other_projects']
				projects = api.find('Project', [['status', 'is', 'active'],
												['code', 'is_not', MAIN_PROJECTS]])
				for prj in projects:
					run(project=prj['code'], **args2)
			else:
				run(**args.__dict__)

	except Exception as err:
		import traceback
		ex_type, ex, tb = sys.exc_info()
		print(traceback.format_exc(tb))
		miserable_failure = True

	if miserable_failure:
		six.reraise(*sys.exc_info())
