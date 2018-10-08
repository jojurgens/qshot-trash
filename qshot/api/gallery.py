# -*- coding: utf-8-*-
__all__ = ['find_galleryitems', 'create', 'check_unc'] # not extract_video_thumbnail, copy_source

# fail rb16 rb25
if __name__=='__main__':
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------
import os, time
from warnings import warn
import qshot
from qshot.sql.model import Assetfile as AF
from qshot.projectpaths import is_local
from qshot import Path
import qshot.loggers2 as loggers2
LOG = loggers2.getLogger(loggers2.getLogName(__file__))

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. _base import resolve
else:
	import _all as api
	from _base import resolve


def _log(level, text, verbosity, start_time=0):
	if level <= verbosity:
		if start_time:
			print '[qshot.api.gallery] {0:>5}:  {1}'.format(round(time.time()-start_time, 2), text)
		else:
			print '[qshot.api.gallery] ' + text
	if start_time:
		LOG.nag('{0:>5}:  {1}'.format(round(time.time()-start_time, 2), text))
	else:
		LOG.nag(text)

OVERWRITE = True
LATEST_SHITBANG_VERSION = True
_GALLERY = qshot.constants.GALLERY


def find_galleryitems(fancyfilters=None, conditions=None, show_latest_version=False,
                      resolve_relation_names=True, query_name='q::api.gallery.find'):
	tm = time.time() # fixme: Belongs to reader, not api

	find = api.find(_GALLERY, fancyfilters=fancyfilters,
	                conditions=conditions, query_name=query_name)
	query = find._queryset.query
	result = find.execute(True)

	for i, e in enumerate(result): # cleanup paths
		for k, v in e.items():
			if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
				e[k] = v.replace('\\','/')

	# Add render data from Qube - this was used on Elias and we *may* want to restore it
	##if conditions and ['link_type', 'is', [u'Shot']] in conditions['conditions']:
	##	for f in result:
	##		f['qubeinfo'] = _add_qubeinfo_to_entity(f)

	# Some kind of Elias hack for showing only last Gallery still on shots.
	if show_latest_version \
	   and ['link_type', 'is', [u'Shot']] in conditions['conditions']:
		shots_versions = {}
		for f in result:
			##version = f['name'].split('_')[-1].split(' ')[0]
			##if version.startswith('v') and all([x.isdigit() for x in version[1:]]):
			##	#print splat, f
			shots_versions.setdefault(f['shot_id'], {})
			shots_versions[f['shot_id']].setdefault(f['version'], [])
			shots_versions[f['shot_id']][f['version']].append(f)

		latest_versions = []
		for shot_id, versions in shots_versions.items():
			latest_shot_versions = versions[sorted(versions.keys())[-1]]
			latest_versions.extend(latest_shot_versions)
		print 'Latest version: %i of %i' % (len(result), len(latest_versions))
		result = latest_versions

	#if resolve_relation_names:
	#	# just hack it
	#	import qshot.sql.schema as sch
	#	schema = sch.SCHEMA['Assetfile']
	#	relation_columns = [entry for entry in sch.SCHEMA['Assetfile'].values()
	#	                    if entry.get('relationship')]
	#	for rel in relation_columns:
	#		column = rel['']
	#	relations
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
	#LOG(dropped)
	import qshot.thumbnail_party as thumbnail_party # avoid circular import
	if start_time is None:
		start_time = time.time()
	# Just printing locals() is bad idead. fix later
	##_log(2, '-'*80, verbosity, start_time)
	##_log(1, 'qshot.api.gallery.create(**{%s})'%locals(), verbosity, start_time)
	##print('qshot.api.gallery.create(**{%s})'%locals())

	# clean up arguments
	if str(type) == "<type 'type'>": # goddamn, rename this
		#_log("Replace <type 'type'> with ''", verbosity, start_time)
		raise Exception("<type 'type'>")
	entity_type = entity['entity_type']
	if isinstance(dropped, basestring):
		dropped = [dropped]
	files = map(Path, dropped)

	# Exclude items in ``files`` that have already been added to given ``entity``
	new_files, existing_files = _exclude_existing(entity, files)

	records = []
	temp = []
	for i, f in enumerate(new_files):
		_log(1, f, verbosity, start_time)
		if f.size_bytes()==0:
			_log(1, f.name+' is 0 kb; skipping', verbosity, start_time)
		else:
			temp.append(f)
	new_files = temp

	for f in new_files:
		# Make database entry *before* creating thumbnail. We'll need to know the
		# database id when saving the thumbnail, and the gui will update faster
		code = name = f.stem
