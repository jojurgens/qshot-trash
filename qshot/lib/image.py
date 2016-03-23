#!/usr/bin/python
# -*- coding: utf-8-*-

import os, subprocess
import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL')#, check_exists=True, errors='ignore')
if not os.path.exists(IMAGEMAGICK):
	IMAGEMAGICK = env.getenv('IMAGEMAGICK')
IMAGEMAGICK = IMAGEMAGICK+'/'

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import os, time
from qshot import Path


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
##def exr2png(source, dest, scale=None):
##	'''Converts an exr file to png, using djv.'''
##	# We don't use ImageMagick for this, as it doesnt support exr on Windows.
##	"""import os
##	from qpath import Path
##	from qlib.process import process2
##	source = Path(r'P:\supersma\footage\q008.0_vinterVignet_2011\q008.0_s004.0_outro\output_render\v005\q008.0_s004.0_light-beauty.0156.exr')
##	dest = source.replace('.exr', '.png').append_date(now=True)
##	djv_convert = r'S:\pipeline\programfiles\video\djv-0.8.3-pre2_winxp-x86\bin\djv_convert.exe'
##	cmd = (r'"%s" ' % source +\
##		   r'"%s" ' % dest +\
##		   '-pixel RGB U8')# -scale 0.5 -load openexr gamma 0.45 -save openexr compression rle
##	print djv_convert + ' ' + cmd
##	print process2(djv_convert + ' ' + cmd)"""
##
##def exr2jpg():
##	pass
"""

OSError: identify.exe: Ignoring incorrect cHRM white(.31269,.32899) r(.63999,.33)g(.21,.71)b(.14999,.05999) when sRGB is also present `S:/pipeline/qshot_storage/thumbnails/Assetfile/4615/thumbnail_320 ... (truncated)
"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_conform.png"
"""
u'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/identify.exe "S:/pipeline/qshot_storage/thumbnails/Assetfile/4617/thumbnail_320.png"'

def identify(img, errors='strict'):
	'''http://www.imagemagick.org/script/identify.php'''
	cmd = u'%sidentify.exe "%s"' % (IMAGEMAGICK, img)
	tm = time.time()
	process = subprocess.Popen(cmd, shell=False,
	                           stdin = subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.PIPE,
	                           creationflags=0x08000000)
	result = process.communicate()#[0]
	print 'identify:', round(time.time()-tm, 3), cmd
	if result[1]:
		if errors=='strict':
			raise OSError(result[1])
		if errors=='return':
			return result[1]
		elif errors=='warn':
			print result[1]
		return {}

	result = result[0].replace(img+' ', '').split(' ')
	width, height = map(int, result[1].split('x'))
	aspect = float(width) / float(height)
	aspect_str = '%s.%s' % (str(aspect).split('.')[0],
	                          str(aspect).split('.')[1][:3])
	data = {
	    'format':     result[0].lower(),
	    'dimensions': result[1],
	    'width':      width,
	    'height':     height,
	    'aspect':     aspect,
	    'aspect_str': aspect_str,
	    'depth':      result[3],
	    'filesize':   result[5]
	}
	return data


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



def convert(source, dest, define='', resize=None, flagstring='',  prnt=True, overwrite=False,
            overwrite_older=True, errors='strict', mogrify=False, all_layers=False, **flags):
	'''
	ImageMagick front end

	* **resize** \n
	  Resize image. Pass width and height or just one value.  If just one value
	  is passed, the image's longest side is fitted to given value.

	* **all_layers**\n
	  Photoshop only - convert *all* layers rather than just the first flattened one.

	Note that resizing with ImageMagick is significantly faster than using PIL,
	at least on Linux.

	'''
	# todo: How to handle overwrite/existing file_
	source = Path(source)
	dest = Path(dest)
	flagString = flagstring + ' ' + ' '.join([('-%s %s ' % (k,v)) for k, v in flags.items()])

	if define:
		define = ' -define '+define

	if resize:
		if isinstance(resize, int):
			flagString += '-resize %sx%s ' % (resize, resize)
		elif isinstance(resize, (list, tuple)):
			flagString += '-resize %sx%s ' % (resize[0], resize[1])
		else:
			flagString += '-resize %s ' % resize

	if not source.exists():
		err = OSError('Source file does not exist: '+source)
		if errors=='strict':
			raise err
		else:
			if errors=='warn':
				print err
			return err

	if dest.exists():
		if overwrite:
			dest.remove() # imagemagick overwrites, oh maybe not
		elif not overwrite and not overwrite_older:
			return None
		elif overwrite_older and not dest.older(source):
			return None

	#tm = time.time()
	dest.parent.mkdir()

##	# getting random crashes on windows when converting with subprocess,
##	# so use os.startfile(bat) for the time being

##	prinxt cmd
##	bat = Path().tempfile(prefix='qshot_thumbnails_', suffix='.bat').write(cmd)
##	go = os.startfile(bat)
##
####	if go == 1:
####		stdout, stderr = '', 'Unknown error'
####	else:
####		stdout, stderr = '', ''
####	#process2(IMAGEMAGICK+'convert  %s %s %s' % (source, flagString, dest))

	exe = 'convert'
	psd_layer = ''
	if not all_layers:
		psd_layer = ('','[0]')[source.lower().endswith('psd')]

	if mogrify:
		exe = 'mogrify'
	cmd = IMAGEMAGICK+exe+ u' {define} "{source}"{psd_layer} {flagString} "{dest}"'.format(**locals())
	import subprocess
	process = subprocess.Popen(cmd.strip(), shell=True,
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
	                           creationflags=0x08000000)
	stdout, stderr = process.communicate()

	if prnt:
		print stdout
	if stderr:
		print stderr
		if errors=='strict':
			raise RuntimeError(stderr.strip())
		else:
			return RuntimeError(stderr.strip())

	if prnt:
		print ('convert %s %s %s' % (source, flagString, dest))

	return dest

##http://www.imagemagick.org/discourse-server/viewtopic.php?f=22&t=18514
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.png', prnt=False)
##	prinxt 'png',sec2str(time.time()-tm)
##pngtot = time.time()-TM
##
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.jpg', prnt=False)
##	prinxt 'jpg',sec2str(time.time()-tm)
##jpgtot = time.time()-TM
##
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.tif', c='lzw', prnt=False)
##	prinxt 'tif',sec2str(time.time()-tm)
##tiftot = time.time()-TM
##
##prinxt 'png', pngtot
##prinxt 'jpg', jpgtot
##prinxt 'tif', tiftot
##
####TM = time.time()
####for f in sourcedir.listdir('*.png'):
####	tm = time.time()
####	convert(f, destdir/f.stem+'.tga', prnt=False)
####	prinxt 'tga',sec2str(time.time()-tm)
####prinxt 'png', pngtot
####prinxt 'tga',time.time()-TM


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

if __name__=='__main__':
	print identify(r"C:\Users\Public\Documents\Unity Projects\3-5_AngryBots\Assets\Scenes\Escape\LightmapFar-0.exr")

