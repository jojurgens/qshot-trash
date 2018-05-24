import os
import qconfig.environment as _env

PILLOW = False #os.getenv('USERNAME', 'jo')
IMAGEMAGICK = _env.getenv('IMAGEMAGICK_LOCAL', _env.getenv('IMAGEMAGICK', True), True, 'warn')

IMAGEMAGICK_FILETYPES = ['dng','exr']
"""Filetypes that Pillow can't handle"""

PRINT = False

FILEICONS_HACK = {'edl': {'thumbnail_sizes': [(256, 256)],
                              'thumbnail_origin': "S:/pipeline/qshot_storage2/misc/filetypes/edl.png",
                              'thumbnail_source_date': '2017-01-06 18:02:52',
                              'thumbnail_source': "S:/pipeline/qshot_storage2/misc/filetypes/edl.png",
                              'thumbnail_source_filesize': 12.76,
                              'thumbnail_fit': None,
                              'thumbnail_path': "S:/pipeline/qshot_storage2/misc/filetypes/edl.png",
                              'thumbnail_date': '2017-01-06 21:45:36',
                              'thumbnail_source_dimensions': (256, 256)},
                  'movie': {'thumbnail_date': '2017-01-06 18:05:16',
                            'thumbnail_fit': 'square',
                            'thumbnail_origin': 'S:/pipeline/qshot_storage2/attachments/solan3/Assetfile/14148/movie.png',
                            'thumbnail_path': 'S:/pipeline/qshot_storage2/attachments/solan3/Assetfile/14148/movie.png',
                            'thumbnail_sizes': [(256, 256)],
                            'thumbnail_source': 'S:/pipeline/qshot_storage2/attachments/solan3/Assetfile/14148/movie.png',
                            'thumbnail_source_date': '2014-05-20 12:00:27',
                            'thumbnail_source_dimensions': (256, 256),
                            'thumbnail_source_filesize': 39.84}}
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