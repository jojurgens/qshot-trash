#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import division
import os, time, subprocess, math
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
import qshot.thumbnail.config_thumbnail as thumb_config
import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(_loggers.getLogName(__file__))

if thumb_config:
	try:
		from  PIL import Image, ImageEnhance
	except:
		pass # still debugging this, so doesnt matter

def identify(img, errors='strict'):
	'''http://www.imagemagick.org/script/identify.php'''
	cmd = u'%sidentify.exe "%s"' % (IMAGEMAGICK, img)
	LOG.nag(cmd)
	tm = time.time()
	LOG.debug(cmd)

	process = subprocess.Popen(cmd, shell=False,
	                           stdin = subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.PIPE,
	                           creationflags=0x08000000)
	result = process.communicate()#[0]
	LOG.debug('Ran identify in {:02f} sec'.format(time.time()-tm, 3))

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
	LOG.nag('Identified {0:.2f} sec'.format(time.time()-tm))
	return data


def convert(source, dest, define='', resize=None, flagstring='',  prnt=False,
            overwrite=False, overwrite_older=True, errors='strict', mogrify=False,
            all_layers=False, pil=False, pil_square=False, pil_force_fit=None, **flags):
	'''
	ImageMagick front end

	* **resize** \n
	  Resize image. Pass width and height or just one value.  If just one value
	  is passed, the image's longest side is fitted to given value.

	* **all_layers**\n
	  Photoshop only - convert *all* layers rather than just the first flattened one.
	'''
	# TODO: How to handle overwrite/existing file?
	# FIXME: Converts everything when source is an animated gif. Should just convert one flattened frame
	# FIXME: This overlaps with qshot.thumbnail.convert.imagemagick_convert()
	source = Path(source)
	dest = Path(dest)
	flagString = flagstring + ' ' + ' '.join([('-%s %s ' % (k,v)) for k, v in flags.items()])

	if define:
		LOG.debug('-define '+define)
		define = ' -define '+define
	if resize:
		if isinstance(resize, int):
			flagString += '-resize %sx%s ' % (resize, resize)
			LOG.debug('-resize %sx%s ' % (resize, resize))
		elif isinstance(resize, (list, tuple)):
			flagString += '-resize %sx%s ' % (resize[0], resize[1])
			LOG.debug('-resize %sx%s ' % (resize[0], resize[1]))
		else:
			flagString += '-resize %s ' % resize
			LOG.debug('-resize %s ' % resize)

	if not source.exists():
		LOG.warn('Source file does not exist: '+source)
		err = OSError('Source file does not exist: '+source)
		if errors=='strict':
			raise err
		else:
			if errors=='warn':
				print err
			return err

	if dest.exists():
		if overwrite:
			LOG.debug('Remove existing file')
			dest.remove() # imagemagick overwrites, oh maybe not
		elif not overwrite and not overwrite_older:
			LOG.debug('Target file exists - abort')
			return None
		elif overwrite_older and not dest.older(source):
			LOG.debug('Target file exists - abort')
			return None

	if not dest.parent.exists():
		LOG.nag("Create parent folder")
		dest.parent.mkdir()

	exe = 'convert'
	psd_layer = ''
	if not all_layers:
		psd_layer = ('','[0]')[source.lower().endswith('psd')]

	if mogrify:
		exe = 'mogrify'

	if pil:
		print '='*100
		size = (320, 320)
		tm = time.time()

##		#enhancer = ImageEnhance.Sharpness(im)
##		#img2 = enhancer.enhance(1.7)
##		im.save(dest)
		# https://github.com/charlesthk/python-resize-image/blob/master/resizeimage/resizeimage.py
		image = Image.open(source)
		img_format = 'png'
		img = image.copy()
		img.thumbnail((size[0], size[1]), Image.LANCZOS)
		background = Image.new('RGBA', (size[0], size[1]), (255, 255, 255, 0))
		img_position = (
			int(math.ceil((size[0] - img.size[0]) / 2)),
			int(math.ceil((size[1] - img.size[1]) / 2))
		)
		background.paste(img, img_position)#, mask=img)
		background.format = img_format
		background.save(dest)
		print 'PIL {0:.3f}'.format(time.time()-tm)
		print '='*100
	else:
		tm = time.time()
		cmd = IMAGEMAGICK+exe+ u' {define} "{source}"{psd_layer} {flagString} "{dest}"'.format(**locals())
		LOG.info(cmd)
		import subprocess
		process = subprocess.Popen(cmd.strip(), shell=True,
			                       stdin=subprocess.PIPE,
			                       stdout=subprocess.PIPE,
			                       stderr=subprocess.STDOUT,
			                       creationflags=0x08000000)
		stdout, stderr = process.communicate()
		if stdout:
			LOG.debug(stdout)
		if stderr:
			LOG.warn(stderr)
		LOG.debug('Converted image in {0:.3f} sec'.format(time.time()-tm))

		if prnt:
			print stdout
		if 'invalid argument' in stdout:
			LOG.warn('ImageMagick: '+stdout)
		elif stdout:
			LOG.info('ImageMagick: '+stdout)
		if stderr:
			print stderr
			if errors=='strict':
				raise RuntimeError(stderr.strip())
			else:
				return RuntimeError(stderr.strip())

	if prnt:
		print ('convert %s %s %s' % (source, flagString, dest))
	return dest

# -----------------------------------------------------------------------------
# https://github.com/charlesthk/python-resize-image/blob/master/resizeimage/resizeimage.py

def resize_contain(image, size):
	"""
	Resize image according to size.
	image:      a Pillow image instance
	size:       a list of two integers [width, height]
	"""
	img_format = image.format
	img = image.copy()
	img.thumbnail((size[0], size[1]), Image.LANCZOS)
	background = Image.new('RGBA', (size[0], size[1]), (255, 255, 255, 0))
	img_position = (
        int(math.ceil((size[0] - img.size[0]) / 2)),
        int(math.ceil((size[1] - img.size[1]) / 2))
    )
	try:
		background.paste(img, img_position, mask=img)
	except ValueError:
		background.paste(img, img_position)

	background.format = img_format
	return background

def resize_width(image, size):
	"""
	Resize image according to size.
	image:      a Pillow image instance
	size:       an integer or a list or tuple of two integers [width, height]
	"""
	try:
		width = size[0]
	except:
		width = size
	img_format = image.format
	img = image.copy()
	img_size = img.size
	new_height = int(math.ceil((width / img_size[0]) * img_size[1]))
	img.thumbnail((width, new_height), Image.LANCZOS)
	img.format = img_format
	return img


def resize_height(image, size):
	"""
	Resize image according to size.
	image:      a Pillow image instance
	size:       an integer or a list or tuple of two integers [width, height]
	"""
	try:
		height = size[1]
	except:
		height = size
	img_format = image.format
	img = image.copy()
	img_size = img.size
	new_width = int(math.ceil((height / img_size[1]) * img_size[0]))
	img.thumbnail((new_width, height), Image.LANCZOS)
	img.format = img_format
	return img

# Some old functions - not supported at this time, can be found in
# c:\qvisten_pipeline\qshot-dev\qshot\thumbnail\_deprecated\deprecated-2018.py
## def immagick_convert(func):
##	'''Decorator for converting images to temporary png file.

##def pil_resize(source, dest, width, load=False):
##	'''Resize an image to given width and a height proportional to the new width.'''

##def batch_convert(sourcedir, destdir, resize=None, prnt=2, **kwargs):
