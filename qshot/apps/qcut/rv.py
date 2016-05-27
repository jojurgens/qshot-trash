import os
##try:
##	from qshot.lib.qpath import Path
##	from qshot.lib.dicts import sdict
##	import _dependencies.qrender_util as util
##	import _dependencies.qrender_config as config
##except:
##	from qpath import Path
##	from qlib.dict import sdict
##	import qrender.util as util
##	import qrender.config as config
from qshot import Path
from qshot.lib.dicts import sdict
import qconfig.environment as qenv

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


rvio_defaults = sdict(
    rv32 = qenv.get_rv(local_first=True, rvio=False, version=32),
    rv64 = qenv.get_rv(local_first=True, rvio=False, version=64),
    fps = 24,
    codec = 'avc1',
    quality = '1'
)

class PlayList(sdict):
	self._log = register_logger(_LOGNAME+'.Rv')

	def __init__(self,
	             INPUT = '',  # [source, in-put, audio, audio_offset, flags]
	             #OUTPUT = '', # target movie
	             AUDIO = '',  # single audio file for all movies

	             range = '',
	             outfps = rvio_defaults.fps,
	             gaps = 0,

	             #AUDIO_OFFSET = None,
	             #AUDIO_OFFSET_FRAMES = None,
	             #AUDIO_STARTFRAME = None,

	             width = None,
	             height = None,
	             overlay = None,

	             # rvio:
	             OUTPUT = None,
	             quality = '1',#rvio_defaults.quality,
	             codec = rvio_defaults.codec,

	             rthreads = 7,
	             outgamma = 0.8,

	             frameburn = True,
	             rv32 = False,
	             #overlay_framenumber = True,
	             **kwargs):

		if 'fps' in kwargs:
			raise Exception("The fps argument is not allowed. Use 'outfps'")

		self._args = locals().copy()
		self._args.pop('self')

		for k in ('outfps', 'quality', 'codec', 'rthreads', 'outgamma'):
			setattr(self, k, self._args[k])

		#try:
		self.input = self.get_input()
		#except:
		#self.input = -1
		#self.audio = self._get_audio('file', quote=False)
		#self.output = self.get_output()
		self.outres = self.get_outres()


	def __setitem__(self, key, value):#x
		self.__dict__[key] = value


	def rvio_command(self, output=None, tempname=True):
		# path to rvio - use 64 if not movie
		# [ source range audio ]
		#' '.join(self.get_overlay()) +
		#.replace('.mov','.png'
		cmd = (
		    r' "%s\rvio.exe" ' % rvio_defaults['rv32']  +
		    self.input +
		    ' -outfps %s '   % self.outfps +
		    ' -codec "%s" '  % self.codec +
		    ' -quality %s '  % self.quality +
		    ' -outgamma %s ' % self.outgamma +
		    ' -rthreads %s ' % self.rthreads +
		    self.get_outres(True) +
		    ' -v ' +
		    ' -o "%s"' % self.get_output(output, tempname)
		    )
		return cmd

	def get_first_frame(self):
		first_frame = self._args['INPUT']
		if isinstance(first_frame, list):
			return Path(first_frame[0]['image_sequence'])
		else:
			return Path(first_frame)


