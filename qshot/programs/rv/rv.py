from __future__ import print_function
from __future__ import division
from qshot.qsix import unicode
__all__ = ['PlayList', 'Rv', 'kill']


import os, sys
from random import randint

import qshot
import qshot.constants as c
import qshot.scratch
import qshot.config as CONFIG
import qshot.config.environment as qenv
from qshot import loggers
from qshot import Path
from qshot.lib.dicts import sdict
from qshot.programs.rv import _AudioPath

LOG = loggers.getLogger(__name__)

import qshot.programs.rv.qshot_playlist as qshot_playlist

# blahrggh - move to global
RV_DEFAULTS = {
    'outfps': 24,
    'outgamma': 1.0,
    'rthreads': 6,
    'quality': 0.9,
    'codec': 'avc1' # not used and outdated!
}


"""
def resolve_version_paths(version, playback_format='proxy'):
	if playback_format=='fullres':
		if 'path_fullres' not in version: # breakppoint 2015-11-16
			# resolve paths and add to each version entry
			import qshot.entities.version.model as versionmodel
			version['path_fullres'] = versionmodel.path-XX_deprecated(version, True) # breakpoint 2018-04-23
		version['source_path'] = version['path_fullres']
	elif playback_format=='proxy':
		if 'path_proxy' not in version:
			# resolve paths and add to each version entry
			import qshot.entities.version.model as versionmodel
			version['path_proxy'] = versionmodel.path-XX_deprecated(version, False) # breakpoint 2018-04-23
		version['source_path'] = version['path_proxy']
	return version
"""
IMSEQ_UNC = False
RVPUSH_TAG = str(randint(1000, 9999))


class _RvioCommand(unicode):
	def __new__(self, text, args):
		return unicode.__new__(self, text)
	def __init__(self, cmd, args):
		self.__dict__ = args.copy()
	def __getitem__(self, k):
		return self.__dict__[k]
	def __setitem__(self, k, v):
		self.__dict__[k] = v


class PlayList(sdict):
	__logname = 'rv.PlayList'
	_log = loggers.getLogger(__logname)

	def __init__(self,
	             INPUT = '',  # [source, in-put, audio, audio_offset, flags]
	             AUDIO = '',  # not in use? single audio file for all movies
	             initial_audio_offset = 0,
	             audio = True,

	             range = '',
	             gaps = 0,

	             width = None,
	             height = None,
	             force_size_hack = None,


	             overlay = None,
	             rvio_overlay = False,

	             rvpush_operation = '',
	             rvpush_tag = RVPUSH_TAG,

	             # rvio:
	             OUTPUT = None,
	             frameburn = True,
	             **kwargs):
		self._log.debug('')

		self.args = locals().copy()
		del(self.args['self'], self.args['kwargs'])
		self.rv_options = kwargs

		for k,v in RV_DEFAULTS.items():
			if k not in self.rv_options:
				self.rv_options[k] = v

	def __setitem__(self, key, value):#x
		self.__dict__[key] = value

	def rvio_command(self, output=None, tempname=True, env_vars=False,
	                 head=0, tail=0, max_width=None, max_height=None, **kwargs):
		self._log.debug('')
		# BUG 9198: get_input/outout are using self.rv_options, not whatever is passed here
		for k,v in kwargs.items():
			if k in self.rv_options and self.rv_options[k] != v:
				raise qshot.exc.ArgumentError('kwargs/rv_options mismatch: %s' % k)

		# Create the session file, or the footage string - [ source.#exr audio.wav ]
		source = self.get_input(head=head, tail=tail, unc=output.endswith('.mov'), rvio=True)

		# Get the output path - eg \\qfile02\movie...\q000.0_s001.0_anim.mov
		dest = self.get_output(output, tempname, head=head, tail=tail)

		args = self.rv_options.copy()
		args.update(kwargs)
		args['executable'] = qenv.get_rv(local_first=False, rvio=True, version=32)

		args['cineon_srgb'] = ('', ' -inlog -outsrgb ')['.dpx' in source.lower()]
		if args['outgamma']:
			args['outgamma'] = ' -outgamma %s ' % args['outgamma']

		args['source'] = source
		args['output'] = dest
		if max_width or max_height:
			# Temp fix for 5k stop motion plates. This needs to be approved, and standardized
			max_width = max_width or 0
			max_height = max_height or 0
			args['outres'] = ' -resize %i %i ' % (max_width, max_height)
		else:
			if args.get('force_size_hack'):
				args['outres'] = ' -resize %i %i ' % args['force_size_hack']
			else:
				args['outres'] = self.set_maximum_size(args)

		# add overlay if maybe
