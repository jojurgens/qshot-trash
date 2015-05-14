import os, sys, subprocess, time, datetime

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot import Path
import qshot._config as CONFIG
import qconfig.environment as qenv
IMAGEMAGICK = qenv.get_imagemagick()

from qshot.api._base import resolve_entity
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.thumbnail.thumbnail as thumb
import qshot.gui.thumbnail.thumbnail_scratch as thumb_scratch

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

def Version__create_thumbnail_and_filmstrip(version, refresh=False, print_=False,
                                            path='', ext='', length=None,
                                            rotate = 0,
                                            create_thumbnail=True,
                                            create_filmstrip=True,
                                            commit=True):
	create_thumbnail, create_filmstrip= True, True

	if not create_thumbnail and not create_filmstrip:
		print 'Warning: create_thumbnail and create_filmstrip are both False'
		return
	v = resolve_entity('Version', version)

	# if rotate is None, use same value as has previosly been set on the Version (if any)
	if rotate is None:
		rotate = v.rotate
	else:
		v.rotate = rotate

	# a little bit of refactor here; gonna make this independent of Version records
	ext = ext or Path(v.pathXX()).ext[1:]
	if path: # REFACTOR
		path = Path(path)
	else:
		path = Path(v.path_root, v.path_base)

	# Dirty DragonFrame take hack - use hq frames (usually smaller, so quicker conversion)
##	if v.take_id and v.step=='shoot':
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
	if v.thumbnail and not refresh:
		# ugly fix for inconsistent saving of thumbnail dates
		thumb_created = v.thumbnail['created_at']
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
			return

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
	# TODO 2015-04-21: Extract frame functionality and checking and gaps etc to amother function
	targetdir = thumb.thumbnail_path2('Version', v.id)
	targetdir.mkdir()

	# todo: we dont actually need the code in the name, now do we?
	if v.shot_id:
		path_filmstrip = targetdir.str + '/' + v.shot.code + '_filmstrip_%i.jpg'
		path_thumbnail = targetdir.str + '/' + v.shot.code + '_thumbnail_%i.jpg'
	else:
		path_filmstrip = targetdir.str + '/' + v.take.code + '_filmstrip_%i.jpg'
		path_thumbnail = targetdir.str + '/' + v.take.code + '_thumbnail_%i.jpg'

	if gapsize:
		# oh lord, that old bug
		# Extract this to function
		frames = [path%(i,ext) for i in range(v.source_in, v.source_out+1)[0::gapsize]]
	else:
		# dont make filmstrip; not enough frames
		frames = []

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

		if create_filmstrip and len(frames) > 1:
			for w,h in ((320,180),):#(512,288),):#, (720,480)):
				montageSHIT = _filmstrip_montage(entry, w,h, frames,
				                                 path_filmstrip, rotate=rotate)
				if not Path(montageSHIT).exists():
					time.sleep(1)
					LOG('filmstrip - try again')
					montageSHIT = _filmstrip_montage(entry, w,h, frames, path_filmstrip)

# ------------------------------------------------------------------------------
# MAKE THUMBNAILS - IMAGEMAGICK
# TODO 2015-04-21: We have another thumbnail functions as well that isnt baked
# into the filmstrip command. Dear lord what a mess
		if create_thumbnail and frames:
			source = get_thumbnail_sourceframe(frames)

			for w,h in ((64,36),(128,72),(128,72),(240,135),(320,180),(512,288),(720,405)):
				result = _do_create_thumbnail(v, entry, source, path_thumbnail, w, h, rotate)
				if result is not True:
					# frame probably didnt exist. Strip existing thumbnail
					# todo: maybe convert the old ones to bw?
					_add_error_message('filmstrip', entry, result)
##		#entry['time_convert'] = round(time.time()-tmm, 4)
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

def get_thumbnail_sourceframe(frames):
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
	return Path(source)


def _do_create_thumbnail(version, entry, source, path_thumbnail, w, h, rotate):
	try:
		thumb_scratch.convert_thumbnail(None, source, path_thumbnail%w,
			                            source_width=1280, source_height=720,
			                            target_width=w, target_height=h,
			                            rotate=rotate)
		entry['thumbnail_sourceframe'] = int(source.splitnum()[1])
		return True
	except Exception as err:
		version.comment = repr(err)
		return err

