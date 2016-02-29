import datetime
import datetime as dt
import qshot
from qshot import Path
from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

def convert_thumbnail(self, source, target,
                      fit='16:9',
                      source_width=0,
                      source_height=0,
                      target_width=0,
                      target_height=0,
                      fill=None,
                      crop=False,
                      rotate=0,
                      errors='strict',
                      caller = ''):
	raise qshot.FUCK_THIS_SHIT('qshot.thumbnail.convert.convert_imagemagick_thumbnail_25')
	print 'Deprecated function: thumbnail_scratch.convert_thumbnail()'
	LOG('%s, %s, %s' % (source, target, fit))
	print 'convert_thumbnail(**%s)' % locals()

	if Path(target).exists():
		Path(target).remove()
	#Path(target).parent.mkdir()

	import qshot.lib.image as image
	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320\

	args = {
	    'w': target_width,
	    'h': target_height
	}
	w, h = target_width, target_height
	if 1:
		flagstring = ''
		crop = ''
		if fit == '16:9':# or fit == 'width':
			if fit == '16:9':
				w, h = target_width, int(target_width/1.777777)
			else:
				if source_width > source_height:
					flagstring = (' -thumbnail 320x -gravity center '
					              '-crop 320x320+0+0 ').format(**locals())

					image.convert(source, target, define = 'jpeg:size=720x720', prnt=True,
					              flagstring = flagstring, overwrite = True, errors=errors)
					return target
				else:
					w, h = target_width, target_height

			w2, h2 = w*2, h*2
			if h < w:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
				              ' -clone 0 -resize {w}x '
				              ' -delete 0 -gravity center -compose over -composite ')\
				    .format(**locals())
			else:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
				              ' -clone 0 -resize x{h} '
				              ' -delete 0 -gravity center -compose over -composite ')\
				    .format(**locals())

			if rotate:
				flagstring += ' -rotate 180'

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
			              '-extent {extent}').format(**locals())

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
"""



def clear_filmstrip(SELF, entities):
	entity_type = list(set([e['entity_type'] for e in entities]))
	if len(entity_type) != 1:
		raise Exception(str(entity_type))
	ids = [e['id'] for e in entities]

	import qshot.sql.model as m
	import datetime
	from qshot import Path
	table = m.TABLES[entity_type[0]]
	records = table.find(table.id.in_(ids))
	for rec in records:
		thumbnail = eval(rec._thumbnail)
		for k in thumbnail.keys():
			if k.startswith('filmstrip'):
				del(thumbnail[k])
		rec._thumbnail = str(thumbnail)
	table.commit()
	SELF.GRID.reload(caller='clear_thumbnails')