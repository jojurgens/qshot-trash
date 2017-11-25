import os
DEFAULT_THUMBNAILS = {
    'maya_file': {'filmstrip': {},
                  'thumbnail_date': '2016-04-26 17:12:24',
                  'thumbnail_fit': '16:9',
                  'thumbnail_origin': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                  'thumbnail_path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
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
##             " 'thumbnail_source': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_1680.png',"
##             " 'thumbnail_source_filesize': 126.8, 'thumbnail_fit': '16:9',"
##             " 'thumbnail_path': 'S:/pipeline/qshot_storage2/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',"
##             " 'thumbnail_source_dimensions': (1679, 944), 'filmstrip': {}, 'thumbnail_date': '2016-04-26 17:12:24'}")


# This is used while debugging batch convert jobs
_ERRORS = {
    'filmstrip source missing': [],
    'thumbnail source missing': [],
    'ImageMagickError': []
}

ERROR_HANDLING = 'ignore' # 'report', 'strict, 'ignore'

"""
High quality porn for everyone - no, not you, Raymond!

http://www.imagemagick.org/discourse-server/viewtopic.php?f=22&t=18514
If you care about the overall quality of a destructively
compressed jpeg, a reasonable thing to do is to compare the visual
quality for a fixed final image size. In the following, I omitted the
final sharpening step. The lanczoses are pretty sharp to start with,
and sharpening makes the final file larger and also introduces more
"JPEG ringing" around sharp interfaces.
"""

# speed tests, different image formats
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.png', prnt=False)
##	prinxt 'png',sec2str(time.time()-tm)
##pngtot = time.time()-TM
##
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.jpg', prnt=False)
##	prinxt 'jpg',sec2str(time.time()-tm)
##jpgtot = time.time()-TM
##
##sourcedir, destdir = Path(r'C:\blur'), Path(r'C:\blur\png')
##TM = time.time()
##for f in sourcedir.listdir('*.png'):
##	tm = time.time()
##	convert(f, destdir/f.stem+'.tif', c='lzw', prnt=False)
##	prinxt 'tif',sec2str(time.time()-tm)
##tiftot = time.time()-TM
##
##prinxt 'png', pngtot
##prinxt 'jpg', jpgtot
##prinxt 'tif', tiftot
##
####TM = time.time()
####for f in sourcedir.listdir('*.png'):
####	tm = time.time()
####	convert(f, destdir/f.stem+'.tga', prnt=False)
####	prinxt 'tga',sec2str(time.time()-tm)
####prinxt 'png', pngtot
####prinxt 'tga',time.time()-TM