##	def get_input(self, quotes=True):
##		INPUT = self._args['INPUT']# or self._paths['frame']
##		if not isinstance(INPUT, list):
##			return self.get_multi_input(quotes=quotes)
##
##		if '#' not in INPUT:
##			INPUT = Path(INPUT).splitnum('#1', True)
##
##		INPUT = ' "%s" %s ' % (INPUT, self._args['range'])
##
##		if self.has_audio():
##			audio = self._get_audio('file', quote=False)
##			offset = self._get_audio('offset', quote=False)
##			INPUT = '%s "%s" %s' % (INPUT, audio, offset)
##		return '[ %s ] ' % INPUT


	def get_input(self, quotes=True):
		INPUT = self._args['INPUT']# or self._paths['frame']
		if not isinstance(INPUT, list):
			INPUT = [INPUT]

		shitfuck = []
		for shot in INPUT:
			if not isinstance(shot, dict):
				raise TypeError('Shot definition must be dict')

			if shot.get('cut_in') is not None:
				framerange = '%s-%s' % (shot['cut_in'], shot['cut_out'])
			else:
				framerange = ''

			imseq = shot.get('image_sequence', shot.get('imseq')) # qcut 1.0 compatibility
			imseq = to_unc(imseq)
			if '#' not in imseq:
				imseq = Path(imseq).splitnum('#1', join=True)

			audio = Path(self._args.get('AUDIO', ''))
			#with Path(audio) as audio
			if not audio.exists():
				# PELLE SOLAN HACK AAARRRGHHH
				audio = audio.replace('_0.wav', '.0.wav').replace('_5.wav', '.5.wav')
			if not audio.exists():
				# PELLE SOLAN HACK AAARRRGHHH
				audio = None
			if isinstance(audio, basestring) and audio:
				# When given SINGLE audio file, calculate the required offset for each shot
				#if shot['cut_in'] != 0:
				#	# normalize cut in/out to start at 0
				# add passed offset
				audio_offset = float(shot['cut_in']) / (self.outfps * -1)
				audio = '"%s" -ao %s' % (audio, audio_offset)
			else:
				audio = ''

			shitfuck.append('[ "%s" %s %s ]' % (imseq, framerange, audio))
			#shitfuck.append('[ smptebars,audio=sine,freq=500,amp=0.5,start=1,end=10,fps=25.movieproc ]')

			if self._args['gaps']:
				# http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html#toc-Subsection-13.1.6
				shitfuck.append(('[ solid,red=.5,green=.5,blue=.5,'
				                 'audio=sine,freq=500,amp=0.1,'
				                 'start=1,end=%(gaps)s,fps=25.movieproc ]' % self._args))

		INPUT = '  '.join(shitfuck)# + self._get_audio('file', quote=False)
		return unicode(INPUT)


##	def do_audio_shit(self, quotes=True):
##		INPUT = self._args['INPUT']# or self._paths['frame']
##		shitfuck = []
##		for shot in INPUT:
##			framerange = '%s-%s' % (shot['cut_in'], shot['cut_out'])
##			imseq = to_unc(shot['image_sequence'])
##			imseq = Path(imseq).splitnum('#1', join=True)
##
##			audio = self._args.get('AUDIO', '')
##			if isinstance(audio, basestring) and audio:
##				# When given SINGLE audio file, calculate the required offset for each shot
##				#if shot['cut_in'] != 0:
##				#	# normalize cut in/out to start at 0
##				# add passed offset
##				audio_offset = float(shot['cut_in']) / (self.outfps * -1)
##				audio = '"%s" -ao %s' % (audio, audio_offset)
##			else:
##				audio = ''
##
##
##			shitfuck.append('[ "%s" %s %s ]' % (imseq, framerange, audio))
##
##		INPUT = '  '.join(shitfuck)# + self._get_audio('file', quote=False)
##		return unicode(INPUT)


	def get_output(self, output, tempname=True, unc=True):
		#OUTPUT = self._args['OUTPUT']# or str(self._paths['moviepath'])
##		if tempname:
##			import datetime as dt
##			date_str = datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
##			name, ext = Path(output).splitext()[0]
##			output = name + '__temp_%s.%s' % (date_str, ext)
		output = Path(output)
		output = output.parent / 'rvio_in_progress' / output.name
		output.parent.mkdir()
		output = unicode(output)
		if os.name=='nt':
			output = output.replace('/', '\\')
		if unc:
			output = to_unc(output, config.drivemap)
		return output


	'''
	def _get_audio(self, what, flag=True, quote=True):
		"""
		:param float AUDIO_OFFSET: Per-source audio offset in seconds
		:param float volume: Per-source or global audio volume (default=1)
		:param bool noMovieAudio: Disable source movie's baked-in audio
		:param str audiocodec: Output audio codec (varies with file format)
		:param int audiorate: Output audio sample rate (default from input)
		:param whatev audiochannels: Output audio channels (default from input)
		:param mixed audioformat: Output audio bits (8, 16, 32) and type (int, float)
		:param int audioquality: Output audio quality (for lossy compression codecs) [0, 1] default = 0.5
		"""
	'''

