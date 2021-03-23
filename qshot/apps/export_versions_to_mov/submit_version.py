from __future__ import print_function, division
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


def batch_submit(project, step=None, seqs='', shots='', versions='',
				 force=False, batch_id=None, moviepath=''):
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
	outpath = Path(moviepath or vp.movie_path(v, 'dnxhd'))

	if v.length < 6:
		# Don't bother with audio on single rame or very short renders
		return None, 0
	else:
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

	job_extra, plugin_extra = _get_extra_info(version)
	jobs = do_submit(name = jobname,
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
					 plugindata = plugin_extra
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
	#if audio_offset:
	#	fps = v.project.fps or constants.FPS_DEFAULT
	#	audio_offset_seconds = audio_offset / (fps * -1)
	#else:
	#	audio_offset_seconds = 0
	if audio_offset:
		print('Unsupported argument because Deadline sucks: audio_offset')

	return audio, 0

submit_version = submit

import socket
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
		'version.projectname,': version.projectname,
		'version.project_id,': version.project_id,
		'version.seqname,': version.seqname,
		'version.sequence_id,': version.sequence_id,
		'version.shotname,': version.shotname,
		'version.shot_id,': version.shot_id,
		'version.code,': version.code,
		'version.id,': version.id,
		'version.step,': version.step,
		'version.layer,': version.layer,
		'version.version_number': version.version_number
	}
	return job_extra, plugin_extra

def do_submit(name, source, dest, start, end, batchname='', fps=24.0,
			  audio='', audio_offset=0.0, version_id=None,
			  jobdata=None, plugindata=None):
	from Deadline.DeadlineConnect import DeadlineCon
	con = DeadlineCon('deadline.qvisten.no', 8082)

	jobdata_override = jobdata
	plugindata_override = plugindata

	source, dest = Path(source), Path(dest)
	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name':    name,
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0': dest.name,
		'OutputDirectory1': source.parent.str,
		'OutputFilename1': source.name,
		'BatchName': batchname,

##		'ExtraInfo0': version.projectname,
##		'ExtraInfo1': version.seqname,
##		'ExtraInfo2': version.shotname,
##		'ExtraInfo3': '%s/%i' % (version.code, version.id),
##		'ExtraInfo4': version.step,
##		'ExtraInfo5': version.layer,
##		'ExtraInfo6': version.version_number,


##		'TaskExtraInfoName0': 'inf0',
##		'TaskExtraInfoName1': 'inf1',
##		'TaskExtraInfoName2': 'inf2',
##		'TaskExtraInfoName3': 'inf3',
##		'TaskExtraInfoName4': 'inf4',
##		'TaskExtraInfoName5': 'inf5',
##		'TaskExtraInfoName6': 'inf6',
##
##		'version.projectname,': version.projectname,
##		'version.seqname,': version.seqname,
##		'version.shotname,': version.shotname,
##		'version.code,': version.code,
##		'version.id,': version.id,
##		'version.step,': version.step,
##		'version.layer,': version.layer,
##		'version.version_number': version.version_number,
##
##
##		'versiondata': {
##			'version.projectname,': version.projectname,
##			'version.seqname,': version.seqname,
##			'version.shotname,': version.shotname,
##			'version.code,': version.code,
##			'version.id,': version.id,
##			'version.step,': version.step,
##			'version.layer,': version.layer,
##			'version.version_number': version.version_number
##		}
	})

	plugindata = {
		'CommandLine': '-outparams pix_fmt=yuv422p vcc:b=36000000',
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'Layer0AudioFiles': audio,
		#'Layer0AudioOffset': audio_offset,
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



##		'ExtraInfo0': version.projectname,
##		'ExtraInfo1': version.seqname,
##		'ExtraInfo2': version.shotname,
##		'ExtraInfo3': '%s/%i' % (version.code, version.id),
##		'ExtraInfo4': version.step,
##		'ExtraInfo5': version.layer,
##		'ExtraInfo6': version.version_number,




##		'version.projectname,': version.projectname,
##		'version.project_id,': version.project_id,
##		'version.seqname,': version.seqname,
##		'version.sequence_id,': version.sequence_id,
##		'version.shotname,': version.shotname,
##		'version.shot_id,': version.shot_id,
##		'version.code,': version.code,
##		'version.id,': version.id,
##		'version.step,': version.step,
##		'version.layer,': version.layer,
##		'version.version_number': version.version_number,


##		'versiondata': {
##			'version.projectname,': version.projectname,
##			'version.seqname,': version.seqname,
##			'version.shotname,': version.shotname,
##			'version.code,': version.code,
##			'version.id,': version.id,
##			'version.step,': version.step,
##			'version.layer,': version.layer,
##			'version.version_number': version.version_number
##		}

	}
	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	dest.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))

	if audio:
		audio_args = ' -audio "%s"' % audio
		#if audio_offset:
		#	audio_args += ' -audio_offset %s' % audio_offset
	else:
		audio_args = ''
	qshot_args = (' -deadline_job {dl}'
				  ' -version_id {version_id}'
				  ' -width 1920'
				  ' -height 1080'
				  ' -fps {fps}'
				  ' -codec dnxhd'
				  ' -params "pix_fmt=yuv422p vcc:b=36000000"'
				  '{audio_args}'
				  ' -source "{source}"'
				  ' -dest "{dest}"').format(dl=rvio_job['_id'],
											**locals())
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
	if jobdata_override:
		qshot_job.update(jobdata_override)
	if plugindata_override:
		qshot_job_plugin.update(plugindata_override)

	qshot_job = con.Jobs.SubmitJob(qshot_job, qshot_job_plugin)
	if isinstance(qshot_job, basestring):
		raise RuntimeError(qshot_job)

	print('Submit Qshot job %s' % qshot_job['_id'])
	return rvio_job, qshot_job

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

	#batch_submit('traktorbanen')
	#batch_submit('kardemommeby', seqs='q666.0', force=True, batch_id=7) # step=['previz', 'anim'],
	#batch_submit('knutsen', versions='q002.5_s002.0_render_main-v672', force=True, batch_id=8) # step=['previz', 'anim'],
	batch_submit('kutoppen2', seqs='q002.0', #step='render', versions='q002.0_s002.0_render_main-v002',
				 force=True, batch_id=16) # step=['previz', 'anim'],

##from qshot import api
##versions = api.find('Version', id=[158720, 153516, 156165, 158721, 158722, 152918, 156071, 158723, 153536, 158716, 158717, 156326, 152917, 158718, 156074, 153488, 158710, 158711, 156336, 153489, 158712, 158713, 156337, 152916, 158714, 158715, 156076, 156252, 158703, 153486, 158704, 156253, 158705, 152915, 158706, 156115, 158707, 153487, 158708, 156254, 158709, 153540, 158699, 156240, 158700, 171575, 152914, 158701, 156075, 158702])
##for v in versions:
##	name = v.code.replace(v.shotname+'_', '')
##	print([name, v.code])
##	v.setattr('name', name)
##v.commit()