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

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
_LOG = _logger.debug

def temp_create_thumbnail(entity_type, projectname, code, source, **kwargs):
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


def create(entity=None, projectname='', entity_type='', entity_id=None,
           source='',  target = '',
           fit='', rotate = 0,
           source_width=None, source_height=None,
           target_width=320, target_height=320,
           format='',
           callback = None, error_callback=None,
           thumbnail_data=None,
           save_to_database=True,
           caller = ''):


	_LOG('%s, %s, %s' % (entity_type, entity_id, source))
	"""
	TODO: Support context in some way as well AND just deprecate entity_type/entity_id - figure out entity from context, entity or hash dict
	TODO: ``fill`` not passed to here
	TODO: ``square`` only makes thumbnail square, but doesnt fill
	TODO: Fix æøå issues
	"""
	_initial_rags = locals()
	sizes = dict((k, _initial_rags[k]) for k in
	             ('source_width', 'source_height', 'target_width', 'target_height'))
##	del source_width, source_height, target_width, target_height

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
		else:
			if entity['projectname'] != projectname:
				raise qshot.ArgumentError('projectname')
			projectname = entity.get('projectname')


##	if entity:
##		if save_to_database:
##			# Get database record. Note that if save_to_database is off, given entity must include projectname, or user must pass it explicitely *must* pass projectname as well
##		# user may pass entity, or entity_type/entity_id.
##		entity_type = entity['entity_type']
##		entity_id = entity['id']
##		if not projectname:
##			try:
##				projectname = entity['projectname']
##			except:
##				# Probably got hash dict without projectname.
##				# Just get it from db and be done with it - if we're going to save to db anyway
##				if save_to_database:
##					entity = api.resolve_one(entity_type, entity)
##					projectname = entity.projectname
##				else:
##					raise qshot.ArgumentError('Missing projectname')
##	if not entity_type:
##		raise qshot.ArgumentError('Missing entity_type')

	if not source: # clear thumbnail
		raise qshot.ArgumentError('Missing source path')


	source = Path(source)
	# bug: shame.thumbnail_path_2015 fails if save_to_database=False and entity_id not given
	ext = source.ext[1:].lower()
	# temp shit hack for none-image file types.
	# todo: merge this w gallery._get_thumbnail_source()
	texttypes = ('calc pdf doc xls csv odf txt rtf ma mb edl').split(' ')
	if ext in thumb_config.FILEICONS_HACK:
		entity = apply_file_icon(entity_type, entity, entity_id, ext)
	# /2.6.6 gfs

	thumbpaths = shame.thumbnail_path_2015(entity_type, projectname, entity_id, source)
	if not target:
		target = thumbpaths['path'] % target_width

	# Check for Æ Ø Å etc in file path
	if entity_type == 'Candidate':
		# Cheap hack - only testing on Candidate for now
		try:
			str(source)
		except:
			name = source.name.encode('ascii', 'xmlcharrefreplace')
			tempdir = Path.gettempdir
			source = source.copy(Path.gettempdir()/name)
	else:
		ok = _fix_none_ascii_names(source, error_callback)
		if not ok:
			return False


	is_movie = source.ext[1:] in qshot.constants.FILETYPES_MOVIE
	if is_movie:
		source = _extract_movie_frame(source)


	if not source.lower().endswith('.psd'):
		if not sizes['source_width']:
			sizes['source_width'], sizes['source_height'] = __get_dimensions(source)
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
		if fit=='square' and sizes['source_width'] != sizes['source_height']:
			# use png for square thumbs that arent't 1:1; they will need transparency
			target    = target.format('png')
		else:
			target    = target.format('jpg')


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
	convert = convert_image(**args)

	if not convert or not Path(convert).exists():
		return


	size = __get_dimensions(convert) # silly man
	source = Path(source)


	if thumbnail_data:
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
		# why do we need to copy source to qshot storage here?
		# Should be able to do as long as we have the entity__id, right?
		# well, we'll need the projectname as well
		source_copy = copy_source_image(projectname, entity_type,
		                                entity_id, source, thumbpaths)
		thumbnail_data['thumbnail_source'] = str(source_copy).replace('//','/')


		# NO THIS IS ALREADY DONE, DAMNIT
