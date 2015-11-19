# -*- coding: utf-8-*-

import os, sys, time, subprocess, pprint
import datetime as dt
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

class ThumbnailError(Exception):
	pass

import qshot
from qshot import Path
from qshot.lib import qpath
import qconfig.environment as qenv
import qshot.config as CONFIG
import qshot.api._base as api
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.lib.image as image
import qshot._shameful_hacks as shame

# imports from same folder - sys.path hack
sys.path.insert(0, Path(__file__).parent)
import convert
sys.path.pop(0)

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

IMAGEMAGICK = qenv.get_imagemagick()
STORAGE = 'S:/pipeline/qshot_storage2'

def storage_path(project_code, entity_type, what, id):
	if entity_type=='Assetfile':
		entity_type = 'Gallery'
	if what=='thumbnail_source':
		return Path('%s/thumbnail_source/%s/%s/%i/' % (STORAGE, project_code, entity_type, id))
	elif what=='attachment':
		return Path('%s/attachments/%s/%s/%i/' % (STORAGE, project_code, entity_type, id))
	elif 'thumbnail' in what:
		if entity_type=='Assetfile':
			entity_type = 'Gallery'
		return Path('%s/thumbnails/%s/%s/%i/' % (STORAGE, project_code, entity_type, id))
	return qshot.ArgumentError(what)

##print storage_path('odd', 'Assetfile', 'thumbnail', 239)
##print storage_path('odd', 'Gallery', 'attachment', 239)
##print storage_path('odd', 'Gallery', 'thumbnail_source', 239)

