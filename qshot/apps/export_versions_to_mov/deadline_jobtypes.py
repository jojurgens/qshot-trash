
from qshot.qsix import basestring

import os, sys, time
import socket
import requests
import json

from qshot import Path, __version__
import qshot.config.environment as qenv

##if sys.version_info.major == 3:
##	REST = True
##else:
##	from qshot.apps.export_versions_to_mov._import_deadline import DeadlineCon
##	REST = False
REST = True

_JOB_DEFAULTS = {
	'Plugin': 'RVIO',
	'Pool': 'win',
	'Group': 'rvio',
	'MachineName': socket.gethostname(),
	'OverrideJobFailureDetection': True,
	'FailureDetectionJobErrors': 10,  # number of errors it takes to trigger a job failure
	'OverrideTaskFailuredetection': True,
	'FailureDetectionTaskErrors': 10
}

DEADLINE_URL = 'http://deadline.qvisten.no:8082/api/jobs'

"""
Update these functions to use Deadline rest api when required, but do support DeadLienApi as well (the latter is Python2 only)
Strive to preserve formatting, but do add more inline comments (skip basic stiff like logging, printing and declaring varaibles). DO preserve all existing comments. We generally want to keep the diff as smallas possible, so only make changes where absolutely needed

Create a lot of unit tests with complete coverage, particularly for submit_rvio_job
You dont need to test the submitting with DeadlineCon - testing submit with rest is more important and should use mocking and all that stuff

Split tests into multiple classes by area and responsibility
Add single line docstring to each test wexzplaining what it does
Try to avoid repeating too much setup code all the time. Make helper fucntions for generating the test data, possibly passing overrides when they need custom values in some places
Try to avoid repeating the same patch decorators all the time, better to set up mocks ion setUp when something gets reused a lot
Note that theres a lot of examples of what locals() look like throughout the code, use this for figuring out test data
Use tabs, not spaces
Never refer to dicts as dictionary!!!

Thought for 90 seconds
"""