##	def get_overlay(self, args=None):
##		# todo: frame_overlay True/false
##		args = args or self._args
##		#if args.get
##		if args.get('overlay'): # temp hack
##			if args['overlay'].startswith('-overlay '):
##				overlay = args['overlay'][9:]
##			else:
##				overlay = args['overlay']
##		else:
##			overlay = 'frameburn 1.0 1.0 27.0'
##		return overlay


	def has_audio(self):
		return self._args['AUDIO'] not in ('', None)


	def get_outres(self, flag=False):
		if not self._args['width']:
			return ''
		outres = '%s %s' % (self._args['width'], self._args['height'])
		if flag:
			return '-outres ' + outres
		return outres

"""
	def get_overlay(self):
		'''Disabled - RVIO overlays are just total crap'''
		import datetime as dt
		first_frame = self.get_first_frame()
		#date_str = dt.datetime.now().strftime('%b %d %Y, %H:%M')
		date_str = Path(first_frame).created().format('%b %d %Y, %H:%M')
		data = self._args['overlay']
##		{'step': 'anim', 'status': 'ip', 'artist': 'Magnhild W'}

		opacity = 1
		grey = 0.9
		size = 16
		overlaystr = '-overlay watermark %(opacity)s %(grey)s %(size)s ' % locals()

		w = 1375
		h = 576
		left = w-40

		overlays = [overlaystr.replace('watermark', 'frameburn')]

##		if 'projectname' in data:
##			text = data['projectname']
##			if 'copyright' in data:
##				if '(c)' not in data['copyright']:
##					text += ' - (c) '
##				text += data['copyright']
##			overlays.append('%s %s %s "%s" ' % (overlaystr, left, h-20, text))
##
##		elif 'copyright' in data:
##			if '(c)' not in data['copyright']:
##				data['copyright'] = '(c) ' + data['copyright']
##			overlays.append('%s %s %s "%s" ' % (overlaystr, left, h-20, data['copyright']))

		# date
		overlays.append('%s %s %s "%s" ' % (overlaystr, 100, h-20, date_str))

		# name, step, status, artist
		if data.get('name'):
			overlays.append('%s %s %s "%s" ' % (overlaystr,  left, 8, data['name']))
		if data.get('step'):
			overlays.append('%s %s %s "%s" ' % (overlaystr, w-200, 8, data['step']))
		if data.get('status'):
			overlays.append('%s %s %s "%s" ' % (overlaystr, w-300, 8, data['status']))
		if data.get('artist'):
			overlays.append('%s %s %s "%s" ' % (overlaystr, w-400, 8, data['artist']))
		print '\n'.join(overlays)

		return overlays
"""

class Rv(object):

	def __init__(self, INPUT=None, AUDIO=None, gaps=0, network=True, port=45124, **kwargs):
		self.port = port
		self.connection = None
		self.converted = []
		self.errors = []
		self.args = locals().copy()
		self.args.update(self.args.pop('kwargs'))
		del(self.args['self'])
		self.playlist = PlayList(**self.args)


##	def connect(self):
##		import rvNetwork
##		if not self.connection:
##			rvc = rvNetwork.RvCommunicator('Qvisten MoviePlayer');
##			rvc.connect ('127.0.0.1', self.port)
##		else:
##			return self.connection
##
##		if (not rvc.connected) :
##			print "Failed to connect to RV"
##			return False
##		self.connection = rvc
##		return rvc


	def play(self):
		'''Launch shot(s) in Rv'''
		input_string = self.playlist.get_input()
		if not '[' in input_string:
			input_string = ' [' + self.playlist.get_input() + ' ]'

		fps = self.playlist.outfps

		#input_string = self.playlist.get_input()
		rv = (rvio_defaults.rv64, rvio_defaults.rv32)[self.args['rv32']]

		cmd = '"{rv}" {input_string} -fps {fps} -play'.format(**locals())
		print cmd
		import subprocess
		subprocess.Popen(cmd, shell=False)
