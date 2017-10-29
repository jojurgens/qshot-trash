__all__ = ['CreateThumbnailFilmstrip', 'create_version_thumbnails',
           'filmstrip_montage', 'extract_movie_frames']
# 2.5
import os, sys, subprocess, time, datetime
import qshot
from qshot import Path
import qshot.thumbnail
import qconfig.environment as qenv
IMAGEMAGICK = qenv.get_imagemagick()

from qshot import PRINT
import qshot.api as api# import resolve_entity, resolve
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.thumbnail.convert as convert
from qshot._shameful_hacks import thumbnail_path_2015

from qshot.loggers import get_logname, register_logger
LOG = register_logger(get_logname(__file__))

class CreateThumbnailFilmstrip(object):
	def __init__(self, entity,
	             refresh = False,
	             print_ = False,
	             path = '',
	             ext = '',
	             length = None,
	             rotate = 0,
	             create_thumbnail = None,
	             create_filmstrip = None,
	             commit = True,
	             entity_type='Version',
	             fit = '', # MERGE
	             lazy = False,
	             error_handling = qshot.thumbnail.ERROR_HANDLING
	             ):
		# make sure this class has same arguments as create_version_thumbnails()
		self.__dict__ = locals().copy()
		del(self.__dict__['self'])

		if (create_thumbnail, create_filmstrip)==(False, False) and not refresh:
			qshot.PRINT('Warning: create_thumbnail and create_filmstrip are both False')
			return

		if entity_type not in ('Version','Assetfile'): # 2.6.6 gfs
			raise qshot.FUCK_THIS_SHIT('aha, okay, gotcha')
		# get database record (if passed entity isn't one already)
		self.entity_type = entity_type
		ent = self.entity = api.resolve_entity(self.entity_type, self.entity)
		del(entity_type)

		if ext:
			# why would we pass this? Dont think its done
			raise Exception('ext')

		# HAKKEVAKKE 1h OFFSET HACKE BALLE
		#if ent.source_in >= 86400:
		#	ent.source_in -= 86400
		#	ent.source_out -= 86400

		self.path, self.ext = \
		    self._get_path_ext(self.entity_type, self.ext,  self.length, self.path)
		del(path, ext)

		self.is_movie = self.ext in ('mov','avi','mpg','mpeg','mv4','mp4')

		if self.entity_type == qshot.constants.GALLERY and not self.is_movie:
			self.create_filmstrip = False

		if self.entity_type=='Version':
			# Dirty DragonFrame take hack - use hq self.frames
			# (usually smaller, so quicker conversion)
			self._dragonframe_hq_hack(ent, self.path)

			self.length = self.length or ent.length
			if not self.length:
				PRINT('Version %s has no length' % ent)
				if ent.source_in is not None and ent.source_out is not None:
					length = ent.source_out - ent.source_in + 1
					print 'Warning: Version %i has no length - setting it to %s' % (ent.id, length)
					self.length = ent.source_out - ent.source_in + 1
				else:
					return

			# if self.rotate is None, use same value as has previosly been set on the Version (if any)
			self.rotate = ent.rotate if self.rotate is None else self.rotate
		elif self.is_movie:
			self.length = 40
		else:
			self.length = None
		# removed if ent.thumbnail

		if self.entity_type=='Assetfile':# 2.6.6 gfs
			self.create_thumbnail = False
			self.create_filmstrip = True
		else:
			thumbnail_uptodate = not refresh and _is_up_to_date('thumbnail', ent, print_)
			filmstrip_uptodate = not refresh and _is_up_to_date('filmstrip', ent, print_)
			if not thumbnail_uptodate:
				self.create_thumbnail = True
			if not filmstrip_uptodate:
				self.create_filmstrip = True
			if not self.create_thumbnail and not self.create_filmstrip:
				return
			if 'render_outline' in ent.code and thumbnail_uptodate:
				return
			del(thumbnail_uptodate, filmstrip_uptodate)

		# removed ugly fix for inconsistent saving of thumbnail dates
		# removed how the hell to do proper math

		tmm = time.time()

		# todooodelidoo: Reuse whatever self.path is set on thumbnail
		# TODO 2015-04-21: Extract frame functionality and checking and gaps etc to amother function

		# hacketyboing: use shotname or takename as filename for thumb
		if self.entity_type=='Assetfile':# 2.6.6 gfs
			#code = Path(ent.path).stem
			thumbpaths = thumbnail_path_2015(self.entity_type, ent.projectname,
				                             ent.id, ent.path)
		else:
			code = ent.shot.code if ent.shot_id else ent.take.code
			thumbpaths = thumbnail_path_2015(self.entity_type, ent.projectname,
				                             ent.id, '', code)

		self.targetdir = thumbpaths['path'].parent
		self.path_thumbnail = thumbpaths['path'].replace('_%i.{0}', '_thumbnail_%i.jpg')
		self.path_filmstrip = thumbpaths['path'].replace('_%i.{0}', '_filmstrip_%i.jpg')

		x = self._get_frames_framenums(self.create_filmstrip, self.length,
		                               ent, self.ext, self.path)

		if x == (0,0,0):
			# todo: Some kind of error reporting here
			qshot.PRINT('FAIL: %s' % self.entity)
		else:
			self.gapsize, self.frames, self.framenums = x

			#prinxt ent, self.length, len(self.frames)#, '-', self.length / 15, self.length / 15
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
					't-rev': qshot.__detailed_version__})
				#'thumbnail_source_date':
				#'thumbnail_source_modified': None,

			if self.create_filmstrip:
				self.entry.update({
					'filmstrip_path':    self.path_filmstrip if len(self.frames)> 0 else '',
					'filmstrip_frames':  len(self.frames),
					'filmstrip_sizes':   '320',
					'filmstrip_gapsize': self.gapsize,
					'filmstrip_framenums': self.framenums,
					'filmstrip_created_at': datetime.datetime.now(),
					'f-rev': qshot.__detailed_version__})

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
			self._do_create_thumbnail(self.frames, self.path, self.rotate, self.path_thumbnail, self.entry)

		if not self.entry['thumbnail_path'] and not self.entry['filmstrip_path']:
			self.entry = ''
		elif not self.entry['thumbnail_path']:
			self.entry['MISSING'] = 1
		elif not self.entry['filmstrip_path']:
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

	def _get_path_ext(self, entity_type, ext, length, path):
		ent = self.entity
		if self.entity_type=='Version':
			path = Path(path or ent.pathXX())
			ext = ext or Path(ent.pathXX()).ext[1:]
		elif self.entity_type==qshot.constants.GALLERY:
			path = Path(self.entity.path)
			ext = path.ext[1:]
		return path, ext.lower()

	def _dragonframe_hq_hack(self, v, path):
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

		if self.create_filmstrip:
			#gaps = -1 # EXTRACT THIS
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

			if self.entity_type=='Assetfile' and self.entity.format=='movie':# 2.6.6 gfs
				if self.length > 400:
					# todo: Figure out a standard for this. Here we're just creating
					# longer strips for longer movies
					gapsize = 20

		if self.create_filmstrip and gapsize:
			# oh lord, that old bug
			# Extract this to function
			if self.is_movie:
				if self.entity_type=='Assetfile' and self.entity.format=='movie':# 2.6.6 gfs
					frames  = range(0, self.length)[0::gapsize]
				else:
					frames = range(ent.source_in, ent.source_out)[0::gapsize] # PLUS ONE????
				framenums = frames
				#for i in range(ent.source_in, ent.source_out+1)[0::gapsize]:
				#	frames.append((i, (self.path % ('%04d' % i))))
				#frames = [self.path % (i,'%s') for i in range(ent.source_in, ent.source_out+1)[0::gapsize]]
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
					return 0, 0, 0
		else:
			# dont make filmstrip; not enough frames
			frames = []
			framenums = []
		return gapsize, frames, framenums


	def _do_create_thumbnail(self, frames, path, rotate, path_thumbnail, entry):
