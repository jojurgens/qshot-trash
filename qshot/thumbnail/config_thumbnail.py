import os
import qshot
#from  qshot.icons2 import _ROOT as ICONS_ROOT
ICONS_ROOT = qshot.STORAGE + '/misc/filetypes'
import qconfig.environment as _env


PILLOW = False #os.getenv('USERNAME', 'jo')
IMAGEMAGICK =  _env.getenv('IMAGEMAGICK_LOCAL', _env.getenv('IMAGEMAGICK', True), True, 'warn')

IMAGEMAGICK_FILETYPES = ['dng','exr']
"""Filetypes that Pillow can't handle"""

PRINT = False

FILEICONS_HACK = {
	'edl': {
		'thumbnail_date': '2020-07-05 17:03:17',
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/edl.png',
		'thumbnail_path': ICONS_ROOT+'/edl.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/edl.png',
		'thumbnail_source_date': '2017-01-06 18:02:52',
		'thumbnail_source_dimensions': (256, 256),
		'thumbnail_source_filesize': 12.76},
	'mb': {
		'thumbnail_date': '2020-07-05 16:46:16',
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/mb.png',
		'thumbnail_path': ICONS_ROOT + '/mb.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/mb.png',
		'thumbnail_source_date': '2014-12-12 20:47:19',
		'thumbnail_source_dimensions': (208, 239),
		'thumbnail_source_filesize': 40.32},
	#'mov': {
	#	'thumbnail_date': '2020-07-05 16:47:30',
	#	'thumbnail_fit': 'square',
	#	'thumbnail_origin': ICONS_ROOT + '/source/mov.png',
	#	'thumbnail_path': ICONS_ROOT+'/mov.png',
	#	'thumbnail_sizes': [(320, 320)],
	#	'thumbnail_source': ICONS_ROOT + '/source/mov.png',
	#	'thumbnail_source_date': '2014-05-20 11:55:22',
	#	'thumbnail_source_dimensions': (256, 256),
	#	'thumbnail_source_filesize': 36.82},
	'movie': {
		'thumbnail_date': '2020-07-05 16:48:11',
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/movie.png',
		'thumbnail_path': ICONS_ROOT+'/movie.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/movie.png',
		'thumbnail_source_date': '2014-05-20 12:00:27',
		'thumbnail_source_dimensions': (256, 256),
		'thumbnail_source_filesize': 39.84},
	'pdf': {
		'thumbnail_date': '2020-07-05 16:49:09',
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/pdf.png',
		'thumbnail_path': ICONS_ROOT+'/pdf.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/pdf.png',
		'thumbnail_source_date': '2014-02-02 00:45:26',
		'thumbnail_source_dimensions': (720, 720),
		'thumbnail_source_filesize': 116.18},
	'psd':{
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/psd.png',
		'thumbnail_path': ICONS_ROOT + '/psd.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/psd.png',
		'thumbnail_source_date': '2014-11-17 22:58:42',
		'thumbnail_source_dimensions': (512, 512),
		'thumbnail_source_filesize': 87.35},
	'rv': {
		'thumbnail_date': '2020-07-05 17:16:19',
		'thumbnail_fit': 'square',
		'thumbnail_origin': ICONS_ROOT + '/source/rv.png',
		'thumbnail_path': ICONS_ROOT + '/rv.png',
		'thumbnail_sizes': [(320, 320)],
		'thumbnail_source': ICONS_ROOT + '/source/rv.png',
		'thumbnail_source_date': '2020-07-05 17:16:15',
		'thumbnail_source_dimensions': (200, 200),
		'thumbnail_source_filesize': 28.65}
}
ASPECT_16_9 = '16:9'
ASPECT_SQUARE = 'square'

ENTITY_TYPE_ASPECT = dict((k, ASPECT_16_9)
                              for k in ('Project','Sequence','Scene','Shot','Take',
                                        'Version','Projetfile','PublishEvent'))
ENTITY_TYPE_ASPECT.update(dict((k, ASPECT_SQUARE)
                              for k in ('Asset','Assetfile','User')))


def entity_aspect_ratio(entity_type):
	if ENTITY_TYPE_ASPECT.get(entity_type) == ASPECT_16_9:
		aspect = ASPECT_16_9
	else:
		aspect = ASPECT_SQUARE
	return aspect


DEFAULT_THUMBNAILS = {
    'maya_file': {'filmstrip': {},
                  'thumbnail_date': '2016-04-26 17:12:24',
                  'thumbnail_fit': '16:9',
                  'thumbnail_origin': qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                  'thumbnail_path': qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                  'thumbnail_sizes': [(320, 180)],
                  'thumbnail_source_date': '2016-04-26 17:12:19',
                  'thumbnail_source_dimensions': (1679, 944),
                  'thumbnail_source_filesize': 126.8,
                  'default_thumbnail': True,
                  'default_thumbnail_category': 'maya_file'},

}
DEFAULT_THUMBNAIL_FILES = dict((os.path.basename(x['thumbnail_path']), x) for x in DEFAULT_THUMBNAILS.values())


##DEFAULT_THUMBNAIL_STRINGS = {
##    'maya': ("{'thumbnail_sizes': [(320, 180)], 'thumbnail_origin': 'bofaa_boffa.png',"
##             " 'thumbnail_source_date': '2016-04-26 17:12:19', 'default_thumbnail': True,"
##             " 'thumbnail_source': qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_1680.png',"
##             " 'thumbnail_source_filesize': 126.8, 'thumbnail_fit': '16:9',"
##             " 'thumbnail_path': qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',"
##             " 'thumbnail_source_dimensions': (1679, 944), 'filmstrip': {}, 'thumbnail_date': '2016-04-26 17:12:24'}")