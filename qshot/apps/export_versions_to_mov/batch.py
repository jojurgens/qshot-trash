import os
import sys
from datetime import datetime
from qshot import Path, api, NULL
import qshot.projectpaths as pp
import qshot.projectpaths.version_path as vp

try:
	from Deadline.DeadlineConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')

DEADLINE_API_SUCKS = {
	'AudioChannels': '2',
	'AudioCodec': '',
	'AudioFormat': 'float',
	'AudioFormatBits': '16',
	'AudioOverrideChannels': 'False',
	'AudioOverrideCodec': 'False',
	'AudioOverrideFormat': 'False',
	'AudioOverrideQuality': 'False',
	'AudioOverrideRate': 'False',
	'AudioQuality': '0.5',
	'AudioRate': '22050',
	'BestQuality': 'False',
	'Build': 'None',
	'CommandLine': '',
	'Flags': '',
	'InitScript': '',
	'InputChannels': 'R G B',
	'InputConvert709': 'False',
	'InputConvertLog': 'False',
	'InputConvertSRGB': 'False',
	'InputExposure': '0.0',
	'InputFlip': 'False',
	'InputFlop': 'False',
	'InputGamma': '1.8',
	'InputOverrideExposure': 'False',
	'InputOverrideGamma': 'False',
	'InputOverrideResize': 'False',
	'InputOverrideScale': 'False',
	'InputPremultiply': 'False',
	'InputResizeHeight': '480',
	'InputResizeWidth': '640',
	'InputScale': '1.0',
	'InputUnpremultiply': 'False',
	'Layer0AudioFiles': '',
	'Layer0AudioOffset': '0.0',
	'Layer0Channels': '',
	'Layer0CropX0': '0',
	'Layer0CropX1': '0',
	'Layer0CropY0': '0',
	'Layer0CropY1': '0',
	'Layer0DisableAudio': 'False',
	'Layer0FPS': '24.0',
	'Layer0FileLut': '',
	#'Layer0Input1': 'N:\\kutoppen2\\output\\comp\\q000.3\\shots\\q000.3_s001.0\\v001\\q000.3_s001.0_comp_v001.01001.jpg',
	#'Layer0Input1EndFrame': '1781',
	#'Layer0Input1StartFrame': '1001',
	'Layer0Input2': '',
	'Layer0Input2EndFrame': '0',
	'Layer0Input2StartFrame': '0',
	'Layer0LookLut': '',
	#'Layer0Name': 'Untitled',
	'Layer0OverrideAudioOffset': 'False',
	'Layer0OverrideChannels': 'False',
	'Layer0OverrideCrop': 'False',
	'Layer0OverrideFPS': 'False',
	'Layer0OverrideFileLut': 'False',
	'Layer0OverrideLookLut': 'False',
	'Layer0OverridePixelAspectRatio': 'False',
	'Layer0OverridePreCacheLut': 'False',
	'Layer0OverrideRangeOffset': 'False',
	'Layer0OverrideStereoOffset': 'False',
	'Layer0OverrideUnCrop': 'False',
	'Layer0OverrideVolume': 'False',
	'Layer0PixelAspectRatio': '1.3333',
	'Layer0PreCacheLut': '',
	'Layer0RangeOffset': '0',
	'Layer0StereoOffset': '0.0',
	'Layer0UnCropH': '0',
	'Layer0UnCropW': '0',
	'Layer0UnCropX': '0',
	'Layer0UnCropY': '0',
	'Layer0Volume': '1.0',
	#'LayerCount': '1',
	'LeaderFrames': '1',
	'LeaderScript': '',
	'NoPrerender': 'False',
	'OutputChannels': 'R G B',
	'OutputCodec': '',
	'OutputCodecQuality': '0.9',
	'OutputComment': '',
	'OutputConvert709': 'False',
	'OutputConvertLog': 'False',
	'OutputConvertSRGB': 'False',
	'OutputCopyright': '',
	'OutputDLut': '',
	'OutputDataRate': '1',
	'OutputFPS': '24.0',
	#'OutputFile': 'N:\\kutoppen2\\movies\\shots\\comp\\q000.3\\q000.3_s001.0_comp_v001.mov',
	'OutputFormat': 'float',
	'OutputFormatBits': '16',
	'OutputGamma': '1.8',
	'OutputKeyInterval': '1',
	'OutputOverrideChannels': 'False',
	'OutputOverrideCodec': 'False',
	'OutputOverrideCodecQuality': 'False',
	'OutputOverrideComment': 'False',
	'OutputOverrideCopyright': 'False',
	'OutputOverrideDLut': 'False',
	'OutputOverrideDataRate': 'False',
	'OutputOverrideFPS': 'False',
	'OutputOverrideFormat': 'False',
	'OutputOverrideGamma': 'False',
	'OutputOverrideKeyInterval': 'False',
	'OutputOverrideResolution': 'False',
	'OutputOverrideTimeRange': 'False',
	'OutputPremultiply': 'False',
	'OutputResolutionHeight': '480',
	'OutputResolutionWidth': '640',
	'OutputStereo': 'False',
	'OutputTimeFromRV': 'False',
	'OutputTimeRange': '',
	'OutputUnpremultiply': 'False',
	'OverlayScript': '',
	'OverrideFlags': 'False',
	'OverrideInitScript': 'False',
	'OverrideInputChannels': 'False',
	'OverrideLeaderFrames': 'False',
	'OverrideLeaderScript': 'False',
	'OverrideOverlayScript': 'False',
	'OverrideResample': 'False',
	'OverrideThreads': 'False',
	'Resample': 'area',
	'Threads': '1'
	}




