def __LIB_IMAGE(): pass



# Apr 30, 2014 - b0b55889424dbe3f72a022f3de210568730ce896
# Some old benchmark - appearently back in the day, Pil was way slower tha ImageMagick.
# With Pillow, it's completely opposite.
'''
   * Convert 1 **png** image (1920x1280) 100 times to a 1280x720 jpg:
     * PIL: 43 seconds
     * IMK: 23 seconds
   * Convert 1 **jpg** image (1920x1280) 100 times to a 1280x720 jpg:
      * PIL: 37 seconds
	  * IMK: 19 seconds
   * Convert 58 **jpg**  images (1280x720) to 720x405 jpg:
     * PIL: 12 seconds
     * IMK: 9.4 seconds
	* Convert 58 **EXR** 16 bit images:
	 * PIL: Sorry, can't do
	 * IMK: 46 seconds
'''


# Feb 29, 2016 - bc6be959719bca1612d1e9b11262ddbe149d2760
def exr2png(source, dest, scale=None):
	'''Converts an exr file to png, using djv.'''
	# We don't use ImageMagick for this, as it doesnt support exr on Windows.
	import os
	from qpath import Path
	from qlib.process import process2
	source = Path(r'P:\supersma\footage\q008.0_vinterVignet_2011\q008.0_s004.0_outro\output_render\v005\q008.0_s004.0_light-beauty.0156.exr')
	dest = source.replace('.exr', '.png').append_date(now=True)
	djv_convert = r'S:\pipeline\programfiles\video\djv-0.8.3-pre2_winxp-x86\bin\djv_convert.exe'
	cmd = (r'"%s" ' % source +\
		   r'"%s" ' % dest +\
		   '-pixel RGB U8')# -scale 0.5 -load openexr gamma 0.45 -save openexr compression rle
	print djv_convert + ' ' + cmd
	print process2(djv_convert + ' ' + cmd)


#  Apr 30, 2014 - b0b55889424dbe3f72a022f3de210568730ce896
def immagick_convert(func):
	'''Decorator for converting images to temporary png file.

	This uses ImageMagick to convert formats that PIL has trouble with - such as
	tif, dpx and exr before they're processed by PIL. The temporary file is
	removed after use.

	TODO: Should we keep the png. Maybe in a specific folder thats cleaned up
	every now and then.

	TODO: This is pointless in a lot of cases. We should just use ImageMagick
	altogether for resize and conevrt, rather than FIRST ImageMagick, THEN
	pil.

	TODO: Pipe
	'''

	def temp_convert(source, dest=None):
		if dest is None:
			import tempfile
			tmpdir = tempfile._get_default_tempdir()
			dest = Path(tmpdir, source.stem+'.png')

		from qlib.process import process
		convert = process([IMAGEMAGICK+'convert', source, dest])
		#import subprocess
		#convert = subprocess.check_call([IMAGEMAGICK, source, f])
		return dest


	def wrapper(*args, **kw):
		args = list(args)
		args[:2] = Path(args[0]), Path(args[1])

		try:
			# just try it with PIL first
			res = func(*args, **kw)
		except:
			# Didnt work; convert using imagemagick
			args[0] = temp_convert(args[0])

			# Now do the PIL stuff, using the temp file
			res = func(*args, **kw)

			# remove immagick temp file
			args[0].remove()

		return res
	return wrapper

#  Apr 30, 2014 - b0b55889424dbe3f72a022f3de210568730ce896
@immagick_convert
def pil_resize(source, dest, width, load=False):
	'''Resize an image to given width and a height proportional to the new width.'''

	# Determines what percentage width is of the original width (img.size[0]), then
	# multiplies the original height (img.size[1]) by that percentage.

	# http://stackoverflow.com/questions/273946/how-do-i-resize-an-image-using-pil-and-maintain-its-aspect-ratio
	source, dest = Path(source), Path(dest)

	img = Image.open(source)
	if img.size[0] <= width:
		img.save(dest)
		return
	wpercent = (width/float(img.size[0]))
	hsize = int((float(img.size[1])*float(wpercent)))
	img = img.resize((width,hsize), Image.ANTIALIAS)
	img.save(dest)

	if load and os.name=='nt':
		os.startfile(dest)
	return img


