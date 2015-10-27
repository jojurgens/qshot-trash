# -*- coding: utf-8-*-

__all__ = ['create_thumbnail_th25',
           'copy_source_image_th25']

import os,sys,time

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

import qshot.api._base as api
import qshot.sql.model as m
from qshot.lib.qpath import Path
import qshot.lib.image as image
from qshot._shameful_hacks import is_local
import convert

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

STORAGE_SERVER = 'S:/pipeline/qshot_storage2/'

def create_thumbnail_th25(entity=None,
                          source='',
                          target = '',
                          fit='width',
                          rotate = 0,
                          source_width=None,
                          source_height=None,
                          target_width=320,
                          target_height=320,
                          format='',
                          callback = None,
                          error_callback=None,
                          thumbnail_data=None,
                          save_to_database=True):
	"""Called by:

	 * note_edit_scratch.save_thumbnail()
	"""
	#LOG('%s, %s, %s' % (entity_type, id, source))
	#if entity:
	entity_type = entity['entity_type']
	#	entity_id = entity['id']
	if not source: # clear thumbnail
		raise Exception('path not set')
	source = Path(source)
	thumbdir, thumbfile, sizes = thumbnail_path(entity['projectname'],
	                                            entity['entity_type'], entity['id'],
	                                            [target_width])
##	try:
##		thumbdir = Path(thumbnail_data['thumbnail_path']).parent.str + '/'
##	except:
##		thumbdir
	target = thumbdir + thumbfile % target_width

	try:
		# TODO: Do æøå handling here!
		str(source)
	except Exception as err:
		message = (u'The selected image or a parent folder contains silly characters,\n'
		           u'such as æ, ø, å. Please rename it first.')
		if error_callback:
			error_callback(u'ÆØÅ',message)
			return False
		else:
			print message
			raise err

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify

	is_movie = source.ext[1:] in ('mov','avi','mpg','mpeg','mv4','mp4')
	if is_movie:
		import qshot.lib.video as video
		#movie_info = video.MediaInfo(source)
		import tempfile
		#tempdir =
		#tempfile = Path().tempfile(
		frame = video.create_video_thumbnail(source, tempfile.gettempdir(),
		                                     source.stem+'.png')
		if not frame:
			return
		source = frame

	if not source.lower().endswith('.psd'):
		if not source_width:
			source_width, source_height = get_dimensions_th25(source)
	else:
		if fit!= 'square':
			print 'Dont know width/height'
		source_width, source_height = 0, 0

	if format:
		target    = target.format(format)
	else:
		if fit=='square' and source_width != source_height:
			target    = target.format('png')
		else:
			target    = target.format('jpg')

##	if Path(target).parent.exists():
##		prinxt 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]

	args = dict(source = source,
	            target = target,
	            fit = fit,
	            source_width = source_width,
	            source_height = source_height,
	            fill = entity['entity_type']=='User',
	            rotate = rotate,
	            target_width = target_width,
	            target_height = target_height)
	converted = convert.convert_image_th25(**args)

	if not converted:
		return

	size = get_dimensions_th25(converted)
	source = Path(source)

	if thumbnail_data:
		thumbnail_data = thumbnail_data.copy()
		thumbnail_data.pop('thumbnail',None)
		thumbnail_data.pop('filmstrip',None)
	else:
		thumbnail_data = {}

	thumbnail_data.update({
        'thumbnail_path': converted,
        'thumbnail_fit': fit,
        'thumbnail_date': Path(converted).modified().str,
        'thumbnail_sizes': [size],
        'thumbnail_origin': str(source).replace('//','/'),
        'thumbnail_source': str(source).replace('//','/'),
        'thumbnail_source_dimensions': (source_width, source_height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		entity = api.resolve_entity(entity_type, entity)

		# why do we need to copy source to qshot storage here?
		# Should be able to do as long as we have the entity__id, right?
		# well, we'll need the projectname as well
		source_copy = copy_source_image_th25(entity_type, entity_id, source)
		thumbnail_data['thumbnail_source'] = str(source_copy).replace('//','/')

		entity._thumbnail = str(thumbnail_data)
		entity.session.commit()

		# do in caller
		if callback:
			callback('Saved', 'Saved "%s" to "%s"' % (source, target))
		try:
			self._sig_show_info_popup.emit(['Saved '+source, 'to '+target], 1000)
		except:
			pass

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
	print pprint.pformat(thumbnail_data)
	return thumbnail_data






def get_dimensions_th25(imagepath):
	if not Path(imagepath).exists():
		return 0,0
	try:
		info = image.identify(imagepath)
	except:
		return 0, 0
	return info['width'], info['height']

# maybe optional? use Qt if iamge is already loaded in gui
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height


def thumbnail_path2(entity_type='', id=None):
	# used by filmstrip
	return Path(STORAGE_SERVER + 'thumbnails/%s/%i/' % (entity_type, id))


def thumbnail_path(projectname, entity_type='',
                   id=None, sizes=None, thumbnail=True,
                   placeholder='drop_image'):
	if projectname in m.TABLES:
		raise Exception('projectname, entity_type')
	if id:
		thumbdir = (STORAGE_SERVER + 'thumbnails/',
		            '{projectname}/{entity_type}/{id}/'.format(**locals()))
		if thumbnail:
			return (thumbdir[0],
			        thumbdir[1] + 'thumbnail_%i.{0}',
			        sizes)
	elif placeholder:
		return (STORAGE_SERVER + 'placeholders/',
		        '%s_%%s.png' % placeholder, [290])
	return []



def copy_source_image_th25(projectname, entity_type, entity_id, source):
	if projectname in m.TABLES:
		raise Exception('projectname, entity_type')
	LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)

	if entity_type in ('Assetfile', 'Note'):
		source_backup = Path('S:/pipeline/qshot_storage2/attachments',
		                     projectname, entity_type, entity_id, source.name)
	else:
		source_backup = Path('S:/pipeline/qshot_storage2/thumbnail_source',
		                     projectname, entity_type, entity_id, source.name)

	source_exists = source!= '.' and source.exists()

	if source_exists and not source_backup.exists():
		try:
			source.copy(source_backup)
		except:
			print 'FAIL', ent, source
	elif not source_exists:
		print 'MISSING', source

	return source_backup