def batch_submit(project, step=None, seqs='', shots='', versions='', force=False, batch_id=None):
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

	versions = api.find('Version', filters)

	jobs = []
	for v in versions:
		movpath = vp.movie_path(v)
		if movpath.exists() and not force:
			pass
			#update_version(v, movpath)
		else:
			job = submit_version(v, batch_id=batch_id)
			jobs.append(job)
	return jobs

def update_version(version, movpath, force=False, metadata=None):
	from qshot import api
	if isinstance(version, (int, long)):
		version = api.resolve('Version', version)
	if not force:
		movpath = Path(movpath)
		if movpath.exists():
			if version.movie_date:
				dates = (v.movie_date.strftime('%Y-%m-%d %H:%M:%S'),
						 movpath.modified().str)
				if dates[0] == dates[1]:
					return version, {}
	v = api.resolve('Version', version, )
	changes = api.version.add_movie_to_version(v, movpath, metadata=metadata)
	return v, changes


def submit(version, moviepath='', batch_id=None, force=False):
	v = version
	if v._filetypes=='mov' and not force:
		# FixMe: Check date in mov vs file date on version - like if image sequence has been updated
		return
	proxypath = vp.extract_path(v, fullres=False).replace('%tiff', 'tiff')

	sourcepath =  os.path.normpath(proxypath) % v.source_in
	outpath = Path(moviepath or vp.movie_path(v))
	print('%s (%i-%i) - %s' % (v.code, v.source_in, v.source_out, sourcepath))


	jobname = '%s: %s (%i frame%s, rvio)' % (v.projectname, v.code, v.length,
											 's' if v.length>1 else '')
	batchname = ('rvio-{prj}-{seq}-{step} ({date}){batch_id}'
				 .format(prj = v.projectname,
						 seq = v.seqname,
						 step = v.step,
						 date = datetime.now().strftime('%Y-%m-%d'),
						 batch_id = (' (%s)' % batch_id) if batch_id else ''))
	jobs = do_submit(name = jobname,
					source = sourcepath,
					dest = os.path.normpath(outpath),
					start = v.source_in,
					end = v.source_out,
					batchname = batchname,
					version_id = v.id,
					fps = v.project.fps or 24
					)
	return jobs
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
		'Name':    name + ' update qshot',
		'Plugin': 'Python',
		'Pool':  'windows',
		'Group': 'rvio',
		'Username': 'jo',
		'Priority':   10,
		'BatchName': batchname,
		'JobDependency0': rvio_job['_id'],
		'custom.dildo': 123,
		'OverrideJobFailureDetection':  True,
		'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
		'OverrideTaskFailuredetection': True,
		'FailureDetectionTaskErrors':   1,
	}
	qshot_job_plugin = {
		'ScriptFile': r'S:\pipeline\qscripts\studio\cmd_update_qshot.py',
		'Arguments': qshot_args,
		'Version': 2.7,
		'custom.dildo': 666,
	}

	qshot_job = con.Jobs.SubmitJob(qshot_job, qshot_job_plugin)
	print('Submit Qshot job %s' % qshot_job['_id'])
	return rvio_job, qshot_job

def update_version_callback(version_id, moviepath):
	api.version.add_movie_to_version(version_id, moviepath)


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
	batch_submit('kardemommeby', step='block', seqs='q666.0', force=True, batch_id=2)