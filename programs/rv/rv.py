import sys, os
from random import randint

import qconfig.environment as qenv
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.lib.qrender_util as util

##try:
##	from qscripts_config import rvio_exe, rv32, rv64, rv_version
##except:
##	rv_version = '3.12.17'
##	rvio_exe = r'S:\pipeline\programfiles\rv\rv-win32-x86-%s\bin\rvio.exe' % rv_version
##	rv32     = r'S:\pipeline\programfiles\rv\rv-win32-x86-%s\bin\rv.exe' % rv_version
##	rv64     = r'S:\pipeline\programfiles\rv\rv-win64-x86-%s\bin\rv.exe' % rv_version

rvio_defaults = sdict(
    #rv32 = rv32.replace('\\rv.exe',''),
    #rv64 = rv64.replace('\\rv.exe',''),
    #rvio_exe =
    fps = 24,
    codec = 'avc1',
    quality = '1'
)
#RVIO = rvio_exe
#del(rvio_exe)

# blahrggh - move to global
# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 0.8,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1'
}

IMSEQ_UNC = False
RVPUSH_TAG = str(randint(1000, 9999))

import qshot.loggers

class RvioCommand(unicode):
	def __new__(self, text, args):
		return unicode.__new__(self, text)
	def __init__(self, cmd, args):
		self.__dict__ = args.copy()



class PlayList(sdict):
	__logname = 'rv.PlayList'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self,
	             INPUT = '',  # [source, in-put, audio, audio_offset, flags]
	             #OUTPUT = '', # target movie
	             AUDIO = '',  # single audio file for all movies
	             initial_audio_offset = 0,

	             range = '',
	             #outfps = RV_DEFAULTS['outfps'],
	             gaps = 0,

	             #AUDIO_OFFSET = None,
	             #AUDIO_OFFSET_FRAMES = None,
	             #AUDIO_STARTFRAME = None,

	             width = None,
	             height = None,

	             overlay = None,
	             rvio_overlay = False,

	             rvpush_operation = '',
	             rvpush_tag = RVPUSH_TAG,

	             # rvio:
	             OUTPUT = None,
	             #quality = '1',#rvio_defaults.quality,
	             #codec = rvio_defaults.codec,

	             #rthreads = 7,
	             #outgamma = 0.8,

	             frameburn = True,

	             UGLY = 9898,
	             audio_only = False,

	             #overlay_framenumber = True,
	             **kwargs):
		self.__debug('')

		if 'fps' in kwargs:
			raise Exception("The fps argument is not allowed. Use 'outfps'")

		self._args = locals().copy()
		del(self._args['self'], self._args['kwargs'])
		self.rv_options = kwargs
		#self.rv_options['outfps'] = outfps


		for k,v in RV_DEFAULTS.items():
			if k not in self.rv_options:
				self.rv_options[k] = v


##		for k in ('outfps', 'quality', 'codec', 'rthreads', 'outgamma'):
##			setattr(self, k, self._args[k])

		#try:
		#self.input = self.get_input()
		#except:
		#self.input = -1
		#self.audio = self._get_audio('file', quote=False)
		#self.output = self.get_output()
		self.outres = self.get_outres()
		self.audio_only = audio_only


	def __setitem__(self, key, value):#x
		self.__dict__[key] = value


	def rvio_command(self, output=None, tempname=True, head=0, tail=0, **kwargs):
		#utfps=None, outgamma=None, width=None,  quality=None, rthreads=None):
		# path to rvio - use 64 if not movie
		# [ source range audio ]
		#' '.join(self.get_overlay()) +
		# Quicktime struggles with rendering to network paths with Windows driveletters,
		#   so auto convert to UNC if output is a QuickTime movie
		self.__debug('')
		source = self.get_input(head=head, tail=tail, unc=output.endswith('.mov'))
		dest = self.get_output(output, tempname, head=head, tail=tail)

		args = self.rv_options.copy()
		args.update(kwargs)
		args['executable'] = qenv.get_rv(local_first=False, rvio=True, version=32)