##		self.targetdir.mkdir()

		if self.is_movie:
			source = self.frames[int(len(self.frames)/2)]
			num = int(Path(source).splitnum()[1])
			path = self.path % mov if '%' in self.path else self.path
			extract = extract_movie_frames(path, [num], '720:-1', self.entity.project.fps)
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
			        'rotate': self.rotate}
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
					raise qshot.FUCK_THIS_SHIT('CreateThumbnailFilmstrip.get_thumbnail_sourceframe')
				except:
					for k,v in self._extract_error_data(locals()).items():
						locals()[k] = v
					del(k);del(v)
					rollbar = qshot.get_rollbar()
					rollbar.report_exc_info(sys.exc_info())
			elif self.error_handling=='strict':
				raise qshot.FUCK_THIS_SHIT('CreateThumbnailFilmstrip.get_thumbnail_sourceframe')
			else:
				print 'FilmStrip source missing: %s' % source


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
			self.frames = extract_movie_frames(path, self.frames, '320:-1', fps)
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


def filmstrip_montage(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	filmstrip_montage('' 320, 180 ['img1.jpeg', 'img.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
##	filmstrip_montage(None, 230, 180,
##	                  [qshot.storage('xxx')+'/thumbnails/odd/Version/40252/q001.0_s001.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40250/q001.0_s002.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40248/q001.0_s003.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40247/q001.0_s004.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40251/q001.0_s001.5_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40249/q001.0_s002.5_thumbnail_320.jpg'],
##	                   qshot.storage('xxx')+'/thumbnails/odd/Sequence/2650/q001.0_filmstrip_320.jpg')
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
		PRINT("NO FRAMES FOR FILMSTRIP: %s" % Path(frames[0]))
		return

	montage_cmd = ('{imagemagick}/montage -geometry {w}x{h}>+4+300 '
	               '-background rgb(57,57,57) '
	               '-tile x1 '
	               '-quality 80 '
	               '{rotate}'
	               '{frame_string}  {out_path}')\
	    .format(imagemagick=IMAGEMAGICK,
	            w=w, h=h,
	            rotate       =  ['','-rotate %s '%rotate][rotate>0],
	            frame_string = ' '.join(existing_frames),
	            out_path     = path_filmstrip)

	LOG.debug('.'*100)
	LOG.debug(montage_cmd.strip())
	tm = time.time()
	import subprocess
	process = subprocess.Popen(montage_cmd.strip(),
	                           shell=True,
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT)
	#creationflags=0x08000000)
	# http://bugs.python.org/msg73408
	result = process.communicate()
	if result[0] or result[1]:
		result
	process.stdin.close()

	if not Path(path_filmstrip).exists():
		Path
	LOG.debug(result)
	PRINT('Created filmstrip in %s sec: %s' % (round(time.time()-tm, 3), path_filmstrip),
	      what = 'create_filmstrip')
	LOG.debug('Filmstrip: %s %s' % (Path(path_filmstrip).exists(), path_filmstrip))
	LOG.debug('.'*100)
	return path_filmstrip


def extract_movie_frames(movie, frames, scale='', fps=24, whole_shitbang=False):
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
##	from qshot.lib.edl import f2t
	TM = time.time()

	for i, num in enumerate(frames):
		tm = time.time() # -accurate_seek
		timefloat = num / float(fps)
##		if not whole_shitbang:
##			timecode = '-ss ' + f2t(num)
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
			PRINT(('    Frame %i (%i/%i) - %s sec (%s)'
			       % (num, i+1, len(frames), round(time.time()-tm, 3), Path(outfile).stem)),
	              what = 'create_thumbnails_detailed')

	PRINT(('    Exctracted %i movie frames in %s sec'
	       % (len(frames), round(time.time()-TM, 3))),
	       what = 'create_thumbnails_detailed')
	return result



def _is_up_to_date(what, v, print_=False):
	entry = v['thumbnail']
	if not entry:
		return False
	if what == 'thumbnail':
		# 2.6.6 gfs
		#if '%s' in entry['thumbnail_path']: # not needed on version
		thumbnails = [Path(entry['thumbnail_path'] % s)
	                  for s in entry['thumbnail_sizes']]
		#else:
		#	thumbnails = [Path(entry['thumbnail_path'])]
		if any([not x.exists() for x in thumbnails]):
			return False
		#created = sorted([x.modified().datetime for x in thumbnails])
		return all([x.modified().datetime > v.newest for x in thumbnails])
	else:
		filmstrip = Path(entry['filmstrip_path'] % 320)
		return filmstrip.exists() and filmstrip.modified().datetime > v.newest


def create_version_thumbnails(versions,
                              refresh = False,
                              print_ = False,
                              path = '',
                              ext = '',
                              length = None,
                              rotate = 0,
                              create_thumbnail = None,
                              create_filmstrip = None,
                              commit = True,
                              entity_type='Version',
                              fit = ''):
	if not isinstance(versions, list):
		#raise TypeError('versions must be list')
		versions = [versions]

	# make sure this function takes same arguments as CreateThumbnailFilmstrip()
	args = locals().copy()
	args.pop('versions')
	# goddamn resolve is totally incompetent
	try:
		ids = [x['id'] for x in versions]
		versions = m.Version.find(m.Version.id.in_(ids))
	except:
		versions = api.resolve('Version', versions)
	shitamaboob = []
	for v in versions:
		shitamaboob.append(CreateThumbnailFilmstrip(v, lazy=False, **args))
	return shitamaboob

create = create_version_thumbnails



if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
	# ------------------------------------------------------------------------------
	from qshot.sql.model import Version
	version = Version.find_one(Version.id==44737)
	converter = CreateThumbnailFilmstrip(version, refresh=False)
	converter