# Apr 30, 2014 - b0b55889424dbe3f72a022f3de210568730ce896
def batch_convert(sourcedir, destdir, resize=None, prnt=2, **kwargs):
	sourcedir, destdir = Path(sourcedir), Path(destdir)
	source_files = sourcedir.listdir('*.jpg')
	destdir.mkdir()

	converted = []
	errors = []
	result = {'result': [], 'messages_errors': [], 'messages_skipped': [],
	          'messages_converted': [], 'converted': [], 'skipped':[], 'errors':[]}

	TM = time.time()
	for i, sourcefile in enumerate(source_files):
		tm = time.time()
		destfile = destdir / sourcefile.name

		# Do ImageMagick conversion
		convert_result = convert(sourcefile, destfile, resize=resize,
		                         overwrite=True, errors='warn', **kwargs)


		if isinstance(convert_result, Exception):
			result['errors'].append((sourcefile, destfile))
			result['messages_errors'].append(str(convert_result))
			result['result'].append([sourcefile, destfile, result['messages_errors'][-1]])

		elif convert_result:
			result['converted'].append((sourcefile, destfile))
			result['messages_converted'].append('converted %s of %s in %s: %s\n' \
					  % (i+1, len(source_files), sec2str(time.time()-tm), convert_result))
			result['result'].append([sourcefile, destfile, result['messages_converted'][-1]])

			if prnt==2:
				print result['messages_converted'][-1]

		elif not convert_result:
			result['skipped'].append((sourcefile, destfile))
			result['messages_skipped'].append(str(convert_result))
			result['result'].append([sourcefile, destfile, result['messages_skipped'][-1]])

			if prnt==2:
				print  'Skipped %s; destination is newer or same' % sourcefile.name

	if result['errors']:
		print '\nErrors have occurred. %s of %s files were not converted' \
		      % (len(result['errors']), len(source_files))

	result['summary'] = '\nConverted %s files in %s' \
		      % (len(result['converted']), sec2str(time.time()-TM))
	if prnt:
		print result['summary']

	return result


def __convert_thumbnail():
	pass




def create(entity=None, projectname='', entity_type='', entity_id=None,):
	self.grudd.inject2([[ENTITY.ID, 'thumbnail', str(thumbnail_data)]])
##		# hacky: inject directly if this in dropped into grid; emit signal if
##		# this is dropped on thumbnail box in details pane
##		self.pageGrid.INJECT_PROJECT_CHANGES_LALALA([
##			(ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
##			(ENTITY.ID, 'path_thumbnail', source)])
	self._sig_detailpage_save_updates.emit([
		    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		    (ENTITY.ID, 'path_thumbnail', source)])

#  Jun 5, 2014 - 562a4c5c30b82fb9834477769e686a2f16f4962c
def convert_image(source, target, fit='16:9',
                  source_width=0, source_height=0,
                  target_width=0, target_height=0,
                  fill=None, crop=False, rotate=0,
                  errors='strict'):

	if fit in ('height', 'none','',None,'longest'):
			# resize directly, fit longest within width/height
			if source_width > source_height:
				scale_factor = float(target_width) / float(source_width)
				x['h'] = int(target_height * scale_factor)
			else:
				scale_factor = float(target_height) / float(source_height)
				x['w'] = int(target_height / scale_factor)

			#prinxt 'source:  %ix%i - target: %ix%i - %s' % (source_width,source_height, x['w'],x['h'], scale_factor)
			flagstring = ' -thumbnail {w}x{h} '.format(**x)
			#prinxt flagstring
