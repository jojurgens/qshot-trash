import os, sys, subprocess, time, datetime
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot.config as CONFIG
import qconfig.environment as qenv
IMAGEMAGICK = qenv.get_imagemagick()

from qshot.api._base import resolve_entity
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.thumbnail.thumbnail as thumb
import qshot.gui.thumbnail.thumbnail_scratch as thumb_scratch
from qshot._shameful_hacks import thumbnail_path_2015

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
#LOG = _logger.debug


V = m.Version

def catch_errors(func):
	def wrapper(*args, **kw):
		if not CONFIG.RAISE_ON_THUMBNAIL_FAIL:
			res = func(*args, **kw)
		else:
			try:
				res = func(*args, **kw)
			except Exception as err:
				print 'THUMBNAIL ERROR: '+repr(err)
				return
		return res
	return wrapper


class MakeThumbnail(object):
	def __init__(self, entity, refresh=False, print_=False,
	             path='',
	             ext='',
	             length=None,
	             rotate = 0,
	             create_thumbnail = None,
	             create_filmstrip = None,
	             commit = True,
	             entity_type='Version',

	             fit = '', # MERGE
	             lazy = False
	             ):
		raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
		self.__dict__ = locals().copy()
		del(self.__dict__['self'])

		if (create_thumbnail, create_filmstrip)==(False, False) and not refresh:
			print 'Warning: create_thumbnail and create_filmstrip are both False'
			return
		self.entity_argument = entity
		ent = self.entity = resolve_entity(self.entity_type, self.entity)


		# HAKKEVAKKE 1h OFFSET HACKE BALLE
		#if ent.source_in >= 86400:
		#	ent.source_in -= 86400
		#	ent.source_out -= 86400

		self.path, self.ext = \
		    self._get_path_ext(self.entity_type, self.ext,  self.length, self.path)

		self.is_movie = self.ext in ('mov','avi','mpg','mpeg','mv4','mp4')

		if self.entity_type == 'Assetfile' and not self.is_movie:
			self.create_filmstrip = False

		if self.entity_type=='Version':
			# Dirty DragonFrame take hack - use hq self.frames
			# (usually smaller, so quicker conversion)
			self._dragonframe_hq_hack(ent, self.path)

			self.length = self.length or ent.length
			if not self.length:
				print 'Version %s has no self.length' % ent
				return

			# if self.rotate is None, use same value as has previosly been set on the Version (if any)
			self.rotate = ent.rotate if self.rotate is None else self.rotate
		elif self.is_movie:
			self.length = 40
		else:
			self.length = None
		# removed if ent.thumbnail


		thumbnail_uptodate = not refresh and is_up_to_date('thumbnail', ent, print_)
		filmstrip_uptodate = not refresh and is_up_to_date('filmstrip', ent, print_)
		if not thumbnail_uptodate:
			self.create_thumbnail = True
		if not filmstrip_uptodate:
			self.create_filmstrip = True
		if not self.create_thumbnail and not self.create_filmstrip:
			return
		if 'render_outline' in ent.code and thumbnail_uptodate:
			return

		# removed ugly fix for inconsistent saving of thumbnail dates
		# removed how the hell to do proper math

		tmm = time.time()

		# todooodelidoo: Reuse whatever self.path is set on thumbnail
		# TODO 2015-04-21: Extract frame functionality and checking and gaps etc to amother function

		# hacketyboing: use shotname or takename as filename for thumb
		code = ent.shot.code if ent.shot_id else ent.take.code
		thumbpaths = thumbnail_path_2015(self.entity_type, ent.projectname,
		                                 ent.id, '', code)

		self.targetdir = thumbpaths['path'].parent
		self.path_thumbnail = thumbpaths['path'].replace('_%i.{0}', '_thumbnail_%i.jpg')
		self.path_filmstrip = thumbpaths['path'].replace('_%i.{0}', '_filmstrip_%i.jpg')


		self.gapsize, self.frames, self.framenums = \
			self._get_frames_framenums(self.create_filmstrip, self.length, ent, self.ext, self.path)

		self.gapsize, self.frames, self.framenums = \
			self._get_frames_framenums(self.create_filmstrip, self.length, ent, self.ext, self.path)


		#prinxt ent, self.length, len(self.frames)#, '-', self.length / 15, self.length / 15
		self.entry = ent.thumbnail.copy()
		self.entry.update({
			'source': self.path,
			'ext': self.ext,
			'source_in': ent.source_in,
			'source_out': ent.source_out
		})

		if self.create_thumbnail:
			self.entry.update({
			    'thumbnail_path':    self.path_thumbnail,
			    'thumbnail_sourceframe':  None,
			    'thumbnail_sizes':   ','.join(map(str, [64, 128, 240, 320, 512, 720])),
			    'thumbnail_created_at': datetime.datetime.now(),
			    't-rev': '2.5-b4'})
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
			    'f-rev': '2.5-b4'})

		if not lazy:
			self.main()

	def main(self):
		if self.create_filmstrip and len(self.frames) > 1:
			# ------------------------------------------------------------------
			# MAKE FILMSTRIP - MONTAGE COMMAND
			# ------------------------------------------------------------------
			self.frames = self._do_create_filmstrip(self.frames, self.path,
			                                        self.rotate, self.entry,
			                                        self.path_filmstrip)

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

	def _update_db_record(self, ent):
		ent._thumbnail = str(self.entry)
		if ent.master:
			if ent.shot_id:
				ent.shot._thumbnail = str(self.entry)
			else:
				ent.take._thumbnail = str(self.entry)

		if self.commit:
			self.entity.commit()

	def _get_path_ext(self, entity_type, ext, length, path):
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
		gapsize = None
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
		if not gapsize:
			gapsize
		return gapsize, frames, framenums


	def _do_create_thumbnail(self, frames, path, rotate, path_thumbnail, entry):
		self.targetdir.mkdir()

		if self.is_movie:
			source = self.frames[int(len(self.frames)/2)]
			num = int(Path(source).splitnum()[1])
			path = self.path % mov if '%' in self.path else self.path
			extract = extract_movie_frames(path, [num], '720:-1')
			source = extract[0][0]
		else:
			source = self.get_thumbnail_sourceframe(self.frames)

		for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
			thumb_scratch.convert_thumbnail(None,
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
		self.targetdir.mkdir()
		if self.is_movie:
			path = self.path % mov if '%' in self.path else self.path
			self.frames = extract_movie_frames(path, self.frames, '320:-1')
			self.frames = [f[0] for f in self.frames]
		for w, h in ((320,180),):#(512,288),):#, (720,480)):
			self.montage_result = _filmstrip_montage(self.entry, w, h,
			                                         self.frames,
			                                         self.path_filmstrip,
			                                         rotate=self.rotate)
			if not Path(self.montage_result).exists():
				time.sleep(1)
				LOG('filmstrip - try again') # what the hell is this good for?
				self.montage_result = _filmstrip_montage(self.entry, w,h,
				                                         self.frames,
				                                         self.path_filmstrip)
		if self.is_movie:
			for f in self.frames:
				Path(f).remove()
		return self.frames


def _filmstrip_montage(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	_filmstrip_montage('' 320, 180 ['img1.jpeg', 'inmg.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
	if not frames:
		return
	frames = frames[:]
	if '%' in path_filmstrip:
		path_filmstrip = path_filmstrip % w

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
	LOG(result)
	print('Created filmstrip in %s sec' % round(time.time()-tm, 3))
	LOG('Filmstrip: %s %s' % (Path(path_filmstrip).exists(), path_filmstrip))
	LOG('.'*100)
	return path_filmstrip


def extract_movie_frames(movie, frames, scale='', whole_shitbang=False):
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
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

def do_filmstrip_lalala(projectname,
                        refresh = False,
                        versions = None,
                        print_ = False,
                        rotate = 0,
                        create_thumbnail = True,
                        create_filmstrip = True):
	"""Stupid function used by scan_folders, thumbnail2.refresh_thumbnails2(), thumbnail_scratch.refresh_thumbnails()"""
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
	if versions:
		from qshot.api._base import resolve
		versions = resolve('Version', versions)
	else:
		raise Exception('do_filmstrip_lalala called without versions')
##		if refresh:
##			versions = m.Version.find(V.projectname==projectname)#, V.code.like('%q00%.0%'))
##			for v in versions:
##				v._thumbnail = None # nnooo not here
##		else:
##			# todo: pass versions as list of ids
##			versions = m.Version.find(V.projectname==projectname,
##			                          V._thumbnail==None)

	RESULT = []
	TM = time.time()
	"""
	class MakeThumbnail(object):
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
	"""
	for y, v in enumerate(versions):
		MakeThumbnail(v,
		              refresh=refresh,
		              print_=print_,
		              rotate=rotate)

	TM = time.time()-TM

	if print_:
		print 'Thumbnails total time:', TM
##	@catch_errors
##	def date_is_same(thumb_created):
##		thumb_created = datetime.datetime.strptime(thumb_created, '%Y-%m-%d %H:%M:%S')
##		if thumb_created > v.newest: # print thumb_created, '\n', v.newest, '\n', (thumb_created > v.newest)
##			if print_:
##				print 'Thumbnail up to date', version
##			return True

def is_up_to_date(what, v, print_=False):
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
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

def filmstrip_command(projectname,
                      refresh = False,
                      versions = None,
                      print_ = False,
                      rotate = 0,
                      create_thumbnail = True,
                      create_filmstrip = True,
                      subprocess = False,
                      communicate = False):
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
	if subprocess is True:
		args = locals().copy()
		del(args['communicate'],args['subprocess'])
		args['versions'] = [v['id'] for v in versions]
		if not isinstance(projectname, basestring):
			args['projectname'] = projectname['code']
		this = __file__.replace('.pyc','.py')
		cmd = 'c:/python26/python.exe %s "%s"' % (this, args)
		print cmd
		import subprocess
		process = subprocess.Popen(cmd, shell=True)
		if communicate:
			print process.communicate()
	else:
		do_filmstrip_lalala(projectname, refresh, versions,
		                    print_, rotate, create_thumbnail, create_filmstrip)


"""if v.thumbnail:
	thumbnail_created_date = v.thumbnail.get('created_at')
	if thumbnail_created_date:
		thumbnail_created_date = datetime.datetime.strptime(thumbnail_created_date, '%Y-%m-%d %H:%M:%S')
		if thumb_created > v.newest and not refresh:
			if print_:
				print 'Thumbnail up to date', version
			return
"""

# ugly fix for inconsistent saving of thumbnail dates
""" thumb_created = v.thumbnail['created_at']
	if isinstance(thumb_created, datetime.datetime):
		thumb_created = str(thumb_created).split('.')[0]

	@catch_errors
	def date_is_same(thumb_created):
		thumb_created = datetime.datetime.strptime(thumb_created, '%Y-%m-%d %H:%M:%S')
		if thumb_created > v.newest and not refresh:
			if print_:
				print 'Thumbnail up to date', version
			return True
	if date_is_same(thumb_created):
		return"""



# how the hell to do proper math
"""
	if gapsize > 20:
		baff = 16
		while gapsize > 20:
			baff += 1
			gapsize = length / baff
	if gapsize > 20:
		# long shot, use maximum of 20 frames
		gapsize
"""
def LOG(x):
	print x

def _add_error_message(what, entry, err):
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.make_thumbnail_filmstrip')
	try:
		entry.update({what+'_path':'',
		              what+'_frames': '',
		              what+'_error': str(err)})
	except UnicodeDecodeError:
		entry.update({what+'_path':'',
		              what+'_frames': '',
		              what+'_error': 'UnicodeDecodeError'})


if __name__=='__main__':
	thm = MakeThumbnail(12612,
	                    create_thumbnail = True,
	                    create_filmstrip=True)
	thm