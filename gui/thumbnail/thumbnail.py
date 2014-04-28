# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui
import qshot.sql.model as m
from qshot.lib.qpath import Path

import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL', env.getenv('IMAGEMAGICK', True), True, 'warn')

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

STORAGE_SERVER = 'S:/pipeline/qshot_storage/'


def thumbnail_path2(entity_type='', id=None):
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


def ASSETFILE_DROP(self, dropped):
	LOG(dropped)
	from qshot.sql.model import Assetfile
	files = []
	records = []

	for f in dropped:
		try:
			str(f)
		except:
			print 'UNICODE ERROR'
			continue

		f = Path(f)
		# Make database entry *before* creating thumbnail. We'll need to know the
		# database id when saving the thumbnail, and the gui will update faster
		args = dict(
			code          = f.stem,
		    path          = f.str.replace('\\','/'),
		    #asset_id      = self.ENTITY['id'],
		    #project_id    = self.ENTITY['project_id'],
		    link_type     = self.ENTITY['entity_type'],
		    file_created  = f.created().datetime,
		    file_modified = f.created().datetime,
		    file_size     = f.size(),
		    file_size_pretty = f.size_pretty(),
		)

		if self.ENTITY['entity_type']=='Asset':
			args['asset_id'] = self.ENTITY['id']
		elif self.ENTITY['entity_type']=='Project':
			args['project_id'] = self.ENTITY['id']

		record = Assetfile(**args)
		Assetfile.session.add(record)
		records.append(record)

	Assetfile.commit()
	#self.load([self.ENTITY], force=True, clear=False)

	# create thumbnails and add to database records
	for record in records:
		f = Path(record.path)
		# todo: most of the save_thumbnail() stuff isnt needed here, should use convert_thumbnail()
		thumb = save_thumbnail(None, 'Assetfile', record.id,
		                       source = record['path'],
		                       fit='square',
		                       save_to_database = False)
		thumb.pop('thumbnail', None)
		thumb.pop('filmstrip', None)
##		print thumb['thumbnail']
##		thumbnail = {
##		    'thumbnail_path': thumb['thumbnail_path'],
##		    'thumbnail_date': Path(thumb['thumbnail_path']).modified().str,
##		    'thumbnail_sizes': [thumb['thumbnail_sizes']],
##		    'thumbnail_source_origin': str(f).replace('//','/'),
##		    'thumbnail_source_path': str(f).replace('//','/'),
##		    'thumbnail_source_dimensions': thumb['thumbnail_source_dimensions'],
##		    'thumbnail_source_filesize': f.size_kb(),
##		    'thumbnail_source_date': f.modified().str
##		}
		record._thumbnail = str(thumb)
	record.commit()
	self.load([self.ENTITY], force=True, clear=False)
	#QtGui.QApplication.processEvents()

##		    'thumbnail_source_origin': str(f).replace('//','/'),
##		    'thumbnail_source_path': str(source_backup).replace('//','/'),



##		print args
##		assetfile = Assetfile(**args)
##		Assetfile.session.add(assetfile)
##		files.append(assetfile)
##
##	Assetfile.commit()
##	self.load([self.ENTITY], force=True, clear=False)
##
##	for f in files:
##		save_thumbnail(None, 'Assetfile', f.id, f.path,
##		               fit='square', widget=None)
##		self.load([self.ENTITY], force=True, clear=False)
##		QtGui.QApplication.processEvents()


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



def save_thumbnail(self, entity_type, id=None, source='', fit='width',
                   widget=None, target_width=320, target_height=320,
                   ENTITY=None, format='',
                   thumbnail_data=None, save_to_database=True,
                   fancy_return='DECREPATED'):
	LOG('%s, %s, %s' % (entity_type, id, source))
	if not source: # clear thumbnail
		raise Exception('path not set')

	thumbdir, thumbfile, sizes = thumbnail_path(entity_type, id, [target_width]) # oh darn, was saving everything to Project
	target = thumbdir + thumbfile % target_width

	try:
		str(source)
	except Exception as err:
		# TODO: DO ÆØÅ  HANDLING HERE!
		if widget:
			QtGui.QMessageBox.critical(widget, u'ÆØÅ',
				    (u'The selected image or a parent folder contains silly characters,\n'
				     u'such as æ, ø, å. Please rename it first.'),
				    QtGui.QMessageBox.Ok)
			return False
		else:
			raise err

	# i THINK this is decrepated
