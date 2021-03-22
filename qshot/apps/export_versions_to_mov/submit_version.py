import os
import sys
from datetime import datetime
from qshot import Path, api, NULL, constants
import qshot.projectpaths as pp
import qshot.projectpaths.version_path as vp

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')


def batch_submit(project, step=None, seqs='', shots='', versions='', force=False, batch_id=None, moviepath=''):
	#def _code_or_id_clause()
	filters = []
	filters.append(['projectname', 'is', project])
	if step:
		filters.append(['step', 'is', step])
	if seqs:
		filters.append(['seqname', 'is', seqs])
	if shots:
		filters.append(['shotname', 'is', shots])
	if versions:
		filters.append(['code', 'is', versions])
	#else:
	#	filters.append(['code', 'contains', '123'])

	versions = api.find('Version', filters)

	jobs = []
	for v in versions:
		if v._filetypes=='mov':
			continue
		if moviepath:
			moviepath = Path(moviepath)
		else:
			moviepath = vp.movie_path(v, 'dnxhd')
		if moviepath.exists() and not force: # shouldnt need to check on disk
			pass
			#update_version(v, moviepath)
		else:
			job = submit_version(v, batch_id=batch_id)
			jobs.append(job)
	return jobs

def submit(version, moviepath='', batch_id=None, force=False):
	v = version
	if v._filetypes=='mov' and not force:
		# FixMe: Check date in mov vs file date on version - like if image sequence has been updated
		return
	proxypath = vp.extract_path(v, fullres=False)
	if proxypath.ext2.startswith('%'):
		# Fix erroryness
		proxypath = proxypath.replace(proxypath.ext, '.'+proxypath.ext2[1:])

	sourcepath =  os.path.normpath(proxypath) % v.source_in
	outpath = Path(moviepath or vp.movie_path(v))

	audio, audio_offset = _get_audio(v)

	print('-'*100)
	print('%s (%i-%i) - %s' % (v.code, v.source_in, v.source_out, sourcepath))

	jobname = '%s: %s (%i frame%s, rvio)' % (v.projectname, v.code, v.length,
											 's' if v.length>1 else '')
	batchname = ('rvio-{prj}-{seq}-{step} ({date}) {batch_id}'
				 .format(prj = v.projectname,
						 seq = v.seqname,
						 step = v.step,
						 date = datetime.now().strftime('%Y-%m-%d'),
						 batch_id = (' #%s' % batch_id) if batch_id else ''))
	batchname = ('rvio-{prj} ({date}) {batch_id}'
				 .format(prj = v.projectname,
						 date = datetime.now().strftime('%Y-%m-%d'),
						 batch_id = (' #%s' % batch_id) if batch_id else ''))
	jobs = do_submit(name = jobname,
					 source = sourcepath,
					 dest = os.path.normpath(outpath),
					 start = v.source_in,
					 end = v.source_out,
					 batchname = batchname,
					 version_id = v.id,
					 audio = audio,
					 audio_offset = audio_offset,
					 fps = v.project.fps or constants.FPS_DEFAULT
					)
	return jobs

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
	if audio_offset:
		fps = v.project.fps or constants.FPS_DEFAULT
		audio_offset_seconds = audio_offset / (audio_offset * -1)
	else:
		audio_offset_seconds = 0
	return audio, audio_offset_seconds

submit_version = submit


_JOB_DEFAULTS =  {
		'Plugin': 'RVIO',
		'Pool':  'windows',
		'Group': 'rvio',
		'Username': os.getenv('USERNAME', os.getenv('USER')),
		#'Priority':   qbjob['priority'],
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}


