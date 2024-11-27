"""
Update these functions to use Deadline rest api when required, but do support DeadLienApi as well (the latter is Python2 only)
Strive to preserve formatting, but do add more inline comments (skip basic stiff like logging, printing and declaring varaibles). DO preserve all existing comments. We generally want to keep the diff as smallas possible, so only make changes where absolutely needed

Create a lot of unit tests with complete coverage, particularly for submit_rvio_job
You dont need to test the submitting with DeadlineCon - testing submit with rest is more important and should use mocking and all that stuff

Split tests into multiple classes by area and responsibility
Add single line docstring to each test wexzplaining what it does
Try to avoid repeating too much setup code all the time. Make helper fucntions for generating the test data, possibly passing overrides when they need custom values in some places
Try to avoid repeating the same patch decorators all the time, better to set up mocks ion setUp when something gets reused a lot
NOte that theres a lot of examples of what locals() look like throughout the code, ise this for figiring out test data
Use tabs, not spaces
Never refer to dicts as dictionary!!!
"""

from qshot.qsix import basestring

import os, sys, time
import socket
from qshot import Path, __version__
import qshot.config.environment as qenv

if sys.version_info.major==3:
	print('Deadline not available for Python 3')
	REST = True
else:
	from qshot.apps.export_versions_to_mov._import_deadline import DeadlineCon
	REST = False

_JOB_DEFAULTS =  {
		'Plugin': 'RVIO',
		'Pool':  'win',
		'Group': 'rvio',
		'MachineName': socket.gethostname(),
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
		'FailureDetectionTaskErrors':   10
	}

