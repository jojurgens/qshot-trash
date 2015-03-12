# -*- coding: utf-8-*-
import time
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

def SHOT_export_quciktime(self, shots):
	from copy import deepcopy
	import qshot.apps.export_movie.gui as export
	cutlist = []
	errors = []
	for shot in shots:
		#shot = row['sourcedata']
		if shot['version_latest']=='deferred load':
			self.show_error.emit('Error', ('Please wait until qShot has loaded the '
			                               'list of latest versions from the database'))
			return
		if not shot['version_latest']:
			errors.append(shot['code'])
			continue
		#path = Path(shot['version_latest']['path_proxy'])
		version = shot['version_latest']['code']
##		if '.' in version:# early knutsen bug - .%06d in version name
##			version = version.split('.')[0]
##		if not version:
##			version = 'v000'
		cut = {
				    #'shot': {
				    'audio':        shot['audio'],
				    'audio_offset_frames': shot['audio_offset'],
				    'edit_in':      shot['edit_in'],
				    'edit_out':     shot['edit_out'],
				    'cut_in':       shot['cut_in'],
				    'cut_out':      shot['cut_out'],
				    'cut_order':    shot['cut_order'],
				    'duration':     shot['cut_duration'],
				    'thumbnail':    shot['thumbnail'],#['thumbnail_path'],#['thumbnail_path'],
				    'image_sequence': shot['version_latest']['path_proxy'],
				    #'entity_type':  'Assetfile',
				    #'image_sequence_info': shot.shot.image_sequence_info,
				    'seqname':      shot['seqname'],
				    'projectname':  shot['project']['code'],
				    'step':         shot['version_latest']['step'],
		            'name':         shot['code'],
		            'code':         shot['code'],
		            'version':      'THIS IS A BUG, PLEASE TELL JO',#version,
		            'version_data': shot['version_latest']
				}
		# hack for carl 2015-03-09:
		if cut['projectname']=='solan2' and cut['step'] == 'animatic':
			cut['audio_offset_frames'] = [0,10][cut['cut_order'] > 10]
		cutlist.append(cut)

	if len(errors)==len(shots):
		self.show_error.emit('Error',
		        ('The Quicktime Exporter uses the versions that are shown.\n'
		         "in the 'Latest Version' column. Nothing appears to be\n"
		         'loaded there.  Try selecting a different pipeline step.'))
		return
	if errors:
		ask = QtGui.QMessageBox.question(self,
		                                 'Warning',
		                                 ('Could not find any footage for %i of %i shots. Do you want to continue?'
		                                  % (len(errors), len(shots))),
		                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                 QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return

	cutlist = deepcopy(cutlist)
	ARGS = dict(projectname=shot['project']['code'],
	            #seqname='q019.0',
	            shots = cutlist,
	            #step='light',
	            standalone=False,
	            #hide_widgets = ['groupBox_outputSeqShot', 'groupBox_sequenceOutput'],
	            #junior = False,
	            #individual_files = True,
	            output = 'default',
	            allow_drop = False,
	            rv_outfps = 24,
	            project_root = shot['project']['path_root'],
	            dark=True)

	#print 'reload(export)'
	#reload(export)
	print 'self.export_gui = export.ExportMovieWindow(**ARGS)'
	self.export_gui = export.ExportMovieWindow(**ARGS)
	print 'self.export_gui.show()'
	#self.__dict__.setdefault('export_guis', [])

	self.export_gui.show()
	print 'self.export_gui.show() DONE'
	#import weakref
	#self.export_guis.append(weakref.proxy(self.export_gui))
	#self


##	reload(export)
##	self.export_gui = export.ExportMovieWindow(**ARGS)
##	self.export_gui.show()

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


def ASSETFILE_DROP(self, entity, dropped, type=None, **kwargs):
	LOG(dropped)
	import qshot.config as CONFIG
	if CONFIG.IS_DEV:
		import qshot.api.gallery as api_gallery
		reload(api_gallery)
		records, existing = api_gallery.create(entity, dropped, type, **kwargs)
		if self:
			self.show_info_popup([message])
		return

	from qshot.sql.model import Assetfile as AF
	records = []
	dropped = map(Path, dropped)
	entity_type = entity['entity_type']
################################################################################
	"""
def _exclude_existing(entity, files):
	"""
	# get list of all existing asset files that belong to given entity.
	# Exclude those that already exist. TODO: Pass list of assetfile records
	relation_column = getattr(AF, entity_type.lower()+'_id')
	assetfiles = AF.find(relation_column==entity['id'],
	                     AF.link_type==entity_type,
	                     retired = False)

# needs improvements: unretire if retired entity already exists
# comparing by size/date may not work; only compare path - OR only date/hour
##	assetfiles_retired = dict((af.path, af) for af in assetfiles if af.retired)
##	if BETTER_CHECK:
	assetfiles = [(af.name, str(af.file_modified)) for af in assetfiles]
##	else:
##		assetfiles         = [af.path for af in assetfiles if not af.retired]

	existing = []

	# check if files have already been added, base on file name and date
	for f in dropped:
		try:
			str(f)
		except:
			print 'UNICODE ERROR' # todo: message
			continue
		if f.startswith('\\\\'):
			raise Exception('cannot do unc paths, man') # refactor Path, you bitch
		f = Path(f)

		from math import ceil
		file_modified = f.created().datetime
		file_size     = int(ceil(f.size()))

# needs improvements: unretire if retired entity already exists
##		if f in assetfiles_retired:
##			assetfiles_retired[f].retired = False
##			records.append(assetfiles_retired[f])
##			continue

##		if BETTER_CHECK:
		if (f.stem, str(file_modified).split('.')[0]) in assetfiles:
			print 'ALREADY EXISTS 1', f
			existing.append(f)
			continue
##		else:
##			if f in assetfiles:
##				print 'ALREADY EXISTS 2', f
##				existing.append(f)
##				continue
		"""
	return new, existing
		"""
################################################################################

		if f.size()==0:
			continue # todo: message

		# Make database entry *before* creating thumbnail. We'll need to know the
		# database id when saving the thumbnail, and the gui will update faster
		code = name = f.stem

		if entity['entity_type']=='Project':
			project_id = entity['id']
			try:
				projectname = entity['code']
			except:
				projectname = entity['projectname']
				print 'Probably dropped on Project overview page'

		else:
			project_id = entity['project_id']
			projectname = entity['projectname']

		filetype = Path(f).filetype


		# SAVE MOVIE
		if filetype == 'movie':
			#extract an image from original quicktime, then pretend thats the Assetfile
			from qshot.lib.video import create_video_thumbnail
			import tempfile
			movie_image = create_video_thumbnail(f, tempfile.gettempdir(), f.stem + '.jpg')
			if not movie_image.exists():
				movie_image = Path(r"S:\pipeline\qshot_storage\misc\filetypes\movie.png")
		else:
			movie_image = None

		args = dict(
			code          = code,
			name          = name,
		    path          = f.str.replace('\\','/'),
		    type          = type,
		    format        = filetype,
		    project_id    = project_id,
		    projectname   = projectname,
		    link_type     = entity['entity_type'],
		    file_created  = f.created().datetime,
		    file_modified = f.created().datetime,
		    file_size     = f.size(),
		    file_size_pretty = f.size_pretty()
		)
		if entity['entity_type']=='Project':
			args['show_in_project_gallery'] = True
		args.update(kwargs)

		#if 'approved' in f.lower():
		#	args['status'] = 'apr'

		if entity['entity_type'] in ('Asset', 'Sequence', 'Shot', 'User'):
			# we won't get proper EventLog entries this way. but it's faster
			# todo: generate events properly when just setting project_id, asset_id
			args['%s_id' % entity['entity_type'].lower()] = entity['id']
##		#elif entity['entity_type']=='Project':
##		#	args['project_id'] = entity['id']

		no_fucking_unicode = {} # raymond bug fix
		for k,v in args.items():
			if isinstance(k, unicode):
				print 'AssetFile drop: keywords must be strings:',k
			no_fucking_unicode[str(k)] = v

		record = AF(**no_fucking_unicode)
		AF.session.add(record)
		records.append(record)

	if records: # todo: extract thumbnail shit to separate function
		AF.commit()
##		#self.load([entity], force=True, clear=False)

		# create thumbnails and add to database records
		ERRORS = []
		for record in records:
			f = Path(record.path)
			# todo: most of the save_thumbnail() stuff isnt needed here, should use convert_thumbnail()
			if 1:
				ext = Path(f).ext[1:].lower()
				# use default thumbnail for pdf, doc, etc
				if ext in ('calc pdf doc xls csv odf txt rtf ma mb').split(' '):
					# no-thumbnail file type
					thumbnail_source = r"S:\pipeline\qshot_storage\misc\filetypes\%s.png" % ext
				else:
					# use extracted image as thumbnail source if dropped is movie
					# else, use droppd image
					thumbnail_source = movie_image or record['path']

				try:
					thumb = save_thumbnail(None, 'Assetfile', record.id,
				                       source = thumbnail_source,
				                       fit = 'square',
				                       save_to_database = False)
				except Exception as err:
					print 'THUMBNAIL ERROR:', err
					thumb = None
					#return record.commit()

				if thumb:
					del(thumb['thumbnail'], thumb['filmstrip'])

				# Copy the source image to qshot storage.
				# If dropped is movie, we will be copying the extracted image from
				# the users temp folder
				# TODO: Should we copy movies as well, maybe not if theyre huge
##				if is_local(f):
##					source_copy = copy_source_image('Assetfile', record.id, f)
##					thumb['thumbnail_source'] = source_copy
##					record.path = source_copy
##					record.path_origin = f

				if format=='movie':
					# For movies, thumbnail souce is the extracted image
					# this is copied from the users local temp folder
					if thumb:
						thumbnail_source_copy = copy_source_image('Assetfile', record.id, thumbnail_source)
						thumb['thumbnail_source'] = thumbnail_source_copy

					# Copy movies to storage if theyre smaller than 100 mb (Make
					# this a user setting?). If movie is local, it's been copied
					# already above
					if f.size_kb() < 100000:
						source_copy = copy_source_image('Assetfile', record.id, f)
						record.path = source_copy
						if is_local(f):
							#from socket import gethostname
							record.path_origin = source_copy#r'\\%s\%s' % (gethostname(), str(f).replace(':','').replace('/','\\'))
						else:
							record.path_origin = f
				else:
					# copy file to cache
					source_copy = copy_source_image('Assetfile', record.id, f)
					if is_local(f):
						# if local file, use source copy as original source path
						if thumb:
							thumb['thumbnail_source'] = source_copy
						record.path = source_copy
						record.path_origin = f
					else:
						record.path_origin = record.path
						record.path = source_copy




##					else:
##						record.path = f
##
##
##				if format=='document':
##					source_copy = copy_source_image('Assetfile', record.id, f)
##					record.path = source_copy
##					record.path_origin = f
##				elif format=='movie':
##
##					if f.size_kb() < 100000:
##						source_copy = copy_source_image('Assetfile', record.id, f)
##						record.path = source_copy
##					else:
##						record.path = f
##				else:
##					# if movie, this will ONLY copy the extracted frame, not the actual movie
##					source_copy = copy_source_image('Assetfile', record.id, thumbnail_source)
##
##
##				# YES, and this needs to be cleaned up and refactored
##				if format == 'movie':
##					record.path_origin = f
##				else:
##					if is_local(f): # todo: if is local drive
##						record.path_origin = source_copy
##					else:
##						record.path_origin = f
##				record.path = source_copy
			if thumb:
				record._thumbnail = str(thumb)

		record.commit()

	added_files   = ['file','files'][len(records)>1]
	skipped_files = ['file','files'][len(existing)>1]
	skipped_files_have_has = ['has','have'][len(existing)>1]

	if records and existing:
		message = ('Added %i %s.\nSkipped %i %s that %s been added previously'
		           % (len(records), added_files, len(existing), skipped_files, skipped_files_have_has))
	elif records:
		message = ('Added %i %s.' % (len(records), added_files))
	elif existing:
		message = ('File already added', 'Files already added')[len(existing)>1]
	else:
		message = 'Whatev'

	if self:
		self.show_info_popup([message])

	return records, existing


	#QtGui.QApplication.processEvents()

##		    'thumbnail_origin': str(f).replace('//','/'),
##		    'thumbnail_source': str(source_backup).replace('//','/'),



##		prinxt args
##		assetfile = AF(**args)
##		AF.session.add(assetfile)
##		files.append(assetfile)
##
##	AF.commit()
##	self.load([entity], force=True, clear=False)
##
##	for f in files:
##		save_thumbnail(None, 'AF', f.id, f.path,
##		               fit='square', widget=None)
##		self.load([entity], force=True, clear=False)
##		QtGui.QApplication.processEvents()

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')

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
	import qshot.config as CONFIG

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

	thumbdir, thumbfile, sizes = thumbnail_path(entity_type, id, [target_width]) # oh darn, was saving everything to Project
	target = thumbdir + thumbfile % target_width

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
##		prinxt 'Photoshop temp hack'
##		[p.remove() for p in Path(target).parent.files('*.jpg')]


	import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
	reload(thumbnail_scratch)
	# HANDLE FFMPEG CRASH HERE?
	convert = thumbnail_scratch.convert_thumbnail(self, source, target, fit,
                                                  width, height, fill=entity_type=='User',
                                                  target_width=target_width,
	                                              target_height=target_height,
	                                              rotate=rotate)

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
        'thumbnail_source_dimensions': (width, height),
        'thumbnail_source_filesize': source.size_kb(),
        'thumbnail_source_date': source.modified().str
    })

	if save_to_database:
		if ENTITY is None and id:
			# remove this? shouldnt save directly from here
			table = m.TABLES[entity_type]
			ENTITY = table.query().filter(table.id==id).one()

			source_copy = copy_source_image(entity_type, ENTITY.id, source)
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
	ASSETFILE_DROP(None, ass, [r"N:\knutsen\asset\char\knutsen\model\dev\output_render\all_look_001\all_look_001.mov"])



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