##		link_name = ''

		# -------------------------------------------------------------------
		# Cheap Knutsen hack - modify name if this is a test render frame passed from Qube
		if type == 'RenderTest' and single_frame:
			# stupid cocksucker
			ff = f.replace('_beauty', '').replace('-beauty', '')
			splat = ff.splitnum()
			name = splat[0].name
			if name[-1] in ('.','-','_'):
				name = name[:-1]
			if single_frame:
				name += ' (' + single_frame + ')'
		# -------------------------------------------------------------------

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
		if 'code' not in entity:
			# When gallery items are dropped on tasks, we only know the id of the asset/shot.
			# this needs to be refactored anyway, so that we can link to the task as well.
			# We could use the Task.link_code property, I guess, but we're not actually passing the whole task
			entity_db = db.execute('SELECT code FROM {entity_type} WHERE id={id}'\
			                          .format(**entity))
			entity['code'] = entity_db[0]['code']
		else:
			print 'we got entity.code'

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
		    link_name     = entity['code'],
		    frame         = framenumber,
		    file_created  = f.created().datetime,
		    file_modified = f.created().datetime,
		    file_size     = f.size_kb(),
		    file_size_pretty = f.size_pretty()
		)
		if entity['entity_type']=='Project':
			args['show_in_project_gallery'] = True
		args.update(kwargs)

		if is_local(f):
			from socket import gethostname
			args['comment'] = '\\\\%s\%s' % (gethostname(), str(f).replace(':','').replace('/','\\'))

		user = None
		if qube_label:
			args['data'] = _extract_qube_data(qube_label, start_time, verbosity)

		if entity['entity_type']=='Task':
			link_type = entity['link_type'].lower()
			args['%s_id' % link_type] = entity['%s_id' % link_type]
			args['type'] = entity['step']
			args['link_type']    = entity['link_type']

			# linkname will be wrong - need query, but fix that later
			link_name    = entity['code']

		elif entity['entity_type'] in ('Asset', 'Sequence', 'Shot', 'User', 'Take', 'Candidate'):
			# Set relation id manually.  We won't get proper EventLog entries
			# this way, but it's faster.
			# todo: generate events properly when just setting project_id, asset_id
			args['%s_id' % entity['entity_type'].lower()] = entity['id']
##		#elif entity['entity_type']=='Project':
##		#	args['project_id'] = entity['id']

		check_unicode_keywords = {} # raymond bug fix
		for k,v in args.items():
			if isinstance(k, unicode):
				print 'AssetFile drop: keywords must be strings:',k
			check_unicode_keywords[str(k)] = v

		if verbosity == 3:
			for k, v in check_unicode_keywords.items():
				_log(3, '{0:>16} - {1}'.format(k,v), 3)

		record = AF(**check_unicode_keywords)
		_log(3, 'Created database record %s'%record, verbosity, start_time)
		AF.session.add(record)
		records.append(record)




	if qube_label:
		# re-add Qube info to existing records;. Temp hack
		#for f in existing_files:
		data = _extract_qube_data(qube_label, start_time, verbosity)

		for f, record in existing_files:
			record.data = data
		if not records:
			AF.commit()

	if records: # todo: extract thumbnail shit to separate function
		AF.commit()
		_log(2, 'Comitted database record %s'%record, verbosity, start_time)