##		if 'wav' in output:
##			name, ext = os.path.splitext(dest)
##			dest = '%s_h%02d_t%02d%s' % (name, head, tail, ext)
		print 'SOLAN DPX HACK'
		args['source'] = source.replace('.jpg','.dpx').replace('.jpeg','.dpx')
		args['cineon_srgb'] = ' -inlog -outsrgb '#('', ' -inlog -outsrgb ')['.dpx' in source.lower()]

		args['output'] = dest
		args['outres'] = self.set_maximum_size(args)

		print args['outres']

		# FIX THIS:
		# self.get_outres(True) +

##		#dest = dest.replace('.wav', '.mov')
##		cineon_srgb = ('', ' -inlog -outsrgb ')['.dpx' in source]
##

		cmd = ('"%(executable)s" %(source)s '
			   ' -outfps %(outfps)s '
			   ' -codec "%(codec)s" '
			   ' -quality %(quality)s '
			   ' -outgamma %(outgamma)s '
			   ' -rthreads %(rthreads)s '
			   '%(cineon_srgb)s'
			   '%(outres)s'
			   ' -v '
			   ' -o "%(output)s"') % args

		cmd = RvioCommand(cmd, args)
##		{
##		    'args': self._args,
##		    'cmdline': unicode(cmd),
##		    'executable': '"%s\rvio.exe" ' % rvio_defaults['rv32'],
##		    'source': source,
##		    'outfps': self.outfps,
##		    'codec': self.codec,
##		    'quality': self.quality,
##		    'outgamma': self.outgamma,
##		    'rthreads': self.rthreads,
##		    'outres': self.get_outres(True),
##		    'output': dest
##		}

		self.__debug("get_first_frame > '%s'" % cmd)
		return cmd

	def set_maximum_size(self, args):
		if self.rv_options['max_width'] or self.rv_options['max_height']:
			widest, tallest = 0, 0
			INPUT = self._args['INPUT']
			for s in INPUT:
				if isinstance(s, dict) and 'info' in s:
					image_width, image_height = s['info']['width'], s['info']['height']
					if image_width > widest:
						widest = image_width
					if image_height > tallest:
						tallest = image_height

			out_width, out_height = 0, 0
			if tallest > self.rv_options['max_height'] and tallest > widest:
				out_height = self.rv_options['max_height']
				#args['outres'] = ' -resize 0 %i ' % self.rv_options['max_height']
			elif widest > self.rv_options['max_width']:
				out_width = self.rv_options['max_width']

				# if height is still larger
				final_height = image_height / (float(image_width) / float(out_width))
				if  final_height > self.rv_options['max_height']:
					out_width = 0
					out_height = self.rv_options['max_height']

				#args['outres'] = ' -resize %i 0 ' % self.rv_options['max_width']
		if out_width and out_height:
			print 'wasnt supposed to be like this'

		if out_width:
			return ' -resize %i 0 ' % out_width
		if out_height:
			return ' -resize 0 %i ' % out_height

		return ''


	def get_first_frame(self):
		first_frame = self._args['INPUT']
		if isinstance(first_frame, list):
			result = Path(first_frame[0]['image_sequence'])
		else:
			result = Path(first_frame)

		self.__debug("get_first_frame > '%s'" % result)
		return result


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


	def get_input(self, quotes=True, head=0, tail=0, video=True, audio=True, unc=False):
		self.__debug('')
		INPUT = self._args['INPUT']# or self._paths['frame']
		if not isinstance(INPUT, list):
			INPUT = [INPUT]

		# normalize initial audio offset lala
		#playlist_start = self.get_playlist_start(INPUT)
		AUDIO_OFFSETS = []

		shot_strings = []
		for shot in INPUT:
			audio_string = self.get_shot_audio(shot)
			shot_string = self.get_shotstring(shot, audio_string, head, tail, unc)
			shot_strings.append(shot_string)

		self.shot_strings = shot_strings
		print '\n'.join(shot_strings)
		result = '  '.join(shot_strings)

		self.__debug("get_input > '%s'" % result)
		return unicode(result)


