# -*- coding: utf-8-*-
__all__ = ['create']

import os,sys,time

import qshot
import qshot.sql.model as m
from qshot import Path, PRINT
import qshot.lib.image as image
import qshot._shameful_hacks as shame
import qshot.thumbnail.config_thumbnail as thumb_config
import qshot.api as api
import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL', env.getenv('IMAGEMAGICK', True), True, 'warn')

import qshot.loggers2 as _loggers
_LOG = _loggers.getLogger(_loggers.getLogName(__file__))
_LOG = _loggers.debug

def temp_create_thumbnail(entity_type, projectname, code, source, **kwargs):
	_LOG.RAISE('temp_create_thumbnail')
	assert entity_type in ('Shot','Version','Take','Asset','Version','Apifile')
	import qshot.sql.helpers as sqh
	querystr = ("SELECT id FROM %s WHERE code='%s' AND projectname='%s'"\
                 % (entity_type, code, projectname))
	PRINT(querystr)
	result = sqh.execute(querystr)
	if not result:
		raise qshot.FindOneError('Found no matching entities')
	if len(result) > 1:
		raise qshot.FindOneError('Found more han one matching entity')
	return create(None, projectname, entity_type, result[0]['id'], source, **kwargs)

class _TimerPlaceHolder(object):
	log = lambda x: x
	reset = lambda: 1