##		tmp = Path().tempfile(suffix='.bat').write(cmd)
##
##		print '.'*80
##		print tmp
##		print cmd
##		print '.'*80
##
##		return os.startfile(tmp)


	def add(self, file, errors='strict'):
		'''Adds given movie to connected instance of Rv Solo.'''
		connection = self.connect()
		if not connection:
			return False
		cmd = """
		{
			int _ret = 0;
			try
			{
				int before = sources().size();
				add(\"%s\");
				play();
				_ret = sources().size() - before;
			}
			catch (object obj)
			{
				_ret = 0;
			}
			_ret;
		}
		""" % file

		result = connection.remoteEvalAndReturn(cmd)

		if (result == "1") :
			print "added '%s'" % file
		else:
			message = "failed to add '%s'" % file
			if errors=='strict':
				raise Exception, message
			else:
				print message

		connection.disconnect()
		return result=='1' and False or True


	def convert(self, output, wait=True):
		'''Convert the footage to video using RVIO.'''
##		try:
##			from _dependencies.process import process
##		except:
##		from qlib.process import process

		cmd = self.playlist.rvio_command(output, True)
		self.bat = Path().tempfile(suffix='.bat')
		self.bat.write(cmd)

		print str(self.bat).replace('/','\\')
		print ' ]\n'.join(cmd.split(']'))

		#previous_version =

		if wait:
			result = os.system(self.bat)
			if result==0:
				try:
					temp_output = Path(self.playlist.get_output(output, True))
					move_to = temp_output.parent.parent / temp_output.name
					#move_to = move_to.split('__temp')[0] + move_to.ext
					if move_to.exists():
						backup = Path(move_to.parent, 'history',
							          move_to.name).append_date()
						move_to.rename(backup)
					temp_output.rename(move_to)
					return True
				except Exception as err:
					print err
					return False
			else:
				return False
		else:
			result = os.startfile(self.bat)


##from qshot.qt.QtCore import QThread
##
##class QtThread(QtCore.QThread):
##	'''Launches RV in a Qt thread, so the GUI remains responsive.'''
##
##	def __init__(self, parent=None):
##
##		QtCore.QThread.__init__(self, parent)
##		self.starting = False
##		self.running = False
##		self.exiting = False
##		self.failure = False
##		self.finished = False
##		self.process = None
##
##	def __del__(self):
##		self.exiting = True
##		self.wait()
##
##	def play(self, cmd):
##		self.cmd = cmd
##		return self.start()
##
##	def run(self):
##		'''This is never called directly. It is called by Qt once the thread
##		environment has been set up.'''
##		self.starting = True
##		#goDaddyGo = os.system(self.cmd)
##		self.process = process(self.cmd, communicate=False)
####		if goDaddyGo=='0':
####			self.starting = False
####			self.running = True
####		else:
####			self.starting = False
####			self.failure = True
##
##	def setCursor(self, wait, obj, cursor=None):
##		'''Just a cheap hack to have a wait cursor show for a few seconds.
##
##		Use this if you're too lazy to check properly for the processs having finished.
##		if ``cursor`` isn't passed, just sets the standard arrow cursor.::
##
##		  self.window.setCursor(QtCore.Qt.BusyCursor)
##		  QtThread().setCursor(3, self.window())
##		  # Do something. The cursor will change back to default after three seconds
##		'''
##		cursor = cursor and cursor or QtCore.Qt.ArrowCursor
##		self.running = True
##		time.sleep(wait)
##		obj.setCursor(cursor)
##		self.finished = True