##		#self.load([entity], force=True, clear=False)

		# create thumbnails and add to database records
		ERRORS = []
		for record in records:
			f = Path(record.path)
			# todo: most of the save_thumbnail() stuff isnt needed here, should use convert_thumbnail()
			if 1:
				thumbnail_source = _get_thumbnail_source(f, record, filetype, start_time, verbosity)

				args = dict(entity_type = _GALLERY,
				            entity_id = record.id,
				            projectname = projectname,
				            source = thumbnail_source,
				            fit = 'square',
				            caller = caller,
				            save_to_database = False)

				if errors=='strict':
					_log(1, 'thumbnail.create_gallery_thumbnail(**(%s))'%str(args), verbosity, start_time)
					thumb = thumbnail_party.create_gallery_thumbnail(**args)
				else:
					try:
						_log(1, '\nthumbnail.create_gallery_thumbnail(**(%s))\n'%str(args), verbosity, start_time)
						thumb = thumbnail_party.create_gallery_thumbnail(**args)
					except Exception as err:
						print 'THUMBNAIL ERROR 9895:', err
						thumb = None

			if thumb:
				_log(2, 'Set thumbnail', verbosity, start_time)
				if verbosity == 3:
					for k, v in check_unicode_keywords.items():
						_log(3, '{0:>16} - {1}'.format(k,v), 3)


				# Copy the source image to qshot storage.
				# If dropped is movie, we will be copying the extracted image from
				# the users temp folder
				# TODO: Should we copy movies as well, maybe not if theyre huge
				copy_source(f, record, thumb, thumbnail_source, filetype, start_time, verbosity)

				# Set thumbnail on database record
				record._thumbnail = str(thumb)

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
		message = (u"Something didn't work. Maybe the file is corrupt, or the path contains Æ Ø Å")

	_log(1, message, verbosity, start_time)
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
		self.path = os.path.join(*tokens)
		self.full_path = full_path


def folder_hierarchy(conditions, flat=True):
	"""
	Arrange all Gallery itemms in to a dict representing the actual folder
	hierarchy for the source file location"""

	files = find_galleryitems(fancyfilters=conditions, show_latest_version=False)
	if flat:
		by_path = {}
		for f in files:
			folder = Path(f.path_origin).parent
			by_path.setdefault(folder, [])
			c[folder].append(f)
		return by_path
	else:
		hierarchy = {' Unknown':[]}
		DEBUG_BOOGER = []
		DEBUG_FUCKER = []
		for f in files:
			all_tokens = []
			if not f.path_origin:
				hierarchy[' Unknown'].append(f)
				DEBUG_BOOGER.append(f)
				continue
			path_components = Path(f.path_origin).splitall()
			hierarchy.setdefault(path_components[0], {})
			hierch_level = hierarchy[path_components[0].capitalize()] # should only capitalize drive letters
			all_tokens = [path_components[0]]
			for i, token in enumerate(path_components[1:]):
				all_tokens = all_tokens[:]
				all_tokens.append(token)
				token = _CaseSensitivitySucks(token, all_tokens, f['path_origin'])
				##if i==len(path_components)-3:
				##	hierch_level.setdefault(token, '"files)
				##	hierch_level = hierch_level[token]
				#if i==len(path_components)-1:
				#	hierch_level
				if i==len(path_components)-2:
					hierch_level.setdefault(':files', [])
					hierch_level[':files'].append(f)
					hierch_level[':files'].append(token)
					DEBUG_BOOGER.append(f)
					DEBUG_FUCKER.append(token)
				else:
					hierch_level.setdefault(token, {})
					hierch_level = hierch_level[token]
		return hierarchy
	return by_path

def check_unc(f):
	if f.startswith('//'):
		f = f.replace('\\','/')
	if f.startswith('\\\\')\
	   and '\\qvisten\\' not in f.lower():
		return False#raise Exception('Cannot handle unc paths, man') # refactor Path, you bitch
	return True

def _exclude_existing(entity, files):
	"""Exclude items in ``files`` that have already been added to given ``entity``."""
	# TODO: Pass list of assetfile records
	if entity['entity_type'] == 'Task':
		relation_column = getattr(AF, entity['link_type'].lower()+'_id')
	else:
		relation_column = getattr(AF, entity['entity_type'].lower()+'_id')
	assetfiles = AF.find(relation_column==entity['id'],
	                     AF.link_type==entity['entity_type'],
	                     retired = False)