def submit_rvio_job(
	    jobname,  # type: str
		source,  # type: str | Path
		dest,  # type: str | Path
		start,  # type: int
		end,  # type: int
		batchname='',
		codec='dnxhd',
		width=0,
		height=0,
		fps=24.0,
		audio='',
		audio_offset=0.0,
		version_id=None,  # type: int | None # not used?
		jobdata=None,  # type: dict
		plugindata=None,  # type: dict
		dry_run=False,
		visitor=None,
		delete_when_done=False
	):
	source = Path(source)
	dest = Path(dest)

	# Set jobdata to _JOB_DEFAULTS dict and update it with new values
	jobdata = jobdata or {}
	jobdata.update({k: v for k, v in _JOB_DEFAULTS.items() if k not in jobdata})
	jobdata.update({
			k: v
			for k, v in {
				'Name': jobname,
				'OutputDirectory0': dest.parent.str,
				'OutputFilename0': dest.name,
				'OutputDirectory1': source.parent.str,
				'OutputFilename1': source.name,
				'BatchName': batchname,
				'Priority': 80,
				'LimitGroups': 'rvio',
			}.items()
			if k not in jobdata
		}
	)
	# Set OnJobComplete to 'Delete' if delete_when_done is True
	if delete_when_done:
		jobdata['OnJobComplete'] = 'Delete'

	# Adjust width and height for DNxHD codec
	if codec == 'dnxhd':
		if width != 1920:
			width = 1920
		if height != 1080:
			height = 1080

	# Set plugindata dict with default values
	plugindata = plugindata or {}
	plugindata.update({
			k: v
			for k, v in {
				'Layer0Input1': source,
				'Layer0Input1StartFrame': start,
				'Layer0Input1EndFrame': end,
				'Layer0Name': 'main',
				'LayerCount': 1,
				'OutputOverrideCodec': True,
				'OutputOverrideFPS': fps != 24,
				'OutputOverrideResolution': True,
				'OutputResolutionWidth': width or 1920,
				'OutputResolutionHeight': height or 1080,
				'OutputFPS': fps,
				'OutputFile': dest,
			}.items()
			if k not in plugindata
		}
	)

	# Configure codec settings
	if codec == 'dnxhd':
		# -outparams pix_fmt=yuv422p vcc:b=36000000 is configuring the DNXHD codec
		# for a video stream with a 4:2:2 YUV color space and a maximum bitrate of 36 Mbps.
		#
		# `pix_fmt` sets the pixel format of the output video
		# stream. yuv422p specifies a planar YUV 4:2:2 color space with 8 bits
		# per sample.
		#
		# `vcc:b` sets the video bitrate in bits per second. In this
		# case, it is set to 36000000 which corresponds to a bitrate of 36 Mbps.
		# This is the maximum bitrate allowed for DNXHD encoding with the ffmpeg
		# encoder.
		if 'OutputCodec' not in plugindata:
			plugindata['OutputCodec'] = 'dnxhd'
		if 'CommandLine' not in plugindata:
			plugindata['CommandLine'] = '-outparams pix_fmt=yuv422p vcc:b=36000000'
	elif codec == 'h264':
		if 'OutputCodec' not in plugindata:
			plugindata['OutputCodec'] = 'libx264'
		if 'CommandLine' not in plugindata:
			plugindata['CommandLine'] = ' '.join((
				'-outparams',
				'pix_fmt=yuv420p', # Sets the pixel format to YUV 4:2:0, which is a common subsampling method used for video compression.
				'vcc:b=2000000'    # Sets the video bitrate to 2,000,000 bits per second.
				'acc:b=160000'     # Sets the audio bitrate to 160,000 bits per second.
				'vcc:g=30'         # Sets the GOP size, which is the number of frames between keyframes, to 30.
				'cc:profile=high'  # Sets the H.264 profile to high, a high-quality compression setting.
				'vcc:bf=0'         # Sets the number of B-frames to 0, which means that only I-frames and P-frames will be used.
			))
		"""
		I-frames are standalone frames that contain all
		the information needed to display the image. P-frames and B-frames are
		compressed frames that rely on other frames to be decoded.

		P-frames (predictive frames) only contain the differences between the
		current frame and the previous I or P-frame. They use motion
		compensation to compare pixels in the current frame with those in the
		previous frame to calculate the differences. This makes P-frames smaller
		and quicker to encode and decode than I-frames.

		B-frames (bi-predictive frames) use motion compensation to compare
		pixels in the current frame with both the previous and next I or
		P-frame. This makes B-frames even smaller than P-frames and helps reduce
		the overall file size. However, B-frames require more processing power
		to encode and decode than P-frames.

		I-frames provide the most compression but require the highest bitrate,
		while P-frames provide good compression and are used most frequently.
		B-frames provide the best compression but require the most computational
		power and can be more prone to visual artifacts.
		"""

	# Set Layer0AudioFiles if source is not a .rv file
	if not source.lower().endswith('.rv') and 'Layer0AudioFiles' not in plugindata:
		plugindata['Layer0AudioFiles'] = audio

	# Set OutputConvertSRGB to True if source is a .exr file
	if source.lower().endswith('.exr') and 'OutputConvertSRGB' not in plugindata:
		plugindata['OutputConvertSRGB'] = True

	# Call before_submit method of visitor object if it exists
	if visitor:
		visitor.before_submit(None, jobdata, plugindata, dry_run=dry_run)

	# Return jobdata and plugindata if dry_run is True
	if dry_run:
		return jobdata, plugindata

	# Submit job to Deadline
	if REST:
		# Use Deadline REST API to submit the job
		job_payload = {
			'JobInfo': jobdata,
			'PluginInfo': plugindata,
			'AuxFiles': []
		}

		# Send the POST request to the Deadline REST API
		response = requests.post(
			DEADLINE_URL,
			headers={'Content-Type': 'application/json'},
			data=json.dumps(job_payload)
		)

		# Check the response status code
		if response.status_code == 200:
			rvio_job = response.json()
		else:
			raise RuntimeError(response.text)
	else:
		# Submit the job using DeadlineCon
		rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
		# Check if submission was successful
		if isinstance(rvio_job, basestring):
			raise RuntimeError(rvio_job)

	# Call after_submit method of visitor object if it exists
	if visitor:
		visitor.after_submit(None, rvio_job)

	# Ensure the destination directory exists
	dest.parent.mkdir()

	print(
		'Submit Rvio job %s \n\tsource: %s \n\t  dest: %s' % (
			rvio_job['_id'], source, dest
		)
	)

	# Return the job information
	return rvio_job

