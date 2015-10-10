# -*- coding: utf-8-*-

import os, sys, time, subprocess, pprint
import datetime as dt

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot
from qshot import Path
from qshot.lib import qpath
import qconfig.environment as qenv
import qshot.config as CONFIG
import qshot.api._base as api
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.lib.image as image
from qshot._shameful_hacks import is_local
import convert

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

IMAGEMAGICK = qenv.get_imagemagick()
STORAGE_SERVER = 'S:/pipeline/qshot_storage/'

def thumbnail_path_25(entity_type='', id=None):
	return Path(STORAGE_SERVER + 'thumbnails/%s/%i/' % (entity_type, id))


class MakeThumbnailFilmstrip_25(object):
	def __init__(self, entity, refresh=False, print_=False,
	             path='',
	             ext='',
	             length=None,
	             rotate = 0,
	             create_thumbnail = True,
	             create_filmstrip = True,
	             commit = True,
	             entity_type='Version',

	             fit = '', # MERGE
	             lazy = False
	             ):
		self.__dict__ = locals().copy()
		del(self.__dict__['self'])

		if not create_thumbnail and not create_filmstrip:
			raise qshot.ArgumentError('create_thumbnail and create_filmstrip are both False')
		# get database record (if passed entity isn't one already)
		ent = self.entity = api.resolve(self.entity_type, self.entity)

		self.path, self.ext = \
		    self._get_path_ext(self.entity_type, self.path, self.ext)

		self.is_movie = self.ext in qpath.FILETYPES_MOVIE

		# entity_type specific stuff
		if self.entity_type == 'Assetfile' and not self.is_movie:
			self.create_filmstrip = False # noooo
		elif self.is_movie:
			self.length = 40 # no idea why
		elif self.entity_type=='Version':
			# Dirty DragonFrame take hack - use hq self.frames
			# (usually smaller, so quicker conversion)
			self._dragonframe_hq_hack(ent, self.path)

			self.length = self.length or ent.length
			if not self.length:
				print 'Version %s has no self.length' % ent
				return

			# Rotate the thumbnail - usually only needed with stop motion takes that
			# are shot with the camera upside down. If rotate argument is None, use
			# same value as has previosly been set on the Version (if any)
			self.rotate = ent.rotate if self.rotate is None else self.rotate

		else:
			self.length = None


		# go home if thumbnail and filmstrip are up to date
		create_thumbnail, create_filmstrip = self._is_uptodate(ent, refresh, print_)
		if not create_thumbnail and not create_filmstrip:
			return
		# ----------------------------------------------------------------------





		# removed ugly fix for inconsistent saving of thumbnail dates
		# removed how the hell to do proper math



		tmm = time.time()

		# todooodelidoo: Reuse whatever self.path is set on thumbnail
		# TODO 2015-04-21: Extract frame functionality and checking and gaps etc
		#                  to another function
		self.targetdir = thumbnail_path_25(self.entity_type, ent.id)

		# GONNA REFACTOR FILENAME AND FOLDER
		if ent.shot_id:
			self.path_filmstrip = self.targetdir.str + ent.shot.code + '_filmstrip_%i.jpg'
			self.path_thumbnail = self.targetdir.str + ent.shot.code + '_thumbnail_%i.jpg'
		else:
			self.path_filmstrip = self.targetdir.str + ent.take.code + '_filmstrip_%i.jpg'
			self.path_thumbnail = self.targetdir.str + ent.take.code + '_thumbnail_%i.jpg'

		self.gapsize, self.frames, self.framenums = \
			self._get_frames_framenums(self.create_filmstrip, self.length, ent, self.ext, self.path)




		#prinxt ent, self.length, len(self.frames)#, '-', self.length / 15, self.length / 15
		self.entry = entity.thumbnail.copy()
		self.entry.update({
			'source': self.path,
			'ext': self.ext,
			'source_in': ent.source_in,
			'source_out': ent.source_out
		})



		if create_thumbnail:
			self.entry.update({
			    'thumbnail_path':    self.path_thumbnail,
			    'thumbnail_sourceframe':  None,
			    'thumbnail_sizes':   ','.join(map(str, [64, 128, 240, 320, 512, 720])),
			    'thumbnail_created_at': dt.datetime.now(),
			    't-rev': '2.5-b4'})
			#'thumbnail_source_date':
			#'thumbnail_source_modified': None,



		if create_filmstrip:
			self.entry.update({
			    'filmstrip_path':    self.path_filmstrip if len(self.frames)> 0 else '',
			    'filmstrip_frames':  len(self.frames),
			    'filmstrip_sizes':   '320',
			    'filmstrip_gapsize': self.gapsize,
			    'filmstrip_framenums': self.framenums,
			    'filmstrip_created_at': dt.datetime.now(),
			    'f-rev': '2.5-b4'})

		if not lazy:
			self.main()


	def main(self):
		ent = self.entity
		self.targetdir.mkdir()

		if self.create_filmstrip and len(self.frames) > 1:
			# ------------------------------------------------------------------
			# MAKE FILMSTRIP - MONTAGE COMMAND
			# ------------------------------------------------------------------
			self.frames = self._do_create_filmstrip(self.frames, self.path,
		                                  self.rotate, self.entry, self.path_filmstrip)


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

		self._update_db_record(ent)



	def _update_db_record(self, ent):
		ent._thumbnail = str(self.entry)
		if ent.master:
			if ent.shot_id:
				ent.shot._thumbnail = str(self.entry)
			else:
				ent.take._thumbnail = str(self.entry)

		if self.commit:
			self.entity.commit()



	def _get_path_ext(self, entity_type, path, ext):
		ent = self.entity
		if self.entity_type=='Version':
			path = Path(path or ent.pathXX())
			ext = ext or Path(ent.pathXX()).ext[1:]
		elif self.entity_type=='Assetfile':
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
		if self.create_filmstrip:
			#gaps = -1 # EXTRACT THIS
			gapsize = self.length / 15
			if gapsize <= 1 or self.length <= gapsize:
				# if total self.length of shot is LESS THAN 6, use all frames
				# if less than gapssize (15), use every other
				gapsize = self.length
				if self.length < 2:
					gapsize = -1
				if self.length<5:
					gapsize = 1
				else:
					gapsize = 2



		if self.create_filmstrip and gapsize:
			# oh lord, that old bug
			# Extract this to function
			if self.is_movie:
				frames = range(ent.source_in, ent.source_out+1)[0::gapsize]
				framenums = frames
				#for i in range(ent.source_in, ent.source_out+1)[0::gapsize]:
				#	frames.append((i, (self.path % ('%04d' % i))))
				#frames = [self.path % (i,'%s') for i in range(ent.source_in, ent.source_out+1)[0::gapsize]]
			else:
				frames = [self.path % i
					      for i in range(ent.source_in, ent.source_out+1)[0::gapsize]]
				framenums = range(ent.source_in, ent.source_out+1)[0::gapsize]
		else:
			# dont make filmstrip; not enough frames
			frames = []
			framenums = []
		return gapsize, frames, framenums



	def _do_create_thumbnail(self, frames, path, rotate, path_thumbnail, entry):
		if 1:
			if self.is_movie:
				source = self.frames[int(len(self.frames)/2)]
				num = int(Path(source).splitnum()[1])
				path = self.path % mov if '%' in self.path else self.path
				extract = extract_movie_frames_25(path, [num], '720:-1')
				source = extract[0][0]
			else:
				source = self.get_thumbnail_sourceframe(self.frames)



		for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
			convert.convert_imagemagick_thumbnail_25(None,
			                                         source,
			                                         self.path_thumbnail % w,
			                                         source_width = 1280,
			                                         source_height = 720,
			                                         target_width = w,
			                                         target_height = h,
			                                         rotate = self.rotate)
			self.entry['thumbnail_sourceframe'] = int(Path(source).splitnum()[1])



		if self.is_movie:
			Path(source).remove()
		self.thumbnail_sourceframe = source





	def get_thumbnail_sourceframe(self, frames): # 2/4; backported to 2.3.9
		if len(self.frames)<3:
			source = Path(self.frames[0])
		else:
			source = Path(self.frames[int(len(self.frames)/2)])



		if not source.exists():
			source = None
			# use first existing frame for thumbnail (nevermind middle frame)
			for f in self.frames:
				if Path(f).exists():
					source = f
					break


		if not source:
			print 'NO IMAGE FOR THUMBNAIL SHITBAG', self.frames[0]
			return
		return Path(source)


	def _do_create_filmstrip(self, frames, path, rotate, entry, path_filmstrip):
		if self.is_movie:
			path = self.path % mov if '%' in self.path else self.path
			self.frames = extract_movie_frames_25(path, self.frames, '320:-1')
			self.frames = [f[0] for f in self.frames]


		for w, h in ((320,180),):#(512,288),):#, (720,480)):
			self.montage_result = _filmstrip_montage_25(self.entry, w, h,
			                                         self.frames,
			                                         self.path_filmstrip,
			                                         rotate=self.rotate)


			if not Path(self.montage_result).exists():
				time.sleep(1)
				LOG('filmstrip - try again')
				self.montage_result = _filmstrip_montage_25(self.entry, w,h,
				                                         self.frames,
				                                         self.path_filmstrip)


		if self.is_movie:
			for f in self.frames:
				Path(f).remove()
		return self.frames


	def _is_uptodate(self, ent, refresh, print_):
		create_thumbnail, create_filmstrip = False, False

		thumbnail_uptodate = not refresh and is_up_to_date_25('thumbnail', ent, print_)
		filmstrip_uptodate = not refresh and is_up_to_date_25('filmstrip', ent, print_)

		if not thumbnail_uptodate:
			create_thumbnail = True
		if not filmstrip_uptodate:
			create_filmstrip = True
		if not create_thumbnail and not create_filmstrip:
			return
		return create_thumbnail, create_filmstrip


