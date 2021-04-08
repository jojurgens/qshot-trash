from __future__ import print_function, division
import os
import sys
import socket
from datetime import datetime

if sys.version_info.major==2:
	# Importing this in Python 3 will fail, but we want to have access to the
	# argparse parser
	import qshot
	from qshot import Path, api, NULL, constants
	import qshot.projectpaths as pp
	import qshot.projectpaths.version_path as vp
	import deadline_jobtypes as jobtypes

	import qshot.loggers2 as loggers
	LOG = loggers.getLogger('qshot.apps...submit_versions')

BATCH_ID = 26


def submit(version, moviepath='', manager='deadline', batch_id=None, force=False, dry_run=False):
	LOG.info('Submit jobs for %s' % version)
	v = version

	proxypath = vp.extract_path(v, fullres=False)
	if proxypath.ext2.startswith('%'):
		# Fix erroryness
		proxypath = proxypath.replace(proxypath.ext, '.'+proxypath.ext2[1:])

	sourcepath =  os.path.normpath(proxypath) % v.source_in
	outpath = Path(moviepath or vp.movie_path(v, 'dnxhd'))
	audio, audio_offset = _get_audio(v)

	print('-'*100)
	print('%s (%i-%i) - %s' % (v.code, v.source_in, v.source_out, sourcepath))

	jobname = '%s: %s (%i frame%s, rvio)' % (v.projectname, v.code, v.length,
											 's' if v.length>1 else '')
	##batchname = ('rvio-{prj}-{seq}-{step} ({date}) {batch_id}'
	##			 .format(prj = v.projectname,
	##					 seq = v.seqname,
	##					 step = v.step,
	##					 date = datetime.now().strftime('%Y-%m-%d'),
	##					 batch_id = (' #%s' % batch_id) if batch_id else ''))
	batchname = ('rvio-{prj} ({date}) {batch_id}'
				 .format(prj = v.projectname,
						 date = datetime.now().strftime('%Y-%m-%d'),
						 batch_id = (' #%s' % batch_id) if batch_id else ''))

	job_extra, plugin_extra = jobtypes._get_extra_info(version)
	rvio_job = jobtypes.submit_rvio_job(jobname = ('%s: %s (%i frame%s, rvio)'
										  % (v.projectname, v.code, v.length,
											 's' if v.length>1 else '')),
										batchname = batchname,
										source = sourcepath,
										dest = os.path.normpath(outpath),
										start = v.source_in,
										end = v.source_out,
										version_id = v.id,
										audio = audio,
										#audio_offset = audio_offset,
										fps = v.project.fps or constants.FPS_DEFAULT,
										jobdata = job_extra,
										plugindata = plugin_extra,
										dry_run = dry_run)

	qshot_job = jobtypes.submit_qshot_job(jobname.replace('(rvio,', '(python,') + ' update qshot',
										  batchname,
										  source = sourcepath,
										  dest = os.path.normpath(outpath),
										  rvio_job = rvio_job, audio = audio,
										  version_id = v.id,
										  fps = v.project.fps or constants.FPS_DEFAULT,
										  jobdata_override = job_extra,
										  plugindata_override = plugin_extra,
										  dry_run = dry_run)
	return rvio_job, qshot_job

def _get_audio(v):
	if v.audio:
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
	if audio_offset:
		print('Unsupported argument because Deadline sucks: audio_offset')
	return audio, 0



# *****************************************************************************

def _argparse():
	def baaalllzz(value):
		if value.endswith(','):
			value = value[:-1]
		if all([x.isdigit() for x in value]):
			return int(value)
		return value


	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse()
	gr = parser.add_argument_group('SUBMIT SHITBALLS')
	gr.add_argument('-project', default='', help='Project name or id')
	gr.add_argument('-steps',
					nargs='*', type=baaalllzz,
					help=('List of steps to submit. All steps'
						  ' will be submitted if empty, unless listed in `-ignore_steps`'))
	gr.add_argument('-exclude_steps',
					nargs='*', type=baaalllzz,
					help='Steps to ignore (when submitting all steps)')
	gr.add_argument('-seqs',
					nargs='*', type=baaalllzz,
					help='Sequence ids or names')
	gr.add_argument('-shots',
					nargs='*', type=baaalllzz,
					help='Comma separated list of shot ids or names')
	gr.add_argument('-versions',
					nargs='*', type=baaalllzz,
					help='Version ids or names')
	gr.add_argument('-minimum_length',
					default=5, type=int,
					help="Don't convert image sequences shorter than this")
	gr.add_argument('-overwrite',
					action='store_true',
					help="Overwrite existing movies - even if they're up to date")
	gr.add_argument('-batch_id',
					type=int, default=BATCH_ID,
					help='Added to Deadline batch name')
	gr.add_argument('-dry_run',
					action='store_true',
					help='Run whole script without actially submitting anything to Deadline')
	gr.add_argument('-sleep',
					type=int,
					help=('Pause for n seconds after submitting, in order to give'
						  ' the user time to read what it says in the command prompt.'
						  ' If submit fails, window will remain open.'))
	return parser


def run(project, steps=None, seqs='', shots='', versions='',
		 exclude_steps = '',
		 overwrite=False, batch_id=None, moviepath='',
		dry_run=False, minimum_length=5, **swallow):

	def is_ids(values):
		is_int = True
		for val in values:
			if any([not x.isdigit() for x in val]):
				return False

	filters = []
	if project:
		filters.append(['projectname', 'is', project])
	for code_column, id_column, values in [('seqname', 'sequence_id', seqs),
										   ('shotname', 'shot_id', shots),
										   ('code', 'id', versions)]:
		if values:
			if all([isinstance(x, (int, long)) for x in values]):
				filters.append([id_column, 'is', values])
			else:
				filters.append([code_column, 'is', values])

	if steps:
		filters.append(['step', 'is', steps])
	if exclude_steps:
		filters.append(['step', 'is_not', exclude_steps])

	versions = api.find('Version', filters)
	LOG.debug('Found %i versions' % len(versions))

	submit_versions = []
	for v in versions:
		if v._filetypes=='mov':
			LOG.nag('Skip version with filetype mov: %s' % v.code)


		if v.length < 5:
			# Don't bother with audio on single rame or very short renders
			LOG.debug('Skip version shorter than %i frames: %s' % (minimum_length, v.code))
			continue

		if not overwrite:
			if v.movie_date and v.movie_date > v.newest:
				LOG.nag('Skip version where movie is newer than image sequence: %s' % v.code)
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

	all_jobs = []
	if submit_versions:
		LOG.debug('Submitting %i versions' % len(submit_versions))
		for v in submit_versions:
			jobs = submit(v, batch_id=batch_id, dry_run=dry_run)
			all_jobs.append(jobs)

		LOG.info('Submitted %i jobs' % (len(all_jobs) * 2))
	else:
		LOG.debug('Found no versions to submit')

	qshot.report_message('ShitBunny', extra_data={'extra1': 2, 'extra2': 3})
	return all_jobs

if __name__=='__main__':
	# 	-project kutoppen2 -seqs q002.0 -step render comp -overwrite
	# 	-project kardemommeby -step render -overwrite -dry_run
	parser = _argparse()
	args = parser.parse_args()

	run(**args.__dict__)
	if args.sleep:
		import time
		time.sleep(args.sleep)
	##try:
	##	args = _args()
	##	run(**args.__dict__)
	##except Exception as err:
	##	import qshot, traceback
	##	ex_type, ex, tb = sys.exc_info()
	##	print(traceback.format_exc(tb))
	##	qshot.report_exception()