# needs improvements: unretire if retired entity already exists
# comparing by size/date may not work; only compare path - OR only date/hour
##	assetfiles_retired = dict((af.path, af) for af in assetfiles if af.retired)
##	if BETTER_CHECK:
	assetfiles = dict(((af.code.lower(), str(af.file_modified)), af)\
	                  for af in assetfiles)
##	else:
##		assetfiles         = [af.path for af in assetfiles if not af.retired]

	existing = []
	new = []

	# check if files have already been added, based on file name and date
	for f in files:

		# 2014-08-06 wtf
		if _is_unicode(f):
			continue
		if not check_unc(f):
			raise Exception('Cannot handle unc paths, man') # refactor Path, you bitch

		from math import ceil
		file_modified = f.created().datetime
		file_size     = int(ceil(f.size_kb()))

# needs improvements: unretire if retired entity already exists
##		if f in assetfiles_retired:
##			assetfiles_retired[f].retired = False
##			records.append(assetfiles_retired[f])
##			continue

##		if BETTER_CHECK:
		key = (f.stem.lower(), str(file_modified).split('.')[0])
		if key in assetfiles:
			existing.append([f, assetfiles[key]])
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


def _get_thumbnail_source(f, record, filetype, start_time, verbosity):
	"""Use record['path'] as source for thumbnail - unless it's a none-image
	file type (txt, doc, pdf, etc)"""
	ext = Path(f).ext[1:].lower()
	# use default thumbnail for pdf, doc, etc
	if ext in ('calc pdf doc xls csv odf txt rtf ma mb').split(' '):
		# no-thumbnail file type
		_log(2, 'Use filetype icon as thumbnail', verbosity, start_time)
		thumbnail_source = qshot.storage('filetypes') + '/%s.png' % ext

	elif filetype == 'movie':
		_log(2, 'extract_video_thumbnail()', verbosity, start_time)
		thumbnail_source = extract_video_thumbnail(f)

	else:
		thumbnail_source = record['path']

	_log(1, 'thumbnail_source = '+thumbnail_source, verbosity, start_time)
	return thumbnail_source


def _extract_qube_data(qube_label, start_time, verbosity):
	warn('Unsupported: gallery._extract_qube_data')
##	def DO_EXTRACT(qube_label, start_time, verbosity):
##		#sys.path.insert(0, r'S:\pipeline\qscripts\qscripts_current\qscripts')
##		import qshot.programs.qube._qb as qb
##		import qshot.programs.qube.qube_jobinfo as qube_jobinfo
##
##		jobs = qb.jobinfo2(filters={'label': qube_label, 'kind':'arnold'}, agenda=True, subjobs=True)
##		if jobs:
##			job = jobs[0]
##			dur = qube_jobinfo.calculate_durations(job)
##			ram = qube_jobinfo.get_memory_info(jobs[0])
##			qube_data = {
##			    'duration': qube_jobinfo.calculate_durations(job),
##			    'memory': qube_jobinfo.get_memory_info(job)}
##			for k in ('id','user','label','env','package'):
##				qube_data[k] = job[k]
##			for k in ('regex_errors', 'regex_maxLines', 'regex_outputPaths', 'regex_highlights'):
##				qube_data['package'].pop(k, None)
##
##			_log(1, 'Found Qube Arnold job %s' % job['id'], verbosity, start_time)
##			_log(3, '   Qube time total: %s' % qube_data['duration']['timetotal'], verbosity, start_time)
##			_log(3, '   Arnold peak: %s' % qube_data['memory']['highest'], verbosity, start_time)
##
##			# set the LoggedInUser to whoever submitted this job
##			import qshot
##			qshot.LoggedInUser.set_user(job['user'])
##			return qube_data
##
##	##if 'qshot-dev' in __file__:
##	data = DO_EXTRACT(qube_label, start_time, verbosity)
##	##else:
##	##	try:
##	##		data = DO_EXTRACT(qube_label, start_time, verbosity)
##	##	except Exception as err:
##	##		_log(1, 'Failed to extract Qube info for job '+qube_label, verbosity, start_time)
##	##		_log(1, 'Qube jobinfo Error: ' + repr(err), verbosity, start_time)
##	return data


