# -*- coding: utf-8-*-
from __future__ import absolute_import
from qshot.qsix import unicode, basestring
from qshot.qsix import map2

__all__ = ['find_galleryitems', 'create'] # not extract_video_thumbnail, copy_source

import os, time
from warnings import warn
import qshot
from qshot.sql.model import Assetfile as AF
from qshot import Path
from qshot import loggers
from qshot.lib import qdebug
LOG = loggers.getLogger(__name__)

from .find import _fnd

def _log(level, text, verbosity, start_time=0):
	try:
		if level <= verbosity:
			if start_time:
				print(u'[qshot.api.gallery] {0:>5}:  {1}'
					  .format(round(time.time()-start_time, 2), text))
			else:
				print(u'[qshot.api.gallery] ' + text)
		if start_time:
			LOG.nag(u'{0:>5}:  {1}'.format(round(time.time()-start_time, 2), text))
		else:
			LOG.nag(text)
	except:
		pass # screw it


OVERWRITE = True
LATEST_SHITBANG_VERSION = True
_GALLERY = qshot.constants.GALLERY


def find_galleryitems(fancyfilters=None, conditions=None,
                      query_name='q::api.gallery.find', **swallow):
	##tm = time.time() # fixme: Belongs to reader, not api

	find = _fnd(_GALLERY,
	            fancyfilters=fancyfilters,
	            conditions=conditions,
	            map_entity=True,
	            query_name=query_name)
	##query = find._queryset.query
	result = find.execute(True)

	for i, e in enumerate(result): # cleanup paths
		for k, v in e.items():
			if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
				e[k] = v.replace('\\','/')
	return result

def find(*args, **kwargs):
	qshot.RAISE_HELL('renamed function find')
	return find_galleryitems(*args, **kwargs)

