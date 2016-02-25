import os, sys, subprocess, time, datetime
REFACTOR_BANG_BANG_BANG = 'qshot-dev' in __file__
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.config as CONFIG
import qconfig.environment as qenv
IMAGEMAGICK = qenv.get_imagemagick()

import qshot.api as api
import qshot.sql.model as m
import qshot.gui.thumbnail.thumbnail as thumb
import qshot.gui.thumbnail.thumbnail_scratch as thumb_scratch
from qshot._shameful_hacks import thumbnail_path_2015

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
#LOG = _logger.debug
def LOG(x):
	print x
def _add_error_message(what, entry, err):
	try:
		entry.update({what+'_path':'',
		              what+'_frames': '',
		              what+'_error': str(err)})
	except UnicodeDecodeError:
		entry.update({what+'_path':'',
		              what+'_frames': '',
		              what+'_error': 'UnicodeDecodeError'})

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

#@qshot.catch_errors
# ONLY USED BY import_animatic
def Version__create_thumbnail_and_filmstrip(version, refresh=False, print_=False,
                                            path='', ext='', length=None,
                                            rotate = 0,
                                            create_thumbnail = True,
                                            create_filmstrip = True,
                                            commit=True):
	raise Exception('THIS PIECE OF SHIT IS COMPLETELY OUT OF DATE (i think)')

	if not create_thumbnail and not create_filmstrip:
		print 'Warning: create_thumbnail and create_filmstrip are both False'
		return
	v = api.resolve_entity('Version', version)

	# if rotate is None, use same value as has previosly been set on the Version (if any)
	v.rotate if rotate is None else rotate

	# A little bit of refactor here; gonna make this independent of Version records
	# 2015-08-11: what's actually happening here?
	if 1:
		if 1:
			if ext:
				ext # breakpoint 2015-08-11
			if path:
				path # breakpoint 2015-08-11
			if length:
				length # breakpoint 2015-08-11
			ext = ext or Path(v.pathXX()).ext[1:]
			if path: # REFACTOR
				path = Path(path)
			else:
				path = Path(v.path_root, v.path_base)
	IS_MOVIE = ext in ('mov','avi','mpg','mpeg','mv4','mp4')

	# Dirty DragonFrame take hack - use hq frames (usually smaller, so quicker conversion)
	if any([x in v.path_base for x in '_X1','_X2','_X3','_X4','_X5','_X6','_X7','_X8']):
		name = '_'.join(path.parent.name.split('_')[:-1])
		hq_path = Path(path.up(2), name+'_feed/hq/', path.name)
		if hq_path.parent.exists():
			path = hq_path

	length = length or v.length
	if not length:
		print 'Version %s has no length' % v
		return
	"""
	if v.thumbnail:
		thumbnail_created_date = v.thumbnail.get('created_at')
		if thumbnail_created_date:
			thumbnail_created_date = datetime.datetime.strptime(thumbnail_created_date, '%Y-%m-%d %H:%M:%S')
			if thumb_created > v.newest and not refresh:
				if print_:
					print 'Thumbnail up to date', version
				return
	"""
	if create_thumbnail and v.thumbnail and not refresh:
		# todo: Check both filmstrip and thumbnail
		if check_date(v, print_):
			if not create_filmstrip:
				return
			create_thumbnail = False
##		# ugly fix for inconsistent saving of thumbnail dates
##		thumb_created = v.thumbnail['created_at']
##		if isinstance(thumb_created, datetime.datetime):
##			thumb_created = str(thumb_created).split('.')[0]
##
##		@catch_errors
##		def date_is_same(thumb_created):
##			thumb_created = datetime.datetime.strptime(thumb_created, '%Y-%m-%d %H:%M:%S')
##			if thumb_created > v.newest and not refresh:
##				if print_:
##					print 'Thumbnail up to date', version
##				return True
##		if date_is_same(thumb_created):
##			return

	tmm = time.time()

	#gaps = -1 # EXTRACT THIS
	gapsize = length / 15
	if gapsize <= 1 or length <= gapsize:
		# if total length of shot is LESS THAN 6, use all frames
		# if less than gapssize (15), use every other
		gapsize = length
		if length < 2:
			gapsize = -1
		if length<5:
			gapsize = 1
		else:
			gapsize = 2