# 3.0 version
		if len(self.args['INPUT']) == 1 and '_entity' in self.args['INPUT'][0]:
			shot = self.args['INPUT'][0]['_entity']
			version = self.args['INPUT'][0]['_version']
			if 'solan2' in shot['projectname']:
				args['overlay'] = self.add_overlay__solan(shot, version)
			elif 'knutsen' in shot['projectname']:
				args['overlay'] = self.add_overlay__knerten4(shot, version)
		else:
			args['overlay'] = ''
			shot = {} # stupid code, this
# 2.5 version
		if shot.get('rvio_overlay', None):
			self.add_overlay(shot)

		# maybe this is right - not sure
		if 'knerten4' in shot.get('projectname', '')\
		   and version['step'] not in ('layout','block','anim'):
			args['overlay'] = self.add_overlay__knerten4(shot, version)
		else:
			args['overlay'] = ''
##		if shot['projectname'] in ('solan2','hakkebakke'):
##			args['overlay'] = self.add_overlay__solan(shot, version)
##		elif shot.get('rvio_overlay'):
##			self.add_overlay(shot)
##		else:
##			args['overlay'] = ''
		if env_vars:
			cmd = ('"{RVIO}" %(source)s'
			       ' {CODEC} {OUTPARAMS} {OUTGAMMA} {QUALITY} {OUTFPS}'
				   ' -rthreads %(rthreads)s '
				   '%(cineon_srgb)s'
				   '%(outres)s'
				   ' %(overlay)s'
				   ' -v '
				   ' -o "%(output)s"<COMMAND_END>') % args

		else:
			cmd = ('"%(executable)s" %(source)s '
				   ' -outfps %(outfps)s '
				   ' -codec libx264 '
				   ' -outparams pix_fmt=yuv420p vcc:b=2000000 acc:b=160000 vcc:g=30 vcc:profile=high vcc:bf=0 '
				   ' -quality %(quality)s'
				   ' -rthreads %(rthreads)s '
				   '%(outgamma)s'
				   '%(cineon_srgb)s'
				   '%(outres)s'
				   ' %(overlay)s'
				   ' -v '
				   ' -o "%(output)s"') % args

		cmd = _RvioCommand(cmd, args)
		return cmd
	def set_maximum_size(self, args): #  width,height = self.rv_options['max_width'], self.rv_options['max_height']
		if self.rv_options['max_width'] or self.rv_options['max_height']:
			widest, tallest = 0, 0
			INPUT = self.args['INPUT']
			for s in INPUT:
				if isinstance(s, dict) and 'info' in s:
					if not isinstance(s['info'], dict):
						print('info attribute should be dict')
						continue
					# info is passed when this is called from, MovieDrop
					# It contains width, height of image)
					image_width, image_height = s['info']['width'], s['info']['height']
					if image_width > widest:
						widest = image_width
					if image_height > tallest:
						tallest = image_height

			out_width, out_height = 0, 0
			if tallest > self.rv_options['max_height'] and tallest > widest:
				out_height = self.rv_options['max_height']
			elif widest > self.rv_options['max_width']:
				out_width = self.rv_options['max_width']

				# if height is still larger
				final_height = image_height / (image_width / out_width) # float
				if  final_height > self.rv_options['max_height']:
					out_width = 0
					out_height = self.rv_options['max_height']

		if out_width and out_height:
			print('wasnt supposed to be like this')

		if out_width:
			return ' -resize %i 0 ' % out_width
		if out_height:
			return ' -resize 0 %i ' % out_height

		return ''

	def get_input(self, quotes=True, head=0, tail=0, video=True, audio=True,
	              unc=False, rvpush=False, rvio=False):
		"""
		Create the session file, or generate the footage string - eg [ source.#exr audio.wav ]

		Note that footage strings haven't been tested for years. No idea if it still works
		"""
		self._log.debug('')
		INPUT = self.args['INPUT']# or self._paths['frame']
		if not isinstance(INPUT, list):
			INPUT = [INPUT]

		try:
			is_quicktime = any([Path(inp['source']).ext.lower() in ('.mov','.mp4',',mv4')\
			                    for inp in INPUT])
		except:
			is_quicktime = False

		# solan take hack
		for i, entry in enumerate(INPUT):
			version = entry.get('_version',{})
			if not version:
				'movieproc'
				continue
			step = version.get('step')
			if step == 'shoot':
				if entry['_entity']['entity_type'] == 'Cut':
					entry['source'] = entry['_version']['path_base']
					entry['source____CUT_AGE_HACKSHIT'] = True
				if entry['_entity']['projectname'] not in (qshot.KARDEMOMMEBY, 'momme'):
					# Play from feed folder, rather than exposure folder
					INPUT[i]= self._take_highquality_hack(entry)

		for shot in INPUT:
			# 2015-03-16: Only pass audio as part of input
			if self.args.get('audio') not in (None,'', False, -666):
				raise qshot.exc.ArgumentError('audio')

		if self.rv_options['rvpush'] != 'merge':
			import qshot.programs.rv.session as session
			self.cuts = []
			for shot in INPUT:
				# BUG OF THE MONTH: Disabled setting shotstring in 2.6.9 when
				# using rv sessions, since it's completely rendundant.
				# BUT set_shot_audio() is ONLY called from that method, so all
				# of a sudden audio on Kutoppen was offset. Will just restore
				# this method for now, and test further later
				self.set_shotstring(shot, -1, head, tail, unc, rvpush=rvpush)
				self.cuts.append(shot)
			sessionfile = session.session(self.cuts, options=self.rv_options, rvio=rvio)
			return sessionfile
		else:
			self.shot_strings = []
			for shot in INPUT:
				self.set_shotstring(shot, '', head, tail, unc, rvpush=rvpush)
				self.shot_strings.append(shot['_command_string'])
			result = u'  '.join(self.shot_strings)

			self._log.debug("get_input > '%s'" % result)
			return result

	def _take_highquality_hack(self, entry):
		# SOLAN LOCAL_SHOOTING GENIUS HACK
		# God, Im such a genius. This was so easy it HAS to fail at some point though
		# -- and yes, it did when playing takes directly 2014-09-22
		import qshot.apps.sm.takepaths as tpaths
		takepath = entry['source']
		if '.dgn' in takepath:
			if entry['_entity']['entity_type'] == 'Shot':
				takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent.parent)
			else:
				takedata = tpaths.resolve_takedata_from_path(Path(takepath).parent.parent) # uh

			paths = tpaths.get_paths(**takedata)
			take_version = self.rv_options.get('take_version')
			if take_version == '5k':
				takepath = paths['frame'].replace('.%s', '.jpg')
			elif take_version == 'raw':
				takepath = paths['frame'].replace('.%s', '.cr2')
			else:
				takepath = paths['frame_hq'].replace('.%s', '.jpg')

			entry['source'] = takepath
		return entry

	def set_shotstring(self, shot, audio_string='', head=0, tail=0, unc=False, rvpush=False):
		self._log.debug('')
		if not isinstance(shot, dict):
			raise TypeError('Shot definition must be dict')
		if audio_string not in ('',None,-1,qshot._NO_VALUE):
			raise DeprecationWarning('audio_string')
		self.set_shot_audio(shot)

		if shot.get('cut_in') not in (None, ''):
			if rvpush:
				framerange = '-in %i -out %i' % (shot['cut_in']-head, shot['cut_out']+tail)
			else:
				framerange = '%s-%s' % (shot['cut_in']-head, shot['cut_out']+tail)
		else:
			#No frame range defined, so don't pass any. Rv will default to all files found
			framerange = ''

		imseq = shot.get('source', shot.get('image_sequence'))
		if not shot.get('fps'):
			shot['fps'] = qshot.constants.FPS_24

		if '#' in imseq:
			# Whats up with stupid ####
			padding = imseq.count('#')
			imseq = imseq.replace('#'*padding, '%%0%id' % padding)
			if not imseq:
				print(shot['code'], 'no path specified; using grey placeholder')
				imseq = 'No path specified for '+shot['code']

		if 'source' not in shot:
			shot['source'] = imseq

		# if using placeholder
		# todo: improve placeholder banana, ONLY when seq
		if imseq.strip().startswith('solid,') or imseq=='solid':
			return self.movieproc(imseq, shot)

		shot['_command_string'] = '[ "%s" %s %s ]' \
		    % (imseq, framerange, shot.get('audio_string',''))

		if self.args['gaps']: # DECREPATING!?
			# http://www.tweaksoftware.com/static/documentation/rv/current/html/rv_manual.html#toc-Subsection-13.1.6
			shot['_command_string'] += ((' [ solid,red=.5,green=.5,blue=.5,'
			                             'audio=sine,freq=500,amp=0.1,'
			                             'start=1,end=%(gaps)s,fps=24.movieproc ] ' % self.args))

		self._log.debug("get_"+"shotstring > '%s'" % shot['_command_string'])
		return shot['_command_string']

	def movieproc(self, imseq, shot):
		# todo: Clean this up a bit - if movie has wav, make placeholder same length?
		# otherwise, just make it really short
		# Optionally set placeholder to length of shot. If unknown, just set it to 1 seconds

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

	def add_overlay(self, shot):
		rvio_overlay = shot.get('rvio_overlay')
		if rvio_overlay:
			rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
			rvio_overlay['size'] = rvio_overlay.get('size', 17)

			shot['_command_string'] += (' -outres 1280 720 -overlay textburn '
				                        '"%(up_left)s" "%(up)s" "%(up_right)s" '
				                        '"%(down_left)s" "%(down)s" "%(down_right)s" '
				                        '%(transparency)f %(size)f'
				                        ) % rvio_overlay

	def add_overlay__solan(self, shot, version):