# Add render data from Qube - this was used on Elias and we *may* want to restore it
##def _add_qubeinfo_to_entity(data): # reader
##	if not data['data']:
##		return {}
##	if isinstance(data['data'], basestring):
##		import cPickle
##		data['data'] = cPickle.loads(data['data']) # whatever
##	qubeinfo = data['data']
##	qubeinfo['id'] = data['id']
##	qubeinfo['code'] = data['code']
##	qubeinfo['file_modified'] = data['file_modified']
##	qubeinfo['f'] = '<b><font color=grey>'
##	qubeinfo['ff'] = '<font></b>'
##
##	# Knutsen and parts of Elias use ['duration']['timetotal'], later
##	# productions use ['duration']['timetotal']
##	qubeinfo['time2'] = qubeinfo['duration'].get('total',
##	                                        qubeinfo['duration'].get('timetotal'))
##	qubeinfo['highest'] =  qubeinfo['memory']['highest']
##	if qubeinfo['highest']:
##		qubeinfo['highest'] = '%s mb' % qubeinfo['highest']
##	else:
##		qubeinfo['highest'] = ''
##	qubeinfo['sampling'] =  qubeinfo['package']['arnold_flags'].get('antialias','')
##
##	text = ('{f}Time:{ff} {time2}<br>'
##            '{f}Memory:{ff} {highest}<br>'
##            '%s'
##            '{f}Qube id: {ff}{id}').format(**qubeinfo)
##	if qubeinfo['sampling']:
##		text = text % '{f}Sampling:{ff} {sampling}<br>'.format(**data)
##	else:
##		text = text % ''
##	qubeinfo['html'] = text
##	return qubeinfo

def extract_video_thumbnail(f):
	from qshot.lib.video import create_video_thumbnail
	import tempfile
	movie_image = create_video_thumbnail(f,
	                                     imagePath = tempfile.gettempdir(),
	                                     imageFileName = f.stem + '.jpg',
	                                     overwrite=True)
	if not movie_image.exists()\
	   or movie_image.size_kb()==0:
		movie_image = Path(qshot.storage('filetypes') + '/movie.png')
	return movie_image


def copy_source(f, record, thumb, thumbnail_source, filetype, start_time, verbosity):
	import qshot._shameful_hacks as shame # avoid importing Qt
	if filetype=='movie':
		# For movies, thumbnail source is the extracted image
		# this is copied from the users local temp folder
		if thumb: # this should be handled same way as when dropping local images
			thumbnail_source_copy = \
			    shame.copy_source_image_th25(_GALLERY,
			                                 record.projectname, record.id, thumbnail_source)
			thumb['thumbnail_source'] = thumbnail_source_copy

		# Copy movies to storage if theyre smaller than 100 mb (Make
		# this a user setting?). If movie is local, it's been copied
		# already above
		if f.size_kb() < 100000:
			source_copy = shame.copy_source_image_th25(_GALLERY,
			                                           record.projectname, record.id, f)
			record.path = source_copy
			#if is_local(f):
			record.path_origin = f#r'\\%s\%s' % (gethostname(), str(f).replace(':','').replace('/','\\'))

	else:
		# copy file to cache
		LOG.debug('_do_copy_source_image()')
		source_copy = shame.copy_source_image_th25(_GALLERY,
		                                           record.projectname, record.id, f)
		LOG.debug('Copied %s to %s' % (f, source_copy))

		if is_local(f):
			LOG.debug('Source file is local')
			# if local file, use source copy as original source path
			if thumb:
				thumb['thumbnail_source'] = source_copy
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

##	if not path.exists():# and 'beauty' not in path:
##		# temp beauty hack
##		parent, num, ext = path.splitnum()
##		if parent[-1] == '.':
##			parent = parent[:-1]
##		path = Path('{parent}-beauty.{num}{ext}'.format(**locals()))
##		if not path.exists():
##			filler = path.parent.files('*.exr')
##			if filler and '_beauty' in filler[0]:
##			# even more temp hack until changing path template in submitter
##				path = Path('{parent}.{num}_beauty{ext}'.format(**locals()))
##		_log(1, "Add 'beauty' to filename", 1, start_time)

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

