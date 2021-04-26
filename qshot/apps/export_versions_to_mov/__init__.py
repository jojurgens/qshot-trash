if __name__=='__main__':
	import os,sys,imp, time
	# ------------------------------------------------------------------------------
	# set sys.path
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	# ------------------------------------------------------------------------------

	from qshot import Path
	PYRRC = r"C:\Python26_x64\Lib\site-packages\PyQt4\pyrcc4.exe"
	if not os.path.exists(PYRRC):
		PYRRC = r"C:\Python27\Library\bin\pyrcc5.exe" # Anaconda install location

	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)


##	import subprocess
##	print 'Build qrc...'
##	args = {'pyrrc': PYRRC, 'qshot_root': qshot.ROOT}
##	##cmd1 = (r'"{pyrrc}" '
##	##       r'-o "{qshot_root}\ui\icons\qrc.py" '
##	##       r'   "{qshot_root}\ui\icons\qrc.qrc"').format(**args)
##	##print cmd1
##	##pr1 = subprocess.Popen(cmd1)
##	##pr1.communicate()
##	##print '-'*100
##
##	cmd2 = (r'"{pyrrc}" '
##	       r'-o "{qshot_root}\ui\icons_gui\gui_qrc.py" '
##	       r'   "{qshot_root}\ui\icons_gui\gui.qrc"').format(**args)
##	print cmd2
##	pr2 = subprocess.Popen(cmd2)
##	# wait for the processes to finish before replacing text in them
##	pr2.communicate()
##
##	for f in (r"{qshot_root}\ui\icons\qrc.py".format(**args),
##	          r"{qshot_root}\ui\icons_gui\gui_qrc.py".format(**args)):
##		f = Path(f)
##		text = f.read().replace('from PyQt4 import QtCore', 'from qshot.qt import QtCore')
##		f.write(text)
##	print 'Done'
##	time.sleep(2)

# -----------------------------------------------------------------------------

##def diff_jobs(job1, job2):
##	job1, job2 = good_job.copy(), bad_job.copy()
##	props1, props2 = job1.pop('Props'), job2.pop('Props')
##	plug1, plug2 = props1.pop('PlugInfo'), props2.pop('PlugInfo')
##	ignore = 'Name Date DateComp DateStart Mach SnglTskPrg _id Name SchdDate TskFailErr'.split(' ')
##
##	for name, data1, data2 in (
##		('JobInfo', job1, job2),
##		('Props', props1, props2),
##		('PlugInfo', plug1, plug2)):
##		namestr = name
##		for k in sorted(data1.keys()):
##			if k not in ignore:
##				if namestr:
##					print('%s\n%s' % (('-'*80), namestr))
##					namestr = ''
##				if data1[k] != data2[k]:
##					print('%s: %s / %s' % (k, data1[k], data2[k]))