##		rvio_overlay['transparency'] = rvio_overlay.get('transparency', 1.0)
##		rvio_overlay['size'] = rvio_overlay.get('size', 17)
		tasks = dict((t.step, t) for t in shot.tasks)

		artists = ''
		shoot = tasks.get('shoot')
		if shoot and shoot['usernames']:
			usernames = shoot['usernames'].strip().split(',')
			if len(usernames)==1:
				if 'morten' in usernames.lower() or 'janne' in usernames.lower():
					artists = '?, %s' % usernames
				else:
					artists = usernames[0]
			else:
				artists =  usernames[0].strip() + ', ' + usernames[1].strip()
		comp_artist = tasks.get('comp',{}).get('usernames')
		if comp_artist:
			if artists:
				artists += ', '+comp_artist
			else:
				artists = '?, ?, '+comp_artist
		artists = artists.replace('Morten.S','Morten').replace('Marius.j','Marius')

		print(version['code'], '  ', artists, '   ',  version['newest'].strftime('%Y-%m-%d'))
		rvio_overlay = {
		    'transparency': 0.8,
		    'size': 15,
		    'up_left': version['code'],
		    'up': '',
		    'up_right': version['newest'].strftime('%Y-%m-%d'),
		    'down_left': artists,
		    'down': '',
		    'down_right': '',
		}
		overlay = (' -overlay textburn'
		           ' "%(up_left)s" "%(up)s" "%(up_right)s"'
		           ' "%(down_left)s" "%(down)s" "%(down_right)s"'
		           ' %(transparency)f %(size)f'
		           ' -overlay frameburn .9 1 15'
		           ) % rvio_overlay
		return overlay

	def add_overlay__knerten4(self, shot, version):
		tasks = dict((t.step, t) for t in shot.tasks)

		anim_photo = ''
		shoot = tasks.get('shoot')
		if shoot and shoot['usernames']:
			usernames = shoot['usernames'].split(',')
			if len(usernames)==1:
				anim_photo = usernames[0]
			else:
				anim_photo =  usernames[0].strip() + '/' + usernames[1].strip()

		anim_artist = tasks.get('anim',{}).get('usernames', '')
		if not anim_artist:
			anim_artist = tasks.get('block',{}).get('usernames', '')
			if not anim_artist:
				anim_artist = tasks.get('layout',{}).get('usernames', '')
		if not anim_artist:
			anim_artist = '?'

		render, comp = (tasks.get('light',{}).get('usernames'),
		                tasks.get('comp',{}).get('usernames'))
		if render and comp:
			render_comp = '%s, %s' % (render, comp)
		elif render:
			render_comp = '%s, ?' % render
		elif comp:
			render_comp = '?, %s' % comp
		else:
			render_comp = '?, ?'

		# The frameburn overlay renders the source frame number onto each frame.
		# It takes three arguments, the opacity, the luminance, and the size.
		rvio_overlay = {
		    'opacity': '.9',
			'transparency': 1,
		    'luminance': 1,
		    'size': 20,
		    'up_left': version['code'],
		    'up': '',
		    'up_right': version['newest'].strftime('%b %d, %Y'),

		    #'down_left': anim_artist,
		    'down_left': '%s, %s' % (anim_artist, render_comp),
		    'down': '',
		    'down_right': ''#render_comp
		}
		if version['step']=='shoot':
			rvio_overlay['up_left']=shot['code'] + '_shoot'

		overlay = (' -overlay textburn '
		           ' "{up_left}" "{up}" "{up_right}"'
		           ' "{down_left}" "{down}" "{down_right}"'
		           ' {transparency} {size}'
		           ' -overlay frameburn {opacity} {luminance} {size}'
		           ).format(**rvio_overlay)

		return overlay

	def set_shot_audio(self, cut):
		self._log.debug('')
		if self.rv_options.get('play_audio') is False:
			return
		if 'audio' not in cut:
			return
		fps = self.rv_options['outfps'] or RV_DEFAULTS['outfps']

		# solan audio hack
		try:
			if cut['_entity']['entity_type']=='Take'\
			   and 'anim' not in cut['_entity']['layer']:
				cut['audio'] = ''
		except:
			pass
		if not cut['audio']:
			cut['audio_string'] = ''
			return

		if cut.get('audio'):
			if cut['audio'].endswith('-1'):
				cut['audio'] = ''
				cut['audio_string'] = ''
				return ''
			if not Path(cut['audio']).exists():
				cut['audio'] = ''
				cut['audio_string'] = ''
				return ''

			if cut.get('audio_offset_frames'):
				# assertin'
				if cut.get('audio_offset_seconds') is not None:
					calculate_just_to_be_sure = \
					    cut['audio_offset_frames'] / (fps * -1) # float

					if cut['audio_offset_seconds'] != calculate_just_to_be_sure:
						raise ValueError('audio_offset mismatch')
				else:
					frames = float(cut['audio_offset_frames'])
					cut['audio_offset_seconds'] = frames / (fps * -1) # float
			else:
				cut['audio_offset_seconds'] = None

			if cut['audio_offset_seconds']:
				cut['audio_string'] = '"%s" -ao %s' % (cut['audio'], cut['audio_offset_seconds'])
			else:
				cut['audio_string'] = '"%s"' % cut['audio']
		else:
			cut['audio_string'] = ''

		self._log.debug("set_shot_audio > '%s'" % cut['audio_string'])
		return cut['audio_string']

	def get_output(self, output, tempname=True, unc=True, head=0, tail=0):
		if head!=0 or tail!=0:
			print('Deprecated arguments: head/tail') # breakpoint
		self._log.debug('')
		output = Path(output)
		if tempname:
			output = output.parent / 'rvio_in_progress' / output.name
		else:
			output = output.parent / output.name

		output = unicode(output)
		output = output.replace('\\', '/') # too much hassle with backslash when embedding command in a Python string etc

		self._log.debug("get_output > '%s'"%output)
		return output