def _filmstrip_montage(pth, w,h, frames, path_filmstrip, rotate=0):
	"""
	_filmstrip_montage('' 320, 180 ['img1.jpeg', 'inmg.jpeg'] 'outout_filmstrip_%i.jpg')

	"""
	if not frames:
		return
	frames = frames[:]
	if '%' in path_filmstrip:
		path_filmstrip = path_filmstrip % w
	if any([x in frames[0] for x in '_X1','_X2','_X3','_X4','_X5','_X6','_X7','_X8']):
		if '/solan/' in frames[0] or '_exr' in frames[0] or 'plate' in frames[0]:
			for i,f in enumerate(frames):
				# from 2103x1401
				frames[i] = f+'[2103x1183+0+109]'
		else:
			# only if dragon ugly jpg
			for i,f in enumerate(frames):
				frames[i] = f+'[1056x594+0+55]'
##	elif 'knerten_02' in frames[0]: for i,f in enumerate(frames): frames[i] = f+'[1920x1080+64+28]'

##	rotate = ['','-rotate %s '%rotate][rotate>0]
##	frame_string = ' '.join(frames)
##	out_path = path_filmstrip % w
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
	            rotate=['','-rotate %s '%rotate][rotate>0],
	            frame_string = ' '.join(existing_frames),
	            out_path = path_filmstrip)

	#	   % (IMAGEMAGICK, w,h, rotate, ' '.join(frames), path_filmstrip % w)) # 240x135>+4+300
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
	#print 'imagemagick/montage', process.communicate()
	#result = process.communicate()
	process.stdin.close()
	LOG(str(process.communicate()))
	print('Created filmstrip in %s sec' % round(time.time()-tm, 3))
	#path_filmstrip = Path(path_filmstrip)
	LOG('Filmstrip: %s %s' % (Path(path_filmstrip).exists(), path_filmstrip))
	LOG('.'*100)
	return path_filmstrip




def do_filmstrip_lalala(projectname,
                        refresh = False,
                        versions = None,
                        print_ = False,
                        rotate = 0,
                        create_thumbnail = True,
                        create_filmstrip = True):
	if versions:
		from qshot.api._base import resolve
		versions = resolve('Version', versions)
	else:
		if refresh:
			versions = m.Version.find(V.projectname==projectname)#, V.code.like('%q00%.0%'))
			for v in versions:
				v._thumbnail = None # nnooo not here
		else:
			# todo: pass versions as list of ids
			versions = m.Version.find(V.projectname==projectname,
			                          V._thumbnail==None)

	RESULT = []
	TM = time.time()
	for y, v in enumerate(versions):
		# errors
		# wtf N:/pelle2/footage/q079.0/shots/q079.0_s026.0/output_comp/v001 - Copy/q079.0_s026.0_comp_v001.6307.jpeg
		#if ' ' in v.path_base:
		#	continue
		if CONFIG.IS_DEV2:
			Version__create_thumbnail_and_filmstrip(v,
			                                        refresh=refresh,
			                                        print_=print_,
			                                        create_thumbnail=create_thumbnail,
			                                        create_filmstrip=create_filmstrip,
			                                        rotate=rotate)
		else:
			try:
				Version__create_thumbnail_and_filmstrip(v,
				                                        refresh=refresh,
				                                        print_=print_,
				                                        rotate=rotate)
##				                                        force=force)
			except Exception as err:
				print 'THUMBNAIL ERROR', type(err), err

	TM = time.time()-TM

	if print_:
		print 'Thumbnails total time:', TM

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
##	if 'qshot-dev' in __file__:
##		versions = m.Version.find(m.Version.projectname=='solan',
##			                      m.Version.step != 'vfx',
##			                      m.Version.step != 'comp')
##		for v in versions:
##			try:
##				Version__create_thumbnail_and_filmstrip(v, refresh=True)
##			except Exception as err:
##				print 'ERRRRRRORO',repr(err)
	args = eval(sys.argv[1])
	do_filmstrip_lalala(**args)