##		# Save the thumbnail data to encoded dict on entity record
##		# Remove 'filmstrip' and 'thumbnail' from dict, if they should be present
##		svae_thumbnail_data = thumbnail_data.copy();
##		svae_thumbnail_data.pop('thumbnail', None); svae_thumbnail_data.pop('filmstrip', None);
		entity._thumbnail = str(thumbnail_data)
		entity.session.commit()


		# do in caller
		if callback:
			callback('Saved', 'Saved "%s" to "%s"' % (source, target))

	# ugly, need for compatibility with delegates
	# todo: original source data reader class
	for x in ('thumbnail', 'filmstrip'):
		thumbnail_data[x] = dict((k.replace(x+'_',''),v)\
			                     for k, v in thumbnail_data.items() \
			                     if k.startswith(x+'_'))



	if callback:
		callback([ENTITY.ID, 'thumbnail', str(thumbnail_data)],
		         (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		         (ENTITY.ID, 'path_thumbnail', source))


##		self.GRID.inject2([[ENTITY.ID, 'thumbnail', str(thumbnail_data)]])
####		# hacky: inject directly if this in dropped into grid; emit signal if
####		# this is dropped on thumbnail box in details pane
####		self.GRID.INJECT_PROJECT_CHANGES_LALALA([
####			(ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
####			(ENTITY.ID, 'path_thumbnail', source)])
##	self._sig_detailpage_save_updates.emit([
##		    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
##		    (ENTITY.ID, 'path_thumbnail', source)])


	import pprint
	PRINT(pprint.pformat(thumbnail_data))
	return thumbnail_data

# 2.6.6 gfs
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
	#movie_info = video.MediaInfo(source)
	import tempfile
	#tempdir =
	#tempfile = Path().tempfile(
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
	_LOG('%s, %s, %s' % (source, target, fit)) # format_string
	PRINT('convert_image(**%s)' % locals())

	if Path(target).exists():
		Path(target).remove()
	#Path(target).parent.mkdir() # Why is this commented out?

	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320



	x = {
	    'w': target_width,
	    'h': target_height,
	    'rotate': ''
	}
	if rotate:
		x['rotate'] = '-rotate %i' % rotate

	if 1:
		flagstring = ''
		#fit = fit or 'width'
##		crop = ''
		if fit=='match_source':
			if source_width==source_height:
				#args['size'] = '320x320'
				#args['extent'] = '320x320'
				flagstring = ' -thumbnail 320x320'
			elif source_width > source_height:
				flagstring = ' -thumbnail 320x'
			else:
				flagstring = ' -thumbnail x320'
			image.convert(source, target, define='jpeg:size=720x720',
			              flagstring=flagstring, overwrite=True, prnt=False)
			return target

		elif fit == '16:9':# or fit == 'width':
			if fit == '16:9':
				x['w'], x['h'] = target_width, int(target_width/1.777777)
			else:
				if source_width > source_height:
					flagstring = (' -thumbnail 320x -gravity center '
						          '-crop 320x320+0+0 {rotate} ').format(**x)

					image.convert(source, target, define = 'jpeg:size=720x720', prnt=True,
						          flagstring = flagstring, overwrite = True, errors=errors)
					return target
				else:
					x['w'], x['h'] = target_width, target_height

			x['w2'], x['h2'] = x['w']*2, x['h']*2
			if x['h'] < x['w']:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
			                  ' -clone 0 -resize {w}x {rotate} '
			                  ' -delete 0 -gravity center -compose over -composite ')\
			        .format(**x)
			else:
				flagstring = ('-clone 0  -gravity center -resize {w2} -crop {w2}x{h2}+0+0 '
			                  ' -clone 0 -resize x{h} {rotate} -delete 0 '
				              '-gravity center -compose over -composite ')\
			        .format(**x)

			#if rotate:
			#	flagstring += ' -rotate %i' % rotate
			image.convert(source, target, define = 'jpeg:size=720x720', flagstring = flagstring, overwrite = True, prnt=False)
			return target