##	def get_playlist_start(self, INPUT):
##		'''If sequence is offset from zero *and* audio is not, we need to compensate
##		for this to keep the sound in sync.
##
##		Note that offsetting audio is buggy in Maya when used with the CameraSequencer,
##		so we're decrepating this.'''
##		return INPUT[0]['cut_in']

	def get_shotstring(self, shot, audio_string='', head=0, tail=0, unc=False):
		self.__debug('')
		if not isinstance(shot, dict):
			raise TypeError('Shot definition must be dict')

		if shot.get('cut_in') not in (None, ''):
			framerange = '%s-%s' % (shot['cut_in']-head, shot['cut_out']+tail)
		else:
			framerange = '' # no frame range defined, so don't pass any. rv will default to all files found TEST THIS!

		imseq = shot.get('source', shot.get('image_sequence', shot.get('imseq'))) # qshot 1.0 compatibility
		if not imseq:
			# FAIL 22 7 8 9
			# NO IMSEQ: q24
			#raise ValueError('Missing path to image sequence')
			print shot['name'], 'no path specified; using grey placeholder'
			imseq = 'solid'

		# if using placeholder
		# todo: improve placeholder banana, ONLY when seq
		if imseq.strip().startswith('solid,') or imseq=='solid':
			# todo: Clean this up a bit - if movie has wav, make placeholder same length?
			# otherwise, just make it really short
			# Set placeholder to length of shot. If unknown, just set it to 1 seconds
##			if shot.get('cut_in') is not None:
##				length = shot['cut_out'] - shot['cut_in']+1
##			else:
##				length = 24
			length = 6
			try:
				movieproc = dict([x.strip().split('=') \
				      for x in imseq.replace('solid','').replace(' ','').split(',') if x])
			except:
				movieproc = {}

			shot['_command_string'] = (
			    ' [ solid,red=%(red)s,green=%(green)s,blue=%(blue)s,'
			    'start=%(start)s,end=%(end)s,fps=%(fps)s.movieproc ] ') % {
			        'red':   movieproc.get('red', 0.5),
			        'green': movieproc.get('green', 0.5),
			        'blue':  movieproc.get('blue', 0.5),
			        'start': movieproc.get('start', 1),
			        'end':   movieproc.get('end', 6),
			        'fps':   movieproc.get('fps', 24)}

			return shot['_command_string']

		elif IMSEQ_UNC:
			# convert to unc, insert # insrtead of frame number
			raise Exception('yeah, its getting called')
			imseq = unc and util.to_unc(imseq) or imseq
			if '#' not in imseq and '%' not in imseq:
				imseq = Path(imseq).splitnum('#1', join=True)
			imseq = '"%s"' % imseq

		shot['_command_string'] = '[ %s %s %s ]' % (imseq, framerange, audio_string )

		#shitfuck.append('[ "%s" %s %s ]' % (imseq, framerange, audio_string ))
		#shitfuck.append('[ smptebars,audio=sine,freq=500,amp=0.5,start=1,end=10,fps=25.movieproc ]')

		if self._args['gaps']: # DECREPATING!
			# http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html#toc-Subsection-13.1.6
			shot['_command_string'] += ((' [ solid,red=.5,green=.5,blue=.5,'
			                       'audio=sine,freq=500,amp=0.1,'
			                       'start=1,end=%(gaps)s,fps=25.movieproc ] ' % self._args))

		if shot.get('rvio_overlay'):
			self.add_overlay(shot)

		self.__debug("get_shotstring > '%s'" % shot['_command_string'])
		return shot['_command_string']

	def add_overlay(self, shot):
		rvio_overlay = shot.get('rvio_overlay')

		if not rvio_overlay:
			return

		rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
		rvio_overlay['size'] = rvio_overlay.get('size', 17)