def create_galleryitem(
           entity, dropped,
           type = None,
           version = '',
           single_frame = '',
           framenumber = None,
           qube_label = None,
           errors = 'warn',
           verbosity = 3,
           start_time = None,
           refresh = False,
           caller = '',
           **kwargs):
	""" ::

	    records, existing_files, message = qshot.api.gallery.create_galleryitem(
	         {'code': u'angryOctopus', 'entity_type': 'Asset','id': 12888L},
	    	 ['D:/___AJ_AJ_AJ/foo.jpg'],
	    )
	    records[9].format = 'imseq'
	    records[0].commit()
	"""
	##LOG(dropped)
	 # avoid circular imports:
	import qshot.filesys.projectpaths.hacks as prp_hacks
	import qshot.thumbnail as thumbnail_party

	if kwargs:
		qshot.RAISE_HELL('unknown args')
	if start_time is None:
		start_time = time.time()
	if 'qube_label' in kwargs:
		qshot.RAISE_HELL('_extract_qube_data')

	# clean up arguments
	if str(type) == "<type 'type'>": # goddamn, rename this
		qshot.RAISE_HELL("Replace <type 'type'> with ''", verbosity, start_time)
		raise Exception("<type 'type'>")

	##entity_type = entity['entity_type']
	if isinstance(dropped, basestring):
		dropped = [dropped]
	files = map2(Path, dropped)

	# Exclude items in ``files`` that have already been added to given ``entity``
	new_files, existing_files = _exclude_existing(entity, files)
	if existing_files and not new_files:
		message = 'File%s already added to Gallery' % ('s' if len(existing_files)>1 else '')
		_log(1, message, verbosity, start_time)
		return [], existing_files, message

	records = []
	temp = []

	# Skip any 0kb items
	for i, f in enumerate(new_files):
		_log(1, f, verbosity, start_time)
		if f.size_bytes()==0:
			_log(1, f.name+' is 0 kb; skipping', verbosity, start_time)
		else:
			temp.append(f)
	if not temp:
		message = 'Cannot add empty files. That would be silly'
		_log(1, message, verbosity, start_time)
		return records, existing_files, message

	new_files = temp

	for f in new_files:
		# Make database entry *before* creating thumbnail. We'll need to know the
		# database id when saving the thumbnail, and the gui will update faster
		if f.ext2.lower() not in ('jpg', 'jpeg', 'png'):
			code = name = f.name
		else:
			code = name = f.stem

		# FixMe 2022: Various unicode errors with silly file names.
		# "うざい.jpg" - doesn't work, for example
		##try: str(code) except UnicodeEncodeError: code = code.encode('ascii', 'xmlcharrefreplace')

		if entity['entity_type']=='Project':
			project_id = entity['id']
			try:
				projectname = entity['code']
			except:
				projectname = entity['projectname']
				print('Probably dropped on Project overview page')
		else:
			project_id = entity['project_id']
			projectname = entity['projectname']

		filetype = Path(f).filetype
		if 'code' not in entity:
			qshot.RAISE_HELL('code not in entity')
			# When gallery items are dropped on tasks, we only know the id of the asset/shot.
			# this needs to be refactored anyway, so that we can link to the task as well.
			# We could use the Task.link_code property, I guess, but we're not actually passing the whole task
			entity_db = db.execute_query('SELECT code FROM {entity_type} WHERE id={id}'\
			                             .format(**entity))
			entity['code'] = entity_db[0]['code']

		# data that will be saved to db:
		args = dict(
		    code          = code,
		    name          = name,
		    path          = f.str.replace('\\','/'),
		    type          = type,
		    format        = filetype,
		    version       = version,
		    project_id    = project_id,
		    projectname   = projectname,
		    link_type     = entity['entity_type'],
		    link_code     = entity['code'],
		    frame         = framenumber,
		    file_created  = f.created().datetime,
		    file_modified = f.created().datetime,
		    file_size     = f.size_kb(),
		    file_size_pretty = f.size_pretty()
		)
		if entity['entity_type']=='Project':
			args['show_in_project_gallery'] = True
		args.update(kwargs)

		if prp_hacks.is_local(f):
			# Add original local unc path to comment
			# this is just completely pointless!
			from socket import gethostname
			args['comment'] = (u'\\\\%s\%s'
			                   % (gethostname(), unicode(f).replace(':','').replace('/','\\')))

		##user = None
		if entity['entity_type']=='Task':
			link_type = entity['link_type'].lower()
			args['%s_id' % link_type] = entity['%s_id' % link_type]
			args['step'] = entity['step']
			args['link_type']    = entity['link_type']

			# linkname will be wrong - need query, but fix that later
			##link_name    = entity['code']

		elif hasattr(AF, entity['entity_type'].lower()+'_id'):
			# Set relation id manually.  We won't get proper EventLog entries
			# this way, but it's faster.
			# todo: generate events properly when just setting project_id, asset_id
			args[entity['entity_type'].lower()+'_id'] = entity['id']

		else:
			raise TypeError('Unsupported entity type:' + entity['entity_type'])

		# huh? kwargs keys can't be unicode? Possibly an old leftover Python 2.6 bugfix...
		"""
		check_unicode_keywords = {} # raymond bug fix
		for k,v in args.items():
			if isinstance(k, unicode):
				print('AssetFile drop: keywords must be strings: %s' % k)
			check_unicode_keywords[str(k)] = v

		if verbosity == 3:
			for k, v in check_unicode_keywords.items():
				_log(3, u'{0:>16} - {1}'.format(k,v), 3)

		record = AF(**check_unicode_keywords)
		"""
		record = AF(**args)
		_log(3, u'Created database record %s' % record, verbosity, start_time)
		AF.session.add(record)
		records.append(record)

	if qube_label:
		qshot.RAISE_HELL('_extract_qube_data')

	thumbnail_exceptions = []
	if records: # todo: extract thumbnail shit to separate function
		AF.commit()
		_log(2, 'Comitted database record %s'%record, verbosity, start_time)

		# create thumbnails and add to database records
		##ERRORS = []
		for record in records:
			f = Path(record.path)
			# todo: most of the save_thumbnail() stuff isnt needed here, should use convert_thumbnail()
			#def do_create_thumbnail(f, record, filetype, start_time, verbosity, projectname, caller):
			if 1:
				thumbnail_source = _get_thumbnail_source(f, record, filetype, start_time, verbosity)

				args = dict(entity_type = _GALLERY,
				            entity_id = record.id,
				            projectname = projectname,
				            source = thumbnail_source,
				            fit = 'square',
				            caller = caller,
				            save_to_database = False)

				try:
					_log(1, u'thumbnail.create_gallery_thumbnail(**(%s))'% args, verbosity, start_time)
					thumb = thumbnail_party.create_gallery_thumbnail(**args)
				except Exception as err:
					##if errors=='strict':
					##	# FixMe: Raising here is stupid as we haven't saved
					##	# the complete database record yet, or copied thes source
					##	# file. Should do this last....
					##	qdebug.raise_exception(err)
					##elif errors=='report':
					qdebug.report_exception()
					thumbnail_exceptions.append(err)
					thumb = None

			if thumb:
				_log(2, 'Set thumbnail', verbosity, start_time)
				if verbosity == 3:
					##for k, v in check_unicode_keywords.items():
					for k, v in args.items():
						_log(3, u'{0:>16} - {1}'.format(k,v), 3)

				# Copy the source image to qshot storage.
				# If dropped is movie, we will be copying the extracted image from
				# the users temp folder
				# TODO: Should we copy movies as well, maybe not if theyre huge
				copy_source(f, record, thumb, thumbnail_source, filetype, start_time, verbosity)

				# Set thumbnail on database record
				record.set_thumbnail(thumb)
			else:
				copy_source(f, record, None, thumbnail_source, filetype, start_time, verbosity)

		record.commit()

	added_files   = ['file','files'][len(records)>1]
	skipped_files = ['file','files'][len(existing_files)>1]
	skipped_files_have_has = ['has','have'][len(existing_files)>1]

	if records and existing_files:
		message = ('Added %i %s.\nSkipped %i %s that %s been added previously'
		           % (len(records), added_files, len(existing_files), skipped_files, skipped_files_have_has))
	elif records:
		message = ('Added %i %s.' % (len(records), added_files))
	elif existing_files:
		message = ('File already added', 'Files already added')[len(existing_files)>1]
	else:
		message = 	"Something didn't work. Maybe the file is corrupt, or the path contains illegal characters"

	_log(1, message, verbosity, start_time)

	if thumbnail_exceptions and qshot.DEBUGMODE:
		# Don't raise here in production use, so that gui refreshes.
		# The item has been added but thumbnail conversion failed.
		qdebug.raise_exception(thumbnail_exceptions[-1])

	return records, existing_files, message

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return create_galleryitem(*args, **kwargs)