####	# how the hell to do proper math
##	if gapsize > 20:
##		baff = 16
##		while gapsize > 20:
##			baff += 1
##			gapsize = length / baff
##	if gapsize > 20:
##		# long shot, use maximum of 20 frames
##		gapsize

	# todooodelidoo: Reuse whatever path is set on thumbnail
	# TODO 2015-04-21: Extract frame functionality and checking and gaps etc to another function
	thumbpaths = thumbnail_path_2015('Version', v.projectname, v.id)
	"""
	TODO 2016-02-25
	c:\qvisten_pipeline\qshot_64\qshot\gui\thumbnail\filmstrip.py
	thumbnail path returns:
	  {'base': 'odd/Version/39008/thumbnail_%i.{0}',
	  'cache': None,
	  'path': Path(u'S:/pipeline/qshot_storage2/thumbnails/odd/Version/39008/thumbnail_%i.{0}'),
	  'root': Path(u'S:/pipeline/qshot_storage2/thumbnails')}

	So thumbnail name will be thumbnail_320.jpg

	But we want q001.0_s001.0_thumbnail_320.jpeg etc for Version thumbnails
	"""
	targetdir = thumbpaths['path'].parent
	targetdir.mkdir()

	# GONNA REFACTOR FILENAME AND FOLDER
	if v.shot_id:
		path_filmstrip = targetdir.str + v.shot.code + '_filmstrip_%i.jpg'
		path_thumbnail = targetdir.str + v.shot.code + '_thumbnail_%i.jpg'
	else:
		path_filmstrip = targetdir.str + v.take.code + '_filmstrip_%i.jpg'
		path_thumbnail = targetdir.str + v.take.code + '_thumbnail_%i.jpg'

	if gapsize:
		# oh lord, that old bug
		# Extract this to function
		if IS_MOVIE:
			frames = range(v.source_in, v.source_out+1)[0::gapsize]
			framenums = frames
			#for i in range(v.source_in, v.source_out+1)[0::gapsize]:
			#	frames.append((i, (path % ('%04d' % i))))
			#frames = [path % (i,'%s') for i in range(v.source_in, v.source_out+1)[0::gapsize]]
		else:
			frames = [path%(i,ext) for i in range(v.source_in, v.source_out+1)[0::gapsize]]
			framenums = range(v.source_in, v.source_out+1)[0::gapsize]
	else:
		# dont make filmstrip; not enough frames
		frames = []
		framenums = []


	#prinxt v, length, len(frames)#, '-', length / 15, length / 15
	entry = {
	    'source': path,
	    'ext': ext,
	    'source_in': v.source_in,
	    'source_out': v.source_out,

	    'thumbnail_path':    path_thumbnail,
	    'thumbnail_sourceframe':  None,
	    'thumbnail_sizes':   ','.join(map(str, [64, 128, 240, 320, 512, 720])),
	    #'thumbnail_source_date':
	    #'thumbnail_source_modified': None,

	    'filmstrip_path':    path_filmstrip if len(frames)> 0 else '',
	    'filmstrip_frames':  len(frames),
	    'filmstrip_sizes':   '320',
	    'filmstrip_gapsize': gapsize,
	    'filmstrip_framenums': framenums,

	    #'shot_id': v.shot.id,
	    #'version_id': v.shot.id,
	    #'step': 'comp',
	    'created_at': datetime.datetime.now()
	}
	if v.thumbnail and 'movie' in v.thumbnail:
		entry['movie'] = v.thumbnail['movie']

	if v._thumbnail is None or refresh:
# ------------------------------------------------------------------------------
# MAKE FILMSTRIP - MONTAGE COMMAND
# ------------------------------------------------------------------------------
		if create_filmstrip and len(frames) > 1:
			if IS_MOVIE:
				frames = extract_movie_frames(path % 'mov', frames, '320:-1')
				frames = [f[0] for f in frames]
			for w,h in ((320,180),):#(512,288),):#, (720,480)):
				montageSHIT = _filmstrip_montage(entry, w,h, frames,
			                                     path_filmstrip, rotate=rotate)
				if not Path(montageSHIT).exists():
					time.sleep(1)
					LOG('filmstrip - try again')
					montageSHIT = _filmstrip_montage(entry, w,h, frames, path_filmstrip)
			if IS_MOVIE:
				for f in frames:
					Path(f).remove()