##		#import datetime as dt
##
##		meta = shot.get('meta')
##		if not meta:
##			return
##
##		anim = (meta['anim']['assignee'] or meta['anim']['status'])\
##		    and 'anim: %s, %s' % (meta['anim']['assignee'], meta['anim']['status']) or ''
##
##		light = (meta['light']['assignee'] or meta['light']['status'])\
##		    and 'light: %s, %s' % (meta['light']['assignee'], meta['light']['status']) or ''
##
##		comp = (meta['comp']['assignee'] or meta['comp']['status'])\
##		    and 'comp: %s, %s' % (meta['comp']['assignee'], meta['comp']['status']) or ''


##		rvio_overlay = {
##	        'transparency': 1.0,
##	        'size': 17,
##	        'up_left': light,
##	        'up': 'Jan 12, 2012',
##	        'up_right': comp,
##	        'down_left': anim,
##	        'down': '%s %s' % (shot['name'], shot['step']),
##	        'down_right': 'timecode'
##		}

##		if rvio_overlay:


		shot['_command_string'] += (' -outres 1280 720 -overlay textburn '
		                            '"%(up_left)s" "%(up)s" "%(up_right)s" '
		                            '"%(down_left)s" "%(down)s" "%(down_right)s" '
		                            '%(transparency)f %(size)f'
		                            ) % rvio_overlay


		slate = (' -leader simpleslate "Qvisten Animation" "Show=Solan" "Shot=%(down)s" '
		         '"Render Date=%(up)s" ') % rvio_overlay
		if rvio_overlay['comp_comments']:
			comment = rvio_overlay['comp_comments']
			#slate += '"Comp Comment=%s" ' % rvio_overlay['comp_comments'][0]
			for i in range(6):
				if len(comment)>i:
					if i == 0:
						slate += '"Comp Comment=%s" ' % comment[i]
					else:
						slate += '".=%s" ' % comment[i]
				else:
					slate += '".=." '

		shot['_command_string'] +=  slate#+' '.join(slate)


	def get_shot_audio(self, shot):
		self.__debug('')
		'''
		Get audio to use for given shot.

		There are two different ways of specifying what audio to use:

		 1. Pass single audio file.

		    For single shot playlists, we simply call rv with the image sequence
			and the audio file. If audio offset is specified (in seconds or frames),
			that is passed as well. For example:

			  rv [ "footage.#.jpg" 1-100 audio.wav ] -fps 24 -play

			For multiple shots, we calculate the offset for each shot::

			  rv [ "footage1.#.jpg" 1-24 audio.wav -ao 0.0] [ "footage1.#.jpg" 25-100 audio.wav -ao 1.0] -fps 24 -play

			Additionally, the user may pass initial_audio_offset, if the image
			sequence starts somewhere haha
			TODO: This necesary?

		'''

		if shot.get('audio'):# new bug!
			audio = Path(shot['audio'])
		elif self._args.get('AUDIO', ''):
			audio = Path(self._args['AUDIO'])
		else:
			self.__debug("get_shot_audio > ''")
			return ''


##		if step.lower() != 'animatic':
##			FUCK_FILES = Path
##		audio = Path(r"N:\pelle2\edit\footage\q048.0\audio\q048.0_gaps_v001.wav")

		if not audio.exists():
			# PELLE SOLAN HACK AAARRRGHHH MOVE UP UP UP^
			audio = audio.replace('_0.wav', '.0.wav').replace('_5.wav', '.5.wav')
		if not audio.exists():
			# PELLE SOLAN HACK AAARRRGHHH
			audio = None
		if audio:
##			if self.old_audio:
##				raise DeprecationWarning('ugly old sound')
##				cut_in = float(shot['cut_in'])
##				offset = float(self._args['initial_audio_offset'])
##				shot['audio_in'] = cut_in - offset
##				shot['audio_offset_seconds'] = shot['audio_in'] / (self.outfps * -1)
##				print Path(shot['image_sequence']).stem, shot['cut_in'], shot['audio_in'], shot['audio_offset_seconds']
##			else:
			if 'audio_offset' in shot:
				raise DeprecationWarning('audio_offset has been decrepated')

			if 'audio_offset_frames' in shot:#shot.get('audio_offset_frames') is not None:
				#audio_offset = shot['audio_offset_seconds']
				# assertin'
				if shot.get('audio_offset_seconds') is not None:
					calculate_just_to_be_sure = \
				        float(shot['audio_offset_frames']) / (self.outfps * -1)

					if shot['audio_offset_seconds'] != calculate_just_to_be_sure:
						raise ValueError('audio_offset mismatch')
				else:

					shot['audio_offset_seconds'] =\
				        float(shot['audio_offset_frames']) / (self.outfps * -1)

			elif 'audio_offset_seconds' in shot:
				# assume that passed offset value is in frames, not seconds
				shot['audio_offset_frames'] = None
			else:
				shot['audio_offset_seconds'] = None
				shot['audio_offset_frames'] = None


			shot['audio_string'] = '"%s" -ao %s' % (audio, shot['audio_offset_seconds'])
		else:
			shot['audio_string'] = ''

		self.__debug("get_shot_audio > '%s'" % shot['audio_string'])
		return shot['audio_string']


	def get_output(self, output, tempname=True, unc=True, head=0, tail=0):
		self.__debug('')
		#OUTPUT = self._args['OUTPUT']# or str(self._paths['moviepath'])
##		if tempname:
##			import datetime as dt
##			date_str = datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
##			name, ext = Path(output).splitext()[0]
##			output = name + '__temp_%s.%s' % (date_str, ext)
		output = Path(output)
		if tempname:
			output = output.parent / 'rvio_in_progress' / output.name
		else:
			output = output.parent / output.name

		#output.parent.mkdir() # craaaazy
		output = unicode(output)
		if os.name=='nt':
			output = output.replace('/', '\\')
		if unc:
			# todo: this is buried pretty deep, isnt't it?
			output = util.to_unc(output)

		#if 'wav' in output and 's:
		#	name, ext = os.path.splitext(output)
		#	output = Path('%s_h%02d_t%02d%s' % (name, head, tail, ext))

		self.__debug("get_output > '%s'"%output)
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
		result = ''
		if not self._args['width']:
			result = ''
		else:
			result = '%s %s' % (self._args['width'], self._args['height'])
			if flag:
				result = '-outres ' + result
		self.__debug("get_outres > '%s'"%result)
		return result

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

import qshot.loggers

class Rv(object):
	__logname = 'rv.Rv'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, INPUT=None, AUDIO=None, gaps=0, network=True, port=45124,
	             rvio_overlay=False, rvpush_operation='', rvpush_tag=RVPUSH_TAG, **kwargs):
		self.__debug('')
		if AUDIO:
			raise DeprecationWarning('global audio argument')
		self.port = port
		self.connection = None
		self.converted = []
		self.errors = []
		self.args = locals().copy()
		del(self.args['kwargs'], self.args['self'])
		#.update(self.args.pop('kwargs'))
		self.rv_options = kwargs

		piss_punk = self.args.copy()
		piss_punk.update(self.rv_options)
		#self.old_audio = UGLY
		#del(self.args['self'])
		self.playlist = PlayList(**piss_punk)


