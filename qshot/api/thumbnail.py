# -*- coding: utf-8-*-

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

import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL', env.getenv('IMAGEMAGICK', True), True, 'warn')

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

STORAGE_SERVER = 'S:/pipeline/qshot_storage/'




def create(entity=None, entity_type='', entity_id=None,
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
	LOG('%s, %s, %s' % (entity_type, id, source))
	if entity:
		entity_type = entity['entity_type']
		entity_id = entity['id']
	if not source: # clear thumbnail
		raise Exception('path not set')

	thumbdir, thumbfile, sizes = thumbnail_path(entity_type, entity_id, [target_width])
	target = thumbdir + thumbfile % target_width

	try:
		# TODO: Do æøå handling here!
		str(source)
	except Exception as err:
		message = (u'The selected image or a parent folder contains silly characters,\n'
		           u'such as æ, ø, å. Please rename it first.')
		if error_callback:
			error_callback('ÆØÅ',message)
			return False
		else:
			print message
			raise err

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify
	if not source.lower().endswith('.psd'):
		if not source_width:
			source_width, source_height = get_dimensions(source)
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


	convert = convert_image(source, target, fit,
	                        source_width, source_height,
	                        fill=entity_type=='User',
	                        rotate=rotate,
	                        target_width=target_width,
	                        target_height=target_height)

	if not convert:
		return

	size = get_dimensions(convert)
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
        'thumbnail_source_dimensions': (source_width, source_height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		if entity:
			entity = api.resolve_entity(entity_type, entity)
		else:
			entity = api.resolve_entity(entity_type, entity_id)

		# why do we need to copy source to qshot storage here?
		# Should be able to do as long as we have the entity__id, right?
		# well, we'll need the projectname as well
		source_copy = copy_source_image(entity_type, entity_id, source)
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


def convert_image(source, target, fit='16:9',
                  source_width=0, source_height=0,
                  target_width=0, target_height=0,
                  fill=None, crop=False, rotate=0,
                  errors='strict'):
	LOG('%s, %s, %s' % (source, target, fit))
	print 'convert_image(**%s)' % locals()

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
			image.convert(source, target, define = 'jpeg:size=720x720', flagstring = flagstring, overwrite = True, prnt=False)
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

			FLAGSTRING ="""
-thumbnail {size} -gravity center -background transparent -extent {extent} """[1:]
			FLAGSTRING = FLAGSTRING.format(**locals())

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



def get_dimensions(imagepath):
	info = image.identify(imagepath)
	return info['width'], info['height']
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height


def thumbnail_path2(entity_type='', id=None):
	# used by filmstrip
	return Path(STORAGE_SERVER + 'thumbnails/%s/%i/' % (entity_type, id))


def thumbnail_path(entity_type='', id=None, sizes=None, thumbnail=True,
                   placeholder='drop_image'):
	if id:
		thumbdir = (STORAGE_SERVER + 'thumbnails/',
		            '{entity_type}/{id}/'.format(**locals()))
		if thumbnail:
			return (thumbdir[0],
			        thumbdir[1] + 'thumbnail_%i.{0}',
			        sizes)
	elif placeholder:
		return (STORAGE_SERVER + 'placeholders/',
		        '%s_%%s.png' % placeholder, [290])
	return []


def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')


def copy_source_image(entity_type, entity_id, source):
	LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)

	if entity_type == 'Assetfile':
		source_backup = Path('S:/pipeline/qshot_storage/attachments',
		                     entity_type, entity_id, source.name)
	else:
		source_backup = Path('S:/pipeline/qshot_storage/thumbnail_source',
		                     entity_type, entity_id, source.name)

	source_exists = source!= '.' and source.exists()

	if source_exists and not source_backup.exists():
		try:
			source.copy(source_backup)
		except:
			print 'FAIL', ent, source
	elif not source_exists:
		print 'MISSING', source

	return source_backup



def version_thumbnails():
	import qshot.sql.model as m
	VERSIONS = m.Version.find(m.Version.path_thumbnail==None,
	                          m.Version.path_root.like('%hydro%'))
	for v in VERSIONS:
		source = v.pathXX() % (v.source_in + 24)
		if Path(source).exists():
			try:
				create(None, 'Version', v.id, source, ENTITY=v)
			except Exception as err:
				print 'ERROR', err
		else:
			source = v.pathXX() % (v.source_in)
			try:
				create(None, 'Version', v.id, source, ENTITY=v)
			except Exception as err:
				print 'ERROR', err
####		try:
####			str(f)
####			stem = f.stem
####		except:
####			#ff = f.decode('utf8')
####			f = f.encode(sys.getfilesystemencoding())
####			stem = f.split('/')[-1]
####			stem = '.'.join(stem.split('.')[:-1])
####
##		try:
##			str(f)
##			stem = f.stem
##		except:
##			stem = bytearray(f.stem, sys.getfilesystemencoding())
##			f = bytearray(f, sys.getfilesystemencoding())
##			#stem = f.split('/')[-1]
##			#stem = '.'.join(stem.split('.')[:-1])
##			#tempname = f.stem.encode('ascii', errors='@')
##
##				Path.write_bytes
##		width, height = get_dimensions(f)
##		import subprocess
##		target = 'C:/Users/joju/Desktop/psd/'+stem+'.png'
##		command = (bytearray('convert ') + f + \
##		           bytearray(' -thumbnail 300x300 -gravity center -background transparent -extent 300x300  ') + \
##		           target)
##		subprocess.Popen(u'convert %s -thumbnail 300x300 -gravity center -background transparent -extent 300x300   %s'\
##		                 % (f, target))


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
		#targetdir = thumbnail_path2('Assefile', ent.id)
		if not ent['path']:
			continue
		create(self = None,
		               entity_type = 'Assetfile',
		               id = ent['id'],
		               source = ent['path'],
		               fit = 'square',
		               target_width = 320,
		               target_height = 320,
		               format = 'png',
		               ENTITY=ent)


def clear_thumbnails(SELF, entities):
	entity_type = list(set([e['entity_type'] for e in entities]))
	if len(entity_type) != 1:
		raise Exception(str(entity_type))
	ids = [e['id'] for e in entities]

	import qshot.sql.model as m
	table = m.TABLES[entity_type[0]]
	records = table.find(table.id.in_(ids))
	for rec in records:
		rec._thumbnail = ''
	table.commit()
	SELF.GRID.reload(_caller='clear_thumbnails')


def refresh_thumbnails(SELF, entities, fit=None, rotate=0):
	die = False
	#if entities[0]['entity_type'] == 'Shot':
	#	entities
	if not len(set([e['entity_type'] for e in entities])) == 1:
		entities
	if not len(set([e['projectname'] for e in entities])) == 1:
		entities
	if entities[0]['entity_type'] == 'Version': # haha, incompetent
		import qshot.gui.thumbnail.filmstrip as filmstrip
		reload(filmstrip)
		filmstrip.do_filmstrip_lalala(entities[0]['entity_type'],
		                              refresh = True,
		                              rotate = rotate,
		                              versions = entities)
		return

	for ent in entities:
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['_thumbnail']\
##		   or not Path(ent['path_thumbnail_source']).exists():
##			continue
		thumbnail = ent['thumbnail']
		if ent['entity_type'] == 'Assetfile':
			thumbnail_source = Path(ent['path'])
			if not thumbnail_source.exists():
				thumbnail_source = Path(ent['path_origin'])
			import qshot.gui.thumbnail.thumbnail as thumbnail
			thumbnail.create(None, 'Assetfile', ent['id'],
			                         source = thumbnail_source,
			                         fit = fit,
			                         save_to_database = True)
			return
			#from qshot.sql.model import Assetfile
			#record = Assetfile.find(Assetfile.id==ent['id'])

		source_origin = Path(thumbnail.get('thumbnail_origin',
		                                   thumbnail.get('thumbnail_origin',
		                                                 thumbnail.get('source'))))
		source_path   = Path(thumbnail.get('thumbnail_source',
		                                   thumbnail.get('thumbnail_source',
		                                                 thumbnail.get('thumbnail_path'))))

		if fit:
			source = source_path
		else:
			if '%' in source_origin and 'thumbnail_sourceframe' in thumbnail:
				source_origin = Path(source_origin % (thumbnail['thumbnail_sourceframe'],
				                                      thumbnail['ext']))
			if source_origin.exists():
				source = source_origin
			else:
				if not source_path.exists():
					continue
				source = source_path

		if not fit:
			if 'thumbnail_fit' in thumbnail:
				fit = thumbnail['thumbnail_fit']
			elif SELF:
				fit = ('','square')[SELF.page_type in ('Asset','User')]# move to config
				if SELF.page_type=='Project':
					fit = '16:9'
			#source = thumbnail

		#import qshot.gui.thumbnail.thumbnail as qthumb
		#reload(qthumb)

		create(SELF,
		       entity_type = ent['entity_type'],
		       entity_id = ent['id'],
		       source = source,
		       fit = fit,
		       rotate = rotate,
		       thumbnail_data = thumbnail)
##		except OSError as err:
##			prinxt err
		if die:
			break



def refresh_thumbnails2(entity_type, entities, fit=None, rotate=0):
	entities = api.resolve(entity_type, entities)

	if entity_type == 'Version': # haha, incompetent
		import qshot.gui.thumbnail.filmstrip as filmstrip
		reload(filmstrip)
		filmstrip.do_filmstrip_lalala('Version',
		                              refresh = True,
		                              rotate = rotate,
		                              versions = entities)
		return

	for ent in entities:
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['_thumbnail']\
##		   or not Path(ent['path_thumbnail_source']).exists():
##			continue
		thumbnail = ent['thumbnail']
		if ent['entity_type'] == 'Assetfile':
			thumbnail_source = Path(ent['path'])
			if not thumbnail_source.exists():
				thumbnail_source = Path(ent['path_origin'])
			import qshot.gui.thumbnail.thumbnail as thumbnail
			thumbnail.create(None, 'Assetfile', ent['id'],
			                         source = thumbnail_source,
			                         fit = fit,
			                         save_to_database = True)
			return
			#from qshot.sql.model import Assetfile
			#record = Assetfile.find(Assetfile.id==ent['id'])

		source_origin = Path(thumbnail.get('thumbnail_origin',
		                                   thumbnail.get('thumbnail_origin',
		                                                 thumbnail.get('source'))))
		source_path   = Path(thumbnail.get('thumbnail_source',
		                                   thumbnail.get('thumbnail_source',
		                                                 thumbnail.get('thumbnail_path'))))

		if fit:
			source = source_path
		else:
			if '%' in source_origin and 'thumbnail_sourceframe' in thumbnail:
				source_origin = Path(source_origin % (thumbnail['thumbnail_sourceframe'],
				                                      thumbnail['ext']))
			if source_origin.exists():
				source = source_origin
			else:
				if not source_path.exists():
					continue
				source = source_path

		if not fit:
			if 'thumbnail_fit' in thumbnail:
				fit = thumbnail['thumbnail_fit']
			elif SELF:
				fit = ('','square')[entity_type in ('Asset','User')]# move to config
				if SELF.page_type=='Project':
					fit = '16:9'
			#source = thumbnail

		#import qshot.gui.thumbnail.thumbnail as qthumb
		#reload(qthumb)

		create(None,
		       entity_type = entity_type,
		       entity_id = ent['id'],
		       source = source,
		       fit = fit,
		       rotate = rotate,
		       thumbnail_data = thumbnail)
##		except OSError as err:
##			prinxt err


def refresh_thumbnails_command(entity_type, entities, fit=None, rotate=0):
	args = locals().copy()
	args['entities'] = [e['id'] for e in entities]
	this = __file__.replace('.pyc','.py')
	cmd = 'c:/python26/python.exe %s refresh_thumbnails2 "%s"' % (this, args)
	print cmd
	import subprocess
	process = subprocess.Popen(cmd, shell=True)


if __name__=='__main__':
	if len(sys.argv)>1:
		if sys.argv[1] == 'refresh_thumbnails2':
			args = eval(sys.argv[2])
			print args
			refresh_thumbnails2(**args)

####	{
####	    'entity_type': 'Assetfile',
####	    'fancy_return': 'DECREPATED',
####	    'fit': 'square',
####	    'format': '',
####	    'id': 4115L,
####	    'save_to_database': False,
####	    'self': None,
####	    'source': u'D:/Google Drive/pix_SATAN/art/man ray 1926 noir et blanche b fb.jpg',
####	    'target_height': 320,
####	    'target_width': 320,
####	    'thumbnail_data': None,
####	    'widget': None}
##	args = {'entity_type': 'Shot',
##	        'fit': '16:9',
##	        'entity_id': 17513,
##	        'save_to_database': True,
##	        'source': u'D:/Google Drive/pix_SATAN/art/moholynagy3 17-516.gif',
##	        'target_height': 180,
##	        'target_width': 320}
##	args = {'entity_type': 'Asset',
##	        'entity_id': 4216,
##	        'save_to_database': True,
##	        'source': u'D:/Google Drive/pix_SATAN/art/moholynagy3 17-516.gif',
##	        'target_height': 320,
##	        'target_width': 320}
##	create(**args)