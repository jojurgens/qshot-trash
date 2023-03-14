from __future__ import print_function, absolute_import
from __future__ import division
__all__ = ['convert_thumbnail', 'imagemagick_convert', 'ImageMagickError']

import sys, time
import subprocess
import qshot
from qshot import Path
import qshot.thumbnail

from qshot.thumbnail.config_thumbnail import IMAGEMAGICK

from qshot import loggers
LOG = loggers.getLogger(__name__)

class ImageMagickError(Exception):
	pass

def convert_thumbnail(source, target,
                      fit='16:9',
                      source_width=0,
                      source_height=0,
                      target_width=0,
                      target_height=0,
                      fill=None,
                      crop=False,
                      rotate=0,
                      print_=True,
                      error_handling=qshot.thumbnail.ERROR_HANDLING,
					  thumbnail_callback = None):
	#LOG.debug('convert_thumbnail: %s, %s, %s' % (source, target, fit))
	msg = ("convert_thumbnail('{source}', '{target}', '{fit}', {source_width}, "
	       "{source_height}, {target_width}, {target_height}, fill={fill}, "
	       "crop={crop}, rotate={rotate}) # 3ui3j3").format(**locals())
	LOG.debug(msg)
	if print_:
		qshot.PRINT(msg, what='create_thumbnails_detailed')

	if Path(target).exists():
		Path(target).remove()

	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320

	w, h = target_width, target_height
	if rotate:
		rotate = '-rotate %i' % rotate
	else:
		rotate = ''
	if 1:
		flagstring = ''
		#fit = fit or 'width'
		crop = ''
		if fit == '16:9':# or fit == 'width':
			if fit == '16:9':
				w, h = target_width, int(target_width // 1.777777)
			else:
				if source_width > source_height:
					flagstring = (' -thumbnail 320x -gravity center '
					              '-crop 320x320+0+0 {rotate} ').format(**locals())

					LOG.nag('Call imagemagick_convert (1)')
					imagemagick_convert(source, target,
					                    define = 'jpeg:size=720x720',
					                    print_ = print_,
					                    flagstring = flagstring,
					                    overwrite = True,
					                    errors = errors,
										thumbnail_callback=thumbnail_callback)
					return target
				else:
					w, h = target_width, target_height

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

			LOG.nag('Call imagemagick_convert (2)')
			success = imagemagick_convert(source, target,
			                    define = 'jpeg:size=720x720',
			                    flagstring = flagstring,
			                    overwrite = True,
								thumbnail_callback = thumbnail_callback,
			                    print_=False)
			return target

		else:
			target = target.replace('.jpg','.png')

			if source_width==source_height:
				if fit=='square':
					size = '%ix%i' % (target_width, target_height)
					extent = '%ix%i' % (target_width, target_height)
				else:
					# fix this, it aint always 320
					size = '320x320'
					extent = '320x320'

			elif source_width > source_height:
				if fill or fit=='height':
					size = 'x320'
					extent = '320x320^'
				else:
					size = '320x'
					extent = '320^x320'

			else:
				if fill or fit=='width':
					size = '320x'
					extent = '320^x320'
				else:
					size = 'x320'
					extent = '320^x320'

			FLAGSTRING = ('-thumbnail {size} '
			              '-gravity center '
			              '-background transparent '
			              '-extent {extent}')\
			    .format(size=size, extent=extent)

			LOG.nag('Call imagemagick_convert (3)')
			imagemagick_convert(source, target,
			                    #define = 'jpeg:size=640x480',
			                    flagstring = FLAGSTRING,
			                    #thumbnail = '320x', -extent {extent}
			                    #gravity = 'center',
			                    #extent = '150^x180',
			                    overwrite = True,
			                    mogrify=False,
			                    error_handling=error_handling)
			return target


def imagemagick_convert(source, dest, define='', resize=None, flagstring='',
                        print_=True, overwrite=False, overwrite_older=True,
                        error_handling=qshot.thumbnail.ERROR_HANDLING, mogrify=False,
                        all_layers=False, thumbnail_callback=None, **flags):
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
	if not Path(IMAGEMAGICK).exists():
		raise OSError('Canot find %s' % IMAGEMAGICK)
	# todo: How to handle overwrite/existing file_
	tm = time.time()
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
		qshot.thumbnail._ERRORS['thumbnail source missing'].append(locals())
		if error_handling=='strict':
			raise err
		else:
			if error_handling=='warn':
				print(err.message)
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

	exe = 'convert'
	psd_layer = ''
	if not all_layers:
		psd_layer = ('','[0]')[source.lower().endswith('psd')]

	if mogrify:
		exe = 'mogrify'
	imagemagick = '%s/%s' % (IMAGEMAGICK, exe)
	cmd = imagemagick + u' {define} "{source}"{psd_layer} {flagString} "{dest}"'.format(**locals())

	msg = ('convert %s > %s\n    %s' % (source, dest, cmd))
	LOG.debug(msg)
	if print_:
		print('convert %s > %s\n    %s' % (source, dest, cmd))

	process = subprocess.Popen(cmd.strip(), shell=True,
	                           stdin = subprocess.PIPE,
	                           stdout = subprocess.PIPE,
	                           stderr = subprocess.PIPE,
	                           creationflags = 0x08000000)
	stdout, stderr = process.communicate()

	if not stderr and not Path(dest).exists():
		stderr = "Output file doesn't exist"
	if not stderr and Path(dest).size_kb()==0:
		stderr = 'Output file too small'

	if stderr:
		qshot.thumbnail._ERRORS['ImageMagickError'].append([stderr, locals()])
		if error_handling=='report':
			try:
				raise ImageMagickError(stderr)
			except:
				qshot.report_exception()
		elif error_handling=='strict':
			raise ImageMagickError(stderr)
		LOG.error(stderr)
		print(cmd)
		print(stderr)
		if thumbnail_callback:
			thumbnail_callback('error', hello='oeido930892',
							   stdout=stdout, stderr=stderr, command=cmd)
	else:
		LOG.info('Created thumbnail {} in {:.2f} seconds'
				 .format(dest.name, time.time()-tm))
		thumbnail_callback('success', hello='320292',
						   stdout=stdout, stderr=stderr, command=cmd)

	return dest