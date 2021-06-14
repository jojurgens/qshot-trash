from __future__ import print_function
__all__ = ['CreateThumbnailFilmstrip', 'create_version_thumbnails',
           'filmstrip_montage', 'extract_movie_frames']

import os, sys, subprocess, time, datetime

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)


import qshot
from qshot import Path
from qshot.lib import qpath
import qshot.thumbnail
import paths
import qshot.config.environment as qenv
IMAGEMAGICK = qenv.get_imagemagick()

from qshot import PRINT
import qshot.api as api# import resolve_entity, resolve
import qshot.sql.model as m
import qshot.sql.helpers as sqh
from qshot.projectpaths import version_path as vpaths
import convert
import paths as tpaths

from qshot import loggers
LOG = loggers.getLogger(__name__)

class CreateThumbnailFilmstrip(object):
	def __init__(self, entity,
	             refresh = False,
	             print_ = False,
	             path = '',
	             length = None,
	             rotate = 0,
	             create_thumbnail = None,
	             create_filmstrip = None,
	             commit = True,
	             entity_type='Version',
	             fit = '', # MERGE
	             lazy = False,
				 ##ext = None,
	             error_handling = qshot.thumbnail.ERROR_HANDLING,
				 **swallow
	             ):
		# FIXME: Make sure this class has same arguments as create_version_thumbnails()
		# This class has a lot of empty lines, so that we can add more comments
		# more easily while stepping through this
		self.__dict__ = locals().copy()
		del self.__dict__['self']

		if swallow:
			qshot.RAISE_HELL('Deprecated or wrong args to CreateThumbnailFilmstrip')

		if (create_thumbnail, create_filmstrip)==(False, False) and not refresh:
			qshot.PRINT('Warning: create_thumbnail and create_filmstrip are both False')
			return

		if entity_type not in ('Version','Assetfile'): # 2.6.6 gfs
			qshot.RAISE_HELL('aha, okay, gotcha')
		# get database record (if passed entity isn't one already)
		self.entity_type = entity_type
		ent = self.entity = api.resolve_entity(self.entity_type, self.entity)
		del(entity_type)

		##if ext is not None:
		##	# why would we pass this? Dont think it's done
		##	qshot.RAISE_HELL('ext')

		# Get path to source footage and file extension
		self.path, self.ext = \
		    self._get_source_path(self.entity, path)
		del path

		self.is_movie = self.ext in qpath.FILETYPES_MOVIE

		# Only create filmstrip for versions
		self.create_filmstrip = (self.entity_type != qshot.constants.GALLERY
								 and not self.is_movie)

		if self.entity_type=='Version':
			if self.is_movie:
				if ent.length:
					self.length = ent.length
				else:
					print('Length is None on %s' % self.entity)
					self.length = self.entity.source_out -self.entity.source_in +1
			else:
				# DragonFrame take hack - hq frames are a lot smaller, so quicker conversion
				self._dragonframe_hq_hack(ent, self.path) # hack

				# Figure out length of version - this decides how many frames the filmstrip will have
				self.length = self.length or ent.length
				if not self.length:
					LOG.warn('Version %s has no length' % ent)
					if ent.source_in is not None and ent.source_out is not None:
						length = ent.source_out - ent.source_in + 1
						LOG.debug('Version %i has no length - setting it to %s' % (ent.id, length))
						if print_:
							print('Version %i has no length - setting it to %s' % (ent.id, length))
						self.length = length
					else:
						msg = ('Could not decide length on %s - skipping' % ent)
						LOG.warn(msg); print(msg)
						return

			# If self.rotate is None, use same value as has previosly been set on the Version (if any).
			# Rotate is a SM only thing, since they often shoot with the camera upside down
			self.rotate = ent.rotate if self.rotate is None else self.rotate
		elif self.is_movie:
			self.length = 400 # huh?
		else:
			self.length = None
		del length
		# removed if ent.thumbnail

		if self.entity_type=='Assetfile':# 2.6.6 gfs
			self.create_thumbnail = False
			self.create_filmstrip = True
		else:
			self.create_thumbnail = refresh or not _is_up_to_date('thumbnail', ent, print_)
			self.create_filmstrip = refresh or not _is_up_to_date('filmstrip', ent, print_)

			if not self.create_thumbnail and not self.create_filmstrip:
				LOG.debug('Thumbnail is up to date; skipping')
				return

		# removed ugly fix for inconsistent saving of thumbnail dates
		# removed "how the hell to do proper math"

		tmm = time.time()

		# todooodelidoo: Reuse whatever self.path is set on thumbnail
		# TODO 2015-04-21: Extract frame functionality and checking and gaps etc to amother function

		# Hack: use shotname or takename as filename for thumb
		if self.entity_type=='Assetfile':
			thumbpaths = tpaths.get_thumbnail_paths(self.entity_type, ent.projectname,
			                                        ent.id, ent.path)
		else:
			code = ent.shot.code if ent.shot_id else ent.take.code
			thumbpaths = tpaths.get_thumbnail_paths(self.entity_type, ent.projectname,
			                                        ent.id, '', code)

		self.targetdir = thumbpaths['path'].parent
		self.path_thumbnail = thumbpaths['path'].replace('_%i.{0}', '_thumbnail_%i.jpg')
		self.path_filmstrip = thumbpaths['path'].replace('_%i.{0}', '_filmstrip_%i.jpg')

		# Get
		# gapsize - space between frames used for filmstrip. Don't think we need this,
		#           but it's always been stored on thubnail entries in db, so...
		# frames - full path to frames to use for filmstrip
		# framenums - just the framebnumbers. Stored with filmstrip data - not sure we need it

		gapsize, self.frames, framenums \
			= self._get_frames_framenums(self.create_filmstrip, self.length,
										 ent, self.ext, self.path)

		if not self.frames:
			# Oh no, version has just one frame or something
			_debug99856 = (self.path, qshot._entity_hash(self.entity), self.entity.source_in)
			try:
				self.frames = [self.path % self.entity.source_in]
			except TypeError:
				# Probably not standard path. This happened with tiff files om Kardemomme slates
				self.frames = [self.path]

			self.create_filmstrip = False

		#if len(self.frames) < 2:
		#	# Too short, man
		#	self.create_filmstrip = False

		if not any([gapsize, self.frames, framenums]):
			# todo: Some kind of error reporting here
			qshot.PRINT('FAIL: %s' % self.entity)
			return

		else:
			self.entry = ent.thumbnail.copy()
			self.entry.update({'source': self.path,
				               'ext': self.ext})

			if self.entity_type=='Version':# 2.6.6 gfs
				self.entry.update({'source_in': ent.source_in,
					               'source_out': ent.source_out})

			if self.create_thumbnail:
				self.entry.update({
					'thumbnail_path':    self.path_thumbnail,
					'thumbnail_sourceframe':  None,
					'thumbnail_sizes':   ','.join(map(str, [64, 128, 240, 320, 512, 720])),
					'thumbnail_created_at': datetime.datetime.now(),
					't-rev': qshot.__version__})


			if self.create_filmstrip:
				self.entry.update({
					'filmstrip_path':    self.path_filmstrip if len(self.frames)> 0 else '',
					'filmstrip_frames':  len(self.frames),
					'filmstrip_sizes':   '320',
					'filmstrip_gapsize':  gapsize, # do we need this?
					'filmstrip_framenums': framenums,
					'filmstrip_created_at': datetime.datetime.now(),
					'f-rev': qshot.__version__})
			else:
				for k in self.entry.keys():
					if k.startswith('filmstrip'):
						self.entry.pop(k)

			if not lazy:
				self.main()


	def main(self):
		if self.create_filmstrip and len(self.frames) > 1:
			# ------------------------------------------------------------------
			# MAKE FILMSTRIP - MONTAGE COMMAND
			# ------------------------------------------------------------------
			self.frames = self._do_create_filmstrip(self.frames, self.path,
			                                        self.rotate, self.entry,
			                                        self.path_filmstrip,
			                                        self.entity.project.fps)

		if self.create_thumbnail and self.frames:
			# ------------------------------------------------------------------
			# MAKE THUMBNAILS - IMAGEMAGICK
			# TODO 2015-04-21: We have another thumbnail functions as well that
			# isn't baked into the filmstrip command. Dear lord what a mess
			# ------------------------------------------------------------------
			# fail on Version(code='q018.0_s010.3_anim_v001', id=187819)
			self._do_create_thumbnail(self.frames, self.path, self.rotate,
			                          self.path_thumbnail, self.entry)


		if not self.entry.get('thumbnail_path') and not self.entry.get('filmstrip_path'):
			self.entry = ''
		elif not self.entry.get('thumbnail_path'):
			self.entry['MISSING'] = 1
		elif not self.entry.get('filmstrip_path'):
			self.entry['MISSING'] = 2
		else:
			self.entry.pop('MISSING',None)

		self._update_db_record(self.entity)

	def _update_db_record(self, ent):# 2.6.6 gfs
		entry = self.entry.copy()
		entry.pop('thumbnail', None)
		entry.pop('filmstrip', None)
		ent._thumbnail = str(entry)
		if self.entity_type=='Version':
			if ent.master:
				# dbconfig - Should e always set thumbnail on shot/take
				if ent.shot_id:
					ent.shot._thumbnail = str(entry)
				else:
					ent.take._thumbnail = str(entry)

		if self.commit:
			self.entity.commit()

	def _get_source_path(self, entity, path):
		if path:
			path = Path(path)
			ext = path.ext.lower()
		elif entity.entity_type=='Version':
			# Need to figure out whether it's the mov or the imseq we need
			# to generate version for
			use_movie = vpaths.is_this_shit_mov(entity)

			path = vpaths.get_path(entity, movie=use_movie)
			filetypes = entity._filetypes.lower().split(',')

			if use_movie:
				exts = [x for x in filetypes if x in qpath.FILETYPES_MOVIE]
			else:
				exts = [x for x in ('jpg','jpeg','png') if x in filetypes]
			if exts:
				ext = exts[0]
			elif filetypes:
				ext = filetypes[0]
			else:
				raise Exception('Cannot figure out file extension')
		elif self.entity_type==qshot.constants.GALLERY:
			path = Path(self.entity.path)
			ext = path.ext[1:]
		return path, ext

	def _dragonframe_hq_hack(self, v, path):
		"""
		DragonFrame take hack - hq frames are a lot smaller, so quicker conversion"""
		ent = self.entity
		assert isinstance(self.path, Path)
		if any([x in ent.path_base for x in '_X1','_X2','_X3','_X4','_X5','_X6','_X7','_X8']):
			name = '_'.join(self.path.parent.name.split('_')[:-1])
			hq_path = Path(self.path.up(2), name+'_feed/hq/', self.path.name)
			if hq_path.parent.exists():
				self.path = hq_path

	def _get_frames_framenums(self, create_filmstrip, length, v, ext, path):
		ent = self.entity
		gapsize = None

		if self.entity_type=='Assetfile' and self.entity.format=='movie':# 2.6.6 gfs
			import qshot.lib.video
			info = qshot.lib.video.MediaInfo(self.entity.path)
			self.length = info.frames
			if self.length == 'error':
				self.length = 100

		OFFSET_HACK = 0
		if 'KnertenogSjoormen_v35_20190405_softlock_v01' in path:
			OFFSET_HACK = -89900

		if self.create_filmstrip:
			#gaps = -1 # EXTRACT THIS
			filetype = getattr(self.entity, 'format',
			                   getattr(self.entity, 'filetypes'))

			if filetype in ('movie', [u'mov']):
				# TODO: Figure out a standard for this. Here we're just creating
				# longer strips for longer movies
				if self.length > (20*10):
					gapsize = 20
				if self.length > (20*24):
					gapsize = 25
				if self.length > (35*24):
					gapsize = 35
				if self.length > (60*24):
					gapsize = 45
				else:
					gapsize = 15
			else:
				gapsize = self.length / 15
				if gapsize <= 1 or self.length <= gapsize:
					# if total self.length of shot is LESS THAN 6, use all frames
					# if less than gapssize (15), use every other
					gapsize = self.length
					if self.length < 2:
						gapsize = -1
					if self.length < 5:
						gapsize = 1
					else:
						gapsize = 2

		if self.create_filmstrip and gapsize:
			# FIXME: Extract this to function
			if self.is_movie:
				if self.entity_type=='Assetfile' and self.entity.format=='movie':# 2.6.6 gfs
					frames  = range(0, self.length)[0::gapsize]
				elif (self.entity_type=='Version'
					  and self.is_movie and
					  self.entity.step!='animatic'):
					# Assuming no timecode in movie
					frames = range(0, self.length)[0::gapsize] # PLUS ONE????
				else:
					frames = range(ent.source_in+OFFSET_HACK,
					               ent.source_out+OFFSET_HACK)[0::gapsize] # PLUS ONE????
				framenums = frames
				#for i in range(ent.source_in, ent.source_out+1)[0::gapsize]:
				#	frames.append((i, (self.path % ('%04d' % i))))
				#frames = [self.path % (i,'%s') for i in range(ent.source_in, ent.source_out+1)[0::gapsize]]
			else:
				if ent.source_in == ent.source_out:
					gapsize, frames, framenums = 1, [], []
				else:
					try:
						# error on Version(code='q005.0_s078.0_comp_v001', id=74279)
						# N:\knerten4\footage\q005.0\shots\q005.0_s078.0\output_comp\v001\q005.0_s078.0_alpha_v001.%05d.%jpg
						frames = [self.path % i
							      for i in range(ent.source_in, ent.source_out+1)[0::gapsize]]
						framenums = range(ent.source_in, ent.source_out+1)[0::gapsize]
					except TypeError:
						import qshot
						qshot.PRINT(('ERROR $3725: Incorrectly formatted path'
						             '\n\t{path}\n\t{ent}')
						            .format(sep='-'*100, path=self.path, ent=self.entity))
						gapsize, frames, framenums = 0, 0, 0
		else:
			# dont make filmstrip; not enough frames
			frames = []
			framenums = []
		return gapsize, frames, framenums

	@qshot.catch_errors
	def _do_create_thumbnail(self, frames, path, rotate, path_thumbnail, entry):
		if self.is_movie:
			if isinstance(self.frames[0], int):
				# I think self.frames is expected to be paths, but somehow it's
				# suddenly just frame numbers wen source is a movie
				# Need to fugure this out, but first make thumbs work at all
				num = self.frames[0]
			else:
				source = self.frames[int(len(self.frames)/2)]
				num = int(Path(source).splitnum()[1])

			path = self.path % mov if '%' in self.path else self.path

			extract = extract_movie_frames(movie = path,
			                               frames = [num],
			                               scale = '720:-1',
			                               fps = self.entity.project.fps,
			                               print_ = self.print_)
			source = extract[0][0]
		else:
			source = self.get_thumbnail_sourceframe(self.frames)
		if not source:
			return

		func = convert.convert_thumbnail
		for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
			args = {'source': source,
			        'target': self.path_thumbnail % w,
			        'source_width': 1280,
			        'source_height': 720,
			        'target_width': w,
			        'target_height': h,
			        'rotate': self.rotate,
			        'print_': self.print_}
			func(**args)
			self.entry['thumbnail_sourceframe'] = int(Path(source).splitnum()[1])

		if self.is_movie:
			Path(source).remove()
		self.thumbnail_sourceframe = source


	def get_thumbnail_sourceframe(self, frames): # extract function
		if len(self.frames)<3:
			source = Path(self.frames[0])
		else:
			source = Path(self.frames[int(len(self.frames)/2)])

		if not source.exists():
			source = None
			# Middle frame did not exist, so just use first frame that can be found
			for x in self.frames:
				if Path(x).exists():
					source = x
					break
		if not source:
			qshot.thumbnail._ERRORS['filmstrip source missing'].append(self)
			# bug hooker - N:\Odd\footage\q004.0\shots\q004.0_s001.0\output_comp\v002
			# folder contains v001 png but v002 exr
			if self.error_handling == 'report':
				try:
					qshot.RAISE_HELL('CreateThumbnailFilmstrip.get_thumbnail_sourceframe')
				except:
					for k,v in self._extract_error_data(locals()).items():
						locals()[k] = v
					del(k);del(v)
					qshot.report_exception()
			elif self.error_handling=='strict':
				qshot.RAISE_HELL('CreateThumbnailFilmstrip.get_thumbnail_sourceframe')
			else:
				print('FilmStrip source missing: %s' % source)


			return
		return source

	def _extract_error_data(self, locals_):
		data = {
		    'LOCALS_UNMODIFIED': locals_.copy(),
		    '-FRAMES': self.frames,
			'-FRAMENUMS':  self.framenums,
			'-ENTITY':  self.entity,
			'-SELF':  {}}
		for k,x in self.__dict__.items():
			if k not in ('frames','entity','entry','framenums'):
				data['-SELF'][k] = x
		for k,x in self.entry.items():
			data['-ENTRY: %s'%k] = x
		return data

	def _do_create_filmstrip(self, frames, path, rotate, entry, path_filmstrip, fps):
		self.targetdir.mkdir()

		if self.is_movie:
			path = self.path % mov if '%' in self.path else self.path

			self.frames = extract_movie_frames(movie = path,
			                                   frames = self.frames,
			                                   scale = '320:-1',
			                                   fps = self.entity.project.fps,
			                                   print_ = self.print_)

			self.frames = [f[0] for f in self.frames]

		for w, h in ((320,180),):#(512,288),):#, (720,480)):
			self.montage_result = filmstrip_montage(self.entry, w, h,
			                                        self.frames,
			                                        self.path_filmstrip,
			                                        rotate=self.rotate)

			if not Path(self.montage_result).exists():
				time.sleep(1)
				LOG.debug('filmstrip - try again') # what the hell is this good for?
				self.montage_result = filmstrip_montage(self.entry, w,h,
				                                         self.frames,
				                                         self.path_filmstrip)
		if self.is_movie:
			for f in self.frames:
				Path(f).remove()
		return self.frames