class _CaseSensitivitySucks(unicode):
	def __new__(class_, text, tokens, full_path):
		low = text.lower()
		return unicode.__new__(class_, low)

	def __init__(self, text, tokens, full_path):
		self.text = text
		self.lowercase = text.lower()
		self.tokens = tokens
		self.path = os.path.join(*tokens).replace('\\', '/')
		self.full_path = full_path.replace('\\', '/')


def folder_hierarchy(conditions, flat=True):
	"""
	Arrange all Gallery itemms into a dict representing the actual folder
	hierarchy for the source file location"""

	files = find_galleryitems(fancyfilters=conditions)
	if flat:
		by_path = {}
		for f in files:
			folder = Path(f.path_origin).parent
			by_path.setdefault(folder, [])
		return by_path
	else:
		hierarchy = {' Unknown':[]}
		for f in files:
			all_tokens = []
			if not f['path_origin']:
				hierarchy[' Unknown'].append(f)
				continue

			path_components = Path(f['path_origin']).splitall()
			if ':' in path_components[0] and path_components[2] == 'feature':
				path_components[0] = (path_components[0] +
				                      '/' + path_components.pop(1) +
				                      '/' + path_components.pop(1)).replace('://', ':/')
			if path_components[0].endswith('/'):
				rootdir = path_components[0][:-1]
			else:
				rootdir = path_components[0]
			if rootdir.endswith(':'):
				rootdir = rootdir.capitalize()

			hierarchy.setdefault(rootdir, {}) # if ':' in path_components[0]
			hierch_level = hierarchy[rootdir] # should only capitalize drive letters
			all_tokens = [path_components[0]]
			for i, token in enumerate(path_components[1:]):
				all_tokens = all_tokens[:]
				all_tokens.append(token)
				token = _CaseSensitivitySucks(token, all_tokens, f['path_origin'])
				if i==len(path_components)-2:
					hierch_level.setdefault(':files', [])
					hierch_level[':files'].append(f)
					hierch_level[':files'].append(token)
				else:
					hierch_level.setdefault(token, {})
					hierch_level = hierch_level[token]
		return hierarchy
	return by_path

def _exclude_existing(entity, files):
	"""Exclude items in ``files`` that have already been added to given ``entity``."""
	import qshot.filesys.projectpaths.hacks as prp_hacks # avoid circular import

	# TODO: Pass list of assetfile records
	if entity['entity_type'] == 'Task':
		relation_column = getattr(AF, entity['link_type'].lower()+'_id')
	else:
		relation_column = getattr(AF, entity['entity_type'].lower()+'_id')
	assetfiles = AF.find(relation_column==entity['id'],
	                     AF.link_type==entity['entity_type'],
	                     include_retired = False)

	assetfiles = {(af.code.lower(), str(af.file_modified)): af for af in assetfiles}

	existing = []
	new = []

	# check if files have already been added, based on file name and date
	for f in files:
		f = prp_hacks.fix_goddamn_unc_paths_hackadoodle(f)

		if prp_hacks.is_unc_path(f):
			raise Exception('Cannot handle unc paths, man') # refactor Path, you bitch

		from math import ceil
		file_modified = f.created().datetime
		file_size     = int(ceil(f.size_kb()))

		# needs improvements: unretire if retired entity already exists
		# comparing by size/date may not work; only compare path - OR only date/hour

		key = (f.stem.lower(), unicode(file_modified).split('.')[0])
		if key in assetfiles:
			existing.append([f, assetfiles[key]])
		else:
			new.append(f)
	return new, existing

