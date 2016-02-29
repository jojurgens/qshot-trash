# 3.0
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


class MakeThumbnailFilmstrip(object):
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

		if (create_thumbnail, create_filmstrip)==(False, False) and not refresh:
			print 'Warning: create_thumbnail and create_filmstrip are both False'
			return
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