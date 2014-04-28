# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui
import qshot.sql.model as m
from qshot.lib.qpath import Path

STORAGE_SERVER = 'S:/pipeline/qshot_storage/'
STORAGE_LOCAL  = 'c:/qvisten_pipeline/qshot/'


import qconfig.environment as env
IMAGEMAGICK = env.getenv('IMAGEMAGICK_LOCAL', env.getenv('IMAGEMAGICK', True), True, 'warn')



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
	from qshot.sql.model import Assetfile
	files = []
	for f in dropped:
		try:
			str(f)
		except:
			print 'UNICODE ERROR'
			continue

		f = Path(f)
		args = dict(
			code          = f.stem,
		    path          = f.str.replace('\\','/'),
		    #asset_id      = self.ENTITY['id'],
		    #project_id    = self.ENTITY['project_id'],
		    link_type     = self.ENTITY['entity_type'],
		    file_created  = f.created().datetime,
		    file_modified = f.created().datetime,
		    file_size     = f.size(),
		    file_size_pretty = f.size_pretty())

		if self.ENTITY['entity_type']=='Asset':
			args['asset_id'] = self.ENTITY['id']
		elif self.ENTITY['entity_type']=='Project':
			args['project_id'] = self.ENTITY['id']

		print args
		assetfile = Assetfile(**args)
		Assetfile.session.add(assetfile)
		files.append(assetfile)

	Assetfile.commit()
	self.load([self.ENTITY], force=True, clear=False)

	for f in files:
		save_thumbnail(None, 'Assetfile', f.id, f.path,
		               fit='square', widget=None)
		self.load([self.ENTITY], force=True, clear=False)
		QtGui.QApplication.processEvents()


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



def save_thumbnail(self, entity_type, id, source, fit='width', widget=None,
                   target_width=320, target_height=320,
                   ENTITY=None, fancy_return=False, format=''):
	"""
	C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe
	-define jpeg:size=640x480
	"C:\Users\joju\SkyDrive\pix\Giorgio_Vasari_-_The_battle_of_Marciano_in_Val_di_Chiana_-_Google_Art_Project.jpg"     -auto-orient     -thumbnail 300x  -gravity center -extent 300^x180   S:/pipeline/qshot_storage/thumbnails/Project/357/thumbnail_320.jpg
	"""
	if not source: # clear thumbnail
		raise Exception('path not set')

	thumbdir, thumbfile, sizes = thumbnail_path(entity_type, id, [target_width]) # oh darn, was saving everything to Project
	target = thumbdir + thumbfile % target_width

	try:
		str(source)
	except Exception as err:
		# TODO: DO ÆØÅ  HANDLINGE HERE!
		if widget:
			QtGui.QMessageBox.critical(widget, u'ÆØÅ',
				    (u'The selected image or a parent folder contains silly characters,\n'
				     u'such as æ, ø, å. Please rename it first.'),
				    QtGui.QMessageBox.Ok)
			return False
		else:
			raise err


	thumb_tpl = '%s%s|%s' % (thumbdir, thumbfile, ','.join(map(str, sizes)))

	# get width/height of source image
	# TODO: Option to use Qt or ImageMagick	identify
	if not source.lower().endswith('.psd'):
		width, height = get_dimensions(source)
	else:
		if fit!= 'square':
			print 'Dont know width/height'
		width, height = 0, 0

	if format:
		thumb_tpl = thumb_tpl.format(format) # need transparency, so silly
		target    = target.format(format)
	else:
		if fit=='square' and width != height:
			thumb_tpl = thumb_tpl.format('png') # need transparency, so silly
			target    = target.format('png')
		else:
			thumb_tpl = thumb_tpl.format('jpg')
			target    = target.format('jpg')