def filmstrip_montage(pth, w,h, frames, path_filmstrip, rotate=0, print_=False):
	"""
	filmstrip_montage('' 320, 180 ['img1.jpeg', 'img.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
	if not frames:
		return
	frames = frames[:]
	if '%' in path_filmstrip:
		path_filmstrip = path_filmstrip % w

	if pth: # what exactly is this arg supposed to be?
		if 'solan' in pth['source'] or 'hakkebakke' in pth['source']:
			# goddamn aspect ratio - i give up
			##	if 'comp' in pth['source']:
			##		for i,f in enumerate(frames):
			##			# source is 1998x1080 + + 1158
			##			frames[i] = f+'[1998x1178+0+0]'
			##			#frames[i] = f+'[1998x1080+0+1]'
			if any([x in frames[0] for x in '_X1','_X2','_X3','_X4','_X5','_X6','_X7','_X8']):
				if 'hq' not in frames[0]:
					for i,f in enumerate(frames):
						# Solan shoot - original resolution is 2103x1401
						# To get a 16:9 thumbnail, use 2103x1183 and crop 109 above and below
						frames[i] = f+'[2103x1183+0+109]'
				else:
					# only if dragon ugly jpg
					for i,f in enumerate(frames):
						frames[i] = f+'[1056x594+0+55]'
			# knerten2: '[1920x1080+64+28]'

	existing_frames = []
	for i, f in enumerate(frames):
		if Path(f.split('[')[0]).exists():
			existing_frames.append(f)
	if len(existing_frames) < 2:
		LOG.debug("Not enough frames for filmstrip: %s" % Path(frames[0]))
		return

	geometry_str = '{w}x{h}>+4+300'.format(w=w, h=h)
	if qshot.EXECUTABLE=='maya':
		geometry_str = '{w}x{h}>+0+0'.format(w=w, h=h)
	geometry_str = '{w}x{h}>+0+0'.format(w=w, h=h)

	montage_cmd = ('{imagemagick}/montage -geometry {geometry_str} '
	               '-background rgb(57,57,57) '
	               '-tile x1 '
	               '-quality 80 '
	               '{rotate}'
	               '{frame_string}  {out_path}')\
	    .format(imagemagick=IMAGEMAGICK,
				geometry_str = geometry_str,
	            rotate       =  ['','-rotate %s '%rotate][rotate>0],
	            frame_string = ' '.join(existing_frames),
	            out_path     = path_filmstrip).strip()
	LOG.nag('.'*100)
	LOG.nag(montage_cmd)
	tm = time.time()

	"""
	2020-04

	Suddenly got "Access is denied errors" when calling imagemagick/montage from
	Maya or Qube - but NOT from Python standalone. This is with code that hasn't
	changed since 2016! Changing to `shell=False` fixes the access error, but
	then the filmstrip is cropped wrong! # Changing to shell=False fixed it
	"""
	process = subprocess.Popen(montage_cmd,
	                           shell=False,
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
							   creationflags=0x08000000)
	stdout, stderr = process.communicate()

	if stdout.strip()=='Access is denied.':
		_send_message('error', 'Filmstrip access denied', path_filmstrip)
	else:
		_send_message('debug', 'Filmstrip', path_filmstrip)

	if not Path(path_filmstrip).exists():
		_send_message('error', 'Filmstrip missing', path_filmstrip)
	##LOG.nag(result)
	msg = ('Created filmstrip in %s sec: Exists: %s, Path: %s'
			 % (round(time.time()-tm, 3), Path(path_filmstrip).exists(), path_filmstrip))
	##if print_:
	PRINT(msg)
	LOG.info(msg)
	LOG.nag('.'*100)
	return path_filmstrip

##def _ugly_montage_bugfixes(subprocess, montage_cmd, path_filmstrip):
##	print("montage: Got 'Access is denied' error")
##	_send_message('Access denied')
##	# Once more, with feeling...
##	process2 = subprocess.Popen(montage_cmd,
##	                            shell=False,
##	                            stdin=subprocess.PIPE,
##	                            stdout=subprocess.PIPE,
##	                            stderr=subprocess.STDOUT,
##	                            creationflags=0x08000000)
##	stdout, stderr = process2.communicate()
##	process2.stdin.close()
##
##	print("Once more, with feeling...")
##	print('Maybe thumbnails will work now? No waffles for Jo otherwise!')
##	print(montage_cmd)
##	print('stdout: %s\nstderr: %s' % (str(stdout).strip(), str(stderr).strip()))
##
##	# Absolutely bizarre behavior when this is called from Maya all of a sudden - filmstrip has wrong crop
##	MAGICK = 'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/'
##	faen = MAGICK+'identify -format "%%h" %s' % path_filmstrip
##	process3 = subprocess.Popen(faen,
##	                            shell=False,
##	                            stdin=subprocess.PIPE,
##	                            stdout=subprocess.PIPE,
##	                            stderr=subprocess.STDOUT,
##	                            creationflags=0x08000000)
##	if subprocess.check_output(faen).strip() != '180':
##		Path(path_filmstrip).copy(path_filmstrip+'-FAEN.jpg', overwrite=True)
##		#fitte = MAGICK+'identify -format "%%w" %s' % path_filmstrip
##		#width = subprocess.check_output(faen)
##		helvete = MAGICK+'convert {0} -gravity Center +repage -crop x180+0+0 {0}'.format(path_filmstrip)#, width)
##		process3 = subprocess.Popen(helvete)
##		stdout, stderr = process3.communicate()
##		#process3.stdin.close()
##		print('Adjust wrong ImageMagcick crop')
##		print(helvete)
##
##	#print('-'*80)
##	##error_handling = 'ignore'
##	##if stdout:
##	##	# montage finishes quietly, unless theres an error - in which case it's printed to stdout!
##	##	stderr = stdout.strip()
##	##if stderr:
##	##	qshot.thumbnail._ERRORS['ImageMagickError'].append([stderr, locals()])
##	##	if error_handling=='report':
##	##		rollbar = qshot.get_rollbar()
##	##		try:
##	##			raise ImageMagickError(stderr)
##	##		except:
##	##			rollbar.report_exc_info(sys.exc_info())
##	##	elif error_handling=='strict':
##	##		raise ImageMagickError(stderr)
##	##	LOG.error(stderr)
##	##	print(montage_cmd.strip())
##	##	print stderr
##    ##
##    ##
##	##if stderr:
##	##	result
##
##	# {'filmstrip_sizes': '320', 't-rev': '3.0-beta55-dev10', 'thumbnail_created_at': '2020-04-03 20:41:30.458000', 'thumbnail_sizes': '64,128,240,320,512,720', 'f-rev': '3.0-beta55-dev10', 'filmstrip_path': u'S:/pipeline/qshot_storage2/thumbnails/kutoppen2/Version/151000/150922/q075.0_s001.0_filmstrip_%i.jpg', 'ext': 'jpg', 'filmstrip_framenums': [999, 1013, 1027, 1041, 1055, 1069, 1083, 1097, 1111, 1125, 1139, 1153, 1167, 1181, 1195, 1209], 'source': u'N:/kutoppen2/footage/q075.0/shots/q075.0_s001.0/output_anim/v001/q075.0_s001.0_anim_v001.%05d.jpg', 'source_in': 999L, 'filmstrip_gapsize': 14L, 'thumbnail_sourceframe': 1111, 'filmstrip_created_at': '2020-04-03 20:41:30.458000', 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/kutoppen2/Version/151000/150922/q075.0_s001.0_thumbnail_%i.jpg', 'source_out': 1214L, 'filmstrip_frames': 16}



def extract_movie_frames(movie, frames, scale='', fps=24, whole_shitbang=False, print_=True):
	TM = time.time()
	FFMPEG = r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg-2015-08-13-win64-static\bin\ffmpeg.exe"
	# ffmpeg -i file.mp4 -r 1/5 filename%03d.jpg
	fps = fps or 24
	name = Path(movie).stem
	fname = str(time.time())
	out = Path('c:/qvisten_pipeline/thumbnail_temp').mkdir()
	result = []

	times = []
	imformat = 'png'

	if scale:
		vfilters = '-vf scale=%s' % scale
	else:
		vfilters = ''

	# png: 2.54, jpg: 4.743, bmp: 6.636

	for i, num in enumerate(frames):
		tm = time.time() # -accurate_seek
		timefloat = num / float(fps)
		outfile = '{out}/{fname}.{num:05d}.png'.format(**locals())
		command = '{FFMPEG}  -ss {timefloat}   -i "{movie}"  -vframes 1  {vfilters} {outfile}'.format(**locals())

		##print 'COMMAND', command
		process = subprocess.Popen(command,
		                           stdin=subprocess.PIPE,
		                           stdout=subprocess.PIPE,
		                           stderr=subprocess.STDOUT,
		                           creationflags=0x08000000)
		communicate = process.communicate()
		result.append([outfile, command, round(time.time()-tm, 3)])
		if not whole_shitbang:
			msg = ('    Frame %i (%i/%i) - %s sec (%s)'
			       % (num, i+1, len(frames), round(time.time()-tm, 3), Path(outfile).stem))
			LOG.nag(msg)
			if print_: PRINT(msg)

	msg = ('    Exctracted %i movie frames in %s sec'
	       % (len(frames), round(time.time()-TM, 3)))
	LOG.debug(msg)
	if print_: PRINT(msg)
	return result

def _is_up_to_date(what, v, print_=False):
	entry = v['thumbnail']
	if not entry:
		return False
	if what == 'thumbnail':
		if not entry.get('thumbnail_path'):
			return False
		thumbnails = [Path(entry['thumbnail_path'] % s)
	                  for s in entry['thumbnail_sizes']]
		if any([not x.exists() for x in thumbnails]):
			return False
		return all([x.modified().datetime > v.newest for x in thumbnails])
	else:
		if not entry.get('filmstrip_path'):
			return False
		filmstrip = Path(entry['filmstrip_path'] % 320)
		return filmstrip.exists() and filmstrip.modified().datetime > v.newest


def create_version_thumbnails(versions,
                              refresh = False,
                              print_ = False,
                              path = '',
                              ext = None,
                              length = None,
                              rotate = 0,
                              create_thumbnail = None,
                              create_filmstrip = None,
                              commit = True,
                              entity_type='Version',
                              fit = ''):
	if not isinstance(versions, list):
		versions = [versions]

	# make sure this function takes same arguments as CreateThumbnailFilmstrip()
	args = locals().copy()
	args.pop('versions')
	args.pop('ext')

	# api.resolve is totally incompetent
	try:
		ids = [x['id'] for x in versions]
		versions = m.Version.find(m.Version.id.in_(ids))
	except:
		versions = api.resolve('Version', versions)

	filmstrips = []
	for v in versions:
		result = CreateThumbnailFilmstrip(v, lazy=False, **args)
		filmstrips.append(result)
	return filmstrips

create = create_version_thumbnails

def _send_message(level, what, path_filmstrip):
	import socket, qshot
	extra_data = {
		##'x-traceback': '\n'.join(tb),
		'path': path_filmstrip.split('Version/')[-1]
		}

	prefix = ''
	if qshot.EXECUTABLE=='maya':
		prefix = 'maya: '
	msg = '%s%s on %s' % (prefix, what, socket.gethostname())
	try:
		qshot.report_message(msg, level=level,
							 extra_data=extra_data)
	except:
		pass


"""
if __name__=='__main__':
	import datetime
	_version = {
		'ID': {'code': u'q000.8_s001.0-animatic03-v001',
			   'id': 149218L,
			   'projectname': u'kutoppen2',
			   'type': 'Version'},
		'_HASH': {'code': u'q000.8_s001.0-animatic03-v001',
				  'entity_type': 'Version',
				  'id': 149218,
				  'name': u'animatic3.5',
				  'projectname': u'kutoppen2'},
		'__i3oi230j': '2jseikwj',
		'_errors': None,
		'_filetypes': u'mov',
		'_metadata': u"{'user': u'Carl', 'qshot_version': '3.0-beta53k'}",
		'_render_passes': None,
		'_thumbnail': None,
		'_thumbnail2': None,
		'audio': None,
		'audio_offset': None,
		'code': u'q000.8_s001.0-animatic03-v001',
		'comment': None,
		'created_at': datetime.datetime(2020, 3, 6, 14, 57, 27),
		u'created_by_id': None,
		'created_by_str': u'Carl',
		'entity_type': 'Version',
		'errors': [],
		'filetypes': [u'mov'],
		'id': 149218,
		'layer': u'main',
		'length': None,
		'master': True,
		'missing_frameranges': None,
		'movie_path': u'',
		'name': u'animatic3.5',
		'newest': datetime.datetime(2020, 3, 6, 14, 56, 31),
		'oldest': datetime.datetime(2020, 3, 6, 14, 56, 31),
		'path_base': u'editorial\\qshot_import\\animatic03\\q000.8_animatic03_v001\\q000.8_animatic03_v001_h264.%s',
		'path_fullres': Path(u'N:/kutoppen2/editorial/qshot_import/animatic03/q000.8_animatic03_v001/q000.8_animatic03_v001_h264.mov'),
		'path_proxy': Path(u'N:/kutoppen2/editorial/qshot_import/animatic03/q000.8_animatic03_v001/q000.8_animatic03_v001_h264.mov'),
		'path_root': u'N:\\kutoppen2',
		u'project_id': 1202,
		'projectname': u'kutoppen2',
		'render_passes': [],
		'retired': False,
		'rotate': None,
		'seqname': u'q000.8',
		'sequence_id': 3694,
		#'shot': Shot(code='q000.8_s001.0', id=46072),
		'shot_id': 46072,
		'shotname': u'q000.8_s001.0',
		'size': 4049653,
		'source_in': 0,
		'source_out': 5,
		'status': u'',
		'step': u'animatic',
		'tagstr': u'',
		'take_id': None,
		'thumbnail': {},
		'updated_at': None,
		u'updated_by_id': None,
		'updated_by_str': None
	}
	_args = {
		'commit': True,
		'create_filmstrip': True,
		'create_thumbnail': True,
		'entity': _version,
		'entity_type': 'Version',
		'error_handling': 'ignore',
		'fit': '',
		'lazy': False,
		'length': None,
		'path': '',
		'print_': False,
		'refresh': True,
		'rotate': None
		}
	CreateThumbnailFilmstrip(**_args)
"""

if __name__=='__main__':
	ids = map(int, sys.argv[1:])
	create_version_thumbnails(ids, refresh=True)