class MakeThumbnailFilmstrip_25(object):
	def __init__(self,
	             entity_type,
	             entity,
	             refresh = False,
	             print_ = False,
	             path = '',
	             ext = '',
	             rotate = 0,
	             create_thumbnail = None,
	             create_filmstrip = None,
	             commit = True,

	             fit = '', # MERGE
	             lazy = False
	             ):
		self.commit = commit
		self.rotate = rotate
		#if refresh:
		#	raise NotImplementedError('refresh')
		if (create_thumbnail, create_filmstrip, refresh) == (False, False, False):
			raise qshot.ArgumentError('create_thumbnail and create_filmstrip are both False')

		# get database record (if passed entity isn't one already)
		self.entity_type = entity_type
		entity = self.entity = api.resolve(entity_type, entity)
		del(entity_type)

		if ext:
			# why would we pass this? Dont think its done
			raise Exception('ext')

		self.path, self.ext = \
		    self._get_path_ext(self.entity_type, path, ext)
		del(path, ext)

		self.is_movie = self.ext in qpath.FILETYPES_MOVIE

		# ----------------------------------------------------------------------
		# todo: Figure this out:
		# ALWAYS refresh if `refresh` arg is True, regardless of create_thumbnail
		# and create_filmstrip? What if we only want to update newest.
		# Should have check for source frames etc?
		if refresh:
			self.create_thumbnail, self.create_filmstrip = True, True
		else:
			# Return if thumbnail and filmstrip are up to date
			self.create_thumbnail, self.create_filmstrip = \
			    self._check_have_something_to_do(refresh, create_thumbnail, create_filmstrip)
		del(refresh, create_filmstrip, create_thumbnail)

		if not self.create_thumbnail and not self.create_filmstrip:
			return
		# ----------------------------------------------------------------------

		tmm = time.time()

		# cheap sm hacking (use Dragon's hq frames, and set rotate)
		self.do_shit_diddle_diddle()

		# GONNA REFACTOR FILENAME AND FOLDER
		self.targetdir, self.path_thumbnail, self.path_filmstrip = \
		    self._get_thumbnail_path()
		if self.entity_type == 'Version': # move this
			self.gapsize, self.frames, self.framenums = \
				self._get_frames_framenums()
			if self.create_filmstrip and not self.gapsize:
				self.create_filmstrip = False
				if not self.create_thumbnail:
					return

		if not lazy:
			self._database_entry()
			self.main()


	def main(self):
		ent = self.entity
		if self.create_filmstrip and len(self.frames) > 1\
		   or self.create_thumbnail and self.frames:
			print ('-'*100) + '\nCreate filmstrip/thumbnail'
			print '   ',self.frames[0]
			print '   ',self.targetdir
		self.targetdir.mkdir()

		if self.create_filmstrip and len(self.frames) > 1:
			# -----------------------------------------------------------------#
			# MAKE FILMSTRIP - MONTAGE COMMAND                                 #
			# -----------------------------------------------------------------#
			self.frames = self._do_create_filmstrip(self.frames, self.path,
			                                        self.rotate, self.entry,
			                                        self.path_filmstrip)


		if self.create_thumbnail and self.frames:
			# -----------------------------------------------------------------#
			# MAKE THUMBNAILS - IMAGEMAGICK                                    #
			# -----------------------------------------------------------------#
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

	def _database_entry(self):
		entity = self.entity
		self.entry = entity.thumbnail.copy()
		self.entry.pop('thumbnail', None)
		self.entry.pop('filmstrip', None)

		self.entry.update({
			'source': self.path,
			'ext': self.ext,
			'source_in': entity.source_in,
			'source_out': entity.source_out
		})

		if self.create_thumbnail:
			self.entry.update({
			    'thumbnail_path':    self.path_thumbnail,
			    'thumbnail_sourceframe':  None,
			    'thumbnail_sizes':   ','.join(map(str, [64, 128, 240, 320, 512, 720])),
			    'thumbnail_created_at': dt.datetime.now(),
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
			    'filmstrip_created_at': dt.datetime.now(),
			    'f-rev': qshot.__detailed_version__})


	def _update_db_record(self, ent):
		ent._thumbnail = str(self.entry)
		if ent.master:
			if ent.shot_id:
				ent.shot._thumbnail = str(self.entry)
			else:
				ent.take._thumbnail = str(self.entry)
		if self.commit:
			self.entity.commit()


	def _check_have_something_to_do(self, refresh, create_thumbnail, create_filmstrip):
		if create_thumbnail in (False, True) and create_filmstrip in (False, True):
			pass
		elif refresh:
			create_thumbnail = create_thumbnail
			create_filmstrip = create_filmstrip
		else:
			create_thumbnail, create_filmstrip = False, False

			create_thumbnail = not is_up_to_date_25('thumbnail', self.entity)
			create_filmstrip = not is_up_to_date_25('filmstrip', self.entity)

		if self.entity_type in ('Assetfile','Gallery') and not self.is_movie:
			create_filmstrip = False # noooo

		return create_thumbnail, create_filmstrip


	def _get_path_ext(self, entity_type, path, ext):
		ent = self.entity
		if self.entity_type=='Assetfile':
			path = Path(self.entity.path)
			ext = path.ext[1:]
		return path, ext.lower()


	def _do_create_thumbnail(self, frames, path, rotate, path_thumbnail, entry):
		if self.is_movie:
			source = self.frames[int(len(self.frames)/2)]
			num = int(Path(source).splitnum()[1])
			path = self.path % mov if '%' in self.path else self.path
			extract = extract_movie_frames_25(path, [num], '720:-1')
			source = extract[0][0]
		else:
			source = self.get_thumbnail_sourceframe(self.frames)

		for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
			convert.convert_imagemagick_thumbnail_25(source,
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


class VersionThumbStrip(MakeThumbnailFilmstrip_25):

	def do_shit_diddle_diddle(self):
		# Dirty DragonFrame take hack - use hq self.frames
		# (usually smaller, so quicker conversion)
		self._dragonframe_hq_hack()

		# Rotate the thumbnail - usually only needed with stop motion takes that
		# are shot with the camera upside down. If rotate argument is None, use
		# same value as has previosly been set on the Version (if any)
		self.rotate = self.entity.rotate if self.rotate is None else self.rotate

	def _get_path_ext(self, entity_type, path, ext):
		path = Path(path or self.entity.pathXX())
		ext = ext or Path(self.entity.pathXX()).ext[1:]
		return path, ext.lower()


	def _get_thumbnail_path(self):
		# hacketyboing: use shotname or takename as filename for thumb
		ent = self.entity
		code = ent.shot.code if ent.shot_id else ent.take.code
		thumbpaths = shame.thumbnail_path_2015(self.entity_type, ent.projectname,
		                                       ent.id, '', code)

		targetdir = thumbpaths['path'].parent
		path_thumbnail = thumbpaths['path'].replace('_%i.{0}', '_thumbnail_%i.jpg')
		path_filmstrip = thumbpaths['path'].replace('_%i.{0}', '_filmstrip_%i.jpg')
		return targetdir, path_thumbnail, path_filmstrip


	def _get_frames_framenums(self):
		ent = self.entity
		gapsize, frames, framenums = 0, [], []

		if self.create_filmstrip:
			length = self.entity.length
			#gaps = -1 # EXTRACT THIS
			gapsize = length / 15
			if gapsize <= 1 or length <= gapsize:
				# if total self.length of shot is LESS THAN 6, use all frames
				# if less than gapssize (15), use every other
				gapsize = length
				if length < 2:
					gapsize = -1
				if length < 5:
					gapsize = 1
				else:
					gapsize = 2
		framenums = range(ent.source_in, ent.source_out+1)
		#frames = [self.path % i for i in framenums]

		if self.create_filmstrip and gapsize:
			if self.is_movie:
				frames = range(ent.source_in, ent.source_out+1)[0::gapsize]
				framenums = frames
			else:
				frames = [self.path % i for i in framenums][0::gapsize]
				framenums = framenums[0::gapsize]
		else:
			frames = [self.path % i for i in framenums]

		return gapsize, frames, framenums


	def get_thumbnail_sourceframe(self, frames): # 2/4; backported to 2.3.9
		if len(self.frames)<3:
			source = Path(self.frames[0])
		else:
			source = Path(self.frames[int(len(self.frames)/2)])

		if not source.exists():
			source = None
			# use first existing frame for thumbnail (never mind middle frame)
			for f in self.frames:
				if Path(f).exists():
					source = f
					break

		if not source:
			print 'NO IMAGE FOR THUMBNAIL', self.frames[0]
			return
		return Path(source)


	def _dragonframe_hq_hack(self):
		ent = self.entity
		assert isinstance(self.path, Path)
		if any([x in ent.path_base for x in ['_X%s'%y for y in range(20)]]): # regex!
			name = '_'.join(self.path.parent.name.split('_')[:-1])
			hq_path = Path(self.path.up(2), name+'_feed/hq/', self.path.name)
			if hq_path.parent.exists():
				self.path = hq_path


def _filmstrip_montage_25(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	_filmstrip_montage_25('' 320, 180 ['img1.jpeg', 'inmg.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
	if not frames:
		return
	frames = frames[:]
	if '%' in path_filmstrip:
		path_filmstrip = path_filmstrip % w
	#import qshot.api.version as api_version
	#version_type = api_version.version_type(frames[0])

	if pth and 'solan' in pth['source'] or 'hakkebakke' in pth['source']:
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

def is_up_to_date_25(what, v):
	entry = v['thumbnail']
	if not entry:
		return False
	if what == 'thumbnail':
		thumbnails = [Path(entry['thumbnail_path'] % s) for s in entry['thumbnail_sizes']]
		if any([not x.exists() for x in thumbnails]):
			return False
		#created = sorted([x.modified().datetime for x in thumbnails])
		return all([x.modified().datetime > v.newest for x in thumbnails])
	else:
		filmstrip = Path(entry['filmstrip_path'] % 320)
		return filmstrip.exists() and filmstrip.modified().datetime > v.newest



def CREATE_THUMB_STRIP_25(entity_type,
                          entities,
                          refresh = False,
                          print_ = False,
                          rotate = 0,
                          create_thumbnail = True,
                          create_filmstrip = True,
                          project = None):
	"""Stupid function used by scan_folders, thumbnail2.refresh_thumbnails2(),
	thumbnail_scratch.refresh_thumbnails()"""
	entities = api.resolve(entity_type, entities, project)
	if not entities:
		raise qshot.ArgumentError('Unable to resolve versions argument to database record')

	tm = time.time()
	if not isinstance(entities, (list, tuple)):
		entities = [entities]
	result = []
	for entity in entities:
		if entity_type=='Version':
			thumb = VersionThumbStrip('Version', entity,
			                          refresh = refresh,
			                          print_ = print_,
			                          rotate = rotate)
		else:
			thumb = MakeThumbnailFilmstrip_25(entity_type, entity,
			                                  refresh = refresh,
			                                  print_ = print_,
			                                  rotate = rotate)
		if thumb.create_thumbnail or thumb.create_filmstrip:
			result.append(thumb)

	#if print_:
	print 'Thumbnails total time: %s sec' % round(time.time()-tm, 3)
	return result


def __x(): pass
def __CREATE_THUMBNAIL_ONLY(): pass


def create_thumbnail_25(entity_type='',
                        entity=None,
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
	#LOG('%s, %s, %s' % (entity_type, id, source))
	#if entity:
	entity_type = entity['entity_type']
	#	entity_id = entity['id']
	if not source: # clear thumbnail
		raise Exception('path not set')
	source = Path(source)
	thumbpath = shame.thumbnail_path_2015(entity['entity_type'],
	                                      entity['projectname'],
	                                      entity['id'],
	                                      source)
	target = thumbpath['path'] % target_width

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
		source_copy = shame.copy_source_image_th25(entity_type, entity_id, source)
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

def copy_source_image_th25(*args, **kwargs):
	return shame.copy_source_image_th25(*args, **kwargs)

# maybe optional? use Qt if iamge is already loaded in gui
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height



def __REFRESH(): pass




def refresh_thumbnails(entity_type, entities,
                       fit = None,
                       rotate = None,
                       refresh_thumbnail = None,
                       refresh_filmstrip = None):
	# get entities from database
	tm = time.time()
	RESULT = []

	# Refresh Version thumbnails if entity_type, is Shot, Take, Version
	# Returned entities are any shots that have their own thumbnails; NOT versions
	if entity_type in ('Shot','Version'):
		entities = _refresh_version_thumbnails(entity_type, entities, rotate,
		                                       refresh_filmstrip, refresh_thumbnail)
	# The rest isnt implemented yet
	return

	# get db records
	entities = api.resolve(entity_type, entities)

	for i, ent in enumerate(entities):
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['_thumbnail']\
##		   or not Path(ent['path_thumb_db']).exists():
##			continue
		try:
			print "Doing %i of %i: %s" % (i+1, len(entities), ent)
		except:
			pass

		thumb_db = ent['thumbnail']
		if ent['entity_type'] == 'Assetfile':
			source = Path(ent['path'])
			if not source.exists():
				source = Path(ent['path_origin'])
			api_thumbnail.create(None, 'Assetfile', ent['id'],
			                     source = source,
			                     fit = fit,
			                     save_to_database = True)

			if FILMSTRIP_REFACTOR:
				filmstrip.Version__create_thumbnail_and_filmstrip(ent,
				                                                  refresh = True,
				                                                  rotate = rotate,
				                                                  create_thumbnail = refresh_thumbnail,
				                                                  create_filmstrip = refresh_filmstrip,
				                                                  entity_type = 'Assetfile')
			#from qshot.sql.model import Assetfile
			#record = Assetfile.find(Assetfile.id==ent['id'])

		# source origin is the original file; source_path is Qshot's copy of the
		# original. This is for Assets; not Versions - not sure about other types
		if not thumb_db \
		   or( not thumb_db.get('thumbnail_origin') \
		       and not thumb_db.get('thumbnail_source')):
			# 2015-08-24 This was failing on shots with no versions
			continue
		source_origin = Path(thumb_db['thumbnail_origin'])
		source_path   = Path(thumb_db['thumbnail_source'])

		if fit:
			source = source_path
		else:
			if '%' in source_origin and 'thumbnail_sourceframe' in thumb_db:
				source_origin = Path(source_origin % (thumb_db['thumbnail_sourceframe'],
			                                          thumb_db['ext']))
			if source_origin.exists():
				source = source_origin
			else:
				if not source_path.exists():
					continue
				source = source_path

		if not fit:
			if 'thumbnail_fit' in thumb_db:
				fit = thumb_db['thumbnail_fit']
			else:
				fit = ('','square')[entity_type in ('Asset','User')]# move to config
				if entity_type=='Project':
					fit = '16:9'
			#source = thumbnail

		#import qshot.gui.thumbnail.thumbnail as qthumb
		#reload(qthumb)

		from qshot.api.thumbnail import create
		thumbnail_data = create(None,
		                        entity_type = entity_type,
		                        entity_id = ent['id'],
		                        source = source,
		                        fit = fit,
		                        rotate = rotate,
		                        thumbnail_data = thumb_db)

		# breakpoint 2015-08-14
		RESULT.append(thumbnail_data)
	return RESULT

def _refresh_version_thumbnails(entity_type, entities, rotate,
                                refresh_filmstrip, refresh_thumbnail):
##	# If this is Shot or Take, refresh the corresponding Version
	shots_wo_versions = []
	tm = time.time()

	if entity_type == 'Shot':
		# sooo...
		# Shots CAN have their own thumbnails, though usually they just use the Version thumbnail
		# Do we want to support shot specific thumbnails at all?
		shots = entities
		versions = []
		for x in entities:
			if x.get('version_latest'):
				versions.append(x['version_latest'])
			else:
				shots_wo_versions.append(x)
	else:
		versions = entities

	# refresh versions
	if versions:
		versions = api.resolve('Version', versions)
		errors = []
		for v in versions:
			try:
				VersionThumbStrip('Version', v,
					              rotate = rotate,
					              create_thumbnail = refresh_thumbnail,
					              create_filmstrip = refresh_filmstrip)
			except Exception as err:
				errors.append((v['code'], unicode(err)))

		if errors:
			error_text = '\n\n'.join(['<b>%s</b><br>%s' % (x[0], repr(x[1]))
			                          for x in errors])
			print error_text
			raise type(err), err, sys.exc_info()[2]
##			QtGui.QMessageBox.critical(self.parent(),
##			                              'Scan Takes Error',
##			                              'Errors occurred:<br><br>'+error_text,
##							  QtGui.QMessageBox.Ok)
##		if results:
##			text = []
##			for t, lines in results.items():
##				text.append(t)
##				text.append('\n'.join(lines))
##			QtGui.QMessageBox.information(self, 'Refreshed %i Takes' % len(results),
##			                              '\n'.join(text),
##			                              QtGui.QMessageBox.Ok)
##		else:
##			QtGui.QMessageBox.information(self, 'Refreshed Takes',
##			                              'No Changes',
##			                              QtGui.QMessageBox.Ok)

##	return shots_wo_versions + versions

def __COMMANDS(): pass

def thumbnail_action(widget, entity_type, entity=None, source='', **kwargs):
	from qshot.qt import QtGui
	try:
		str(source)
	except Exception as err:
		# TODO: DO ÆØÅ  HANDLING HERE!
		if isinstance(widget, QtGui.QWidget):
			QtGui.QMessageBox.critical(widget, u'ÆØÅ',
				    (u'The selected image or a parent folder contains illegal characters,\n'
				     u'such as æ, ø, å. Please rename it first.'),
				    QtGui.QMessageBox.Ok)
			return False
		else:
			raise err

if __name__=='__main__':
	CREATE_THUMB_STRIP_25('Version', 38857, refresh=True)