def submit_rvio_job(
	    jobname, # type: str
		source, # type: str | Path
		dest, # type: str | Path
		start, # type: int
		end, # type: int
		batchname = '',
		codec = 'dnxhd',
		width = 0,
		height = 0,
		fps = 24.0,
		audio = '',
		audio_offset = 0.0,
		version_id = None, # type: int | None # not used?
		jobdata = None, # type: dict
		plugindata = None, # type: dict
		dry_run = False,
		visitor = None,
		delete_when_done = False
	):
	"""
	Submit an RVIO job to Deadline.

	:param str jobname: Name of the RVIO job.
	:param str source: Path to the source media file.
	:param str dest: Path to the output RV file.
	:param int start: Starting frame number.
	:param int end: Ending frame number.
	:param str batchname: Name of the batch.
	:param str codec: Output video codec.
	:param float fps: Output video frame rate.
	:param str audio: Path to the audio file.
	:param float audio_offset: Audio offset in seconds.
	:param str version_id: Version ID. Not used?
	:param dict jobdata: Optional dict with job data.
	:param dict plugindata: Optional dict with plugin data.
	:param bool dry_run: If True, only return the job and plugin data without submitting the job.
	:param visitor: Optional visitor object with before/after submit hooks.
	:param bool delete_when_done: If True, delete the job when it's completed.

	:return: Dict with the RVIO job information.
	""" # chatgpt
	if not dry_run:
		# Import the DeadlineCon class from the Deadline.DeadlineConnect module
		con = DeadlineCon('deadline.qvisten.no', 8082)

	# Create copies of jobdata and plugindata to override later
	jobdata_override = jobdata
	plugindata_override = plugindata

	# Convert source and dest to Path objects
	source, dest = Path(source), Path(dest)

	# Set jobdata to _JOB_DEFAULTS dict and update it with new values
	jobdata = _JOB_DEFAULTS.copy()
	jobdata.update({
		'Name': jobname,
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0': dest.name,
		'OutputDirectory1': source.parent.str,
		'OutputFilename1': source.name,
		'BatchName': batchname,
		'Priority': 80,
		'LimitGroups': 'rvio',
	})
	# Set OnJobComplete to 'Delete' if delete_when_done is True
	if delete_when_done:
		jobdata['OnJobComplete'] = 'Delete'

	if codec=='dnxhd' and (width!=1920):
		width = 1920
	if codec=='dnxhd' and (height!=1080):
		height = 1080

	# Set plugindata dict with default values
	plugindata = {
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'LayerCount': 1,
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionWidth':  width or 1920,
		'OutputResolutionHeight': height or 1080,
		'OutputFPS': fps,
		'OutputFile': dest,
	}
	# Set OutputCodec and CommandLine based on codec value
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
		plugindata['OutputCodec'] = 'dnxhd'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv422p vcc:b=36000000'

	elif codec == 'h264':
		plugindata['OutputCodec'] = 'libx264'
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
	if not source.lower().endswith('.rv'):
		plugindata['Layer0AudioFiles'] = audio

	# Set OutputConvertSRGB to True if source is a .exr file
	if source.lower().endswith('.exr'):
		plugindata['OutputConvertSRGB'] = True

	# Update jobdata and plugindata with overrides if they exist
	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	# Call before_submit method of visitor object if it exists
	if visitor:
		visitor.before_submit(None, jobdata, plugindata, dry_run=dry_run)

	# Return jobdata and plugindata if dry_run is True
	if dry_run:
		return (jobdata, plugindata)

	# Submit job to Deadline and store the result in rvio_job variable
	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)

	# Raise a RuntimeError if rvio_job is a string
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	if REST:
		# USE DEADLINE REST API HERE
		# SOMETHING SIMILAR TO THIS:
		'''
		# Job submission payload, using the  job and plugin values defined aboev
		job_payload = {
			'JobInfo': {
				'Name': '%s: %s (Nuke 15)' % (
					os.getenv('PROJECTNAME', 'UNKNOWN_PROJECT'),
					os.path.basename(nuke.root().name())
				),
				'Plugin':...
			},

			'PluginInfo': {
				/...
			},
			'AuxFiles': []
		}

		# Submit the job
		print("""
	........................................................................................
	import requests, json
	response = requests.post(
		'%s',
		headers=%s,
		data=json.dumps({\n %s\n}))
	print('Submitted job %%s.' %% response.json()['_id']
		  if response.status_code else response.text)
	........................................................................................
		""" % (url, headers, pprint.pformat(job_payload)[1:-1]))

		response = requests.post(url, headers=headers, data=json.dumps(job_payload))

		# Check response
		if response.status_code:
		    rvio_job = response.json()
		else:
		    raise RuntimeError(response.text)
			  '''
	else:
		rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	if visitor:
		visitor.after_submit(None, rvio_job)

	dest.parent.mkdir()

	print(
		'Submit Rvio job %s \n\tsource: %s \n\t  dest: %s' % (
			rvio_job['_id'], source, dest
	))
	# Example of locals at this point:
	"""
	{'audio': '',
 'audio_offset': 0.0,
 'batchname': 'QShot Rvio Nov 29, 13:49',
 'codec': 'h264',
 'con': <Deadline.DeadlineConnect.DeadlineCon instance at 0x0000000019165488>,
 'delete_when_done': False,
 'dest': Qpath(u'//storage01/pipeline/pipeline/test_projects/qshot_test_project/dailies/2024-11-29/w.mov'),
 'dry_run': False,
 'end': 1,
 'fps': 666L,
 'height': 1080,
 'jobdata': {'BatchName': 'QShot Rvio Nov 29, 13:49',
             'FailureDetectionJobErrors': 10,
             'FailureDetectionTaskErrors': 10,
             'Group': 'rvio',
             'LimitGroups': 'rvio',
             'MachineName': 'STASJON109',
             'Name': u'qshot_test_project - w (Qshot Rvio - 48 shots)',
             'OutputDirectory0': u'//storage01/pipeline/pipeline/test_projects/qshot_test_project/dailies/2024-11-29',
             'OutputDirectory1': u'S:/pipeline/qshot_storage2/rv/rv_jo.jurgens/2024-11-29/13',
             'OutputFilename0': u'w.mov',
             'OutputFilename1': u'69ef1e70-ae50-11ef-a844-1860247dfd52.rv',
             'OverrideJobFailureDetection': True,
             'OverrideTaskFailuredetection': True,
             'Plugin': 'RVIO',
             'Pool': 'win',
             'Priority': 80},
 'jobdata_override': None,
 'jobname': u'qshot_test_project - w (Qshot Rvio - 48 shots)',
 'plugindata': {'CommandLine': '-outparams pix_fmt=yuv420p vcc:b=2000000acc:b=160000vcc:g=30cc:profile=highvcc:bf=0',
                'Layer0Input1': Qpath(u'S:/pipeline/qshot_storage2/rv/rv_jo.jurgens/2024-11-29/13/69ef1e70-ae50-11ef-a844-1860247dfd52.rv'),
                'Layer0Input1EndFrame': 1,
                'Layer0Input1StartFrame': 1,
                'Layer0Name': 'main',
                'LayerCount': 1,
                'OutputCodec': 'libx264',
                'OutputFPS': 666L,
                'OutputFile': Qpath(u'//storage01/pipeline/pipeline/test_projects/qshot_test_project/dailies/2024-11-29/w.mov'),
                'OutputOverrideCodec': True,
                'OutputOverrideFPS': True,
                'OutputOverrideResolution': True,
                'OutputResolutionHeight': 1080,
                'OutputResolutionWidth': 1920},
 'plugindata_override': None,
 'rvio_job': {u'Aux': [],
              u'Bad': [],
              u'ComFra': 0,
              u'CompletedChunks': 0,
              u'DataSize': -1,
              u'Date': u'2024-11-29T13:49:47.0607585+01:00',
              u'DateComp': u'0001-01-01T00:00:00Z',
              u'DateStart': u'0001-01-01T00:00:00Z',
              u'Errs': 0,
              u'ExtraElements': None,
              u'FailedChunks': 0,
              u'IsSub': False,
              u'Mach': u'STASJON109',
              u'Main': False,
              u'MainEnd': 0,
              u'MainStart': 0,
              u'OutDir': [u'//storage01/pipeline/pipeline/test_projects/qshot_test_project/dailies/2024-11-29',
                          u'S:/pipeline/qshot_storage2/rv/rv_jo.jurgens/2024-11-29/13'],
              u'OutFile': [u'w.mov',
                           u'69ef1e70-ae50-11ef-a844-1860247dfd52.rv'],
              u'PendingChunks': 0,
              u'Plug': u'RVIO',
              u'Props': {... abbreviated...
                         u'Name': u'qshot_test_project - w (Qshot Rvio - 48 shots)',
                         u'NoBad': False,
                         u'PlugInfo': ...same as above...,
                         u'White': False},
              u'_id': u'6749b86b47451101f8d2b62e'},
 'source': Qpath(u'S:/pipeline/qshot_storage2/rv/rv_jo.jurgens/2024-11-29/13/69ef1e70-ae50-11ef-a844-1860247dfd52.rv'),
 'start': 1,
 'version_id': None,
 'visitor': None,
 'width': 1920}
 """
	return rvio_job

