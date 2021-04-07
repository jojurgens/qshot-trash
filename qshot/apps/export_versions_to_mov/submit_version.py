from __future__ import print_function, division
import os
import sys
import socket
from datetime import datetime
from qshot import Path, api, NULL, constants
import qshot.projectpaths as pp
import qshot.projectpaths.version_path as vp

import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.apps...submit_versions')

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon


_JOB_DEFAULTS =  {
		'Plugin': 'RVIO',
		'Pool':  'windows',
		'Group': 'rvio',
		'Username': os.getenv('USERNAME', os.getenv('USER')),
		'MachineName': socket.gethostname(),
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}


def submit(version, moviepath='', batch_id=None, force=False, dry_run=False):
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

	job_extra, plugin_extra = _get_extra_info(version)
	rvio_job = submit_rvio_job(jobname = ('%s: %s (%i frame%s, rvio)'
										  % (v.projectname, v.code, v.length,
											 's' if v.length>1 else '')),
							   source = sourcepath,
							   dest = os.path.normpath(outpath),
							   start = v.source_in,
							   end = v.source_out,
							   batchname = batchname,
							   version_id = v.id,
							   audio = audio,
							   #audio_offset = audio_offset,
							   fps = v.project.fps or constants.FPS_DEFAULT,
							   jobdata = job_extra,
							   plugindata = plugin_extra,
							   dry_run = dry_run
							  )

	qshot_job = submit_qshot_job(jobname.replace('(rvio,', '(python,') + ' update qshot',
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

def _get_extra_info(version):
	job_extra = {
		'ExtraInfo0': version.projectname,
		'ExtraInfo1': version.seqname,
		'ExtraInfo2': version.shotname,
		'ExtraInfo3': '%s/%i' % (version.code, version.id),
		'ExtraInfo4': version.step,
		'ExtraInfo5': version.layer,
		'ExtraInfo6': version.version_number,
	}
	plugin_extra = {
		'version.version_number': version.version_number,
		'version.sequence_id,':      version.sequence_id,
		'version.projectname,':      version.projectname,
		'version.project_id,':        version.project_id,
		'version.shotname,':            version.shotname,
		'version.seqname,':              version.seqname,
		'version.shot_id,':              version.shot_id,
		'version.layer,':                  version.layer,
		'version.code,':                    version.code,
		'version.step,':                     version.step,
		'version.id,':                         version.id,
	}
	return job_extra, plugin_extra
submit_version = submit

def submit_rvio_job(jobname, source, dest, start, end, batchname='', fps=24.0,
			  audio='', audio_offset=0.0, version_id=None,
			  jobdata=None, plugindata=None, dry_run=False):
	if not dry_run:
		from Deadline.DeadlineConnect import DeadlineCon
		con = DeadlineCon('deadline.qvisten.no', 8082)
		con = DeadlineCon('deadline.qvisten.no', 8082)

	jobdata_override = jobdata
	plugindata_override = plugindata

	source, dest = Path(source), Path(dest)
	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name':    jobname,
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0': dest.name,
		'OutputDirectory1': source.parent.str,
		'OutputFilename1': source.name,
		'BatchName': batchname,
	})

	plugindata = {
		'CommandLine': '-outparams pix_fmt=yuv422p vcc:b=36000000',
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'Layer0AudioFiles': audio,
		##'Layer0AudioOffset': audio_offset,
		'LayerCount': 1,
		'OutputCodec': 'dnxhd',
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionHeight': 1080,
		'OutputResolutionWidth': 1920,
		'OutputConvertSRGB': source.lower().endswith('.exr'),
		'OutputFPS': fps,
		'OutputFile': dest,

	}
	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	if dry_run:
		return (jobdata, plugindata)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	dest.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))

	return rvio_job

def submit_qshot_job(jobname, batchname, source, dest, rvio_job, audio, version_id,
					 fps, jobdata_override, plugindata_override, dry_run=False):
	connection = DeadlineCon('deadline.qvisten.no', 8082)
	if audio:
		audio_args = ' -audio "%s"' % audio
		#if audio_offset:
		#	audio_args += ' -audio_offset %s' % audio_offset
	else:
		audio_args = ''

	rviojob_id = None if dry_run else rvio_job['_id']

	qshot_args = (' -deadline_job {rviojob_id}'
				  ' -version_id {version_id}'
				  ' -width 1920'
				  ' -height 1080'
				  ' -fps {fps}'
				  ' -codec dnxhd'
				  ' -params "pix_fmt=yuv422p vcc:b=36000000"'
				  '{audio_args}'
				  ' -source "{source}"'
				  ' -dest "{dest}"').format(**locals())
	jobdata = {
		'Name':    jobname,
		'Plugin': 'Python',
		'Pool':  'windows',
		'Username': 'jo',
		'Priority':   10,
		'BatchName': batchname,
		'JobDependency0': rviojob_id,
		'EnvironmentKeyValue0': r'PYTHONPATH=S:\pipeline\qscripts\qshot',
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}
	plugindata = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot\apps\export_versions_to_mov\cmd_update_qshot.py',
		'Arguments': qshot_args,
		'Version': 2.7,
		'custom.NisseDildo': 666,
	}
	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	if dry_run:
		return (jobdata, plugindata)
	else:
		job = connection.Jobs.SubmitJob(jobdata, plugindata)

		if isinstance(job, basestring):
			raise RuntimeError(job)

		print('Submit Qshot job %s' % job['_id'])
		return job