from qshot import loggers

class Rv(object):
	__logname = 'rv.Rv'
	_log = loggers.getLogger(__logname)

	def __init__(self,
	             INPUT = None,
	             gaps = 0,
	             network = True,
	             port = 45124,
	             rvpush = False,
	             rvio_overlay = False,
	             rvpush_operation = '',
	             rvpush_tag = RVPUSH_TAG,
	             fullscreen = False,
	             audio = -666,
	             **kwargs):
		self._log.debug('Rv()')
		if audio!=-666:
			audio
		self.port = port
		self.connection = None
		self.converted = []
		self.errors = []
		self.args = locals().copy()
		del(self.args['kwargs'], self.args['self'])
		self.rv_options = kwargs

		self.rv_options['fullscreen'] = fullscreen
		self.args.pop('fullscreen')

		args = self.args.copy()
		args.update(self.rv_options)
##		self.old_audio = UGLY
##		del(self.args['self'])
		self.playlist = PlayList(**args)

	def play(self, head=0, tail=0, argstring='', rvpush_operation=-1):
		'''Launch shot(s) in Rv'''
		input_string = self.playlist.get_input(head=head, tail=tail, rvpush=True)
		if input_string ==-1: # no_value break
			print('no_value break 989898')

		if self.rv_options.get('fastloadmov'):
			command = self.get_fastloadmov_command()
			if command:
				return self.fastloadmov(command)

		if 'rv/bin' in sys.executable.replace('\\','/').lower():
			# Play command executed inside Rv
			qshot.scratch.rv_play(input_string)
		elif self.args['rvpush']:
			return self._rvpush(input_string)
		else:
			return self.fastloadmov(input_string)

	def save_session(self):
		sessionfile = self.playlist.get_input()
		return sessionfile

	_fastloadmov_envs = [
		('HM', 'N:/heltsuper/feature/movies/shots/'),
		('KM', 'N:/kardemommeby/feature/movies/shots/')]

	def fastloadmov(self, cmd):
		#cmd = self.get_fastloadmov_command()
		self.command = cmd

		print('.'*80)
		print('cmd length: %i'% len(cmd))
		print(cmd)
		print('.'*80)

		from  qshot import  Path
		bat = Path().tempfile(suffix='.bat')
		text = ['set %s=%s' % (env, path) for (env, path) in self._fastloadmov_envs]
		text.append('\n'+cmd)
		print('Command length: %i' % len('\n'.join(text)))
		bat.write('\n'.join(text))
		print(bat.bslash)

		#os.system('start '+bat)
		import subprocess
		# Grabbing stdout caused a number of problems in Rv 7, that have never happened before.
		# Just running straight Popen here instead and not worrying about the output
		LOG.info('Execute command: '+cmd)
		process = subprocess.Popen(bat, shell=False,
								   #env = {'MOVS': 'N:/kardemommeby/feature/movies/shots/'},
		                           #stdout = subprocess.STDOUT,
		                           #stderr = subprocess.STDERR,
		                           creationflags = 0x08000000)
		return self

	def get_fastloadmov_command(self):
		# I think this builds a commanline with explicit paths to movs rather
		# than using a sesion file. Probably deprecating this...
		FUCKLIST = []
		for cut in self.playlist.cuts: # cut =  self.playlist.cuts[0]
			if not cut['source'][-3:] in ('mov', 'mp4'):
				return ''
			short_path = cut['source'].replace('\\','/')
			for env, pth in self._fastloadmov_envs:
				short_path = short_path.replace(pth, '%'+env+'%')
			entry = ('[ {short_path} -in {cut_in} -out {cut_out} ]'
					 .format(short_path=short_path, **cut))
			FUCKLIST.append(entry)

		argstring = ' '.join(FUCKLIST)

		cmd = ('"{rv}" {fullscreen} {argstring}'
			   .format(rv = qenv.get_rv(),
					   fullscreen = ('-fullscreen'\
									 if self.rv_options.get('fullscreen') else ''),
					   argstring = argstring))
		return cmd

	def _rvpush(self, input_string):
		rvpush_exe = qenv.get_rv().replace('rv.exe', 'rvpush.exe')
		tag = self.args['rvpush_tag']

		rvpush_operation = self.args['rvpush_operation']
		if rvpush_operation=='new':
			rvpush_operation = 'set'

		format_strings = {'rvpush_exe':rvpush_exe,
		                  'tag': tag,
		                  'rvpush_operation': rvpush_operation,
		                  'input_string': input_string}
		noMovieAudio = ['-noMovieAudio', ''][self.rv_options['play_audio']]

		if rvpush_operation!='merge':
			cmd = ('"{rvpush_exe}" -tag {tag} {rvpush_operation} {input_string}'.format(**format_strings))
			if os.name=='nt':
				cmd = cmd.replace('/','\\')
		else:
			cmd = ('"{rvpush_exe}" -tag {tag}  {rvpush_operation} {input_string}'.format(**format_strings))

		print('.'*80)
		print(cmd)
		print('.'*80)
		self.command = cmd

		import subprocess
		# Grabbing stdout caused a number of problems in Rv 7, that have never happened before.
		# Just running straight Popen here instead and not worrying about the output
		process = subprocess.Popen(cmd, shell=False,
		                           #stdout=subprocess.STDOUT,
		                           #stderr=subprocess.PIPE,
		                           creationflags=0x08000000)

		return self


	def get_command(self, output, head=0, tail=0, tempname=False, env_vars=False, **kwargs):
		"""Build an RVIO command."""
		# No point updating self.rv_options with kwargs,
		# playlist.rvio_command does that
		##rv_options = self.rv_options.copy() # why?
		##for k,v in self.rv_options.items():
		##	if k not in kwargs:
		##		kwargs[k] = v
		##rv_options.update(kwargs)
		return self.playlist.rvio_command(output, tempname=tempname, env_vars=env_vars,
		                                  head=head, tail=tail, **kwargs)



def kill(self):
	'''Kill all running instances of RV Solo.'''
	os.system("taskkill /im rv.exe /f")