def execute_rvio_job(source, # type: Path
					 dest,   # type: Path
					 audio,  # type: Path
					 start,  # type: int
					 end,    # type: int
					 fps,    # type: int
					 codec = 'dnxhd',
					 width = 1920,
					 height = 1080,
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
	# C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe"'
	# [ "N:/heltsuper/FeaTurE/OutPuT/cache_anim/q003.0/shots/q003.0_s001.0/v001/preview/q003.0_s001.0_cache_anim_v001.999-1057@@@@@.png" "N:/heltsuper/FeaTurE/FooTagE/q003.0/audio/q003.0_s001.0_v001.wav" ]
	# -v -err-to-out -outres 1920 1080 -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000
	# -o "N:/heltsuper/FeaTurE/movies/shots/cache_anim/q003.0/dnxhd/q003.0_s001.0_cache_anim_v001.mov"'''
	source, dest = Path(source), Path(dest)
	rvio = qenv.get_rv('rvio')
	currdate = source.modified().datetime if source.exists() else None

	cmd_template = (
		'"{rvio}"'
		' [ "{source}" "{audio}" ]'
		' -v -err-to-out'
		' -outres {width} {height}'
		' -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000'
		' -o "{dest}"')

	cmd = cmd_template.format(**locals())

	tm = time.time()
	print(cmd)
	try:
		dest.parent.mkdir()
	except Exception as e:
		print('Failed to create ' + dest.parent)
		print(repr(err))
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

		# print a limited amount
		progress = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
		for line in iter(process.stdout.readline,''):
			if 'INFO: MovieFFMpeg:' in line:
				if 'done' in line:
					percentage = int(float(line.split('(')[1].split('%')[0]))
					if percentage in progress:
						progress.pop(progress.index(percentage))
						print('    ' + line.rstrip().replace('INFO: MovieFFMpeg: ', ''))
			else:
				print('    ' + line.rstrip())

		# Check that the destination file exists and that it has been modified more recently than the source file
		assert dest.exists()
		if currdate:
			assert dest.modified().datetime > currdate

		print('Exported %s in %i seconds' % (dest.name, (time.time()-tm)))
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
		#if audio_offset:
		#	audio_args += ' -audio_offset %s' % audio_offset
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
		'Name':    jobname,
		'Plugin': 'Qshot',
		'Group': '',
		'Priority':   95,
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
		return (jobdata, plugindata)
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
		#'OutputDirectory1': sessionfile.parent.str,
		#'OutputFilename1': source.name,
		'BatchName': batchname,
		'Frames': 1,
		'Plugin': 'CommandLine',
	})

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
		#for k in ('PreJobScript', 'PostobScript', 'PreTaskScript', 'PostTaskScripts'):
		#	JobInfo[k] = r'S:\pipeline\hello_world.py'

		#obj.PluginInfo.update({
		#	'project.id': self.project['id'],
		#	'project.code': self.project['id'],
		#	'project.code': self.project['id'],
		#})
		pass

	def after_submit(self, obj, jobs, **kwargs):
		pass