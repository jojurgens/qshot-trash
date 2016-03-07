__all__ = ['convert_thumbnail', 'imagemagick_convert']
import sys
from qshot.lib.qpath import Path
from qshot.thumbnail.config_thumbnail import IMAGEMAGICK
from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

ERROR_HANDLING = 'report'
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
                      error_handling=ERROR_HANDLING):
	LOG('convert_thumbnail: %s, %s, %s' % (source, target, fit))
	print ("convert_image_25('{source}', '{target}', '{fit}', {source_width}, "
	       "{source_height}, {target_width}, {target_height}, fill={fill}, "
	       "crop={crop}, rotate={rotate})").format(**locals())

	if Path(target).exists():
		Path(target).remove()

	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320

##	args = {
##	    'w': target_width,
##	    'h': target_height
##	}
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
				w, h = target_width, int(target_width/1.777777)
			else:
				if source_width > source_height:
					flagstring = (' -thumbnail 320x -gravity center '
					              '-crop 320x320+0+0 {rotate} ').format(**locals())

					imagemagick_convert(source, target, define = 'jpeg:size=720x720', prnt=True,
					              flagstring = flagstring, overwrite = True, errors=errors)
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
                        prnt=True, overwrite=False, overwrite_older=True,
                        error_handling=ERROR_HANDLING, mogrify=False,
                        all_layers=False, **flags):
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
	imagemagick = '%s/%s' % (IMAGEMAGICK, exe)
	cmd = imagemagick + u' {define} "{source}"{psd_layer} {flagString} "{dest}"'.format(**locals())
	if prnt:
		print ('convert %s > %s\n    %s' % (source, flagString, dest, cmd))

	import subprocess
	process = subprocess.Popen(cmd.strip(), shell=True,
	                           stdin = subprocess.PIPE,
	                           stdout = subprocess.PIPE,
	                           stderr = subprocess.PIPE,
	                           creationflags = 0x08000000)
	stdout, stderr = process.communicate()

	if not stderr and not Path(dest).exists():
		stderr = 'Output file doesnt exist'
	if not stderr and Path(dest).size_kb() < 1:
		stderr = 'Output file too small'

	if stderr:
		if error_handling=='report':
			import qshot
			rollbar = qshot.get_rollbar()
			try:
				raise ImageMagickError(stderr)
			except:
				rollbar.report_exc_info(sys.exc_info())
		elif error_handling=='strict':
			raise ImageMagickError(stderr)
		else:
			print stderr

	return dest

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