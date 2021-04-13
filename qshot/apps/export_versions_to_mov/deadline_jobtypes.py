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
		'FailureDetectionJobErrors':    1, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}


def submit_rvio_job(jobname, source, dest, start, end, batchname='', fps=24.0,
					audio='', audio_offset=0.0, codec='dnxhd', version_id=None,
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
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'Layer0AudioFiles': audio,
		##'Layer0AudioOffset': audio_offset,
		'LayerCount': 1,
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionHeight': 1080,
		'OutputResolutionWidth': 1920,
		'OutputConvertSRGB': source.lower().endswith('.exr'),
		'OutputFPS': fps,
		'OutputFile': dest
	}
	if codec=='dnxhd':
		plugindata['OutputCodec'] = 'dnxhd'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv422p vcc:b=36000000'
	elif codec=='h264':
		plugindata['OutputCodec'] = 'libx264'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0'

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



def submit_rvio_job2(jobname, source, dest, start, end, batchname='',
					 codec='dnxhd', fps=24.0,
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
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		##'Layer0AudioOffset': audio_offset,
		'LayerCount': 1,
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionHeight': 1080,
		'OutputResolutionWidth': 1920,
		'OutputFPS': fps,
		'OutputFile': dest,
	}
	if codec=='dnxhd':
		plugindata['OutputCodec'] = 'dnxhd'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv422p vcc:b=36000000'
	elif codec=='h264':
		plugindata['OutputCodec'] = 'libx264'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0'


	if not source.lower().endswith('.rv'):
		plugindata.update({
			'Layer0AudioFiles': audio,
			'OutputConvertSRGB': source.lower().endswith('.exr'),
		})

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


"""
Blacklist=
EnvironmentKeyValue0=FOUNDRY_LICENSE=\\qlicense\license\foundry_client.lic
EventOptIns=
Frames=1
Group=rvio
MachineName=STASJON109
Name=ThickBox ShitFace
OverrideTaskExtraInfoNames=False
Plugin=CommandLine
Region=
ScheduledStartDateTime=08/04/2021 20:23
UserName=jo


Arguments=N:\kardemommeby\feature\movies\q065.7.rv   -codec libx264 -outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0 -outgamma 1.0 -quality 0.9 -outfps 24 -rthreads 6  -resize 2172 910   -v  -o N:\kardemommeby\feature\movies\q065.7.mov
Executable=C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe
Shell=default
ShellExecute=False
SingleFramesOnly=False
StartupDirectory=


"""

def submit_rv_session_job(sessionfile, output, jobname='rvio',
						  batchname='Rvio2', codec='h264', fps=24, dry_run=False):
	if not dry_run:
		from Deadline.DeadlineConnect import DeadlineCon
		con = DeadlineCon('deadline.qvisten.no', 8082)
		con = DeadlineCon('deadline.qvisten.no', 8082)

	sessionfile, output = Path(sessionfile), Path(output)


	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name': jobname,
		'OutputDirectory0': output.parent.str,
		'OutputFilename0': output.name,
		#'OutputDirectory1': sessionfile.parent.str,
		#'OutputFilename1': source.name,
		'BatchName': batchname,
		'Frames': 1,
		'Plugin': 'CommandLine',
	})
##	C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe
##	N:\kardemommeby\feature\movies\q065.7.rv
##	-codec libx264 -outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0 -outgamma 1.0 -quality 0.9 -outfps 24 -rthreads 6  -resize 2172 910   -v
##	-o N:\kardemommeby\feature\movies\q065.7.mov
	"""

Arguments=N:\kardemommeby\feature\movies\q065.7.rv   -codec libx264 -outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0 -outgamma 1.0 -quality 0.9 -outfps 24 -rthreads 6  -resize 2172 910   -v  -o N:\kardemommeby\feature\movies\q065.7.mov
Executable=C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe
Shell=default
ShellExecute=False
SingleFramesOnly=False
StartupDirectory=
"""
	if codec=='h264':
		codec = 'libx264'
		outparams = 'pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0'
		extra = ' -quality 0.9 -resize 1920 1200'
	else:
		codec='dnxhd'
		# -outparams pix_fmt=yuv422p vcc:b=36000000
		outparams = 'pix_fmt=yuv422p vcc:b=36000000'
		extra = ' -resize 1920 1200'

	plugindata = {
		'Executable': 'C:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe',
		'Arguments': ('{sessionfile}'
					  ' -codec {codec}'
					  ' -outparams {outparams}'
					  '{extra}'
					  ' -outfps {fps} -rthreads 8   -v'
					  ' -o {output}').format(**locals())
		}

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	output.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], sessionfile, output))

	return rvio_job