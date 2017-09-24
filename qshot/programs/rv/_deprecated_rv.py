# RV PUSH
"""
usage: rvpush [-tag <tag>] <command> <commandArgs>
	   rvpush set <mediaArgs>
	   rvpush merge <mediaArgs>
	   rvpush mu-eval <mu>
	   rvpush mu-eval-return <mu>
	   rvpush py-eval <python>
	   rvpush py-eval-return <python>
	   rvpush py-exec <python>
	   rvpush url rvlink://<rv-command-line>

	   Examples:

	   To set the media contents of the currently running RV:
		   rvpush set [ foo.mov -in 101 -out 120 ]

	   To add to the media contents of the currently running RV with tag "myrv":
		   rvpush -tag myrv merge [ fooLeft.mov fooRight.mov ]

	   To execute arbitrary Mu code in the currently running RV:
		   rvpush mu-eval 'play()'

	   To execute arbitrary Mu code in the currently running RV, and print the result:
		   rvpush mu-eval-return 'frame()'

	   To evaluate an arbitrary Python expression in the currently running RV:
		   rvpush py-eval 'rv.commands.play()'

	   To evaluate an arbitrary Python expression in the currently running RV, and print the result:
		   rvpush py-eval-return 'rv.commands.frame()'

	   To execute arbitrary Python statements in the currently running RV:
		   rvpush py-exec 'from rv import commands; commands.play()'

	   To process an rvlink url in the currently running RV, loading a movie into the current session:
		   rvpush url 'rvlink:// -reuse 1 foo.mov'

	   To process an rvlink url in the currently running RV, loading a movie into a new session:
		   rvpush url 'rvlink:// -reuse 0 foo.mov'

	   Set environment variable RVPUSH_RV_EXECUTABLE_PATH if you want rvpush to
	   start something other than the default RV when it cannot find a running
	   RV.  Set to 'none' if you want no RV to be started.

	   Exit status:
			4: Connection to running RV failed
		   11: Could not connect to running RV, and could not start new RV
		   15: Cound not connect to running RV, started new one.


When calling rvpush with the fullscreen argument, this works the first
time. The *second* time rvpush is called with the *same* tag and fullscreen, it will crash.

This works:

rvpush -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
rvpush -tag schrunch set "smptebars,audio=sine,freq=5000,start=1,end=30,fps=30.movieproc"

The second time rvpush is called with a movieproc, it works, but I
get an error message saying Cannot access file -fullscreen (1).

rvpush -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc" -fullscreen
rvpush -tag schrunch set "smptebars,audio=sine,freq=9000,start=1,end=30,fps=30.movieproc" -fullscreen

In some cases, when loading sessions, Rv will just crash on the second
load when the fullscreen argument is included

Also, I cant put the fullscreen argument anywhere else than at the end
rvpush -fullscreen -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
rvpush -tag schrunch -fullscreen  set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"


rvpush -tag schrunch set "C:\qvisten_pipeline\rvpushcrash.rv" -fullscreen
rvpush -tag schrunch set "C:\qvisten_pipeline\rvpushcrash.rv" -fullscreen
rvpush -tag schrunch set "smptebars,audio=sine,freq=9000,start=1,end=30,fps=30.movieproc" -fullscreen


rvpush  -fullscreen  -tag schrunch set "smptebars,audio=sine,freq=1000,start=1,end=30,fps=30.movieproc"
Cannot access file -fullscreen (1)


Normally, I always call rvpush with the same tags, since I cant know if the user has closed Rv in the meantime
I cant know in advance whether the user has clos

"""

# rvpush fullscreen
def Rv__rvpush__fullscreen_fail():
	if CONFIG.devoptions.RV_FULLSCREEN:
		fullscreen = ('', '-fullscreen')[self.rv_options['fullscreen']]
		if not self.rvPushTag2:
			import time
			self.__class__.rvPushTag2 = str(time.time())
		#else:
		#	fullscreen = ''
		tag = self.rvPushTag2
##		"c:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe" -tag asdasd set -noMovieAudio  "S:\pipeline\qube\temp\rv_jo\2015-09-14\16\7ecb42de-5aec-11e5-ac88-d4bed993c8ff.rv"


		# temp hack for quicktime playing
		# todo: dont wrap the input string in quotes here. Should be done where it is defined
		chunks = [x for x in input_string.split('"')  if x.strip()]
		is_quicktime = any([Path(chunk).ext.lower() in ('.mov','.mp4',',mv4')\
		                    for chunk in chunks])
		if self.use_session():# and not is_quicktime:
			111



