# -*- coding: utf-8-*-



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


def photoshop_jalla_balla(entities):
	from qshot.sql.model import Assetfile
	entities = Assetfile.find(Assetfile.id.in_([e['id'] for e in entities]))
	for entity in entities:
		entity.path_thumbnail = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/fileicons/photoshop_file_%i.png|320'
	Assetfile.commit()


import time
import qshot
from qshot.qt import QtCore, QtGui
import qshot.sql.model as m
from qshot.lib.qpath import Path
import qshot._shameful_hacks as shame

import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL', env.getenv('IMAGEMAGICK', True), True, 'warn')

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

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
import qshot._shameful_hacks as shame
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
	thumbpath = shame.thumbnail_path_2015(entity['entity_type'],
	                                entity['projectname'],
	                                entity['id'],
	                                source)
	target = thumbpath['path'] % target_width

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
	converted = convert.convert_imagemagick_thumbnail_25(**args)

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
		source_copy = shame.copy_source_image_th25(entity_type, entity_id, source)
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

def copy_source_image_th25(*args, **kwargs):
	return shame.copy_source_image_th25(*args, **kwargs)

# maybe optional? use Qt if iamge is already loaded in gui
##	pixmap = QtGui.QPixmap(imagepath)
##	width = pixmap.width()
##	height = pixmap.height()
##	return width, height


class Thumbnail(QtGui.QPushButton):
	received_drop  = QtCore.pyqtSignal(unicode)
	def __init__(self, parent=None, entity_type=''):
		super(Thumbnail, self).__init__(parent)
		self.entity_type = entity_type
		self.id = -666
		self.source_file = None

		self.setMinimumWidth(292)
		self.setMinimumHeight(165)
		self.setMaximumHeight(292)
		self.setMaximumWidth(165)
		self.setAcceptDrops(True)
		self.setIconSize(QtCore.QSize(290, 163))

	def setImage(self, path):
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(path))
		self.setIcon(icon1)
		QtGui.QApplication.processEvents()


	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.received_drop.emit(l[0])
		#self.setImage(l[0])


def SAVE_MOVIE(entity_type, entity, movie, commit=True, set_frame_length=False):
	table = m.TABLES[entity_type]
	if isinstance(entity, (int,long)):
		m.Shot.commit()
		entity = table.find_one(table.id==entity) # precommit=True
	thumbnail = entity.thumbnail
	import fnmatch
	if fnmatch.fnmatch(movie, '*users*temp*movieclipping*mov'):
		raise Exception('Please set the in and out points in the Quicktime movie\n'
		                'to the same frame (just press I and O)')

	if not thumbnail:
		raise Exception('That didnt work. You need to add the thumbnail first')

	# Cannot change original thumnail dict; it will remain the same in SQL Record class
	# need setter and getter
	thumbnail = thumbnail.copy()
	thumbnail.pop('thumbnail',None)
	thumbnail.pop('filmstrip',None)

	if entity['projectname']=='rulletrappen':
		thumbnail['movie'] = {
		    'path': movie,
		    'width': 1280,
		    'height': 720}
	else:
		import qshot.lib.video as video
		info = video.MediaInfo(movie)

		thumbnail['movie'] = {
			'path': movie,
			'width': info['width'],
			'height': info['height'],
			'frames': info['frames'],
			'frame_rate': info['frame_rate'],
	}

	if (entity_type=='Sequence' or 'solan2' in entity.projectname):
		entity.cut_duration = info['frames']
		entity.fps = info['frame_rate']

	entity.movie_date = Path(movie).modified()
	entity._thumbnail = str(thumbnail) # todo: thumbnail setter
	entity._thumbnail_decoded = None
	if commit:
		entity.commit()
	return thumbnail


	#except:
	#	thumbnail['movie'] = {'path': thumbail, 'width': None, 'height': None}
