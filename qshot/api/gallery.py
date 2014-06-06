if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	print '\n'.join(sys.path)
	print '-'*80
# ------------------------------------------------------------------------------

from qshot.api._base import resolve
from qshot.sql.model import Assetfile as AF
import qshot.api.thumbnail as thumbnail
from qshot import Path

def create(entity, dropped, type=None, **kwargs):
	#LOG(dropped)
	records = []
	entity_type = entity['entity_type']
	if isinstance(dropped, basestring):
		dropped = [dropped]

	files = map(Path, dropped)
	files, existing = _exclude_existing(entity, files)

	for f in files:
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
				if ext in ('calc pdf doc xls csv odf txt rtf').split(' '):
					# no-thumbnail file type
					thumbnail_source = r"S:\pipeline\qshot_storage\misc\filetypes\%s.png" % ext
				elif filetype == 'movie':
					thumbnail_source = _extract_video_thumbnail(f)
				else:
					thumbnail_source = record['path']

				args = dict(entity_type='Assetfile',
				            entity_id=record.id,
				            source = thumbnail_source,
				            fit = 'square',
				            save_to_database = False)
				import qshot.config as CONFIG
				if CONFIG.IS_DEV:
					thumb = thumbnail.create(**args)
					del(thumb['thumbnail'], thumb['filmstrip'])
				else:
					try:
						thumb = thumbnail.create(entity_type='Assetfile',
							                     entity_id=record.id,
							                     source = thumbnail_source,
							                     fit = 'square',
							                     save_to_database = False)
					except Exception as err:
						print 'THUMBNAIL ERROR:', err
						thumb = None

				# Copy the source image to qshot storage.
				# If dropped is movie, we will be copying the extracted image from
				# the users temp folder
				# TODO: Should we copy movies as well, maybe not if theyre huge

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

	return records, existing, message

def _extract_video_thumbnail(f):
	from qshot.lib.video import create_video_thumbnail
	import tempfile
	movie_image = create_video_thumbnail(f, tempfile.gettempdir(), f.stem + '.jpg')
	if not movie_image.exists():
		movie_image = Path(r"S:\pipeline\qshot_storage\misc\filetypes\movie.png")
	return movie_image

def _exclude_existing(entity, files):
	# get list of all existing asset files that belong to given entity.
	# Exclude those that already exist. TODO: Pass list of assetfile records
	relation_column = getattr(AF, entity['entity_type'].lower()+'_id')
	assetfiles = AF.find(relation_column==entity['id'],
	                     AF.link_type==entity['entity_type'],
	                     retired = False)

# needs improvements: unretire if retired entity already exists
# comparing by size/date may not work; only compare path - OR only date/hour
##	assetfiles_retired = dict((af.path, af) for af in assetfiles if af.retired)
##	if BETTER_CHECK:
	assetfiles = [(af.name, str(af.file_modified)) for af in assetfiles]
##	else:
##		assetfiles         = [af.path for af in assetfiles if not af.retired]

	existing = []
	new = []

	# check if files have already been added, base on file name and date
	for f in files:
		if _is_unicode(f):
			continue
		if f.startswith('\\\\'):
			raise Exception('cannot do unc paths, man') # refactor Path, you bitch
		#f = Path(f)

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
		else:
			new.append(f)
	return new, existing

def _is_unicode(f):
	try:
		str(f)
		return False
	except:
		print 'UNICODE ERROR' # todo: message
		return True

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:')

def copy_source_image(entity_type, entity_id, source):
	#LOG('%s, %s, %s' % (entity_type, id, source))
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


if __name__=='__main__':
	print 'startup'
	from qshot.sql.model import TABLES
	if len(sys.argv)==1:
		entity_type, projectname, code, imagetype, path = ('Asset','knutsen','alfred','pikk',
		                            r"D:\Google Drive\pix_SATAN\S4-Bob'sBasement003.jpg")
	else:
		entity_type, projectname, code, imagetype, path = sys.argv[1:]

	table = TABLES[entity_type]
	entity = table.find_one(table.projectname==projectname,
	                        table.code==code)
	print 'Found database entity:', entity
	# Shot big_buck_bunny 08_a-team_001 "C:\_drive\pix_SATAN\21925_578058922210310_1438382948_n.jpg"
	print 'start app'
	print 'baby yeah;'

##	entity = {
##	    'entity_type': 'Shot',
##	    'id': 1757,
##	    'code': '08_a-team_001',
##	    'projectname':'big_buck_bunny',
##	    'project_id': 98
##	}
	print 'go for it, bitch'
	x = create(entity, path, imagetype)
	print 'Result:', x