def _get_thumbnail_source(f, record, filetype, start_time, verbosity):
	"""Use record['path'] as source for thumbnail - unless it's a none-image
	file type (txt, doc, pdf, etc)"""
	ext = Path(f).ext[1:].lower()
	# use default thumbnail for pdf, doc, etc
	#if ext in ('calc pdf doc xls csv odf txt rtf ma mb').split(' '):
	#	# no-thumbnail file type
	#	_log(2, 'Use filetype icon as thumbnail', verbosity, start_time)
	#	thumbnail_source = qshot.environment.storage('filetypes') + '/%s.png' % ext
    #
	if filetype == 'movie':
		_log(2, 'extract_video_thumbnail()', verbosity, start_time)
		thumbnail_source = extract_video_thumbnail(f)

	else:
		thumbnail_source = record['path']

	_log(1, 'thumbnail_source = '+thumbnail_source, verbosity, start_time)
	return thumbnail_source

def extract_video_thumbnail(f):
	from qshot.lib.video import create_video_thumbnail
	import tempfile
	movie_image = create_video_thumbnail(f,
	                                     imagePath = tempfile.gettempdir(),
	                                     imageFileName = f.stem + '.jpg',
	                                     overwrite=True)
	if not movie_image.exists()\
	   or movie_image.size_kb()==0:
		movie_image = Path(qshot.environment.storage('filetypes') + '/movie.png')
	return movie_image


def copy_source(f, record, thumb, sourcefile, filetype, start_time, verbosity):
	import qshot.thumbnail as thumbnail # avoid importing Qt
	import qshot.filesys.projectpaths.hacks as prp_hacks # avoid circular import

	if not thumb:
		# No thumbnail exists for file - probably because it's of an unknown format.
		# We still want to copy it to the cache though
		source_copy = thumbnail.copy_attachment_to_storage(_GALLERY,
													   record.projectname, record.id,
													   sourcefile)
		record.path = source_copy
		record.path_origin = f

	elif filetype=='movie':
		# For movies, thumbnail source is the extracted image
		# this is copied from the users local temp folder
		if thumb: # this should be handled same way as when dropping local images
			sourcefile_copy = \
			    thumbnail.copy_attachment_to_storage(_GALLERY,
			                                     record.projectname, record.id,
			                                     sourcefile)
			thumb['sourcefile'] = sourcefile_copy

		# Copy movies to storage if theyre smaller than 100 mb (Make
		# this a user setting?). If movie is local, it's been copied
		# already above
		if f.size_kb() < 100000:
			source_copy = thumbnail.copy_attachment_to_storage(_GALLERY,
			                                               record.projectname,
			                                               record.id, f)
			record.path = source_copy
			#if prp_hacks.is_local(f):
			record.path_origin = f#r'\\%s\%s' % (gethostname(), str(f).replace(':','').replace('/','\\'))

	else:
		# copy file to cache
		LOG.debug('_do_copy_source_image()')
		source_copy = thumbnail.copy_attachment_to_storage(_GALLERY,
		                                               record.projectname,
		                                               record.id, f)
		LOG.debug('Copied %s to %s' % (f, source_copy))

		if prp_hacks.is_local(f):
			LOG.debug('Source file is local')
			# if local file, use source copy as original source path
			if thumb:
				thumb['sourcefile'] = source_copy
			record.path = source_copy
			record.path_origin = f
		else:
			record.path_origin = record.path
			record.path = source_copy


def __stoopid_path_hackshit(Path, path, start_time, _log):
	orig_path = path
	path = Path(path).replace('.exr', '.png')

	if '%s' in orig_path:
		path = Path(path % 'beauty')
	else:
		path = Path(path)

	if path.exists():
		return path
	else:
		# try with different padding
		parent, num, ext = path.splitnum()
		num = int(num)
		for goddamn in [
		    '{parent}-beauty.{num:04d}.png',
		    '{parent}-beauty.{num:05d}.png',
		    '{parent}{num:04d}_beauty.png',
		    '{parent}{num:05d}_beauty.png']:
			path = Path(goddamn.format(**locals()))
			if path.exists():
				return path
	raise OSError('File not found '+orig_path)

def get_paths(items):
	paths = []
	for it in items:
		# fixMe: Do we want to copy the original or the cached version?
		#        Guess the cached is kind'a logical, sincve the original may have
		#        been saved. If Qshot was a web page, the user would expect to
		#        get the uploaded version.
		cache, source = Path(it['path']), Path(Path(it['path_origin']))
		if cache.exists():
			paths.append(cache)
		elif source.exists():
			paths.append(source)
	return paths