# *****************************************************************************

def _args():
	# -project kardemommeby  -seqs q065.7  -steps  cache_anim  -overwrite   -logwindow   -loglevel DEBUG
	import argparse
	parser = argparse.ArgumentParser('Submit Versions')
	gr = parser

	gr.add_argument('-project', default='', help='Project name or id')
	gr.add_argument('-steps', default='',
					help=('List of steps to submit. All steps'
						  ' will be submitted if empty, unless listed in `-ignore_steps`'))
	gr.add_argument('-exclude_steps', default='',
					help='Steps to ignore (when submitting all steps)')
	gr.add_argument('-seqs',
					help='Sequence ids or names')
	gr.add_argument('-shots', default='',
					help='Comma separated list of shot ids or names')
	gr.add_argument('-versions', default='',
					help='Version ids or names')
	gr.add_argument('-minimum_length', default=5, type=int,
					help="Don't convert image sequences shorter than this")
	gr.add_argument('-overwrite', action='store_true',
					help="Overwrite existing movies - even if they're up to date")
	gr.add_argument('-batch_id', type=int, default=22,
					help='Added to Deadline batch name')
	gr.add_argument('-dry_run', action='store_true',
					help='Run whole script without actially submitting anything to Deadline')
	known, known_unknowns = parser.parse_known_args()
	return known


def run(project, steps=None, seqs='', shots='', versions='',
		exclude_steps = '', overwrite=False, batch_id=None, moviepath='',
		dry_run=False, minimum_length=5, **swallow):

	def _split(value):
		if isinstance(value, basestring):
			if ' ' in value:
				return [x for x in value.split(' ') if x]
			elif ',' in value:
				return [x.strip() for x in value.split(',') if x.strip()]
		return value

	filters = []
	filters.append(['projectname', 'is', project])
	if steps:
		filters.append(['step', 'is', _split(steps)])
	if exclude_steps:
		filters.append(['step', 'is_not', _split(exclude_steps)])
	if seqs:
		filters.append(['seqname', 'is', _split(seqs)])
	if shots:
		filters.append(['shotname', 'is', _split(shots)])
	if versions:
		filters.append(['code', 'is', _split(versions)])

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
			#if moviepath:
			#	moviepath = Path(moviepath)
			#else:
			#	moviepath = vp.movie_path(v, 'dnxhd')
			#if moviepath.exists() and not overwrite: # shouldnt need to check on disk
			#	LOG.nag('Skip version where movie exists: %s' % v.code)
			#	continue
			#	#update_version(v, moviepath)
		submit_versions.append(v)

	all_jobs = []
	if submit_versions:
		LOG.debug('Submitting %i versions' % len(submit_versions))
		for v in submit_versions:
			jobs = submit_version(v, batch_id=batch_id, dry_run=dry_run)
			all_jobs.append(jobs)

		LOG.info('Submitted %i jobs' % (len(all_jobs) * 2))
	else:
		LOG.debug('Found no versions to submit')

	return all_jobs

if __name__=='__main__':
	# 	-project kutoppen2 -seqs q002.0 -step render comp -overwrite
	# 	-project kardemommeby -seqs q065.7 -step cache_anim -overwrite
	args = _args()
	run(**args.__dict__)

	#main('traktorbanen')
	#main('kardemommeby', seqs='q666.0', force=True, batch_id=7) # step=['previz', 'anim'],
	#main('knutsen', versions='q002.5_s002.0_render_main-v672', force=True, batch_id=8) # step=['previz', 'anim'],

##from qshot import api
##versions = api.find('Version', id=[158720, 153516, 156165, 158721, 158722, 152918, 156071, 158723, 153536, 158716, 158717, 156326, 152917, 158718, 156074, 153488, 158710, 158711, 156336, 153489, 158712, 158713, 156337, 152916, 158714, 158715, 156076, 156252, 158703, 153486, 158704, 156253, 158705, 152915, 158706, 156115, 158707, 153487, 158708, 156254, 158709, 153540, 158699, 156240, 158700, 171575, 152914, 158701, 156075, 158702])
##for v in versions:
##	name = v.code.replace(v.shotname+'_', '')
##	print([name, v.code])
##	v.setattr('name', name)
##v.commit()