def execute_rvio_job(source,  # type: Path
					 dest,    # type: Path
					 audio,   # type: Path
					 start,   # type: int
					 end,     # type: int
					 fps,     # type: int
					 codec='dnxhd',
					 width=1920,
					 height=1080,
					 **kwargs):
	"""
	Executes an RVIO job to create a movie file from a series of images and an audio file.

	:param Path source: The source path of the image sequence.
	:param Path dest: The destination path where the movie file will be saved.
	:param Path audio: The path of the audio file to be added to the movie.
	:param int start: The frame number to start the rendering.
	:param int end: The frame number to end the rendering.
	:param int fps: The frames per second of the image sequence.
	:param str codec: The codec to use for the output movie. Default is 'dnxhd'.
	:param int width: The width of the output movie. Default is 1920.
	:param int height: The height of the output movie. Default is 1080.
	"""
	# Prepare the command template
	source, dest = Path(source), Path(dest)
	rvio = qenv.get_rv('rvio')
	currdate = source.modified().datetime if source.exists() else None

	cmd_template = (
		'"{rvio}"'
		' [ "{source}" "{audio}" ]'
		' -v -err-to-out'
		' -outres {width} {height}'
		' -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000'
		' -o "{dest}"'
	)

	cmd = cmd_template.format(**locals())

	tm = time.time()
	print(cmd)
	try:
		dest.parent.mkdir()
	except Exception as e:
		print('Failed to create ' + dest.parent)
		print(repr(e))
		return False
	try:
		import subprocess
		process = subprocess.Popen(
			cmd,
			stdin=subprocess.PIPE,
			stdout=subprocess.PIPE,
			stderr=subprocess.STDOUT,
			creationflags=0x08000000
		)

		# Print progress, but not all
		progress = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
		for line in iter(process.stdout.readline, ''):
			if 'INFO: MovieFFMpeg:' in line:
				if 'done' in line:
					percentage = int(float(line.split('(')[1].split('%')[0]))
					if percentage in progress:
						progress.pop(progress.index(percentage))
						print('    ' + line.rstrip().replace('INFO: MovieFFMpeg: ', ''))
			else:
				print('    ' + line.rstrip())

		# Check that the destination file exists and has been updated (newer than source file)
		assert dest.exists()
		if currdate:
			assert dest.modified().datetime > currdate

		print('Exported %s in %i seconds' % (dest.name, (time.time() - tm)))
	except Exception as err:
		print(repr(err))
		return False
	return True