def create(entity=None, projectname='', entity_type='', entity_id=None,
           source='',  target = '',
           fit='', rotate = 0,
           source_width=None, source_height=None,
           target_width=320, target_height=320,
           format='',
           callback = None, error_callback=None,
           thumbnail_data=None,
           save_to_database=True,
           caller = '',
           TIMER = None):

	_LOG.info('%s, %s, %s' % (entity_type, entity_id, source))
	"""
	TODO: Support context in some way as well AND just deprecate entity_type/entity_id - figure out entity from context, entity or hash dict
	TODO: ``fill`` not passed to here
	TODO: ``square`` only makes thumbnail square, but doesnt fill
	TODO: Fix ÆØÅ issues
	"""
	loc = locals()
	sizes = dict((k, loc[k]) for k in
	             ('source_width', 'source_height', 'target_width', 'target_height'))
	del source_width, source_height, target_width, target_height

	if not TIMER:
		TIMER = _TimerPlaceHolder()

	if not entity_type:
		if isinstance(entity, m.Base):
			entity_type = entity.__tablename__
		else:
			entity_type = entity['entity_type']

	if save_to_database:
		if entity:
			entity = api.resolve_one(entity_type, entity)
		else:
			entity = api.resolve_one(entity_type, entity_id)

		_LOG.nag('Resolved db record: %s' % entity); TIMER.log('Resolved db record %s' % entity)

		# Get entity database record. Note that if save_to_database is False,
		# given entity must include projectname, or user must pass it explicitely.
		if entity_type and entity_type != entity['entity_type']:
			raise qshot.ArgumentError('entity_type')
		if entity_id and entity_id != entity['id']:
			raise qshot.ArgumentError('entity_id')
		entity_type = entity['entity_type']
		entity_id = entity['id']

		if projectname in ('NO_PROJECT', '', None):
			projectname = None
		elif projectname != 'UNKNOWN_PROJECT':
			if entity['project']['code'] != projectname:
				raise qshot.ArgumentError('projectname')
			projectname = entity.get('projectname')

	if not source: # clear thumbnail
		raise qshot.ArgumentError('Missing source path')

	source = Path(source)
	# bug: shame.thumbnail_path_2015 fails if save_to_database=False and entity_id not given
	ext = source.ext[1:].lower()

	# Temp  hack for none-image file types.
	# FixMe: merge this w gallery._get_thumbnail_source()
	texttypes = ('calc pdf doc xls csv odf txt rtf ma mb edl').split(' ')
	if ext in thumb_config.FILEICONS_HACK:
		_LOG.debug('apply_file_icon (%s)' % ext)
		entity = apply_file_icon(entity_type, entity, entity_id, ext)

	if not target:
		thumbpaths = shame.thumbnail_path_2015(entity_type, projectname, entity_id, source)
		target = thumbpaths['path'] % sizes['target_width']
	_LOG.debug('Save thumkbnail to %s' % target)

	# Check for ÆØÅ etc in file path
	if entity_type == 'Candidate':
		# Cheap hack - only testing on Candidate for now
		try:
			str(source)
		except:
			_LOG.warn(u'Stupid ÆØÅ hack')
			name = source.name.encode('ascii', 'xmlcharrefreplace')
			tempdir = Path.gettempdir
			source = source.copy(Path.gettempdir()/name)
	else:
		ok = _fix_none_ascii_names(source, error_callback)
		if not ok:
			_LOG.error(u'ÆØÅ fail')
			return False


	is_movie = source.ext[1:] in qshot.constants.FILETYPES_MOVIE
	if is_movie:
		_LOG.nag('Call _extract_movie_frame')
		source = _extract_movie_frame(source)


	if not source.lower().endswith('.psd'):
		if not sizes['source_width']:
			sizes['source_width'], sizes['source_height'] = _get_dimensions(source)
	else:
		if fit!= 'square':
			PRINT('Dont know width/height')
		sizes['source_width'], sizes['source_height'] = 0, 0


	# GODDAMN REFACTOR right here
	# Should have global config for fit, but just do it here for now, and gradually
	# replace with config
	if entity_type in ('ProjectFile','PublishEvent'):
		fit = ''
	elif not fit:
		PRINT(qshot.ArgumentError('fit'))


	if format: # 'bah.{0}'.format('jpg')
		target    = target.format(format)
	else:
		if thumb_config.PILLOW:
			target = target.format('png') # transparency bugs - deal w later
		else:
			if fit=='square' and sizes['source_width'] != sizes['source_height']:
				# use png for square thumbs that arent't 1:1; they will need transparency
				target    = target.format('png')
			else:
				target    = target.format('jpg')
	_LOG.nag('Fit: %s' % fit)

	# refactoring fitting
	if entity_type in ('Note','Candidate+NONONO'):
		fit = 'match_source'
	args = {'source':        source,
	        'target':        target,
	        'fit':           fit,
	        'source_width':  sizes['source_width'],
	        'source_height': sizes['source_height'],
	        'fill':          (entity_type=='User' and fit=='square'),
	        'rotate':        rotate,
	        'target_width':  sizes['target_width'],
	        'target_height': sizes['target_height']}

	# DO IT
	TIMER.log('Start creating thumbnail')
	convert = convert_image(**args)
	TIMER.log('Created thumbnail (%s)' % convert)

	if not convert or not Path(convert).exists():
		_LOG.error('Creating thumbnail failed - abort')
		return

	_LOG.nag('Call __get_dimensions')
	size = _get_dimensions(convert) # silly man
	_LOG.debug('Converted file dimensions: %s' % str(size))
	TIMER.log('Got dimensions')

	# Make dict with thumbnail data that will be saved to parent entity in db
	if thumbnail_data:
		_LOG.nag('Update existing thumbnail data')
		thumbnail_data = thumbnail_data.copy()
		thumbnail_data.pop('thumbnail',None)
		thumbnail_data.pop('filmstrip',None)
	else:
		thumbnail_data = {}

	thumbnail_data.update({
        'thumbnail_path': convert,
        'thumbnail_fit': fit,
        'thumbnail_date': Path(convert).modified().str,
        'thumbnail_sizes': [size],
        'thumbnail_origin': str(source).replace('//','/'),
        'thumbnail_source': str(source).replace('//','/'),
        'thumbnail_source_dimensions': (sizes['source_width'], sizes['source_height']),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		# Why do we need to copy source to qshot storage here?
		# Should be able to do as long as we have the entity__id, right?
		# well, we'll need the projectname as well
		_LOG.nag('Call copy_source_image')
		source_copy = copy_source_image(projectname, entity_type,
		                                entity_id, source, thumbpaths, TIMER)
		#TIMER.log("Copied %s kilobyte sourcefile %s to '%s'"
		#          % (source.size_kb(), source, source_copy))
		thumbnail_data['thumbnail_source'] = str(source_copy).replace('//','/')
		_LOG.debug('Copied source to cache folder (%s > %s)' % (source, source_copy))


		# NO THIS IS ALREADY DONE, DAMNIT
##		# Save the thumbnail data to encoded dict on entity record
##		# Remove 'filmstrip' and 'thumbnail' from dict, if they should be present
##		svae_thumbnail_data = thumbnail_data.copy();
##		svae_thumbnail_data.pop('thumbnail', None); svae_thumbnail_data.pop('filmstrip', None);
		entity._thumbnail = str(thumbnail_data)

		TIMER.log('Start save to db')
		entity.session.commit()
		TIMER.log('Saved to db')


		# do in caller
		if callback:
			_LOG.debug('Execute callback %s (saved to db)' % callback)
			callback('Saved', 'Saved "%s" to "%s"' % (source, target))

	# ugly, need for compatibility with delegates
	# todo: original source data reader class
	for x in ('thumbnail', 'filmstrip'):
		thumbnail_data[x] = dict((k.replace(x+'_',''),v)\
			                     for k, v in thumbnail_data.items() \
			                     if k.startswith(x+'_'))

	if callback:
		_LOG.debug('Execute callback %s (not saving to db)' % callback)
		callback([ENTITY.ID, 'thumbnail', str(thumbnail_data)],
		         (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		         (ENTITY.ID, 'path_thumbnail', source))

	return thumbnail_data


def apply_file_icon(entity_type, entity, entity_id, ext):
	if entity:
		entity = api.resolve_entity(entity_type, entity)
	else:
		entity = api.resolve_entity(entity_type, entity_id)
	entity._thumbnail = str(thumb_config.FILEICONS_HACK[ext])
	entity.session.commit()
	return thumb_config.FILEICONS_HACK[ext]


def _extract_movie_frame(source):
	import qshot.lib.video as video
	import tempfile
	frame = video.create_video_thumbnail(source, tempfile.gettempdir(),
	                                     source.stem+'.png')
	if not frame:
		return
	return frame


def convert_image(source, target, fit='16:9',
                  source_width=0, source_height=0,
                  target_width=0, target_height=0,
                  fill=None, crop=False, rotate=0,
                  errors='strict'):
	_LOG.debug("convert_image('%s', '%s', '%s')" % (source, target, fit)) # format_string
	PRINT('\nconvert_image(**%s)' % locals())

	if Path(target).exists():
		# Fixme: Don't delete until we know creating thumbnail succeeded
		_LOG.debug('Delete existing target file')
		Path(target).remove()

	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320

	x = {
	    'w': target_width,
	    'h': target_height,
	    'rotate': ''
	}
	if rotate:
		_LOG.debug('Rotate thumbnail')
		x['rotate'] = '-rotate %i' % rotate
	tm = time.time()
	PIL_HACK = thumb_config.PILLOW and any([x in target for x in ('Asset','Note','User')])
	PIL_SQUARE = 'Note' not in target

	if 1:
		flagstring = ''
		#fit = fit or 'width'
##		crop = ''
		if fit=='match_source':
			if source_width==source_height:
				_LOG.debug('Fit=match_source, square')
				#args['size'] = '320x320'
				#args['extent'] = '320x320'
				flagstring = ' -thumbnail 320x320'
			elif source_width > source_height:
				_LOG.debug('Fit=match_source, image wider')
				flagstring = ' -thumbnail 320x'
			else:
				_LOG.debug('Fit=match_source, image taller')
				flagstring = ' -thumbnail x320'

			_LOG.debug("Call: image.convert('{source}', '{target}', define='jpeg:size=720x720',"
			           " flagstring='{flagstring}', overwrite={overwrite}".format(**locals()))
			image.convert(source, target, define='jpeg:size=720x720',
			              pil=PIL_HACK, pil_square=PIL_SQUARE,
			              flagstring=flagstring, overwrite=True, prnt=False)
			return target

		elif fit == '16:9':# or fit == 'width':
			if fit == '16:9': # huh?
				# Well, of course it's 16:9. I assume the block below is never reached
				x['w'], x['h'] = target_width, int(target_width/1.777777)
			else:
				_LOG.RAISE('This isnt supposed to be reached')
				if source_width > source_height:
					flagstring = (' -thumbnail 320x -gravity center '
						          '-crop 320x320+0+0 {rotate} ').format(**x)

					_LOG.debug("Call: image.convert('{source}', '{target}', define='jpeg:size=720x720',"
					           " flagstring='{flagstring}', overwrite={overwrite}".format(**locals()))
					image.convert(source, target, define = 'jpeg:size=720x720', prnt=True,
					              pil=PIL_HACK, pil_square=PIL_SQUARE,
						          flagstring = flagstring, overwrite = True, errors=errors)
					return target
				else:
					x['w'], x['h'] = target_width, target_height

			x['w2'], x['h2'] = x['w']*2, x['h']*2
			if x['h'] < x['w']:
				_LOG.debug('Fit=16:9, image wider')
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
			                  ' -clone 0 -resize {w}x {rotate} '
			                  ' -delete 0 -gravity center -compose over -composite ')\
			        .format(**x)
			else:
				_LOG.debug('Fit=16:9, image taller or square')
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
			                  ' -clone 0 -resize x{h} {rotate} -delete 0 '
				              '-gravity center -compose over -composite ')\
			        .format(**x)

##			if rotate:
##				flagstring += ' -rotate %i' % rotate
			_LOG.debug("Call: image.convert('{source}', '{target}', define='jpeg:size=720x720',"
			          " flagstring='{flagstring}', overwrite={overwrite}".format(**locals()))
			image.convert(source, target, define = 'jpeg:size=720x720',
			              pil=PIL_HACK, pil_square=PIL_SQUARE,
			              flagstring = flagstring, overwrite = True, prnt=False)
			return target

		else: # NEVER CALLED? ************************************************#
			qshot.RAISE_HELL('oh, so it IS getting called')                   #
			args = {}                                                         #
			target = target.replace('.jpg','.png')                            #
                                                                              #
			if source_width==source_height:                                   #
				if fit=='square':                                             #
					args['size'] = '%ix%i' % (target_width, target_height)    #
					args['extent'] = '%ix%i' % (target_width, target_height)  #
				else:                                                         #
					# fix this, it ain't always 320                           #
					args['size'] = '320x320'                                  #
					args['extent'] = '-extent 320x320'                        #
			elif source_width > source_height:                                #
				if fill or fit=='height':                                     #
					args['size'] = 'x320'                                     #
					args['extent'] = '-extent 320x320^'                       #
				else:                                                         #
					args['size'] = '320x'                                     #
					args['extent'] = '-extent 320^x320'                       #
			else:                                                             #
				if fill or fit=='width':                                      #
					args['size'] = '320x'                                     #
					args['extent'] = '-extent 320^x320'                       #
				else:                                                         #
					args['size'] = 'x320'                                     #
					args['extent'] = '-extent 320^x320'                       #
                                                                              #
			# hackfix until we know we don't break anything else - no idea    #
			# why we're passing flag name with extent, since command is built #
			# from dict keys and values                                       #
			args['extent'] = args['extent'].replace('-extent ','')            #
                                                                              #
			if fit in ('','free'):                                            #
				FLAGSTRING = '-thumbnail ' + args['size']                     #
			else:                                                             #
				FLAGSTRING = (' -thumbnail {size}'                            #
				              ' -gravity center'                              #
				              ' -background transparent'                      #
				              ' -extent {extent}').format(**args)             #
			# Suddenly we got the wrong flags - "-extent -extent 320^x320"    #
			# But don't wanna risk changing anything (PySide branch)          #
			FLAGSTRING = FLAGSTRING.replace('-extent -extent ','-extent ')    #
                                                                              #
			image.convert(source, target,                                     #
			              pil=PIL_HACK,                                       #
			              pil_square=PIL_SQUARE,                              #
			              pil_force_fit = fit,                                #
		                  #define = 'jpeg:size=640x480',                      #
		                  flagstring = FLAGSTRING,                            #
		                  #thumbnail = '320x', -extent {extent}               #
		                  #gravity = 'center',                                #
		                  #extent = '150^x180',                               #
		                  overwrite = True,                                   #
			              mogrify=False)                                      #
			_LOG.debug('Converted thumbnail in {0:.2f} sec'.format(time.time()-tm))
			return target


def _get_dimensions(imagepath):
	if not Path(imagepath).exists():
		return 0,0
	if thumb_config.PILLOW:
		try:
			from PIL import Image
			tm = time.time()
			im = Image.open(imagepath)
			return im.size
		except:
			pass
	try:
		info = image.identify(imagepath)
		return info['width'], info['height']
	except:
		return 0, 0


def copy_source_image(projectname, entity_type, entity_id, source,
                      thumbpaths=None, TIMER=None):
	_LOG.debug("copy_source_image('%s', '%s', %s, '%s', %s)")
	if not TIMER:
		TIMER = _TimerPlaceHolder()
	TM = time.time()
	storage = qshot.storage(projectname)
	source = Path(source)

	if thumbpaths:
		# 2016-05-02 fx stupidiity - downport this to 2.6
		source_backup = thumbpaths['cache']
	else:
		if entity_type == qshot.constants.GALLERY:
			source_backup = Path(storage+'/attachments',
		                         entity_type, entity_id, source.name)
		else:
			source_backup = Path(storage+'/thumbnail_source',
				                 entity_type, entity_id, source.name)

	# Some kind'a strange hang here, so some extra logging for a while...


	# Some kind'a strange hang here, so some extra logging for a while...
	tm = time.time()
	source_exists = source!= '.' and source.exists()
	TIMER.log('   source_exists: {0} - {1:.2f}'.format(source_exists, time.time()-tm))
	#print('# ***** source_exists: {0} - {1:.2f} *****'.format(source_exists, time.time()-tm))

	tm = time.time()
	backup_exists = source_backup.exists()
	TIMER.log('   backup_exists: {0} - {1:.2f}'.format(backup_exists, time.time()-tm))
	#print('# ***** backup_exists: {0} - {1:.2f} *****'.format(backup_exists, time.time()-tm))

	if source_exists and not backup_exists:
		try:
			TM = time.time()
			source.copy(source_backup)
			msg = ('Copied {size} kb source file in {time:.2f} to {pth}'
			       .format(size = int(source.size_kb()),
			               time = time.time()-TM,
			               pth = source_backup))
			_LOG.debug(msg)
			TIMER.log(msg)
		except Exception as err:
			PRINT(repr(err))
			_LOG.exception(msg)
	elif not source_exists:
		PRINT('MISSING %s' % source)
		_LOG.warn('Missing %s' % source)
	return source_backup



def _fix_none_ascii_names(source, error_callback):
	try:
		str(source)
	except Exception as err:
		message = (u'The selected image or a parent folder contains silly characters,\n'
	               u'such as Æ, Ø, Å. Please rename it first.')
		if error_callback:
			error_callback(message)
			return False
		else:
			PRINT(message)
			raise err
	return True

if __name__ == '__main__':
	print sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and callable(globals()[x])])