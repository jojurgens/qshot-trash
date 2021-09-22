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
		'Pool':  'win',
		'Group': 'rvio',
		#'UserName': os.getenv('USERNAME', os.getenv('USER')),
		'MachineName': socket.gethostname(),
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
		'FailureDetectionTaskErrors':   10,
		#'PreJobScript':                 r"S:\pipeline\hello_world.py",
		#'PostJobScript':                r"S:\pipeline\hello_world.py",
		#'PreTaskScript':                r"S:\pipeline\hello_world.py",
		#'PostTaskScript':               r"S:\pipeline\hello_world.py",
	}
"""
"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe" [ "N:\heltsuper\feature\editorial\qshot_import\animatic01\q013.0_animatic01_v001\q013.0_animatic01_v001_h264.mov" -in 753 -out 795 ]  -outres 1920 1080 -v -err-to-out -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000 -o "N:\heltsuper\feature\movies\shots\animatic\q013.0\dnxhd\q013.0_s013.0-animatic01-v001_duplicate3.mov"



"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe" [ "N:\heltsuper\feature\editorial\qshot_import\animatic01\q013.0_animatic01_v001\q013.0_animatic01_v001_h264.mov" -in 753 -out 795 ]


"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe" "N:\heltsuper\feature\editorial\qshot_import\animatic01\q013.0_animatic01_v001\q013.0_animatic01_v001_h264.mov" -outres 1920 1080  -v -err-to-out -o "N:\heltsuper\feature\output\animatic\ffmpeg\q013.0_animatic.%05d.jpg"

"""

def deadline_and_rvio_can_go_fuck_themself(jobname, batchname, source, dest, dry_run=False):

	##shell> rvio [ foo.mov -in 101 -out 120 ] [ bar.mov -in 58 -out 123 ] -o out.mov
	#commandstr = (
	#	r'"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe"'
	#	' [ "{source}" -in {start} -out {end} ]'
	#	' -outres 1920 1080'
	#	' -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000'
	#	' -v -err-to-out'
	#	' -o "{dest}"').format(**locals())
	#print(commandstr)
	if not dry_run:
		from Deadline.DeadlineConnect import DeadlineCon
		con = DeadlineCon('deadline.qvisten.no', 8082)

	jobdata = {
		'Name': jobname,
		'BatchName': batchname,
		'OutputDirectory0': Path(dest).parent,
		'OutputFilename0': 'q013.0_animatic.%05d.jpg',
		'Plugin': 'FFmpeg',
		'Priority': 100,
		'UserName': 'jo.jurgens'
	}
	plugindata = {
		'InputFile0': source,
		'OutputFile': dest,
		'RvioGoToHell': True,
		'ReplacePadding0': False
		}

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)
	Path(dest).parent.mkdir()
	return rvio_job, jobdata, plugindata



def submit_rvio_job(jobname, source, dest, start, end, batchname='',
					codec='dnxhd', fps=24.0,
					audio='', audio_offset=0.0, version_id=None,
					jobdata=None, plugindata=None, dry_run=False,
					visitor=None, delete_when_done=False):
	if not dry_run:
		from Deadline.DeadlineConnect import DeadlineCon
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
		'Priority':   80,
		'LimitGroups': 'rvio',
	})
	if delete_when_done:
		jobdata['OnJobComplete'] = 'Delete'

	plugindata = {
		'Layer0Input1': source,
		'Layer0Input1StartFrame': start,
		'Layer0Input1EndFrame': end,
		'Layer0Name': 'main',
		'LayerCount': 1,
		'OutputOverrideCodec': True,
		'OutputOverrideFPS': fps != 24,
		'OutputOverrideResolution': True,
		'OutputResolutionHeight': 1080,
		'OutputResolutionWidth': 1920,
		'OutputFPS': fps,
		'OutputFile': dest,
	}
	#  -inlog -outsrgb
	if codec=='dnxhd':
		plugindata['OutputCodec'] = 'dnxhd'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv422p vcc:b=36000000'
	elif codec=='h264':
		plugindata['OutputCodec'] = 'libx264'
		plugindata['CommandLine'] = '-outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0'

	if not source.lower().endswith('.rv'):
		plugindata['Layer0AudioFiles'] = audio

	if source.lower().endswith('.exr'):
		#plugindata['InputConvertLog'] = True
		plugindata['OutputConvertSRGB'] = True

	if jobdata_override:
		jobdata.update(jobdata_override)
	if plugindata_override:
		plugindata.update(plugindata_override)

	if visitor:
		visitor.before_submit(None, jobdata, plugindata)
	if dry_run:
		if visitor:
			visitor.before_submit(None, jobdata, plugindata, dry_run=True)
		return (jobdata, plugindata)


	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)

	if visitor:
		visitor.after_submit(None, rvio_job)

	dest.parent.mkdir()

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))

	return rvio_job