"""



	SHOTS = m.Shot.find(m.Shot.projectname=='rulletrappen')
	for s in SHOTS:
		path = 'N rulletrappen/editorial/sequences/%s/shots/%s_anim.mov'\
		    % (s.seqname, s.code)
			print SAVE_MOVIE('Shot', s, path, commit=False, set_frame_length=False)
	m.Shot.commit()


if __name__=='__main__':

	import qshot.sql.events
	qshot.sql.events.NO_EVENTS = True

##	SOLAN_SHOTS = m.Shot.find(m.Shot.projectname=='solan2',
##	                          m.Shot._thumbnail!=None)
##	for s in SOLAN_SHOTS:
##		import datetime
##		thumb = eval(s._thumbnail)
##		if 'movie' not in thumb:
##			print s
##		else:
##			movie = Path(thumb['movie']['path'])
##			print movie
####		date = movie.modified()
####		thumb['movie']['date'] = str(date)
####		s.movie_date = str(date)
####		s._thumbnail = str(thumb)
####		prinxt s, s.movie_date
####		movie
####	m.Shot.commit()

##	SHOTS = m.Shot.find(m.Shot.projectname=='pelle2')
##	for s in SHOTS:
##		print s.code, s.cut_in, s.cut_out
##		if 'movie' in s.thumbnail:
##			continue
##		path = "N:/pelle2/edit/sequences/%s/shots/comp/%s_comp.mov"\
##		    % (s.seqname, s.code)
##		if Path(path).exists():
##			print SAVE_MOVIE('Shot', s, path, commit=False, set_frame_length=False)
##	m.Shot.commit()

	SHOTS = m.Shot.find(m.Shot.projectname=='solan')
	for s in SHOTS:
		if not s._thumbnail:
			continue
		if 'movie' in s.thumbnail:
			continue
		path = "N:/solan/editorial/reels/assets/%s_comp.mov"\
		    % (s.code)
		if Path(path).exists():
			print SAVE_MOVIE('Shot', s.id, path, False)
		else:
			print 'MISSING', path
	m.Shot.commit()
"""

def save_thumbnail(self, entity_type, projectname, id=None, source='', fit='width', rotate=0,
                   widget=None, target_width=320, target_height=320,
                   ENTITY=None, format='',
                   thumbnail_data=None, save_to_database=True,
                   fancy_return='DEPRECATED'):
	raise qshot.FUCK_THIS_SHIT('go to hell')
	LOG('%s, %s, %s' % (entity_type, id, source))
	import qshot.config as CONFIG # breakpoint 2016-01-19

	if CONFIG.IS_DEV:
		import qshot.api.thumbnail as api_thumbnail
		thumb = api_thumbnail.create(entity=ENTITY,
		                             entity_type=entity_type,
		                             entity_id=id,
		                             source=source,
		                             fit=fit, rotate=rotate,
		                             target_width=target_width,
		                             target_height=target_height,
		                             format=format,
		                             thumbnail_data=thumbnail_data,
		                             save_to_database=save_to_database)
		return thumb

	if not source: # clear thumbnail
		raise Exception('path not set')
	if entity_type != 'Note':
		entity_type # breakpoint 2015-10-27

	thumbpaths = shame.thumbnail_path_2015(entity_type, projectname, id, source)
	target = thumbpaths['path'] % target_width

	try:
		str(source)
	except Exception as err:
		# TODO: DO ÆØÅ  HANDLING HERE!
		if not isinstance(widget, QtGui.QWidget):
			if hasattr(self, 'widget'):
				widget = self.widget

		if widget:
			QtGui.QMessageBox.critical(widget, u'ÆØÅ',
				    (u'The selected image or a parent folder contains silly characters,\n'
				     u'such as æ, ø, å. Please rename it first.'),
				    QtGui.QMessageBox.Ok)
			return False
		else:
			raise err

	# i THINK this is deprecated
##	thumb_tpl = '%s%s|%s' % (thumbdir, thumbfile, ','.join(map(str, sizes)))

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify
	if not source.lower().endswith('.psd'):
		width, height = __get_dimensions(source)
	else:
		if fit!= 'square':
			print 'Dont know width/height'
		width, height = 0, 0

	if format:
##		thumb_tpl = thumb_tpl.format(format) # need transparency, so silly
		target    = target.format(format)
	else:
		if fit=='square' and width != height:
##			thumb_tpl = thumb_tpl.format('png') # need transparency, so silly
			target    = target.format('png')
		else:
##			thumb_tpl = thumb_tpl.format('jpg')
			target    = target.format('jpg')

	import qshot.thumbnail.convert as tconvert
	args = dict(source=source, target=target, fit=fit,
	            source_width = width,
	            source_height = height,
	            target_width = target_width,
	            target_height = target_height,
	            fill = entity_type=='User',
	            rotate = rotate)
	convert = tconvert.convert_imagemagick_thumbnail_25(**args)

##	if Path(target).parent.exists():
##		prinxt 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]


# HANDLE FFMPEG CRASH HERE?
##	import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
##	reload(thumbnail_scratch)
##	convert = thumbnail_scratch.convert_thumbnail(self, source, target, fit,
##                                                  width, height, fill=entity_type=='User',
##                                                  target_width=target_width,
##	                                              target_height=target_height,
##	                                              rotate=rotate)

	if not convert:
		return

	size = __get_dimensions(convert)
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
        'thumbnail_source_dimensions': (width, height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		if ENTITY is None and id:
			# remove this? shouldnt save directly from here
			table = m.TABLES[entity_type]
			ENTITY = table.query().filter(table.id==id).one()

			source_copy = shame.copy_source_image_th25(entity_type, projectname,
			                                           ENTITY.id, source)
			thumbnail_data['thumbnail_source'] = str(source_copy).replace('//','/')

		if ENTITY is not None:
			ENTITY._thumbnail = str(thumbnail_data)
			ENTITY.session.commit()

		# do in caller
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

	# do in caller
	if self is not None and hasattr(self, 'GRID'):
		self.GRID.inject2(
		    [[ENTITY.ID, 'thumbnail', str(thumbnail_data)]])
##		# hacky: inject directly if this in dropped into grid; emit signal if
##		# this is dropped on thumbnail box in details pane
##		self.GRID.INJECT_PROJECT_CHANGES_LALALA([
##			(ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
##			(ENTITY.ID, 'path_thumbnail', source)])
	elif widget:
		self._sig_detailpage_save_updates.emit([
		    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		    (ENTITY.ID, 'path_thumbnail', source)])

##	thumbnail_data['thumbnail'] = dict((k.replace('thumbnail_',''),v) \
##	                                   for k,v in thumbnail_data.items() \
##	                                   if k.startswith('thumbnail_'))
##	thumbnail_data['thumb_template'] = thumb_tpl

	import pprint
	print pprint.pformat(thumbnail_data)
	return thumbnail_data


def __get_dimensions(imagepath):
	pixmap = QtGui.QPixmap(imagepath)
	width = pixmap.width()
	height = pixmap.height()
	return width, height

def version_thumbnails():
	#VERSIONS = m.Version.find(m.Version.projectname==u'pelle2',
	#                          m.Version.code.like(u'q019%'))
	raise qshot.FUCK_THIS_SHIT('go to hell')
	VERSIONS = m.Version.find(m.Version.path_thumbnail==None,
	                          m.Version.path_root.like('%hydro%'))
	for v in VERSIONS:
		source = v.pathXX() % (v.source_in + 24)
		if Path(source).exists():
			try:
				save_thumbnail(None, 'Version', v.id, source, ENTITY=v)
			except Exception as err:
				print 'ERROR', err
		else:
			source = v.pathXX() % (v.source_in)
			try:
				save_thumbnail(None, 'Version', v.id, source, ENTITY=v)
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
##	convert_thumbnail(None, f, temptarget,
##	                  fit='square', fill=True,
##	                  target_width=target_width, target_height=target_height,
##	                  )
##	result_files = tempdir.files('*'+target.ext)
##	result_files = sorted(result_files)
##	if len(result_files)>1:
##		target = target.parent /  target.stem+'_LAYER0' +target.ext
##	result_files[0].copy(target, overwrite=True)



##		source
####		target = ent['path_thumbnail']
####		if not target:
####			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
##		if not ent['path_thumbnail_source']\
##		   or not Path(ent['path_thumbnail_source']).exists():
##			continue
##
##		try:
##			save_thumbnail(SELF,
##		               entity_type = ent['entity_type'],
##		               id=ent['id'],
##		               source = ent['path_thumbnail_source'],
##		               fit = 'square')
##		except OSError as err:
##			prinxt err
##		if die:
##			break
##

##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	__fix_photoshop_thumbnails()
####	import sys
####	app = QtGui.QApplication([])
####	#version_thumbnails()
####	##	source = r"N:\solan\footage\q012.0\shots\q012.0_s008.0\output_comp\v001\q012.0_s008.0_comp_v001.0001.jpeg"
####	##	target = r"N:\solan\footage\q012.0\shots\q012.0_s008.0\output_comp\v001\thumbnail.jpeg"
####	##	width, height = __get_dimensions(source)
####	files = Path(r'C:\Users\joju\Desktop\psd').files('*.psd')
####	files = sorted(files, key=lambda x: x.lower())
####	for f in files:
####		try:
####			str(f)
####		except:
####			continue
####		#psdlayer = ''
####		#if f.ext.lower() == '.psd':
####		#	psdlayer = '[0]'
####		c = convert_thumbnail(None, f, 'C:/Users/joju/Desktop/psd/'+f.stem+'.png',
####		                      fit='square', fill=True,
####		                      target_width=320, target_height=320)
####		c
##
##
##
##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	f = r"C:\Users\joju\Desktop\psd\ap_halvorsen og bondevik.psd"
##	width, height = __get_dimensions(f)
##	convert_thumbnail(None, f, r"C:\Users\joju\Desktop\psd\ap_halvorsen og bondevik.png",
##		                      fit='square', fill=True,
##		                      source_width=width, source_height=height,
##		                      target_width=320, target_height=200,
##		                      )
##	123


# some kind of filmnstrip cleanup shit:
##import time
##import datetime
##from qshot import Path
##from qshot.sql.model import Shot, Version
####THUMBS = {}
####version_thumbs = Version.find(Version._thumbnail!=None)
####for v in version_thumbs:
####	thumb = eval(v._thumbnail)
####	THUMBS[v.code] = thumb
####	thumb['VERSION'] = v
####error = [t for t in THUMBS.values() if t.get('errors')]
####no_filmstrip = [t for t in THUMBS.values() if not t['filmstrip_path']]
####no_thumbnail = [t for t in THUMBS.values() if not t['thumbnail_path']]
####no_nothing = [t for t in THUMBS.values() \
####              if not t['thumbnail_path'] and not t['filmstrip_path']]
####no_one_thing = [t for t in THUMBS.values() \
####                if (not t['thumbnail_path'] or not  t['filmstrip_path'])\
####                and not (not t['thumbnail_path'] and not  t['filmstrip_path'])]
####
######tm = time.time()
######version_thumbs2 = Version.query(Version._thumbnail).filter(Version._thumbnail!=None).all()
######prinxt round(time.time()-tm, 4)
####
####
####for version, thumb in no_nothing:
####	version._thumbnail=None
####	version.shot._thumbnail = None
####Version.commit()
##
##"""
##shots = Shot.find(Shot.projectname=='hydro_seeds', Shot._thumbnail!=None, joinedload=['versions','tasks'])
##THINGS = []
##for s in shots:
##	versions_by_step, tasks_by_step = {},{}
##	for v in s.versions:
##		step = v.step
##		versions_by_step.setdefault(step, [])
##		versions_by_step[step].append(v)
##	for step, versions in versions_by_step.items():
##		versions_by_step[step] = sorted(versions, key=lambda x: x.master)
##
##	for t in s.tasks:
##		step_version = versions_by_step.get(t.step)
##		if step_version:
##			t._thumbnail = step_version[-1]._thumbnail
##	THINGS.append([s, versions_by_step, tasks_by_step])
##"""
##
##
##
##shots = Shot.find(Shot.projectname=='hydro_seeds', Shot._thumbnail!=None, joinedload=['versions','tasks'])
##THINGS = []
##for s in shots:
##	versions_by_step, tasks_by_step = {},{}
##	for v in s.versions:
##		step = v.step
##		versions_by_step.setdefault(step, [])
##		versions_by_step[step].append(v)
##	for step, versions in versions_by_step.items():
##		versions_by_step[step] = sorted(versions, key=lambda x: x.master)
##
##	for t in s.tasks:
##		step_version = versions_by_step.get(t.step)
##		if step_version:
##			t._thumbnail = step_version[-1]._thumbnail
##	THINGS.append([s, versions_by_step, tasks_by_step])
##
##
##
##shots
##
##