##			else:
##				flagstring = ' -thumbnail {w}x{h} -extent {w}x{h} '.format(**x)

			image.convert(source, target, prnt=True,
		                  flagstring = flagstring, overwrite = True, errors=errors)
			#define = 'jpeg:size=720x720',

		if 1:
			123
		else: # square asset
			if source_width==source_height:
				size = '{width}x{height}'
				extent = '{width}x{height}'
			elif source_width < source_height:
				size = '{width}x'
				extent = '{width}^x{height}'
			else:
				size = 'x{height}'
				extent = '{width}^x{height}'
			size = size.format(width=target_width, height=target_height)
			extent = extent.format(width=target_width, height=target_height)

			FLAGSTRING ='''
-thumbnail {size} -gravity center -background transparent -extent {extent} '''[1:]
			FLAGSTRING ='''
-thumbnail {size} -gravity center -background transparent'''[1:]
			FLAGSTRING ='''
-resize 320x -gravity center'''[1:]
			FLAGSTRING = FLAGSTRING.format(**locals())

			image.convert(source, target,
		                  #define = 'jpeg:size=640x480',
		                  flagstring = FLAGSTRING,
		                  #thumbnail = '300x', -extent {extent}
		                  #gravity = 'center',
		                  #extent = '150^x180',
		                  overwrite = True,
			              mogrify=False)
		return target
##	except Exception as err:
##		prinxt err
##		# dont do gui stuff here, silly. move to caller
##		QtGui.QMessageBox.information(widget, 'Error',
##		                              ('Could not convert image.\n'
##		                               'Try saving it as png from Photoshop first.'),
##		                              QtGui.QMessageBox.Ok)
		return False



# Jun 6, 2014 - 081b038ea29fe0e1df1e1474629c19bcf0dfde03
def version_thumbnails():
	import qshot.sql.model as m
	VERSIONS = m.Version.find(m.Version.path_thumbnail==None,
	                          m.Version.path_root.like('%hydro%'))
	for v in VERSIONS:
		source = v.pathXX() % (v.source_in + 24)
		if Path(source).exists():
			try:
				create(None, 'Version', v.id, source, ENTITY=v)
			except Exception as err:
				print 'ERROR', err
		else:
			source = v.pathXX() % (v.source_in)
			try:
				create(None, 'Version', v.id, source, ENTITY=v)
			except Exception as err:
				print 'ERROR', err
####		try:
####			str(f)
####			stem = f.stem
####		except:
####			#ff = f.decode('utf8')
####			f = f.encode(sys.getfilesystemencoding())
####			stem = f.split('/')[-1]
####			stem = '.'.join(stem.split('.')[:-1])
####
##		try:
##			str(f)
##			stem = f.stem
##		except:
##			stem = bytearray(f.stem, sys.getfilesystemencoding())
##			f = bytearray(f, sys.getfilesystemencoding())
##			#stem = f.split('/')[-1]
##			#stem = '.'.join(stem.split('.')[:-1])
##			#tempname = f.stem.encode('ascii', errors='@')
##
##				Path.write_bytes
##		width, height = _get_dimensions(f)
##		import subprocess
##		target = 'C:/Users/joju/Desktop/psd/'+stem+'.png'
##		command = (bytearray('convert ') + f + \
##		           bytearray(' -thumbnail 300x300 -gravity center -background transparent -extent 300x300  ') + \
##		           target)
##		subprocess.Popen(u'convert %s -thumbnail 300x300 -gravity center -background transparent -extent 300x300   %s'\
##		                 % (f, target))


def convert_photoshop(source, target, target_width=320, target_height=200, fit='square', fill=True):
	source, target = map(Path, (source, target))
	tempdir = Path().tempdir()
	temptarget = tempdir / target.name
	#source = source.copy_to(tempdi
	convert_image(None, f, temptarget,
	                  fit='square', fill=True,
	                  target_width=target_width, target_height=target_height,
	                  )
	result_files = tempdir.files('*'+target.ext)
	result_files = sorted(result_files)
	if len(result_files)>1:
		target = target.parent /  target.stem+'_LAYER0' +target.ext
	result_files[0].copy(target, overwrite=True)




def _fix_photoshop_thumbnails():
	from qshot.sql.model import Assetfile
	entities = Assetfile.find(Assetfile.path.like('%.psd'))
	for ent in entities:
		if not ent['path']:
			continue
		create(self = None,
		       entity_type = 'Assetfile',
		       id = ent['id'],
		       source = ent['path'],
		       fit = 'square',
		       target_width = 320,
		       target_height = 320,
		       format = 'png',
		       ENTITY=ent)