def submit_qshot_job(jobname, batchname, source, dest, rvio_job, audio, version_id,
					 fps, jobdata_override, plugindata_override, dry_run=False,
					 visitor=None, audio_offset=None, delete_when_done=False):
	connection = DeadlineCon('deadline.qvisten.no', 8082)
	if audio:
		audio_args = ' -audio "%s"' % audio
	else:
		audio_args = ''

	rviojob_id = None if dry_run else rvio_job['_id']

	qshot_args = (
		' -deadline_job {rviojob_id}'
		' -version {version_id}'
		' -width 1920'
		' -height 1080'
		' -fps {fps}'
		' -codec dnxhd'
		' -params "pix_fmt=yuv422p vcc:b=36000000"'
		'{audio_args}'
		' -qshot_version {qshot_version}'
		' -source "{source}"'
		' -dest "{dest}"'
	).format(qshot_version='3.8.0', **locals())

	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name': jobname,
		'Plugin': 'Qshot',
		'Group': '',
		'Priority': 95,
		'BatchName': batchname,
		'JobDependency0': rviojob_id,
		'EnvironmentKeyValue0': r'PYTHONPATH=S:\pipeline\qscripts\qshot'
	})
	if delete_when_done:
		jobdata['OnJobComplete'] = 'Delete'

	plugindata = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot-master\qshot\apps\export_versions_to_mov\cmd_update_qshot.py',
		'Arguments': qshot_args,
		'Version': 2.7
	}
	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	if visitor:
		visitor.before_submit(None, jobdata, plugindata)

	if dry_run:
		if visitor:
			visitor.after_submit(None, None, dry_run=True)
		return jobdata, plugindata
	else:
		job = connection.Jobs.SubmitJob(jobdata, plugindata)

		if isinstance(job, basestring):
			raise RuntimeError(job)

		if visitor:
			visitor.after_submit(None, job)

		print('Submit Qshot job %s' % job['_id'])
		return job

def execute_qshot_job(version, outpath):
	import qshot.apps.export_versions_to_mov.cmd_update_qshot as cmd
	cmd.update_version(version, os.path.normpath(outpath).replace('dnxhd', '%s'))

def _get_extra_info(version):
	job_extra = {
		'ExtraInfo0': version['projectname'],
		'ExtraInfo1': version['seqname'],
		'ExtraInfo2': version['shotname'],
		'ExtraInfo3': version['code'],
		'ExtraInfo4': version.step,
		'ExtraInfo6': version.shot_id,
		'ExtraInfo7': version.version_number,
	}
	plugin_extra = {
		'version.version_number': version['version_number'],
		'version.sequence_id,':      version['sequence_id'],
		'version.projectname,':      version['projectname'],
		'version.project_id,':        version['project_id'],
		'version.shotname,':            version['shotname'],
		'version.seqname,':              version['seqname'],
		'version.shot_id,':              version['shot_id'],
		'version.layer,':                  version['layer'],
		'version.code,':                    version['code'],
		'version.step,':                    version['step'],
		'version.id,':                        version['id'],
	}
	return job_extra, plugin_extra

def submit_rv_session_job(sessionfile, output, jobname='rvio',
						  batchname='Rvio2', codec='h264', fps=24, dry_run=False):
	if not dry_run:
		con = DeadlineCon('deadline.qvisten.no', 8082)

	sessionfile, output = Path(sessionfile), Path(output)

	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name': jobname,
		'OutputDirectory0': output.parent.str,
		'OutputFilename0': output.name,
		'BatchName': batchname,
		'Frames': 1,
		'Plugin': 'CommandLine',
	})

	if codec=='h264':
		codec = 'libx264'
		outparams = 'pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0'
		extra = ' -quality 0.9 -resize 1920 1200'
	else:
		codec = 'dnxhd'
		outparams = 'pix_fmt=yuv422p vcc:b=36000000'
		extra = ' -resize 1920 1200'

	plugindata = {
		'Executable': qenv.get_rv('rvio'),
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

class Visitor(object):
	def __init__(self, project, entity, job_group):
		self.project = project
		self.entity = entity
		self.job_group = job_group

	def before_submit(self, obj, JobInfo, PluginInfo, **kwargs):
		# Custom logic before submitting the job
		#for k in ('PreJobScript', 'PostobScript', 'PreTaskScript', 'PostTaskScripts'):
		#	JobInfo[k] = r'S:\pipeline\hello_world.py'

		#obj.PluginInfo.update({
		#	'project.id': self.project['id'],
		#	'project.code': self.project['id'],
		#	'project.code': self.project['id'],
		#})
		pass

	def after_submit(self, obj, jobs, **kwargs):
		# Custom logic after submitting the job
		pass