##
##		elif fit in ('height', 'none','',None,'longest'):
##			# resize directly, fit longest within width/height
##			if source_width > source_height:
##				scale_factor = float(target_width) / float(source_width)
##				x['h'] = int(target_height * scale_factor)
##			else:
##				scale_factor = float(target_height) / float(source_height)
##				x['w'] = int(target_height / scale_factor)
##
##			#prinxt 'source:  %ix%i - target: %ix%i - %s' % (source_width,source_height, x['w'],x['h'], scale_factor)
##			flagstring = ' -thumbnail {w}x{h} '.format(**x)
##			#prinxt flagstring
####			else:
####				flagstring = ' -thumbnail {w}x{h} -extent {w}x{h} '.format(**x)
##
##			image.convert(source, target, prnt=True,
##		                  flagstring = flagstring, overwrite = True, errors=errors)
##			#define = 'jpeg:size=720x720',

		else:
			args = {}
			target = target.replace('.jpg','.png')

			if source_width==source_height:
				if fit=='square':
					args['size'] = '%ix%i' % (target_width, target_height)
					args['extent'] = '%ix%i' % (target_width, target_height)
				else:
					# fix this, it ain't always 320
					args['size'] = '320x320'
					args['extent'] = '-extent 320x320'

			elif source_width > source_height:
				if fill or fit=='height':
					args['size'] = 'x320'
					args['extent'] = '-extent 320x320^'
				else:
					args['size'] = '320x'
					args['extent'] = '-extent 320^x320'

			else:
				if fill or fit=='width':
					args['size'] = '320x'
					args['extent'] = '-extent 320^x320'
				else:
					args['size'] = 'x320'
					args['extent'] = '-extent 320^x320'

			if fit in ('','free'):
				FLAGSTRING = '-thumbnail ' + args['size']
			else:
				FLAGSTRING = (' -thumbnail {size}'
				              ' -gravity center'
				              ' -background transparent'
				              ' -extent {extent}').format(**args)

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
FUCK THIS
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


def __get_dimensions(imagepath):
	if not Path(imagepath).exists():
		return 0,0
	try:
		info = image.identify(imagepath)
	except:
		return 0, 0
	return info['width'], info['height']
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height


def copy_source_image(projectname, entity_type, entity_id, source, thumbpaths=None):
	_LOG('%s, %s, %s' % (entity_type, id, source))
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

	source_exists = source!= '.' and source.exists()

	if source_exists and not source_backup.exists():
		try:
			source.copy(source_backup)
		except:
			PRINT('FAIL %s %s' % (ent, source))
	elif not source_exists:
		PRINT('MISSING %s' % source)

	return source_backup