def do_submit(name, source, dest, start, end, batchname='', fps=24.0,
			  version_id=None, ):
	from Deadline.DeadlineConnect import DeadlineCon
	con = DeadlineCon('deadline.qvisten.no', 8082)

	source, dest = Path(source), Path(dest)
	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name':    name,
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0': dest.name,
		'OutputDirectory1': source.parent.str,
		'OutputFilename1': source.name,
		'BatchName': batchname
	})

	plugindata = {}#DEADLINE_API_SUCKS.copy()
	plugindata.update({
		'CommandLine': '-outparams pix_fmt=yuv422p vcc:b=36000000',
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'LayerCount': 1,
		'OutputCodec': 'dnxhd',
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionHeight': 1080,
		'OutputResolutionWidth': 1920,
		'OutputConvertSRGB': source.lower().endswith('.exr'),
		'OutputFPS': fps,
		'OutputFile': dest
	})
	dest.parent.mkdir()

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))

	qshot_args = (' -deadline_job {dl}'
				  ' -version_id {v}'
				  ' -width 1920'
				  ' -height 1080'
				  ' -fps {fps}'
				  ' -codec dnxhd'
				  ' -params "pix_fmt=yuv422p vcc:b=36000000"'
				  ' -source "{source}"'
				  ' -dest "{dest}"').format(dl=rvio_job['_id'],
											v=version_id,
											fps=fps,
											source=source,
											dest=dest)
	qshot_job = {
		'Name':    name.replace('(rvio,', '(python,') + ' update qshot',
		'Plugin': 'Python',
		'Pool':  'windows',
		'Username': 'jo',
		'Priority':   10,
		'BatchName': batchname,
		'JobDependency0': rvio_job['_id'],
		'EnvironmentKeyValue0': r'PYTHONPATH=S:\pipeline\qscripts\qshot',
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}
	qshot_job_plugin = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot\apps\export_versions_to_mov\cmd_update_qshot.py',
		'Arguments': qshot_args,
		'Version': 2.7,
		'custom.dildo': 666,
	}

	qshot_job = con.Jobs.SubmitJob(qshot_job, qshot_job_plugin)
	print('Submit Qshot job %s' % qshot_job['_id'])
	return rvio_job, qshot_job


def update_version(version, moviepath, force=1, metadata=None, echo=True):
	version = api.resolve('Version', version)
	print('Resolved %s' % version)

	if not force:
		# Check if movie date in shot is same as date of file we're adding
		moviepath = Path(moviepath)
		if moviepath.exists():
			if version.movie_date:
				dates = (version.movie_date.strftime('%Y-%m-%d %H:%M:%S'),
						 moviepath.modified().str)
				if dates[0] == dates[1]:
					print('Version movie data already updated')
					return version, {}
	changes = api.version.add_movie_to_version(version, moviepath, metadata=metadata)
	return version, changes

# -----------------------------------------------------------------------------

def diff_jobs(job1, job2):
	job1, job2 = good_job.copy(), bad_job.copy()
	props1, props2 = job1.pop('Props'), job2.pop('Props')
	plug1, plug2 = props1.pop('PlugInfo'), props2.pop('PlugInfo')
	ignore = 'Name Date DateComp DateStart Mach SnglTskPrg _id Name SchdDate TskFailErr'.split(' ')

	for name, data1, data2 in (
		('JobInfo', job1, job2),
		('Props', props1, props2),
		('PlugInfo', plug1, plug2)):
		namestr = name
		for k in sorted(data1.keys()):
			if k not in ignore:
				if namestr:
					print('%s\n%s' % (('-'*80), namestr))
					namestr = ''
				if data1[k] != data2[k]:
					print('%s: %s / %s' % (k, data1[k], data2[k]))


if __name__=='__main__':
	import argparse

##	parser = argparse.ArgumentParser()
##	parser.add_argument('operation')
##	parser.add_argument('-version', default='')
##	parser.add_argument('-project', default='')
##	parser.add_argument('-steps', default='')
##	parser.add_argument('-movie', default='')
##	args = parser.parse_args()
##
##	if args.operation=='submit':
##		batch_submit(args.projectname, args.steps.split(','))
##	elif  operation=='update_version':


	#batch_submit('traktorbanen')
	#batch_submit('kardemommeby', seqs='q666.0', force=True, batch_id=7) # step=['previz', 'anim'],
	#batch_submit('knutsen', versions='q002.5_s002.0_render_main-v672', force=True, batch_id=8) # step=['previz', 'anim'],
	batch_submit('knutsen', seqs='q002.5', step='comp', force=True, batch_id=9) # step=['previz', 'anim'],