def execute_rvio_job(source, dest, audio, start, end, fps, codec='dnxhd', width=1920, height=1080, **kwargs):
	'''"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe"'
	[ "N:/heltsuper/feature/output/cache_anim/q003.0/shots/q003.0_s001.0/v001/preview/q003.0_s001.0_cache_anim_v001.999-1057@@@@@.png" "N:/heltsuper/feature/footage/q003.0/audio/q003.0_s001.0_v001.wav" ]
	-v -err-to-out -outres 1920 1080 -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000
	-o "N:/heltsuper/feature/movies/shots/cache_anim/q003.0/dnxhd/q003.0_s001.0_cache_anim_v001.mov"'''
	source, dest = Path(source), Path(dest)
	rvio = r'C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe'
	currdate = source.modified().datetime if source.exists() else None

	cmd_template = (
		'"{rvio}"'
		' [ "{source}" "{audio}" ]'
		' -v -err-to-out'
		' -outres {width} {height}'
		' -codec "dnxhd" -outparams pix_fmt=yuv422p vcc:b=36000000'
		' -o "{dest}"')

	cmd = cmd_template.format(**locals())

	import time
	tm = time.time()
	print(cmd)
	dest.parent.mkdir()
	try:
		import subprocess
		process = subprocess.Popen(cmd,
								   stdin=subprocess.PIPE,
								   stdout=subprocess.PIPE,
								   stderr=subprocess.STDOUT,
								   creationflags=0x08000000)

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

		#assert '100%' in result
		assert dest.exists() # 'N:/heltsuper/feature/movies/shots/render/q012.0/dnxhd/q012.0_s001.0_render_main-v001.mov, N:/heltsuper/feature/movies/shots/render/q012.0/dnxhd/q012.0_s002.0_render_main-v001.mov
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

	qshot_args = (' -deadline_job {rviojob_id}'
				  ' -version {version_id}'
				  ' -width 1920'
				  ' -height 1080'
				  ' -fps {fps}'
				  ' -codec dnxhd'
				  ' -params "pix_fmt=yuv422p vcc:b=36000000"'
				  '{audio_args}'
				  ' -source "{source}"'
				  ' -dest "{dest}"').format(**locals())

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
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\cmd_update_qshot2.py',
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
	import qshot.apps.export_versions_to_mov.cmd_update_qshot2 as cmd
	cmd.update_version(version, os.path.normpath(outpath).replace('dnxhd', '%s'))

def _get_extra_info(version):
	job_extra = {
		'ExtraInfo0': version['projectname'],
		'ExtraInfo1': version['seqname'],
		'ExtraInfo2': version['shotname'],
		'ExtraInfo3': '%s/%i' % (version['code'], version['id']),
		'ExtraInfo4': version.step,
		'ExtraInfo5': version.layer,
		'ExtraInfo6': version.version_number,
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
		'version.step,':                     version['step'],
		'version.id,':                         version['id'],
	}
	return job_extra, plugin_extra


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