##def version_thumbnails():
##	import qshot.sql.model as m
##	VERSIONS = m.Version.find(m.Version.path_thumbnail==None,
##	                          m.Version.path_root.like('%hydro%'))
##	for v in VERSIONS:
##		source = v.pathXX() % (v.source_in + 24)
##		if Path(source).exists():
##			try:
##				create(None, 'Version', v.id, source, ENTITY=v)
##			except Exception as err:
##				print 'ERROR', err
##		else:
##			source = v.pathXX() % (v.source_in)
##			try:
##				create(None, 'Version', v.id, source, ENTITY=v)
##			except Exception as err:
##				print 'ERROR', err
######		try:
######			str(f)
######			stem = f.stem
######		except:
######			#ff = f.decode('utf8')
######			f = f.encode(sys.getfilesystemencoding())
######			stem = f.split('/')[-1]
######			stem = '.'.join(stem.split('.')[:-1])
######
####		try:
####			str(f)
####			stem = f.stem
####		except:
####			stem = bytearray(f.stem, sys.getfilesystemencoding())
####			f = bytearray(f, sys.getfilesystemencoding())
####			#stem = f.split('/')[-1]
####			#stem = '.'.join(stem.split('.')[:-1])
####			#tempname = f.stem.encode('ascii', errors='@')
####
####				Path.write_bytes
####		width, height = __get_dimensions(f)
####		import subprocess
####		target = 'C:/Users/joju/Desktop/psd/'+stem+'.png'
####		command = (bytearray('convert ') + f + \
####		           bytearray(' -thumbnail 300x300 -gravity center -background transparent -extent 300x300  ') + \
####		           target)
####		subprocess.Popen(u'convert %s -thumbnail 300x300 -gravity center -background transparent -extent 300x300   %s'\
####		                 % (f, target))


##def convert_photoshop(source, target, target_width=320, target_height=200, fit='square', fill=True):
##	source, target = map(Path, (source, target))
##	tempdir = Path().tempdir()
##	temptarget = tempdir / target.name
##	#source = source.copy_to(tempdi
##	convert_image(None, f, temptarget,
##	                  fit='square', fill=True,
##	                  target_width=target_width, target_height=target_height,
##	                  )
##	result_files = tempdir.files('*'+target.ext)
##	result_files = sorted(result_files)
##	if len(result_files)>1:
##		target = target.parent /  target.stem+'_LAYER0' +target.ext
##	result_files[0].copy(target, overwrite=True)

"""
def create(self, entity_type, id, source, fit='width', widget=None,
			   target_width=320, target_height=320,
			   ENTITY=None, fancy_return=False, format=''):

"""
def __fix_photoshop_thumbnails():
	from qshot.sql.model import Assetfile
	entities = Assetfile.find(Assetfile.path.like('%.psd'))
	for ent in entities:
		if not ent['path']:
			continue
		create(self = None,
		       entity_type = qshot.constants.GALLERY,
		       id = ent['id'],
		       source = ent['path'],
		       fit = 'square',
		       target_width = 320,
		       target_height = 320,
		       format = 'png',
		       ENTITY=ent)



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


##if __name__=='__main__':
##	temp_create_thumbnail('Asset','test_project2','thing_01',
##	                      r"C:\Users\joju\OneDrive\Pictures\shoot-head-suicide-an-hero.png")


# elias thumbnails
##if __name__=='__main__':
##	files = {}
##	for f in Path(r'C:\qvisten_pipeline\elias\01_season01').files('*.png'):
##		stem = f.split(';')[-2]
##		if not f.endswith('.ma.png') and not f.endswith('.mb.png'):
##			print f
##		files.setdefault(stem, [])
##		files[stem].append(f)
##
##	import qshot.sql.helpers as sqh
##	assets = sqh.execute("SELECT id, code, path_root FROM Asset WHERE projectname='elias'")
##	for ass in assets:
##		if ass['code'] in files:
##			for f in files[ass['code']]:
##				target = Path(ass['path_root']+'/_'+f.split(';')[-1])
##				if not target.exists():
##					Path(f).copy(target)
####		if ass['code'] in files:
####			prevs = dict((f.split('.')[-3].split('_')[-1], f)
####			             for f in files[ass['code']])
####			if 'HI' in prevs:
####				img = prevs['HI']
####			elif 'LO' in prevs:
####				img = prevs['LO']
####			elif 'RN' in prevs:
####				img = prevs['RN']
####			else:
####				img = prevs.values()[0]
####			print ass['code']
####			create('Asset','elias',ass['id'], img)

if __name__ == '__main__':
	print sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and callable(globals()[x])])