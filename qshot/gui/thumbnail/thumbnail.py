# -*- coding: utf-8-*-
import time
from qshot.qt import QtCore, QtGui
import qshot.sql.model as m
from qshot.lib.qpath import Path
from qshot.shameful_hacks import is_local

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


def ASSETFILE_export_quicktime(self, rows):
	import qshot.apps.export_movie.gui as export
	cutlist = []
	for row in rows:
		data = row['sourcedata']
		if data['format'] not in ('movie','imseq'):
			continue
		path = Path(data['path_origin'])
		if not data['path_origin'] or not path.exists():
			path = Path(data['path'])
		#if data['format']path = path.splitnum('%', join=True)
		cut = data.copy()
		cut.update({
		    'image_sequence': path,
		    'projectname':  data['project']['code'],
		    'format':       ''})
		#if data.get('asset'):
		#	data['asset'] = data['asset'].extract() # FIX IN EXTRACT
		"""
				{
		    #'shot': {
##		    'audio':        shot.audio,
##		    'audio_offset_frames': shot.audio_offset,
##		    'edit_in':      shot.edit_in,
##		    'edit_out':     shot.edit_out,
##		    'cut_in':       shot.cut_in,
##		    'cut_out':      shot.cut_out,
##		    'duration':     shot.cut_duration,
		    #'thumbnail':    data['thumbnail'],#['thumbnail_path'],#['thumbnail_path'],
		    'image_sequence': path,
		    #'entity_type':  'Assetfile',
		    #'image_sequence_info': shot.data.image_sequence_info,
		    #'seqname':      shot.seqname,
		    'projectname':  data['project']['code'],
		    #'step':         V.step,
		    #'name':         data['code'],
		    #'status':       data['status'],
		    'format':       '',
		    # 'imseq_age': shot.image_sequence.modified_age,
		    #'movie': shot.movie,
		    #'movie_age': shot.movie.modified_age
		}
		"""
		cutlist.append(cut)
	#cache = Path('N rulletrappen/footage/.config/cutlist_test.pcw')
	#cache.write(cutlist, pickle=True)
	#cutlist = cache.read(pickle=True)

	ARGS = dict(projectname=data['project']['code'],
	            #seqname='q019.0',
	            shots=cutlist,
	            #step='light',
	            #standalone=False,
	            #hide_widgets = ['groupBox_outputSeqShot', 'groupBox_sequenceOutput'],
	            junior = True,
	            individual_files = True,
	            output = 'parent',
	            allow_drop = False,
	            rv_outfps = 27,
	            project_root = data['project']['path_root'],
	            dark=True)
	reload(export)
	self.export_gui = export.ExportMovieWindow(**ARGS)
	self.export_gui.show()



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

def save_thumbnail(self, entity_type, id=None, source='', fit='width', rotate=0,
                   widget=None, target_width=320, target_height=320,
                   ENTITY=None, format='',
                   thumbnail_data=None, save_to_database=True,
                   fancy_return='DEPRECATED'):
	LOG('%s, %s, %s' % (entity_type, id, source))
	import qshot._config as CONFIG

	# Qshot 2.4 thumbnail refactor
	import qshot.api.thumbnail as api_thumbnail
	thumb = api_thumbnail.create(entity = ENTITY,
                                 entity_type = entity_type,
                                 entity_id = id,
                                 source = source,
                                 fit = fit,
	                             rotate = rotate,
                                 target_width = target_width,
                                 target_height = target_height,
                                 format = format,
                                 thumbnail_data = thumbnail_data,
                                 save_to_database = save_to_database)
	# Removed shitload of 2.3 stuff here
	return thumb


def get_dimensions(imagepath):
	pixmap = QtGui.QPixmap(imagepath)
	width = pixmap.width()
	height = pixmap.height()
	return width, height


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


if __name__=='__main__':
	app = QtGui.QApplication([])
	ass = m.Asset.find_one(m.Asset.code=='alfred')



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
####	##	width, height = get_dimensions(source)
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
##	width, height = get_dimensions(f)
##	convert_thumbnail(None, f, r"C:\Users\joju\Desktop\psd\ap_halvorsen og bondevik.png",
##		                      fit='square', fill=True,
##		                      source_width=width, source_height=height,
##		                      target_width=320, target_height=200,
##		                      )
##	123