##	def connect(self):
##		self.__debug('')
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


	def play(self, head=0, tail=0, argstring='', rvpush_operation=-1):
		'''Launch shot(s) in Rv'''
		input_string = self.playlist.get_input(head=head, tail=tail)
		try:
			return self._rvpush(input_string)
		except:
			self._boring_play(input_string)


	def _boring_play(self, input_string):
		rv = qenv.get_rv()
		cmd = '"%(rv)s" %(input_string)s' % locals()

		print '.'*80
		print cmd
		print '.'*80
		self.command = cmd

		import subprocess
		process = subprocess.Popen(cmd, shell=True,
	                               stdout=subprocess.PIPE,
	                               stderr=subprocess.STDOUT,
	                               creationflags=0x08000000)
		return self



	def _rvpush(self, rvpush_operation):
		rvpush_exe = rv64.replace('rv.exe', 'rvpush.exe')
		tag = self.args['rvpush_tag']
		rvpush_operation = (self.args['rvpush_operation'],
	                        rvpush_operation)[rvpush_operation != -1]
		if rvpush_operation=='new':
			rvpush_operation = 'set'

		cmd = "%(rvpush_exe)s  -tag %(tag)s  %(rvpush_operation)s  %(input_string)s" % locals()

##		self.__debug('')
##		input_string = self.playlist.get_input(head=head, tail=tail)
##		if not '[' in input_string:
##			input_string = ' [' + self.playlist.get_input() + ' ]'
##
##		fps = self.playlist.rv_options['outfps']
##
##		#input_string = self.playlist.get_input()
##		rv = rv64
##		cmd = '"%(rv)s" %(input_string)s -fps %(fps)s -play %(argstring)s ' % locals()

		print '.'*80
		#print tmp
		print cmd
		print '.'*80
		self.command = cmd

		#if operation

		#tmp = Path().tempfile(suffix='.bat').write(cmd)
		#return os.startfile(tmp)
		import subprocess
		process = subprocess.Popen(cmd, shell=True,
	                               stdout=subprocess.PIPE,
	                               stderr=subprocess.STDOUT,
	                               creationflags=0x08000000)
		import time
		tm = time.time()
		i = 0
		while time.time()-tm < 0.5:
			stdout = process.stdout.readline().strip()
			if 'cannot connect to any running RV, starting new one' in stdout:
				return self

		try:
			cmd2 = "%(rvpush_exe)s -tag %(tag)s mu-eval \"play()\"" % locals()
			subprocess.Popen(cmd2, shell=False,
		                     stdout=subprocess.PIPE,
		                     stderr=subprocess.STDOUT,
		                     creationflags=0x08000000)
		except:
			print 'rvpush command failed'

		return self



	def add(self, file, errors='strict'):
		'''Adds given movie to connected instance of Rv Solo.'''
		self.__debug('')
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


	def get_command(self, output, head=0, tail=0, tempname=False, **kwargs):
		rv_options = self.rv_options.copy()
		rv_options.update(kwargs)
		return self.playlist.rvio_command(output, tempname=tempname,
		                                  head=head, tail=tail, **rv_options)


	def convert(self, output, callback=None, wait=False, head=0, tail=0,
	            execute=True, tempname=False, **kwargs):
		'''Convert the footage to video using RVIO.
		If ``execute`` is False, only returns the Rvio command.'''
		self.__debug('')

		if not output:
			raise ValueError('output not specified')

		cmd = self.playlist.rvio_command(output, tempname=tempname,
		                                 head=head, tail=tail, **kwargs)

		if not execute:
			return cmd

		Path(output).parent.mkdir()
		self.bat = Path().tempfile(suffix='.bat')
		self.bat.write(cmd)

		print str(self.bat).replace('/','\\')
		print ' ]\n'.join(cmd.split(']'))

		#previous_version =
		if callback:
			callback(locals())

		if wait:
			#result = os.system(self.bat)
			import subprocess, time
			process = subprocess.Popen(self.bat, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
			while 1:
				ANAL = process.stdout.readline()
				print 'subprocess', ANAL.trim()
				time.sleep(0.2)

			if result==0:
				try:
					temp_output = Path(self.playlist.get_output(output, True, head=head, tail=tail))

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
			print cmd
		return cmd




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
		    ('ao'          , 'audio_offset_seconds'      , float, 'Per-source audio offset in seconds'),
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
		os.system(rv64 + '/rv.exe -help')

	def play(self):
		self.playlist = PlayList(self.sources, self.args)

		input_string = self.playlist.get_input()
		if not '[' in input_string:
			input_string = ' [' + self.playlist.get_input() + ' ]'

		#input_string = self.playlist.get_input()
		rv = rv64
		cmd = '"%(rv)s/rv.exe" %(input_string)s ' % locals()

		for k, v in self.args.items():
			if isinstance(v, bool):
				v = [0,1][v]
			if k in 'c l ns noRanges over diff tile wipe'.split(' '):
				cmd += ' -%s ' % k
			else:
				cmd += ' -%s %s ' % (k,v)

		cmd += ' -play'

		#tmp = Path().tempfile(suffix='.bat').write(cmd)
		#return os.startfile(tmp)
		print cmd
		import subprocess
		subprocess.Popen(cmd, shell=False)
		return cmd

##rv = RvSolo([(u'N:/solan/edit/footage/imseq/q026.0/q026.0_#.jpg', 0, 123),
##             (u'N:/solan/edit/footage/imseq/q026.0/q026.0_#.jpg', 0, 123)],
##            wipe = True)
##rv.play()



def kill(self):
	'''Kill all running instances of RV Solo.'''
	os.system("taskkill /im rv.exe /f")


shots = [{'cut_in': 0,
  'cut_out': 99,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0000.jpg'),
  'name': u'q026.0_s001.0'},
 {'cut_in': 100,
  'cut_out': 161,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0100.jpg'),
  'name': u'q026.0_s002.0'},
 {'cut_in': 162,
  'cut_out': 200,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0162.jpg'),
  'name': u'q026.0_s003.0'},
 {'cut_in': 201,
  'cut_out': 259,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0201.jpg'),
  'name': u'q026.0_s004.0'},
 {'cut_in': 260,
  'cut_out': 286,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0260.jpg'),
  'name': u'q026.0_s005.0'},
 {'cut_in': 287,
  'cut_out': 328,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0287.jpg'),
  'name': u'q026.0_s006.0'},
 {'cut_in': 329,
  'cut_out': 367,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0329.jpg'),
  'name': u'q026.0_s007.0'},
 {'cut_in': 368,
  'cut_out': 461,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0368.jpg'),
  'name': u'q026.0_s008.0'},
 {'cut_in': 462,
  'cut_out': 785,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0462.jpg'),
  'name': u'q026.0_s009.0'},
 {'cut_in': 786,
  'cut_out': 859,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0786.jpg'),
  'name': u'q026.0_s010.0'},
 {'cut_in': 860,
  'cut_out': 918,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0860.jpg'),
  'name': u'q026.0_s011.0'},
 {'cut_in': 919,
  'cut_out': 959,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0919.jpg'),
  'name': u'q026.0_s012.0'},
 {'cut_in': 960,
  'cut_out': 1035,
  'image_sequence': Path(u'N:/solan/edit/footage/imseq/q026.0/q026.0_0960.jpg'),
  'name': u'q026.0_s013.0'}]

#rv = RvSolo(shots[:6], tile = True)
#rv.play()



if __name__=='__main__':
	for s in shots:
		rv = Rv(
			INPUT = [s],
		    overlay = {'name': s['name'], 'projectname': 'Solan Animatic 2', 'copyright': 'Qvisten/Maipo'},
			#output = Path(r'N:\solan\edit\q026.0.mov'),#.append_date(now=True),
			#INPUT = r'N:\solan\edit\footage\imseq\q026.0\q026.0_#.jpg',
			#range = r'0-99',
			# UDIO = r'N:\solan\edit\audio\sequences\q026.0.wav'
		)
		#rv.play()
		rv.convert(Path(r'N:/solan/edit/'+s['name']+'.mov'), wait=True)#.append_date(now=True))