##	thumb_tpl = '%s%s|%s' % (thumbdir, thumbfile, ','.join(map(str, sizes)))

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify
	if not source.lower().endswith('.psd'):
		width, height = get_dimensions(source)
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

##	if Path(target).parent.exists():
##		print 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]


	import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
	reload(thumbnail_scratch)
	convert = thumbnail_scratch.convert_thumbnail(self, source, target, fit,
	                            width, height, fill=entity_type=='User',
	                            target_width=target_width, target_height=target_height)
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
        'thumbnail_source_origin': str(source).replace('//','/'),
        'thumbnail_source_path': str(source).replace('//','/'),
        'thumbnail_source_dimensions': (width, height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		if ENTITY is None and id:
			# remove this? shouldnt save directly from here
			table = m.TABLES[entity_type]
			ENTITY = table.query().filter(table.id==id).one()

			#source_copy = copy_source_image(entity_type, ENTITY.id, source)
			#thumbnail_data['thumbnail_source_path'] = str(source_copy).replace('//','/')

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
		    [[ENTITY.ID, 'thumbnail', thumbnail_data]])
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
	#print pprint.pformat(thumbnail_data)
	return thumbnail_data




def get_dimensions(imagepath):
	pixmap = QtGui.QPixmap(imagepath)
	width = pixmap.width()
	height = pixmap.height()
	return width, height

def copy_source_image(entity_type, entity_id, source):
	LOG('%s, %s, %s' % (entity_type, id, source))
	source = Path(source)
	source_backup = Path(r'S:\pipeline\qshot_storage\thumbnail_source', entity_type, entity_id, source.name)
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
	#VERSIONS = m.Version.find(m.Version.projectname==u'pelle2',
	#                          m.Version.code.like(u'q019%'))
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

"""
def save_thumbnail(self, entity_type, id, source, fit='width', widget=None,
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
		save_thumbnail(self = None,
		               entity_type = 'Assetfile',
		               id = ent['id'],
		               source = ent['path'],
		               fit = 'square',
		               target_width = 320,
		               target_height = 320,
		               format = 'png',
		               ENTITY=ent)
	entities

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
##			print err
##		if die:
##			break
##

if __name__=='__main__':
	app = QtGui.QApplication([])
	__fix_photoshop_thumbnails()
##	import sys
##	app = QtGui.QApplication([])
##	#version_thumbnails()
##	##	source = r"N:\solan\footage\q012.0\shots\q012.0_s008.0\output_comp\v001\q012.0_s008.0_comp_v001.0001.jpeg"
##	##	target = r"N:\solan\footage\q012.0\shots\q012.0_s008.0\output_comp\v001\thumbnail.jpeg"
##	##	width, height = get_dimensions(source)
##	files = Path(r'C:\Users\joju\Desktop\psd').files('*.psd')
##	files = sorted(files, key=lambda x: x.lower())
##	for f in files:
##		try:
##			str(f)
##		except:
##			continue
##		#psdlayer = ''
##		#if f.ext.lower() == '.psd':
##		#	psdlayer = '[0]'
##		c = convert_thumbnail(None, f, 'C:/Users/joju/Desktop/psd/'+f.stem+'.png',
##		                      fit='square', fill=True,
##		                      target_width=320, target_height=320)
##		c



if __name__=='__main__':
	app = QtGui.QApplication([])
	f = r"C:\Users\joju\Desktop\psd\ap_halvorsen og bondevik.psd"
	width, height = get_dimensions(f)
	convert_thumbnail(None, f, r"C:\Users\joju\Desktop\psd\ap_halvorsen og bondevik.png",
		                      fit='square', fill=True,
		                      source_width=width, source_height=height,
		                      target_width=320, target_height=200,
		                      )
	123