##		if len(num)==4:
##			num = int(num)
##			path = Path('{parent}-beauty.{num:05d}.png'.format(**locals()))
##			if path.exists():
##				_log(1, "Use 4 digit padding", 1, start_time)
##				return path
##
##			path = Path('{parent}.{num:05d}_beauty.png'.format(**locals()))
##		else:
##			num = int(num)
##			path = Path('{parent}-beauty.{num}.png'.format(**locals()))
##			_log(1, "Use 5 digit padding", 1, start_time)
##	if not path.exists():
##		_log(1, 'Failed to replace path "%s" with "%s"' % (orig_path, path), 1, start_time)
	raise OSError('File not found '+orig_path)
	#return path

# stupid man:
##	try:
##		(entity_type, projectname, code, imagetype, version,
##		 framenumber, single_frame, qube_label, path) = sys.argv[1:]
##	except ValueError:
##		#elias render q014.2_s017.0 "{'single_frame': '', 'ass_id': 160691, 'projectname': u'elias', 'single_frame_layer': True, 'render_id': 160691, 'version': 'v001', 'shotname': u'q014.2_s017.0', 'gallery': False}"
##		projectname, step, code, data = sys.argv[1:]
##		data = eval(data)
##		entity_type = 'Shot'
##		imagetype = 'RenderTest'
##		version = data['version']
##	_log(1, 'Import database model', 1, start_time)

if __name__=='__main__':
	# works on rws02,sm06,stasjon54,rws04,stasjon52,smunit04,sm02,rws04
	start_time = time.time()
	_log(1, str(sys.argv), 1, start_time)

	from qshot.sql.model import TABLES
	_log(1, 'Import database model', 1, start_time)

	"""
	('{python} {pyfile} Shot '
	               '{projectname} {shotname} RenderTest {version} {framenumber} {single_frame} '
		          ' {label} {path}"').format(**locals())
	Shot knutsen q016.0_s015.0 RenderTest SviskeBalle 6666 middle
	N:/knutsen/footage/q016.0/testrenders/qshot_test_v001/q016.0_s015.0_qshot_test_v001.5328.exr"
	"""
	['Shot',
	 'elias',
	 'q077.0_s003.0',
	 'RenderTest',
	 'v009',
	 '1601',
	 '8a964230-1eb0-11e7-a1ae-180373326c4f',
	 'N:/elias/footage/q077.0/shots/q077.0_s003.0/output_render/main-v009/q077.0_s003.0-main-v009-%s.1601.exr']
	if len(sys.argv)==10:
		(entity_type, projectname, code, imagetype, version,
		 framenumber, single_frame, qube_label, path) = sys.argv[1:]
	else:
		(entity_type, projectname, code, imagetype, version,
		 framenumber, qube_label, path) = sys.argv[1:]
		single_frame = str(framenumber)
	print """
	entity_type:  {entity_type}
	projectname:  {projectname}
	code:   {code}
	imagetype:  {imagetype}
	version:  {version}
	single_frame:  {single_frame}
	framenumber:  {framenumber}
	qube_label:  {qube_label}
	path:  {path}""".format(**locals())

	_log(1, 'Import database model', 1, start_time)

	table = TABLES[entity_type]
	entity = table.find_one(table.projectname==projectname,
	                        table.code==code)
	_log(1, 'Found database entity: %s' % entity, 1, start_time)

	path = __stoopid_path_hackshit(Path, path, start_time, _log)
	_log(1, 'Qshot party: %s' % path, 1, start_time)


	x = create(entity = entity,
		       dropped = path,
		       type = imagetype,
		       version = version,
	           framenumber = framenumber,
	           single_frame = '',
	           qube_label = qube_label,
	           #type = 'RenderTest',
	           errors = 'strict',
	           verbosity = 3,
	           start_time = start_time,
	           refresh = True)
	_log(1, 'Done', 1, start_time)