# ------------------------------------------------------------------------------
# MAKE THUMBNAILS - IMAGEMAGICK
# TODO 2015-04-21: We have another thumbnail functions as well that isnt baked
# into the filmstrip command. Dear lord what a mess
# ------------------------------------------------------------------------------
		if create_thumbnail and frames:
			if REFACTOR_BANG_BANG_BANG:
				if IS_MOVIE:
					source = frames[int(len(frames)/2)]
					num = int(Path(source).splitnum()[1])
					extract = extract_movie_frames(path % 'mov', [num], '720:-1')
					source = extract[0][0]
				else:
					source = get_thumbnail_sourceframe(frames)

			for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
				if not REFACTOR_BANG_BANG_BANG:
					if len(frames)<3:
						source = Path(frames[0])
					else:
						source = Path(frames[int(len(frames)/2)])
				result = _do_create_thumbnail(v, entry, source, path_thumbnail, w, h, rotate)
				if result is not True:
					# frame probably didnt exist. Strip existing thumbnail
					# todo: maybe convert the old ones to bw?
					_add_error_message('thumbnail', entry, result)

			if IS_MOVIE:
				Path(source).remove()

	# --------------------------------------------------------------------------

	if not entry['thumbnail_path'] and not entry['filmstrip_path']:
		entry['MISSING'] = 2
	elif not entry['thumbnail_path'] or not entry['filmstrip_path']:
		entry['MISSING'] = 1

	if commit:
		v._thumbnail = str(entry)
		if v.master:
			if v.shot_id:
				v.shot._thumbnail = str(entry)
			else:
				v.take._thumbnail = str(entry)
	##	else:
	##		versions = sorted(versions,
	##		v
		tm = time.time()
		m.Version.commit()
	##		prinxt 'Converted %i of %i in %s seconds (%s - %s)' \
	##	          % (y+1, len(versions), round(time.time()-tmm, 1), v.projectname, v.code)
			#prinxt 'COMMIT:', round(time.time()-tm, 4)

			#RESULT.append(entry)
	return entry

def get_thumbnail_sourceframe(frames): # 2/4; backported to 2.3.9
	if len(frames)<3:
		source = Path(frames[0])
	else:
		source = Path(frames[int(len(frames)/2)])

	if not source.exists():
		source = None
		# use first existing frame for thumbnail (nevermind middle frame)
		for f in frames:
			if Path(f).exists():
				source = f
				break
	if not source:
		print 'NO IMAGE FOR THUMBNAIL SHITBAG', frames[0]
		return
	return Path(source)


def _do_create_thumbnail(version, entry, source, path_thumbnail, w, h, rotate):
	#try:
	thumb_scratch.convert_thumbnail(None, source, path_thumbnail%w,
                                    source_width=1280, source_height=720,
                                    target_width=w, target_height=h,
                                    rotate=rotate)
	entry['thumbnail_sourceframe'] = int(Path(source).splitnum()[1])
	return True
##	except Exception as err:
##		version.comment = repr(err)
##		return err

def _filmstrip_montage(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	_filmstrip_montage('' 320, 180 ['img1.jpeg', 'inmg.jpeg'] 'outout_filmstrip_%i.jpg')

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

	if REFACTOR_BANG_BANG_BANG:
		existing_frames = []
		for i, f in enumerate(frames):
			if Path(f.split('[')[0]).exists():
				existing_frames.append(f)
		if len(existing_frames) < 2:
			print "NO FRAMES FOR FILMSTRIP", Path(frames[0])
			return
	else:
		existing_frames = frames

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
	if versions:
		versions = api.resolve('Version', versions)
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
	for y, v in enumerate(versions):
		Version__create_thumbnail_and_filmstrip(v,
	                                            refresh=refresh,
	                                            print_=print_,
	                                            rotate=rotate,
	                                            ##create_thumbnail=create_thumbnail,
	                                            ##create_filmstrip=create_filmstrip,
	                                            )

	TM = time.time()-TM

	if print_:
		print 'Thumbnails total time:', TM

def check_date(v, print_=False):
	thumb_created = v.thumbnail['created_at']
	if isinstance(thumb_created, datetime.datetime):
		thumb_created = str(thumb_created).split('.')[0]

	@catch_errors
	def date_is_same(thumb_created):
		thumb_created = datetime.datetime.strptime(thumb_created, '%Y-%m-%d %H:%M:%S')
		if thumb_created > v.newest: # print thumb_created, '\n', v.newest, '\n', (thumb_created > v.newest)
			if print_:
				print 'Thumbnail up to date', version
			return True
	return date_is_same(thumb_created)

def filmstrip_command(projectname,
                      refresh = False,
                      versions = None,
                      print_ = False,
                      rotate = 0,
                      create_thumbnail = True,
                      create_filmstrip = True,
                      subprocess = False,
                      communicate = False):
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

if __name__=='__main__':
	Version__create_thumbnail_and_filmstrip(36962, refresh=True)
##if __name__=='__main__':
####	if 'qshot-dev' in __file__:
####		versions = m.Version.find(m.Version.projectname=='solan',
####			                      m.Version.step != 'vfx',
####			                      m.Version.step != 'comp')
####		for v in versions:
####			try:
####				Version__create_thumbnail_and_filmstrip(v, refresh=True)
####			except Exception as err:
####				print 'ERRRRRRORO',repr(err)
##	args = eval(sys.argv[1])
##	do_filmstrip_lalala(**args)
