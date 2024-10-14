#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import, division
from qshot.qsix import map2

import time, subprocess, math
from qshot import Path, Path as Qpath
from qshot import loggers
from qshot.qsix import map2
LOG = loggers.getLogger(__name__)


import _qshot_bootstrap
IMAGEMAGICK = _qshot_bootstrap.locate_imagemagick() + '/'

OIOTOOL = r'S:\pipeline\programfiles\openImageIO\lib64\oiiotool.exe'

try:
	from PIL import Image as _Image
	_pil = True
except:
	_pil = False

class ImageInfo(object):
	_timing = {
		'pil':      {'count': 0, 'average': 0, 'times': []},
		'immagick': {'count': 0, 'average': 0, 'times': []},
		'oiiotool': {'count': 0, 'average': 0, 'times': []},
	}
	def _timeit(what):
		def decorator(func):
			def wrapper(slf):
				tm = time.time()
				info = func(slf)
				tm = time.time()-tm

				tmdata = slf._timing[what]
				tmdata['count'] += 1
				tmdata['times'].append(tm)
				tmdata['average'] = sum(tmdata['times']) / tmdata['count']

				return info
			return wrapper
		return decorator

	def __init__(self, path):
		self.path = Qpath(path)
		self.width = self.height = self.deep = self.data = None
		if self.path.ext2=='exr':
			self.oiiotool()
		else:
			if _pil:
				self.pil()
			else:
				self.immagick()

	def __repr__(self):
		return '<%s %s %ix%i>' % (self.__class__.__name__,
								  self.path, self.width, self.height)

	@_timeit('oiiotool')
	def oiiotool(self):
		info = exr_info(self.path)
		self.width, self.height = info.pop('width'), info.pop('height')
		self.deep = info.pop('deep')
		self.data = info
		return self

	@_timeit('pil')
	def pil(self):
		im = _Image.open(self.path)
		self.width, self.height = im._size
		return self

	@_timeit('immagick')
	def immagick(self):
		info = identify(self.path)
		self.width, self.height = info.pop('width'), info.pop('height')
		self.data = {}
		return self


def exr_info(path):
	cmd = '%s --info "%s"' % (OIOTOOL, path)
	process = subprocess.Popen(cmd, shell=False,
	                           stdin = subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.PIPE,
	                           creationflags=0x08000000)
	stdout, stderr = process.communicate()
	if not stdout:
		if 'OpenImageIO could not open' in stderr:
			raise IOError(stderr)
		else:
			raise Exception(stderr)

	# 930 x  390, 6 channel, deep float/float/float/half/float/float openexr
	# 930 x  390, 3 channel, uint8 jpeg

	text = stdout.split(' : ')[1].strip().replace('  ', ' ')
	data = {
		'width':    int(text.split(' ')[0]),                 # 123 x 456
		'height':   int(text.split(' ')[2].split(',')[0]),   # 123 x 456
		'channels': int(text.split(',')[1].strip().split(' ')[0]), # 6 channel, 3 channel
		'format':   text.split(',')[-1].strip(),
		'deep':     ' deep ' in text
	}
	return data

##if __name__=='__main__':
##	oiiotool(r"N:\heltsuper\FeaTurE\OutPuT\render\q012.0\shots\q012.0_s013.0\main-v008\q012.0_s013.0-main-v008.beauty.13001.exr")
##	oiiotool(r"N:\heltsuper\FeaTurE\OutPuT\render\q012.0\shots\q012.0_s013.0\main-v008\q012.0_s013.0-main-v008.13001.exr")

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
			print(result[1])
		return {}

	result = result[0].replace(img+' ', '').split(' ')
	width, height = map2(int, result[1].split('x'))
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
	# FIXME: Converts everything when source is an animated gif.
	# Should just convert one flattened frame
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
				print(err)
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
		print('='*100)
		size = (320, 320)
		tm = time.time()

##		#enhancer = ImageEnhance.Sharpness(im)
##		#img2 = enhancer.enhance(1.7)
##		im.save(dest)
		# https://github.com/charlesthk/python-resize-image/blob/master/resizeimage/resizeimage.py
		image = _Image.open(source)
		img_format = 'png'
		img = image.copy()
		img.thumbnail((size[0], size[1]), _Image.LANCZOS)
		background = _Image.new('RGBA', (size[0], size[1]), (255, 255, 255, 0))
		img_position = (
			int(math.ceil((size[0] - img.size[0]) / 2)),
			int(math.ceil((size[1] - img.size[1]) / 2))
		)
		background.paste(img, img_position)#, mask=img)
		background.format = img_format
		background.save(dest)
		print('PIL {0:.3f}'.format(time.time()-tm))
		print('='*100)
	else:
		tm = time.time()
		sourcefile, unicode_hack = _ugly_unicode_path_hack(source)
		cmd = IMAGEMAGICK+exe+ u' {define} "{sourcefile}"{psd_layer} {flagString} "{dest}"'.format(**locals())
		LOG.info(cmd)
		import subprocess
		process = subprocess.Popen(cmd.strip(), shell=True,
			                       stdin=subprocess.PIPE,
			                       stdout=subprocess.PIPE,
			                       stderr=subprocess.STDOUT,
			                       creationflags=0x08000000)
		stdout, stderr = process.communicate()
		stdout = str(stdout) if stdout else ''
		stderr = str(stderr) if stdout else ''

		if stdout:
			LOG.debug(stdout)
		if stderr:
			LOG.warn(stderr)
		LOG.debug('Converted image in {0:.3f} sec'.format(time.time()-tm))

		if prnt:
			print(stdout)
		if 'invalid argument' in stdout:
			LOG.warn('ImageMagick: '+stdout)
		elif stdout:
			LOG.info('ImageMagick: '+stdout)
		if stderr:
			print(stderr)
			if errors=='strict':
				raise RuntimeError(stderr.strip())
			else:
				return RuntimeError(stderr.strip())
	if unicode_hack:
		sourcefile.remove()

	if prnt:
		print('convert %s %s %s' % (source, flagString, dest))
	return dest

def _ugly_unicode_path_hack(pth):
	"""
	Subprocess barfs on none-ascii characters in file name. Life is too short
	to deal with this, so just make a copy of the sucker with a legit filename
	when that is the case.
	"""
	try:
		str(pth)
		return pth, False
	except:
		pass
	pth = Path(pth)
	import tempfile
	temp = tempfile.gettempdir() + '/qshot_thumbnail_temp' + pth.ext
	copied = pth.copy(temp)
	return copied, True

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
	img.thumbnail((size[0], size[1]), _Image.LANCZOS)
	background = _Image.new('RGBA', (size[0], size[1]), (255, 255, 255, 0))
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
	img.thumbnail((width, new_height), _Image.LANCZOS)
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
	img.thumbnail((new_width, height), _Image.LANCZOS)
	img.format = img_format
	return img

# Some old functions - not supported at this time, can be found in
# c:\qvisten_pipeline\qshot-dev\qshot\thumbnail\_deprecated\deprecated-2018.py

if __name__=='__main__':
	info = ImageInfo(r'N:\fullgass\feature\output\preview\q201.0\q201.0_s001.0\main\v003\q201.0_s001.0-preview-main-v003-ACEScg-Beauty.01001.jpg')