def _filmstrip_montage_25(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	_filmstrip_montage_25('' 320, 180 ['img1.jpeg', 'inmg.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
	if not frames:
		return
	frames = frames[:]
	if '%' in path_filmstrip:
		path_filmstrip = path_filmstrip % w

	if pth and 'solan' in pth['source']:
		# goddamn aspect ratio - i give up
		##	if 'comp' in pth['source']:
		##		for i,f in enumerate(frames):
		##			# source is 1998x1080 + + 1158
		##			frames[i] = f+'[1998x1178+0+0]'
		##			#frames[i] = f+'[1998x1080+0+1]'
		if any([x in frames[0] for x in '_X1','_X2','_X3','_X4','_X5','_X6','_X7','_X8']):
			if '/solan/' in frames[0] or '_exr' in frames[0] or 'plate' in frames[0]:
				for i,f in enumerate(frames):
					# Solan shoot - original resolution is 2103x1401
					# To get a 16:9 thumbnail, use 2103x1183 and crop 109 above and below
					frames[i] = f+'[2103x1183+0+109]'
			else:
				# only if dragon ugly jpg
				for i,f in enumerate(frames):
					frames[i] = f+'[1056x594+0+55]'
		# knerten2: '[1920x1080+64+28]'

	# -------------------------------------------------------
	# go home if not enough actual frames exist for filmstrip
	existing_frames = []
	for i, f in enumerate(frames):
		if Path(f.split('[')[0]).exists():
			existing_frames.append(f)
	if len(existing_frames) < 2:
		print "NO FRAMES FOR FILMSTRIP", Path(frames[0])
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

	LOG('.'*100)
	LOG(montage_cmd.strip())
	tm = time.time()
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
	LOG(result)
	print('Created filmstrip in %s sec' % round(time.time()-tm, 3))
	LOG('Filmstrip: %s %s' % (Path(path_filmstrip).exists(), path_filmstrip))
	LOG('.'*100)
	return path_filmstrip


def extract_movie_frames_25(movie, frames, scale='', whole_shitbang=False):
	FFMPEG = r"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg-2015-08-13-win64-static\bin\ffmpeg.exe"
	# ffmpeg -i file.mp4 -r 1/5 filename%03d.jpg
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
	from qshot.lib.edl import f2t
	TM = time.time()

	for i, num in enumerate(frames):
		tm = time.time() # -accurate_seek
		timefloat = num / 24.0
		if not whole_shitbang:
			timecode = '-ss ' + f2t(num)
		outfile = '{out}/{fname}.{num:05d}.png'.format(**locals())
		command = '{FFMPEG}  -ss {timefloat}   -i {movie}  -vframes 1  {vfilters} {outfile}'.format(**locals())

		process = subprocess.Popen(command,
		                           stdin=subprocess.PIPE,
		                           stdout=subprocess.PIPE,
		                           stderr=subprocess.STDOUT,
		                           creationflags=0x08000000)
		communicate = process.communicate()
		result.append([outfile, command, round(time.time()-tm, 3)])
		if not whole_shitbang:
			print '    Frame %i (%i/%i) - %s sec (%s)' % (num, i+1, len(frames), round(time.time()-tm, 3), Path(outfile).stem)

	print '    Exctracted movie frames: %s sec', round(time.time()-TM, 3)
	return result

def is_up_to_date_25(what, v, print_=False):
	entry = v['thumbnail']
	if what == 'thumbnail':
		thumbnails = [Path(entry['thumbnail_path'] % s) for s in entry['thumbnail_sizes']]
		if any([not x.exists() for x in thumbnails]):
			return False
		#created = sorted([x.modified().datetime for x in thumbnails])
		return all([x.modified().datetime > v.newest for x in thumbnails])
	else:
		filmstrip = Path(entry['filmstrip_path'] % 320)
		return filmstrip.exists() and filmstrip.modified().datetime > v.newest



def CREATE_THUMB_STRIP_25(projectname,
                          refresh = False,
                          versions = None,
                          print_ = False,
                          rotate = 0,
                          create_thumbnail = True,
                          create_filmstrip = True):
	"""Stupid function used by scan_folders, thumbnail2.refresh_thumbnails2(),
	thumbnail_scratch.refresh_thumbnails()"""
	if versions:
		from qshot.api._base import resolve
		versions = api.resolve('Version', versions)
	else:
		raise qshot.ArgumentError('Unable to resolve versions argument to database record')

	RESULT = []
	tm = time.time()

	for y, v in enumerate(versions):
		MakeThumbnailFilmstrip_25(v,
		                          refresh=refresh,
		                          print_=print_,
		                          rotate=rotate)

	tm = time.time()-tm

	if print_:
		print 'Thumbnails total time: %s sec' % round(time.time()-tm, 3)



def __CREATE_THUMBNAIL_ONLY(): pass


def create_thumbnail_25(entity=None, entity_type='', entity_id=None,
                          source='',
                          target = '',
                          fit='width',
                          rotate = 0,
                          source_width=None,
                          source_height=None,
                          target_width=320,
                          target_height=320,
                          format='',
                          callback = None,
                          error_callback=None,
                          thumbnail_data=None,
                          save_to_database=True):
	"""
	This ONLY creates thumbnail, not filmstrip. Major overlap with MakeThumbnail
	Called by:

	 * note_edit_scratch.save_thumbnail()
	"""
	LOG('%s, %s, %s' % (entity_type, id, source))
	if entity:
		entity_type = entity['entity_type']
		entity_id = entity['id']
	if not source: # clear thumbnail
		raise Exception('path not set')
	source = Path(source)
	thumbdir, thumbfile, sizes = thumbnail_path(entity_type, entity_id, [target_width])
##	try:
##		thumbdir = Path(thumbnail_data['thumbnail_path']).parent.str + '/'
##	except:
##		thumbdir
	target = thumbdir + thumbfile % target_width

	try:
		# TODO: Do æøå handling here!
		str(source)
	except Exception as err:
		message = (u'The selected image or a parent folder contains silly characters,\n'
		           u'such as æ, ø, å. Please rename it first.')
		if error_callback:
			error_callback(u'ÆØÅ',message)
			return False
		else:
			print message
			raise err

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify

	is_movie = source.ext[1:] in ('mov','avi','mpg','mpeg','mv4','mp4')
	if is_movie:
		import qshot.lib.video as video
		#movie_info = video.MediaInfo(source)
		import tempfile
		#tempdir =
		#tempfile = Path().tempfile(
		frame = video.create_video_thumbnail(source, tempfile.gettempdir(),
		                                     source.stem+'.png')
		if not frame:
			return
		source = frame

	if not source.lower().endswith('.psd'):
		if not source_width:
			source_width, source_height = get_dimensions_25(source)
	else:
		if fit!= 'square':
			print 'Dont know width/height'
		source_width, source_height = 0, 0

	if format:
		target    = target.format(format)
	else:
		if fit=='square' and source_width != source_height:
			target    = target.format('png')
		else:
			target    = target.format('jpg')

##	if Path(target).parent.exists():
##		prinxt 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]

	args = dict(source = source,
	            target = target,
	            fit = fit,
	            source_width = source_width,
	            source_height = source_height,
	            fill = entity_type=='User',
	            rotate = rotate,
	            target_width = target_width,
	            target_height = target_height)

	converted = convert.convert_imagemagick_thumbnail_25(**args)

	if not converted:
		return

	size = get_dimensions_25(converted)
	source = Path(source)

	if thumbnail_data:
		thumbnail_data = thumbnail_data.copy()
		thumbnail_data.pop('thumbnail',None)
		thumbnail_data.pop('filmstrip',None)
	else:
		thumbnail_data = {}

	thumbnail_data.update({
        'thumbnail_path': converted,
        'thumbnail_fit': fit,
        'thumbnail_date': Path(converted).modified().str,
        'thumbnail_sizes': [size],
        'thumbnail_origin': str(source).replace('//','/'),
        'thumbnail_source': str(source).replace('//','/'),
        'thumbnail_source_dimensions': (source_width, source_height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		if entity:
			entity = api.resolve_entity(entity_type, entity)
		else:
			entity = api.resolve_entity(entity_type, entity_id)

		# why do we need to copy source to qshot storage here?
		# Should be able to do as long as we have the entity__id, right?
		# well, we'll need the projectname as well
		source_copy = copy_source_image_25(entity_type, entity_id, source)
		thumbnail_data['thumbnail_source'] = str(source_copy).replace('//','/')

		entity._thumbnail = str(thumbnail_data)
		entity.session.commit()

		# do in caller
		if callback:
			callback('Saved', 'Saved "%s" to "%s"' % (source, target))
		try:
			self._sig_show_info_popup.emit(['Saved '+source, 'to '+target], 1000)
		except:
			pass

	# ugly, need for compatibility with delegates
	# todo: original source data reader class
	for x in ('thumbnail', 'filmstrip'):
		thumbnail_data[x] = dict((k.replace(x+'_',''),v)\
			                     for k, v in thumbnail_data.items() \
			                     if k.startswith(x+'_'))

	if callback:
		callback([ENTITY.ID, 'thumbnail', str(thumbnail_data)],
		         (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		         (ENTITY.ID, 'path_thumbnail', source))


##		self.GRID.inject2([[ENTITY.ID, 'thumbnail', str(thumbnail_data)]])
####		# hacky: inject directly if this in dropped into grid; emit signal if
####		# this is dropped on thumbnail box in details pane
####		self.GRID.INJECT_PROJECT_CHANGES_LALALA([
####			(ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
####			(ENTITY.ID, 'path_thumbnail', source)])
##	self._sig_detailpage_save_updates.emit([
##		    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
##		    (ENTITY.ID, 'path_thumbnail', source)])


	print pprint.pformat(thumbnail_data)
	return thumbnail_data


def get_dimensions_25(imagepath):
	if not Path(imagepath).exists():
		return 0,0
	try:
		info = image.identify(imagepath)
	except:
		return 0, 0
	return info['width'], info['height']

# maybe optional? use Qt if iamge is already loaded in gui
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height




def copy_source_image_25(entity_type, entity_id, source):
	LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)

	if entity_type == 'Assetfile':
		source_backup = Path('S:/pipeline/qshot_storage/attachments',
		                     entity_type, entity_id, source.name)
	else:
		source_backup = Path('S:/pipeline/qshot_storage/thumbnail_source',
		                     entity_type, entity_id, source.name)

	source_exists = source!= '.' and source.exists()

	if source_exists and not source_backup.exists():
		try:
			source.copy(source_backup)
		except:
			print 'FAIL', ent, source
	elif not source_exists:
		print 'MISSING', source

	return source_backup