##	if Path(target).parent.exists():
##		print 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]

	convert = convert_thumbnail(self, source, target, fit, width, height,
	                            fill=entity_type=='User',
	                            target_width=target_width, target_height=target_height)
	if not convert:
		return

	if ENTITY is None:
		table = m.TABLES[entity_type]
		ENTITY = table.query().filter(table.id==id).one()

	if ENTITY is not None:
		ENTITY.path_thumbnail_source = source
		ENTITY.path_thumbnail = thumb_tpl
		ENTITY.session.commit()

	# do in caller
	try:
		self._sig_show_info_popup.emit([
		    'Saved '+source,
		    'to '+target
		], 1000)
	except:
		pass

	# do in caller
	if self is not None and hasattr(self, 'GRID'):
		# hacky: inject directly if this in dropped into grid; emit signal if
		# this is dropped on thumbnail box in details pane
		self.GRID.INJECT_PROJECT_CHANGES_LALALA([
			(ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
			(ENTITY.ID, 'path_thumbnail', source)])
	elif widget:
		self._sig_detailpage_save_updates.emit([
		    (ENTITY.ID, 'path_thumbnail_source', thumb_tpl),
		    (ENTITY.ID, 'path_thumbnail', source)])

	if fancy_return:
		return {
		    'thumb_template': thumb_tpl,
		    'source': source,
		    'thumbnail': target,
		    'source_size': (width,height),
		    'thumbnail_size': get_dimensions(target)
		}
	return thumb_tpl


def crop_16_9(source, dest):
	1

def convert_thumbnail(self, source, target, fit='16:9',
                      source_width=0, source_height=0,
                      target_width=0, target_height=0,
                      fill=None, crop=False, errors='strict'):
	import qshot.lib.image as image
	result_width, result_height = 0, 0
	if not target_width and not target_height:
		target_width = target_height = 320\

	args = {
	    'w': target_width,
	    'h': target_height
	}
	if 1:
		flagstring = ''
		#fit = fit or 'width'
		crop = ''
		if fit in ('width', '16:9'):
			flagstring = ' -thumbnail {w}^x{h} -extent {w}x{h} '.format(**args)

			if fit=='16:9' and float(source_width)/float(source_height) != 1.777777:
				# incompetent hack - only works on images WIDER than 16:9
				flagstring = '-background transparent -gravity center -thumbnail x180 -extent x180 -crop 320x180+0+0 '

			image.convert(source, target,
		                  define = 'jpeg:size=720x405',
		                  flagstring = flagstring,
		                  overwrite = True,
			              errors=errors,
			              prnt=False)

		elif fit in ('none','',None,'longest'):
			# resize directly, fit longest within width/height
			if source_width > source_height:
				scale_factor = float(target_width) / float(source_width)
				args['h'] = int(target_height / scale_factor)
			else:
				scale_factor = float(target_height) / float(source_height)
				args['w'] = int(target_height / scale_factor)

			print 'source:  %ix%i - target: %ix%i - %s' % (source_width,source_height, args['w'],args['h'], scale_factor)
			flagstring = ' -thumbnail {w}x{h} '.format(**args)
			print flagstring
##			else:
##				flagstring = ' -thumbnail {w}x{h} -extent {w}x{h} '.format(**args)

			image.convert(source, target, define = 'jpeg:size=720x405', prnt=True,
		                  flagstring = flagstring, overwrite = True, errors=errors)

		else:
			if source_width==source_height:
				if fit=='square':
					size = '%ix%i' % (target_width, target_height)
					extent = '%ix%i' % (target_width, target_height)
				else:
					# fix this, it aint always 300
					size = '300x300'
					extent = '300x300'

			elif source_width > source_height:
				if fill:
					size = 'x300'
					extent = '300x300^'
				else:
					size = '300x'
					extent = '300^x300'

			else:
				if fill:
					size = '300x'
					extent = '300^x300'
				else:
					size = 'x300'
					extent = '300^x300'

			FLAGSTRING ="""
-thumbnail {size} -gravity center -background transparent -extent {extent} """[1:]
			FLAGSTRING = FLAGSTRING.format(**locals())

			image.convert(source, target,
		                  #define = 'jpeg:size=640x480',
		                  flagstring = FLAGSTRING,
		                  #thumbnail = '300x', -extent {extent}
		                  #gravity = 'center',
		                  #extent = '150^x180',
		                  overwrite = True,
			              mogrify=False)
			1
		return target
##	except Exception as err:
##		print err
##		# dont do gui stuff here, silly. move to caller
##		QtGui.QMessageBox.information(widget, 'Error',
##		                              ('Could not convert image.\n'
##		                               'Try saving it as png from Photoshop first.'),
##		                              QtGui.QMessageBox.Ok)
		return False


def get_dimensions(imagepath):
	pixmap = QtGui.QPixmap(imagepath)
	width = pixmap.width()
	height = pixmap.height()
	return width, height


def refresh_thumbnails(SELF, entities):
	die = False
	for ent in entities:
##		target = ent['path_thumbnail']
##		if not target:
##			target = thumbnail_path(ent['entity_type'], ent['id'], [300])
		if not ent['path_thumbnail_source']\
		   or not Path(ent['path_thumbnail_source']).exists():
			continue

		try:
			save_thumbnail(SELF,
		               entity_type = ent['entity_type'],
		               id=ent['id'],
		               source = ent['path_thumbnail_source'],
		               fit = 'square')
		except OSError as err:
			print err
		if die:
			break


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