class RvSolo(object):
	def __init__(self,
	             sources,
	             fps=25,
	             #comp=None,
	             #layout=None,
	             **kwargs):

		if isinstance(sources, basestring):
			sources = [sources]
		self.sources = []
		self.add(sources)

		self.args = kwargs
		self.args['fps'] = fps

	def add(self, sources, *args, **kwargs):
		keys = (
		    ('pa'          , 'pixel_aspect_ratio', float, 'Per-source pixel aspect ratio'),
		    ('ro'          , 'range_offset'      , int  , 'Per-source range offset'),
		    ('fps'         , 'fps'               , float, 'Per-source or global fps'),
		    ('ao'          , 'audio_offset'      , float, 'Per-source audio offset in seconds'),
		    ('aof'         , 'audio_offset_frames',int,   'Per-source audio offset in frames'),# not implemented
		    ('so'          , 'stereo_offset'     , float, 'Per-source stereo relative eye offset'),
		    ('volume'      , 'volume'            , float, 'Per-source or global audio volume (default=1)'),
		    ('flut'        , 'file_lut'          , str  , 'Per-source file LUT'),
		    ('llut'        , 'source_lut'        , str  , 'Per-source look LUT'),
		    ('pclut'       , 'pre_cache'         , str  , 'Per-source pre-cache software LUT'),
		    ('cmap'        , 'channel_mapping'   , str  , 'Per-source channel mapping (channel names, separated by ',')'),
		    ('crop'        , 'crop'              , int  , 'Per-source crop (xmin, ymin, xmax, ymax)'),
		    ('uncrop'      , 'uncrop'            , int  , 'Per-source uncrop (width, height, xoffset, yoffset)'),
		    ('in_'         , 'cut_in'            , int  , 'Per-source cut-in frame'),
		    ('out'         , 'cut_out'           , int  , 'Per-source cut-out frame'),
		    ('noMovieAudio', 'no_audio'          , bool , 'Disable source movie\'s baked-in audio'))

		if not isinstance(sources, (list, tuple)):
			sources = [sources]

		for src in sources:
			if isinstance(src, basestring):
				self.sources.append({'image_sequence': source})
			elif isinstance(src, dict):
				self.sources.append(src)
			elif isinstance(src, (list, tuple)) and len(src)==3:
				self.add(src)
				#self.sources.append({'image_sequence': src[0], 'cut_in': src[1], 'cut_out': src[2]})

		return self

	def fps(self, fps):
		self.args['fps'] = fps

	def help(self):
		os.system(rvio_defaults.rv64 + '/rv.exe -help')

	def play(self):
		self.playlist = PlayList(self.sources, self.args)

		input_string = self.playlist.get_input()
		if not '[' in input_string:
			input_string = ' [' + self.playlist.get_input() + ' ]'

		#input_string = self.playlist.get_input()
		rv = rvio_defaults.rv64
		cmd = '"%(rv)s/rv.exe" %(input_string)s ' % locals()

		for k, v in self.args.items():
			if isinstance(v, bool):
				v = [0,1][v]
			if k in 'c l ns noRanges over diff tile wipe'.split(' '):
				cmd += ' -%s ' % k
			else:
				cmd += ' -%s %s ' % (k,v)

		cmd += ' -play'

		tmp = Path().tempfile(suffix='.bat').write(cmd)
		print cmd
		return os.startfile(tmp)




def to_unc(pth, drivemap=None):
	'''Replaces drive letters in given path with corresponding unc path on Windows.

	Uses ``config.drivemap` if no mapping passed.

	  >>> print to_unc('P:/myProject', {'p:': r'\\server/projects'})
	  \\server\projects\myProject
	  >>> print to_unc('P:/myProject', {'P': r'\\server\projects'})
	  \\server\projects\myProject
	  '''
	if not drivemap:
		# avoid circular imports, for now
		try:
			import qrender.config as config
		except:
			import qrender_config as config

		drivemap = config.drivemap
	pth = unicode(pth).replace('/', '\\')
	for drive, mapping in drivemap.iteritems():
		if len(drive)==1:
			drive+=':'
		if drive == pth[:-2] or drive.lower() in pth[:2].lower():
			if not mapping.endswith('\\'):
				mapping += '\\'
			pth = mapping + pth[3:]
			break
	return os.path.normpath(pth)