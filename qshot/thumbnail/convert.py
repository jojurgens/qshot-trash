from qshot.lib.qpath import Path
import qshot.lib.image as image
from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

def convert_imagemagick_thumbnail_25(source, target,
                                     fit='16:9',
                                     source_width=0,
                                     source_height=0,
                                     target_width=0,
                                     target_height=0,
                                     fill=None,
                                     crop=False,
                                     rotate=0,
                                     errors='strict'):
	LOG('%s, %s, %s' % (source, target, fit))
	print ("convert_image_25('{source}', '{target}', '{fit}', {source_width}, "
	       "{source_height}, {target_width}, {target_height}, fill={fill}, "
	       "crop={crop}, rotate={rotate})").format(**locals())

	if Path(target).exists():
		Path(target).remove()
	#Path(target).parent.mkdir()

	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320

	args = {
	    'w': target_width,
	    'h': target_height
	}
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

					image.convert(source, target, define = 'jpeg:size=720x720', prnt=True,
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
			image.convert(source, target, define = 'jpeg:size=720x720',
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
##			image.convert(source, target, prnt=True,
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

			image.convert(source, target,
			              #define = 'jpeg:size=640x480',
			              flagstring = FLAGSTRING,
			              #thumbnail = '320x', -extent {extent}
			              #gravity = 'center',
			              #extent = '150^x180',
			              overwrite = True,
			              mogrify=False)
			return target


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
"""