##DEADLINE_API_SUCKS = {
##	'AudioChannels': '2',
##	'AudioCodec': '',
##	'AudioFormat': 'float',
##	'AudioFormatBits': '16',
##	'AudioOverrideChannels': 'False',
##	'AudioOverrideCodec': 'False',
##	'AudioOverrideFormat': 'False',
##	'AudioOverrideQuality': 'False',
##	'AudioOverrideRate': 'False',
##	'AudioQuality': '0.5',
##	'AudioRate': '22050',
##	'BestQuality': 'False',
##	'Build': 'None',
##	'CommandLine': '',
##	'Flags': '',
##	'InitScript': '',
##	'InputChannels': 'R G B',
##	'InputConvert709': 'False',
##	'InputConvertLog': 'False',
##	'InputConvertSRGB': 'False',
##	'InputExposure': '0.0',
##	'InputFlip': 'False',
##	'InputFlop': 'False',
##	'InputGamma': '1.8',
##	'InputOverrideExposure': 'False',
##	'InputOverrideGamma': 'False',
##	'InputOverrideResize': 'False',
##	'InputOverrideScale': 'False',
##	'InputPremultiply': 'False',
##	'InputResizeHeight': '480',
##	'InputResizeWidth': '640',
##	'InputScale': '1.0',
##	'InputUnpremultiply': 'False',
##	'Layer0AudioFiles': '',
##	'Layer0AudioOffset': '0.0',
##	'Layer0Channels': '',
##	'Layer0CropX0': '0',
##	'Layer0CropX1': '0',
##	'Layer0CropY0': '0',
##	'Layer0CropY1': '0',
##	'Layer0DisableAudio': 'False',
##	'Layer0FPS': '24.0',
##	'Layer0FileLut': '',
##	#'Layer0Input1': 'N:\\kutoppen2\\output\\comp\\q000.3\\shots\\q000.3_s001.0\\v001\\q000.3_s001.0_comp_v001.01001.jpg',
##	#'Layer0Input1EndFrame': '1781',
##	#'Layer0Input1StartFrame': '1001',
##	'Layer0Input2': '',
##	'Layer0Input2EndFrame': '0',
##	'Layer0Input2StartFrame': '0',
##	'Layer0LookLut': '',
##	#'Layer0Name': 'Untitled',
##	'Layer0OverrideAudioOffset': 'False',
##	'Layer0OverrideChannels': 'False',
##	'Layer0OverrideCrop': 'False',
##	'Layer0OverrideFPS': 'False',
##	'Layer0OverrideFileLut': 'False',
##	'Layer0OverrideLookLut': 'False',
##	'Layer0OverridePixelAspectRatio': 'False',
##	'Layer0OverridePreCacheLut': 'False',
##	'Layer0OverrideRangeOffset': 'False',
##	'Layer0OverrideStereoOffset': 'False',
##	'Layer0OverrideUnCrop': 'False',
##	'Layer0OverrideVolume': 'False',
##	'Layer0PixelAspectRatio': '1.3333',
##	'Layer0PreCacheLut': '',
##	'Layer0RangeOffset': '0',
##	'Layer0StereoOffset': '0.0',
##	'Layer0UnCropH': '0',
##	'Layer0UnCropW': '0',
##	'Layer0UnCropX': '0',
##	'Layer0UnCropY': '0',
##	'Layer0Volume': '1.0',
##	#'LayerCount': '1',
##	'LeaderFrames': '1',
##	'LeaderScript': '',
##	'NoPrerender': 'False',
##	'OutputChannels': 'R G B',
##	'OutputCodec': '',
##	'OutputCodecQuality': '0.9',
##	'OutputComment': '',
##	'OutputConvert709': 'False',
##	'OutputConvertLog': 'False',
##	'OutputConvertSRGB': 'False',
##	'OutputCopyright': '',
##	'OutputDLut': '',
##	'OutputDataRate': '1',
##	'OutputFPS': '24.0',
##	#'OutputFile': 'N:\\kutoppen2\\movies\\shots\\comp\\q000.3\\q000.3_s001.0_comp_v001.mov',
##	'OutputFormat': 'float',
##	'OutputFormatBits': '16',
##	'OutputGamma': '1.8',
##	'OutputKeyInterval': '1',
##	'OutputOverrideChannels': 'False',
##	'OutputOverrideCodec': 'False',
##	'OutputOverrideCodecQuality': 'False',
##	'OutputOverrideComment': 'False',
##	'OutputOverrideCopyright': 'False',
##	'OutputOverrideDLut': 'False',
##	'OutputOverrideDataRate': 'False',
##	'OutputOverrideFPS': 'False',
##	'OutputOverrideFormat': 'False',
##	'OutputOverrideGamma': 'False',
##	'OutputOverrideKeyInterval': 'False',
##	'OutputOverrideResolution': 'False',
##	'OutputOverrideTimeRange': 'False',
##	'OutputPremultiply': 'False',
##	'OutputResolutionHeight': '480',
##	'OutputResolutionWidth': '640',
##	'OutputStereo': 'False',
##	'OutputTimeFromRV': 'False',
##	'OutputTimeRange': '',
##	'OutputUnpremultiply': 'False',
##	'OverlayScript': '',
##	'OverrideFlags': 'False',
##	'OverrideInitScript': 'False',
##	'OverrideInputChannels': 'False',
##	'OverrideLeaderFrames': 'False',
##	'OverrideLeaderScript': 'False',
##	'OverrideOverlayScript': 'False',
##	'OverrideResample': 'False',
##	'OverrideThreads': 'False',
##	'Resample': 'area',
##	'Threads': '1'
##	}
##
##
##
