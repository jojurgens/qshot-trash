import os, sys
import socket
from qshot import Path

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