# REMOVED Oct 2014
##	def convert(self, output, callback=None, wait=False, head=0, tail=0,
##	            execute=True, tempname=False, **kwargs):
##		'''Convert the footage to video using RVIO.
##		If ``execute`` is False, only returns the Rvio command.'''
##		self.__debug('')
##
##		if not output:
##			raise ValueError('output not specified')
##
##		cmd = self.playlist.rvio_command(output, tempname=tempname,
##		                                 head=head, tail=tail, **kwargs)
##
##		if not execute:
##			return cmd
##
##		Path(output).parent.mkdir()
##		self.bat = Path().tempfile(suffix='.bat')
##		#self.bat = Path(r'S:\pipeline\qube\temp\rvio_%s_%s.bat').append_date(now=True)
##		self.bat.write(cmd)
##
##		print str(self.bat).replace('/','\\')
##		print ' ]\n'.join(cmd.split(']'))
##
##		if callback:
##			callback(locals())
##
##		if wait:
##			#result = os.system(self.bat)
##			import subprocess, time
##			process = subprocess.Popen(self.bat, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
##			while 1:
##				ANAL = process.stdout.readline()
##				print 'subprocess', ANAL.trim()
##				time.sleep(0.2)
##
##			if result==0:
##				try:
##					temp_output = Path(self.playlist.get_output(output, True, head=head, tail=tail))
##
##					move_to = temp_output.parent.parent / temp_output.name
##					#move_to = move_to.split('__temp')[0] + move_to.ext
##					if move_to.exists():
##						backup = Path(move_to.parent, 'history',
##							          move_to.name).append_date()
##						move_to.rename(backup)
##					temp_output.rename(move_to)
##					return True
##				except Exception as err:
##					print err
##					return False
##			else:
##				return False
##		else:
##			result = os.startfile(self.bat)
##			print cmd
##		return cmd





##keys = (
##    ('pa'          , 'pixel_aspect_ratio', float, 'Per-source pixel aspect ratio'),
##    ('ro'          , 'range_offset'      , int  , 'Per-source range offset'),
##    ('fps'         , 'fps'               , float, 'Per-source or global fps'),
##    ('ao'          , 'audio_offset_seconds'      , float, 'Per-source audio offset in seconds'),
##    ('aof'         , 'audio_offset_frames',int,   'Per-source audio offset in frames'),# not implemented
##    ('so'          , 'stereo_offset'     , float, 'Per-source stereo relative eye offset'),
##    ('volume'      , 'volume'            , float, 'Per-source or global audio volume (default=1)'),
##    ('flut'        , 'file_lut'          , str  , 'Per-source file LUT'),
##    ('llut'        , 'source_lut'        , str  , 'Per-source look LUT'),
##    ('pclut'       , 'pre_cache'         , str  , 'Per-source pre-cache software LUT'),
##    ('cmap'        , 'channel_mapping'   , str  , 'Per-source channel mapping (channel names, separated by ',')'),
##    ('crop'        , 'crop'              , int  , 'Per-source crop (xmin, ymin, xmax, ymax)'),
##    ('uncrop'      , 'uncrop'            , int  , 'Per-source uncrop (width, height, xoffset, yoffset)'),
##    ('in_'         , 'cut_in'            , int  , 'Per-source cut-in frame'),
##    ('out'         , 'cut_out'           , int  , 'Per-source cut-out frame'),
##    ('noMovieAudio', 'no_audio'          , bool , 'Disable source movie\'s baked-in audio'))




"""
if __name__=='__main__':
	# solan: cut_in is 47, but footage starts on 1
	rv = Rv(
		[{'audio': FEATURE+u'solan/editorial/sequences/q002.0/audio/q002.0_s002.0_h06_t06.wav',
	      'audio_offset_frames': 0,
	      'code': u'q002.0_s002.0',
	      'cut_in': 47,
	      'cut_out': 96,
	      'source': (r'N:\solan\footage\q002.0\shots\q002.0_s002.0\output_comp\v001'
	                 r'\q002.0_s002.0_comp_v001.%04d.jpeg')
	      }])
	rv.play()



{'audio': u'N:/knutsen/editorial/sequences/q002.0/audio/q002.0_v001.wav',
				   'audio_offset_frames': 0,
				   'cut_in': 1001,
				   'cut_out': 1369,
				   'edit_in': 0,
				   'edit_out': 368,
				   'image_sequence': Path(u'N:\\knutsen\\footage\\q002.0\\shots\\q002.0_s001.0\\output_layout\\v001\\q002.0_s001.0_layout_v001.%05d.jpg'),
				   'output_dir': Path(u'N:/knutsen/editorial/sequences/q002.0'),
				   'output_name': u'q002.0_layout.mov'},
"""