##	filmstrip_montage(None, 230, 180,
##	                  [qshot.storage('xxx')+'/thumbnails/odd/Version/40252/q001.0_s001.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40250/q001.0_s002.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40248/q001.0_s003.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40247/q001.0_s004.0_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40251/q001.0_s001.5_thumbnail_320.jpg',
##	                   qshot.storage('xxx')+'/thumbnails/odd/Version/40249/q001.0_s002.5_thumbnail_320.jpg'],
##	                   qshot.storage('xxx')+'/thumbnails/odd/Sequence/2650/q001.0_filmstrip_320.jpg')


def __convert():
	pass

# Sep 15, 2015 - fff94af2b6775be8e8fd7f81ca4a7338e3d0c9cd

def convert_thumbnail(source, target,):
	# Was trying desperately to get filmstrip/montage aspet ratio to match thumbnail/qshot 16:9 aspect.
	# Still doesnt work
	if 1:
		if 1:
			w2, h2 = w*2, h*2
			if h < w:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
				              ' -clone 0 -resize {w}x {rotate} '
				              ' -delete 0 -gravity center -compose over -composite ')\
				    .format(**locals())
			else:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
				              ' -clone 0 -resize x{h} {rotate} '
				              ' -delete 0 -gravity center -compose over -composite ')\
				    .format(**locals())

			#if rotate:
			#	flagstring += ' -rotate %i' % rotate
			imagemagick_convert(source, target, define = 'jpeg:size=720x720',
			                    flagstring = flagstring, overwrite = True, prnt=False)
			return target
##
##		elif fit in ('height', 'none','',None,'longest'):
##			# resize directly, fit longest within width/height
##			if source_width > source_height:
##				scale_factor = float(target_width) / float(source_width)
##				args['h'] = int(target_height * scale_factor)
##			else:
##				scale_factor = float(target_height) / float(source_height)
##				args['w'] = int(target_height / scale_factor)
##
##			#prinxt 'source:  %ix%i - target: %ix%i - %s' % (source_width,source_height, args['w'],args['h'], scale_factor)
##			flagstring = ' -thumbnail {w}x{h} '.format(**args)
##			#prinxt flagstring
####			else:
####				flagstring = ' -thumbnail {w}x{h} -extent {w}x{h} '.format(**args)
##
##			imagemagick_convert(source, target, prnt=True,
##		                  flagstring = flagstring, overwrite = True, errors=errors)
##			#define = 'jpeg:size=720x720',

# More desperation
# Sep 15, 2015 - fff94af2b6775be8e8fd7f81ca4a7338e3d0c9cd
"""
The remains of an old struggle:
		else: # square asset
			if source_width==source_height:
				size = '{width}x{height}'
				extent = '{width}x{height}'
			elif source_width < source_height:
				size = '{width}x'
				extent = '{width}^x{height}'
			else:
				size = 'x{height}'
				extent = '{width}^x{height}'
			size = size.format(width=target_width, height=target_height)
			extent = extent.format(width=target_width, height=target_height)

			FLAGSTRING ='''
-thumbnail {size} -gravity center -background transparent -extent {extent} '''[1:]
			FLAGSTRING ='''
-thumbnail {size} -gravity center -background transparent'''[1:]
			FLAGSTRING ='''
-resize 320x -gravity center'''[1:]
			FLAGSTRING = FLAGSTRING.format(**locals())

			imagemagick_convert(source, target,
		                  #define = 'jpeg:size=640x480',
		                  flagstring = FLAGSTRING,
		                  #thumbnail = '300x', -extent {extent}
		                  #gravity = 'center',
		                  #extent = '150^x180',
		                  overwrite = True,
			              mogrify=False)
		return target
##	except Exception as err:
##		prinxt err
##		# dont do gui stuff here, silly. move to caller
##		QtGui.QMessageBox.information(widget, 'Error',
##		                              ('Could not convert image.\n'
##		                               'Try saving it as png from Photoshop first.'),
##		                              QtGui.QMessageBox.Ok)
		return False
"""
