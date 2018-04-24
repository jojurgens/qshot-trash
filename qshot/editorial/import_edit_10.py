# -*- coding: utf-8-*-

"""
TODO:

Make sure project exists in db
Make sure fps is set on project

Model childNumber bug AFTER deleting shots! (Bug 3873874)
"""

import os,sys,imp,time
import datetime as dt
from random import randint
import pprint
import warnings
import traceback

# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path, sdict
import qshot.api as api
import qshot._ipython
reload(qshot._ipython)
import qshot.thumbnail_party
import qshot.lib.edl.EDL as edl
from qshot.sql.helpers import execute
from qshot.sql.model import Project, Sequence, Shot, Version, Activity
import qshot.editorial.export_audio as export_audio

IMPORT_ANIMATIC_VERSION = int(Path(__file__).stem.split('_')[-1])
USE_MOVIE = True
OVERWRITE_MOV = True
#DRY_RUN = True
PROJECT_ROOT_HACKBANG = {
    'solan2': 'C:/QVISTEN/solan2',
    'hakkebakke': 'N:/hakkebakke',
    'kutoppen': 'N:/kutoppen',
    'olsenbanden_2016': 'P:/olsenbanden_2016',
    'elias': 'N:/elias',
    'solan3': 'G:/solan3',
    'knerten4': 'N:/knerten4',
    'nsb_app_2017': 'P:/nsb_app_2017'
}
PRINT_CREATE_VERSION = False
PRINT_CREATE_SHOT = False
PRINT_CHANGE_SHOT_VALUES = False
PRINT_PATHS = False
PATH_VERSION = 2

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper

LOG_TEXT = []
def _log(text, level=None, prefix='', verbosity=0, start_time=None, spaces=0):
	#if (level, text, verbosity, start_time) == (None,'',None,None):
	#	text = prefix
	#	prefix = ''
	if not text:
		print
		return
	level = level or 0
	verbosity = verbosity or 0

	tb = traceback.extract_stack()
	linenum = tb[-2][1]
	prefix = ('[%s] ' % prefix) if prefix else tb[-2][2]

	if level <= verbosity:
		if spaces:
			spaces = ' '*spaces
		else:
			spaces = ''
		#if start_time:
		#	LOG_TEXT.append('{linenum:>3}{spaces}{prefix + '{0}{1:>3}  {2:>5}: {3}'\
		#	                .format(prefix, linenum, round(time.time()-start_time, 2), text))
		#else:
		LOG_TEXT.append('{linenum:>5} {spaces}{prefix} - {text}'.format(**locals()))
	print LOG_TEXT[-1]


class Stdout(object):
	def __init__(self, logpath):
		self.terminal = sys.stdout
		self.log = open(logpath, "a")

	def write(self, message):
		self.terminal.write(message)
		self.log.write(message)

	def flush(self):
		# Needed for python 3 compatibility.
		pass


class Importer(object):
	"""
	**`project`**:
	The project's name or id. This must match the `Project.code` property on
	an existing Qshot project.

	**`sequence`**:
	Either the name or id of an existing sequence, or the new sequence that we want to create.

	**`animatic_version`**:
	By default *animatic1*

	**`edit_version`**:
	The version number used by the edl and corresponding movie

	**`custom_edit_name`**:
	Specify the edit's version name, if it's not simply ``{sequence}_animatic{n}_v00{n}``

	**`enforce_start_on_zero`**
	If True, raise an exception if edl does not start on 00:00:00:00
	"""
	# IMPORTANT: Some of the functionality in this class will be moved to the
	# App. We currently call App's methods - eventually this class will just
	# be fed the data it needs from the app.
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, project='', sequence='', cuts=None,
		         custom_edit_name = False,
		         cut_range = None,
		         fps = 24,
		         paths = None,
		         enforce_start_on_zero = True,
		         **swallow):
		loc = locals().copy(); del(loc['self'])
		self.__dict__ = loc
		self._initial_args = loc.copy()

		for k in ('projectname','seqname'):
			if k in swallow:
				raise qshot.ArgumentError(k)
		##for k in ('self', 'project', 'sequence', 'app'):
		##	del(self.__dict__[k])
		self.app = app
		isinstance(app, ImportEdlApp)

		self._projectname = project
		self._seqname = sequence
		self._paths = paths
		self.cuts = cuts

		self.shots_new = []
		self.shots_all = []
		self.shots_deleted = []
		self.versions_new = []
		#self.versions_all = []
		self.changes = {}
		self.messages = {}
		self.dry_run = False
		self.project = None
		self.sequence = None
		self.result = None
		self.shots = {}
		self.fps = fps
		#self.args = {'enforce_start_on_zero': enforce_start_on_zero,
		#             'fps': fps}

	def execute(self,
		        overwrite_data = True,
		        auto_name_shots = True,
		        dry_run = None,
		        create_thumbnails = True):
		# Todo: What args to pass to execute() and what to constructor
		self.dry_run = dry_run
		if self.dry_run:
			# make absolutely sure nothing is saved to db
			Project.session.DONT_EVEN_THINK_ABOUT_IT = True
			warnings.warn('`dry_run` is True, so no changes will be applied')

		self.project, self.sequence, self.shots = self._get_database_records(auto_create=True)
		if not self.dry_run: # ehhh?
			self.sequence.audio = self._paths.audio

		if self.shots:
			self._shots_before_changes_applied = _extract_shotdata(self.shots)
		else:
			self._shots_before_changes_applied = None

		if auto_name_shots:
			# Auto rename shots in cutlist according to Qvisten standard -
			#{seqname}_s001.0 etc
			# This should never be used when updating an existing edit
			# FixMe: How this works could be a lot clearer.
			# FixMe: Have some `update_only` argument or whatev
			self._set_shotnames(self.cuts) # todo: set cut.ORPHAN
			if any(['{}' in x.CODE for x in self.cuts]):
				#if any(['{}' in x.CODE for x in self.cuts]):
				raise Exception('skdjskdksjd')
		else:
			# Attempt to figure out which shot corresponds with which cut.
			# This assumes that the footage in the edl contains the shot names
			# - eg q000.0_s000.0_anim.mov
			self._match_cuts_to_shots()
		# ---------------------------------------------------------------------
		for i, cut in enumerate(self.cuts):
			# TODO: MOVE THIS TO APP OR NEW CLASS!
			# Create shots in db if they don't exist; or update existing ones
			# with data from edl
			shot = self._create_or_update_shot(cut, overwrite_data)
			version = create_version(self.app,
						             self.project, self.sequence, shot,
						             cut, self._paths, self.dry_run,
						             self.changes[shot.code])
			if not version.id:
				self.versions_new.append(version)

		if not dry_run:
			Project.commit() # print [x for x in s.dirty]
		else:
			_log('dry_run is True. Nothing changed')

		for c in self.changes.values():
			c['version']['id'] = c['version'].pop('record').id

		# Save an Activity record to db, and pickle files.
##		# The ``result`` object can be html-printed in IPython
##		if not self.dry_run:
##			self.result = self.app.get_changelist(self, dry_run = self.dry_run,
##			                                      shots_before = self._shots_before_changes_applied)
##			self.result.save_activity()
##			self.result.save_pickle()


		#if not dry_run and create_thumbnails:
		#	self.create_thumbnails()

	def _get_database_records(self, auto_create=False, print_=True):
		# FixMe: Importer shouldn't really do this. Perhaps create placeholder shot entries
		if not self.sequence: #self.app.api.find_one('Project', code=self._projectname)
			self.project = Project.find_one(Project.code==self._projectname,
						                    precommit=qshot.NOCOMMIT)

			sequences = Sequence.find(Sequence.project==self.project,
						              Sequence.code==self._seqname,
						              precommit=qshot.NOCOMMIT)
			if sequences:
				_log('Use existing sequence %s' % sequences[0])
				self.sequence = sequences[0]
			else:
				if auto_create:
					self.sequence = Sequence(code=self._seqname,
										     project=self.project, precommit=qshot.NOCOMMIT)
					if not self.dry_run:
						self.sequence.add_to_session()
					_log('Create new sequence: %s' % self.sequence)
				else:
					self.sequence = None

		if not self.shots and self.sequence.id:
			# If sequence did exist, fetch shots on it. If sequence had to be created, that means we will have to create shots as well
			self.shots = Shot.find(Shot.sequence_id==self.sequence.id,
			                       joinedload=['versions'], precommit=qshot.NOCOMMIT)
			self.shots = dict((s.code,s) for s in self.shots)
		return self.project, self.sequence, self.shots

	def _set_shotnames(self, cuts, seqname=''):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		seqname = seqname or self._seqname
		names = []
		for i, cut in enumerate(cuts):
			name = self.app.get_shotname_from_cut(cut, seqname, i+1)
			cut.CODE = name
			names.append(name)
		return names

	def _match_cuts_to_shots(self):# match_by='code'):
		cuts_by_name = {}
		dupes = []
		for c in self.cuts:
			name = c.clip_name[:13]
			if name in cuts_by_name:
				dupes.append(name)
			else:
				cuts_by_name[name] = c

		if dupes:
			raise Exception('Duplicate names in edl: %s' % ', '.join(dupes))

		x = {'sourcelist_orphans': {},
			 'targetlist_orphans': {},
			 'matches': {}}

		for name in sorted(cuts_by_name.keys()):
			cut = cuts_by_name[name]
			if name in self.shots.keys():
				_log('Shot exists: %s' % name)
				cut.CODE = name
				self.shots[name].CUT = cut # not needed
				cut.NEW = False
				x['matches'][name] = {'cut': cut, 'shot': self.shots[name]}
			else:
				_log('New cut: %s' % name)
				x['sourcelist_orphans'][name] = cut
				cut.CODE = name
				cut.NEW = True

		for s in self.shots.values():
			if not hasattr(s, 'CUT') and s.status != 'omt':
				_log('Orphan shot: %s' % name)
				if not self.dry_run:
					s.status = 'hld'
				self.shots_deleted.append(s)
				self.shots_all.append(s) # blehhrgg
				_log('Remove shot '+s.code)
				msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
				self.messages[s.code] = msg
				x['targetlist_orphans'][s.code] =  s
		return x


	def _create_or_update_shot(self, cut, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		code = cut.CODE # The shotname
		shot = self.shots.get(code)
		self.changes.setdefault(code, {'edl': self.paths['edl'],
				                       'edl_text': '\n'.join(cut.lines)})
		if shot:
			_log(code + ' - updating existing shot', spaces=4)
			self.changes[code]['create_shot'] = False
			# `set_shot_data()` is located on App, not Importer. Kind'a stupid, but it
			# makes overriding the method easier. We should probably move it back to
			# Importer class, or have a separate data setter class. Also,
			# _apply_cutdata_to_shot is still on Importer, so there's no rhyme or
			# reason to this at all
			changes = self.app.set_shot_data(cut, shot, self.dry_run)
			self.changes[code].update(changes)
		else:
			self.changes[code]['create_shot'] = True
			shot = Shot()
			_log('CREATE SHOT %s' % code, spaces=4)
			self.app.set_shot_data(cut, shot)
			if not self.dry_run:
				shot.add_to_session()
			self.shots_new.append(shot)
##			#msg = ('<font color=blue>  Create <b>%s</b> (%s frames)</font><br>' % (shot.code, shot.cut_duration))
			_log('Created shot %s' % shot, spaces=4)

		if not shot.id or overwrite_data:
			changes = self._apply_cutdata_to_shot(shot, cut)
			self.changes[code].update(changes)

		if not shot.description and not self.dry_run:
			# Temp fix to make life easier - perhaps we should add this to
			# a note or something
			shot.description = '\n'.join(cut.lines)

		if len(self.changes[code]) > 1:
			changes['cut_text'] = '\n'.join(cut.lines)
		else:
			_log('No changes on ' + shot.code, spaces=4)
		self.shots_all.append(shot)
		return shot


	def _apply_cutdata_to_shot(self, shot, cut):
		# not sure if cut_in/out should be same
		if self._projectname=='knerten4':
			change_values = {
				'cut_in':   cut.source_in.frame,
				'cut_out':  cut.source_out.frame-1,
				'edit_in':  cut.edit_in.frame,
				'edit_out': cut.edit_out.frame-1}
		else:
			change_values = {
				'cut_in':   cut.edit_in.frame,
				'cut_out':  cut.edit_out.frame-1,
				'edit_in':  cut.edit_in.frame,
				'edit_out': cut.edit_out.frame-1}

		changes = {}
		length = shot.cut_duration # store length BEFORE any cut changes are applied
		#changed['length'] =  [shot.cut_duration]

		for key, new_value in change_values.items():
			_update_attr(shot, key, new_value, self.dry_run, changes)
##			old_value = getattr(shot, k)
##			if old_value != new_value:
##				changed[k] = [old_value, new_value]
####				if not dry_run or shot.id is None:
####				print('setattr',shot, k, new_value)
##				setattr(shot, k, new_value)

		if changes and not self.dry_run:
			if isinstance(length, long):
				length = int(length)
			changes['length'] = (length, shot.cut_duration)
##		print shot['code'], changed
		return changes


	def create_thumbnails(self, overwrite=False):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		tm_total = time.time()
		import qshot.thumbnail_party as filmstrip
		for i, s in enumerate(self.shots_all): # new shots, changed shots?
			for v in s.versions:
				if not v._thumbnail or overwrite:
					tm = time.time()
					qshot.thumbnail_party.create_filmstrip(v)
					_log('Created %s thumbnails in %s sec (%i of %i)'
						 % (s.code, round(time.time()-tm, 1),
							i+1, len(self.shots_all)))
		_log('Created all thumbnails in %s sec' % round(time.time()-tm_total, 1))



from qshot.lib.edl import t2f, f2t
#assert f2t(900130, 25) == '10:00:05:05'
EDL_START = 900130
#movie_start = t2f('09:59:55:00', 25)
MOVIE_START = 899874
VERSION_OFFSET = (EDL_START - MOVIE_START) + 2

def create_version(app, project, sequence, shot, cut, paths, dry_run, changes):
	# todo: Check if version exists
	movie = Path(paths['movie'])
	version_code = app.get_versionname(project, sequence, shot, cut, paths, movie) # oh god, what a mess
	version_code.replace('_v001','') # why remove v001?
	#version_code = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
	version = None
	if shot.versions:
		for shot_version in shot.versions:
			if version_code == shot_version.code:
				version = shot_version
				break

	if not version:
		version = Version(version_code,
				          project = project,
				          sequence = sequence,
				          shot = shot,
				          layer = 'animatic2',
				          oldest = paths['movie_date'],
				          newest = paths['movie_date'],
				          master = True)
		changes['create_version'] = True
		_log('Create version '+version_code, spaces=2)
	else:
		changes['create_version'] = False
		_log('Update version %s' % version)

	filetype = Path(paths['movie']).ext
	version_args = dict(code          = version_code,
		                name          = 'animatic2', # knerten4 hack - or maybe always source movie
		                source_in     = cut.edit_in.frame,
		                source_out    = cut.edit_out.frame-1,
		                length        = cut.edit_length,
		                _filetypes    = filetype[1:],
		                path_root     = paths['root'],
		                path_base     = (paths['movie']).replace(paths['root']+'/', '').replace(filetype, '.%s'),
		                size          = movie.size_bytes(),
		                step          = 'animatic',
		                _metadata = str({'import_edit_version': IMPORT_ANIMATIC_VERSION,
		                                 'user':                qshot.LoggedInUser.name,
		                                 'qshot_version':       qshot.__detailed_version__})
		                )

	changes['version'] = {'record': version}
	for k, v in version_args.items():
		current_value = getattr(version, k)
		if current_value != v:
			#if k not in ('_metadata', 'id',
			changes['version'][k] = (current_value, v)
			if not dry_run:
				setattr(version, k, v)
			_log('%s = %s' % (k, v), spaces=6)

	if not dry_run and not version.id:
		version.add_to_session()
	return version


# ------------------------------------------------------------------------------

class EditPaths(sdict):
	""" par example: ::

	  {'audio': '',
	  'audio_output': 'N:/knerten4/footage/000_movie/audio/SHOTNAME_v001.wav',
	  'date_edl': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
	  'movie_date': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
	  'date_wav': None,
	  'date_xml': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
	  'edit_version': 'v001',
	  'edl': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.edl',
	  'import_dir': u'N:/knerten4/editorial/qshot_import/q000.0_movie',
	  'movie': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.mp4',
	  'premiere': '',
	  'projectname': 'knerten4',
	  'root': 'N:/knerten4',
	  'seq_dir': 'N:/knerten4/editorial/sequences/000_movie',
	  'seqname': '000_movie',
	  'shot_output': 'N:/knerten4/editorial/sequences/000_movie/animatic/SHOTNAME_v001.mov',
	  'wav': '',
	  'xml': u'N:/knerten4/editorial/qshot_import/q000.0_movie/KNERTEN_09_20161027_TC_spor1.xml'}
	"""
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, project, seqname, import_dir,
		         custom_edit_name = False,
		         path_overrides = None,
		         version = 1,
		         **swallow):
		if custom_edit_name and version:
			raise qshot.ArgumentError('Cannot pass both `custom_edit_name` and `version`')
		self.path_overrides = path_overrides = (path_overrides or {})
		self.version = version

		self.app = app
		isinstance(app, ImportEdlApp)

		self._args = locals().copy()
		del(self._args['self'], self._args['app'], self._args['swallow'])

		import_dir = Path(import_dir).fslash
		if '{' in import_dir:
			import_dir = import_dir.format(**self._args)
		#elif not import_dir.parent.endswith('editorial/qshot_import'):
		#	raise Exception('import_dir is not located in editorial/qshot_import')
		paths = {
		    'root':        PROJECT_ROOT_HACKBANG.get(project['code'],
		                                             'N:/%s' % project['code']),\
		    'projectname': project['code'],
		    'seqname':     seqname,
		    'import_dir':  ''
		}
		if import_dir:
			files_by_type = self.find_files(import_dir, path_overrides)
			paths.update({
			    'import_dir':  import_dir.str,
			    'edl':         files_by_type['edl'].str,
			    'movie':       files_by_type['mov'].str,
			    'premiere':    (files_by_type['prproj'].str
			                    if files_by_type.get('premiere') else '')})

			for ext in ('xml','wav'):
				if files_by_type[ext]:
					paths.update({ext: files_by_type[ext].str,
						          'date_'+ext: files_by_type[ext].modified().datetime})
				else:
					paths.update({ext: '', 'date_'+ext: None})
		else:
			paths.update(path_overrides)

		paths['audio'] = paths['wav']
		for k in ('movie','edl'):
			if paths[k]:
				paths[k+'_date'] = Path(paths[k]).modified().datetime
			else:
				paths[k+'_date'] = ''

		# Not totally sure what this is for, or if it's needed
		self._set_edit_version(paths, custom_edit_name, version, import_dir)

		paths['seq_dir']    = '{root}/editorial/sequences/{seqname}'.format(**paths)

		# audio_output path for stop motion projects is completely different and will be set elsewhere
		paths['audio_output']  = '{root}/footage/{seqname}/audio/SHOTNAME_{edit_version}.wav'.format(**paths)
		paths['shot_output']   = '{seq_dir}/animatic/SHOTNAME_{edit_version}.mov'.format(**paths)

		self.__dict__.update(paths)

	def find_files(self, import_dir, path_overrides):
		files_by_type = import_dir.files()
		files_by_type = {'edl':[], 'xml':[], 'mov':[], 'mp4':[], 'wav':[], 'prproj':[]}
		for f in Path(import_dir).files():
			ext = f.ext2
			if ext in files_by_type:
				files_by_type[ext].append(f)

		if files_by_type['mp4'] and not files_by_type['mov']:
			files_by_type['mov'] = files_by_type.pop('mp4')
		else:
			files_by_type.pop('mp4')

		for ext, files in files_by_type.items():
			if path_overrides.get(ext):
				if '/' in path_overrides[ext] or '\\' in path_overrides[ext]:
					files_by_type[ext] = path_overrides[ext]
				else:
					files_by_type[ext] = import_dir / path_overrides[ext]

			elif ext not in ('prproj','xml','wav') and not files:
				raise OSError('Cannot find %s' % ext)

			elif ext == 'wav':
				files_by_type['wav'] = self._check_files_wav(files)

			elif ext == 'mov' and len(files) > 1:
				print("ERROR\nToo many mov files in %s.\n"
			          "Please specify `path_movie` when calling `Importer`.\n"
			          "For example `Importer(path_movie='my_snazzy.movie')\n"+('-'*80)) % import_dir
				raise Exception('Too many mov files in folder %s`' % import_dir)

			elif ext != 'prproj' and len(files) > 1:
				raise Exception('Too many %s files' % ext)

			elif files:
				files_by_type[ext] = files[-1]

			else:
				files_by_type[ext] = None

		del(files,ext,)
		return files_by_type


	def _set_edit_version(self, paths, custom_edit_name, version, import_dir):
		"""Not totally sure what this is for, or if it's needed	"""
		if custom_edit_name:
			paths['edit_version'] = custom_edit_name
		elif isinstance(version, basestring):
			paths['edit_version'] = version
		elif isinstance(version, (int,long)):
			paths['edit_version'] = 'v%03d' % version
		else:
			edit_version = import_dir.split('_')[-1]
			if edit_version.startswith('v') \
			   and all([x.isdigit() for x in edit_version[1:]]):
				paths['edit_version'] = 'v{0:03d}'.format(int(edit_version[1:]))
			else:
				raise Exception('Folder name doesnt end with v00x')

	def serialize(self):
		data = {}
		for k,v in self.items():
			data[k] = str(v)
		return data

	def _check_files_wav(self, files):
		if len(files) > 1:
			# If this is a stop motion project, we may have multiple audio files
			wavs = [x for x in files if 'vomufx' in x.lower()]
			if len(wavs) == 1:
				return wavs[0]
			raise Exception('Too many wav files')
		return files[0]

def check_cut_duration():
	shots = m.Shot.find(m.Shot.projectname=='hakkebakke')
	for s in shots:
		if s.cut_duration != s.cut_out - s.cut_in + 1\
		   and (s.cut_out, s.cut_in) != (0,0):
			raise Exception('cut_duration')



class ChangeList(object):
	def __init__(self, app, importer, dry_run=False, **data):
		self.importer = importer
		self.dry_run = dry_run
		self.data = data
		self.app = app
		isinstance(app, ImportEdlApp)

		self.data.update({
			'qshot_version': qshot.__detailed_version__,
			'qshot_user':    qshot.LoggedInUser.name,
			'shots_after':   _extract_shotdata(importer.shots),
			'new_shots':     [{'code':x.code,
				               'id': x.id} for x in importer.shots_new],
			'changes':       importer.changes,
			'messages':      importer.messages,
			'paths':         importer.paths.serialize(),
			'cutlist':       importer.cuts.serialize()
		})

	def _repr_html_(self):
		imp = self.importer
		html = '<h3>Created %i shots</h3>' % len(imp.new_shots)
		html += qshot._ipython.entitylist(('code','id','project_id','sequence_id','cut_duration'),
				                          imp.new_shots)
		html += '<h3>Created %i versions</h3>' % len(imp.new_versions)
		html += qshot._ipython.entitylist(('code','id','shot_id','path_base'),
				                          imp.new_versions)
		return html


	def save_pickle(self, f=''):
		if not f:
			f = Path(r'C:\qvisten_pipeline\qshot-dev\qshot\editorial\savepoint\%s\%s_{0}.pcl'
					 % (self.importer._projectname, self.importer._seqname))\
				.append_date(now=True)
		else:
			f = Path(f)
		pickle_cutlist, pickle_data = None, None
		try:
			picklefile_cutlist = Path(f.format('cutlist'))
			picklefile_cutlist.write(self.importer.cuts, pickle=True)
			pickle_cutlist = picklefile_cutlist.read(pickle=True)
		except Exception as err1:
			print 'pickle error', repr(err1), picklefile_cutlist

		try:
			picklefile_data = Path(f.format('data'))
			picklefile_data.write(self.data, pickle=True)
			pickle_data = picklefile_data.read(pickle=True)
		except Exception as err2:
			print 'pickle error', repr(err2), picklefile_cutlist

		text = 'import datetime\nfrom qshot import Path\n\n'+pprint.pformat(self.data)
		prettyprinted = Path(f.replace('.pcl','.py').replace('_{0}','')).write(text)

		self.picklefile_cutlist, self.picklefile_data, self.prettyprinted \
			= picklefile_cutlist, picklefile_data, prettyprinted


	def save_activity(self):
		shot = self.importer.all_shots[0]
		seq = self.importer.sequence
		activity = Activity(("Imported sequence '%s' into project '%s'"
				             % (seq.code, shot.projectname)),
				            name          = 'Import Shots',
				            project_id    = shot.project_id,
				            projectname   = shot.projectname,
				            entity_type   = 'Sequence',
				            entity_code   = seq.code,
				            entity_id     = seq.id,
				            sequence_id   = seq.id,
				            sequence_code = seq.code,
				            text = ("Imported %i shots from %s"
				                    % (len(self.data['new_shots']),
				                       self.data['paths']['edl'])),
				            data = self.data)
		if not self.dry_run:
			activity.add_to_session()
			activity.commit()
		self.activities = activity


class _ChangePreview(sdict):
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, importer, project, sequence, shots):
		self.app = app
		self._importer = importer
		isinstance(app, ImportEdlApp)
		isinstance(importer, Importer)
		imp = importer
		cuts = imp.cuts#edl.EditList(imp.paths['edl'])
		#if self.cut_range:
		#	cuts = cuts[self.cut_range[0]:self.cut_range[1]]

		self.import_edl   = imp.paths['edl']
		self.import_movie = imp.paths['movie']

		if not shots:
			self.existing_shots = []
			self.create_shots_count = len(cuts)
		else:
			self.existing_shots = shots.values()
			self.create_shots_count = len(cuts) - len(shots)
		self.existing_sequence = sequence
		self.create_sequence = imp._seqname if sequence is None else False

		imp._set_shotnames(cuts, imp._seqname)
		create_shots = []
		for c in cuts:
			if c.CODE not in shots:
				#create_shots.append('%s - <tt>%s - %s</tt> (%i frames)' % (c.CODE, c.edit_in, c.edit_out, c.edit_length))
				create_shots.append(c)
		self.create_shots = edl.EditList(create_shots)#._repr_html_()

		self.get_edit_changes(shots, cuts)


	def _repr_html_(self):
		import jinja2
		rows = []
		for k,v in self.__dict__.items():
			if k.startswith('_'):
				continue
			elif k=='create_shots':
				if len(self.create_shots) == 0:
					rows.append((k,'[]'))
			elif hasattr(v, '_repr_object'):
				rows.append((k, v._repr_object(True)))
			else:
				rows.append((k,v))

		html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		html = html.render(rows=rows)

		html += '<br><h3>Create Shots</h3>'
		html += self.create_shots._repr_html_()

		return html

	def get_edit_changes(self, shots, cuts):
		changes = {}
		for c in cuts:
			if c.CODE in shots:
				s = sdict(shots[c.CODE].extract())
				x =  self._importer._apply_cutdata_to_shot(s, c)
				if x:
					changes[c.CODE] = x
		if changes:
			self.edit_changes = self.make_table(changes)
		else:
			self.edit_changes = None

	def make_table(self, changes):
		class Changes(object):
			def _repr_html_(self):
				change_table = []
				columns = ['shot','edit_in','edit_out','cut_in','cut_out','length']
				for shotname, change in changes.items():
					entry = [shotname]
					for key in columns[1:]:
						if key not in change:
							entry.append('')
						elif change[key][0] != change[key][1]:
							#entry.append(('%i <span class="glyphicon glyphicon-arrow-right"></span> %i' % (change[key][0], change[key][1])))
							entry.append(('%i > %i' % (change[key][0], change[key][1])))
						else:
							entry.append('<font color=grey>unchanged: %s</font>'% change[key][0])
					change_table.append(entry)

				import jinja2
				html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
				html = html.render(headers=columns, rows=change_table)
				return html
		return Changes()


class ExportAudio(object):
	def __init__(self, app, project, sequence, shots, custom_edit_name=False,
	             paths = None, version = None):
		self.app = app
		self.paths = paths
		isinstance(app, ImportEdlApp)

		self.result = None
		if isinstance(project, basestring):
			self.project = Project.find_one(Project.code==project)

			self.sequence = Sequence.find_one(Sequence.project==self.project,
						                      Sequence.code==sequence)

			self.shots = Shot.find(Shot.sequence==self.sequence)
			#self.shots = dict((s.code,s) for s in self.shots)
		else:
			self.project, self.sequence, self.shots = project, sequence, shots

##		self.import_dir = import_dir
##
##		self.paths = self.app.get_editpaths(self.project.code, self.sequence.code,
##				                            import_dir,
##				                            custom_edit_name=False,
##				                            path_overrides = {'mov': path_movie,
##				                                              'wav': path_audio,
##				                                              'edl': path_edl},
##				                            version = version)
##

	def _repr_html_(self, data=None):
		if not self.result:
			return repr(self)
		return self._AudioExportResult(self.result)._repr_html_()


	def preview(self):
		result = self.execute(skip_existing=True, overwrite=False,
				              dry_run=True, verbosity=0)
		self.result = []
		return result


	def execute(self, skip_existing=True, overwrite=False, dry_run=False, verbosity=1, save_db=True):
		self.result = []
		for s in self.shots: # s= se
			args = {'audio_seq':     self.paths.audio,
					'audio_shot':    self.paths.audio_output.replace('SHOTNAME', s.code),
					'shot_start':    s.edit_in,
					'shot_end':      s.edit_out+1,
					#'length_audio':  s.cut_duration,
					'fps':           self.project.fps,
					'audio_offset':float(s.edit_in) / self.project.fps * -1,
					'overwrite':     overwrite,
					'skip_existing': skip_existing,
					'dry_run':       dry_run,
					'logger':        _log}

			if verbosity==1:
				_log('')
				_log(('Export {shotname}'
				      '\n  "{audio_shot}" - {shot_start}-{shot_end}'
				      '\n  length: {length} - audio_offset: {audio_offset}'
				      ).format(length=s.cut_duration, shotname=s.code, **args))
			elif verbosity==2:
				args['print_'] = True
				_log('-'*100)
				_log(('EXPORTING "{audio_shot}" - {shot_start}-{shot_end}'
				      ' (length: {length} - audio_offset: {audio_offset}').format(length=s.cut_durationm **args))
				args['print_'] = True

			export_result = self.export_shot(**args)

			if dry_run:
				export_result['id'] = None
			elif save_db and export_result['result']:
				audio_record, activity = \
				    export_audio._create_audiofile_db_record(s, export_result, commit=True)
				export_result['id'] = audio_record.id
				self.result.append(audio_record)
		if dry_run:
			_log('WARNING: `dry_run` is True. Nothing has been changed')
		return self._AudioExportResult(self.result)


	def export_shot(self, audio_seq='', audio_shot='',
		            shot_start=None, shot_end=None, audio_offset=None, fps=None,
		            skip_existing=True, overwrite=False,
		            callback=None, dry_run=False, logger=None):
		args = locals().copy(); del(args['self'])
		return export_audio.export_shot_audio(**args)

	class _AudioExportResult(object):
		def __init__(self, data):
			self.data = data

		def _repr_html_(self):
			import jinja2
			headers = ['id','shotname','start','end','fps','audio_offset',
					   'result','result_message','audio_shot']

			#data = data or self.result
			data = [[row[k] for k in headers] for row in self.data]

			html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
			html = html.render(headers=headers, rows=data)
			return html

from qshot.core import Application

class SaveActivities(object):
	def __init__(self, shots, sequence, paths_edl, paths_movie, changes,
	             shots_new, shots_deleted, versions_new, dry_run, lazy=False):
		activities = []
		self.shots = shots
		self.sequence = sequence
		self.paths_edl = paths_edl
		self.paths_movie = paths_movie
		self.changes = changes
		self.shots_new = shots_new
		self.shots_deleted = shots_deleted
		self.versions_new = versions_new
		self.dry_run = dry_run
		if not lazy:
			self.main()

	def main(self):
		if self.shots_deleted:
			shots_deleted = ', removed %i shots' % len(self.shots_deleted)
			for shot in self.shots_deleted:
				# Not sure what this is for
				self.changes[shot.code] = {'remove': True}

##		seq = self.sequence
##		updated = [x for x in self.changes.values() if len(x)>1]
##		shots_created, shots_deleted, create_versions = '','', ''
##		if self.shots_new:
##			shots_created = ', created %i shots' % len(self.shots_new)
##		if self.shots_deleted:
##			shots_deleted = ', removed %i shots' % len(self.shots_deleted)
##			for shot in self.shots_deleted:
##				# fickit
##				self.changes[shot.code] = {'remove': True}
##		if self.versions_new:
##			create_versions = ', created %i versions' % len(self.versions_new)

		# mess mess mess
		for shotname, change in self.changes.items():
			change['shot_id'] = self.shots.get(shotname).id
			if 'version' in change:
				change['version_id'] = change['version']['id']
				del(change['version'])

		self.sequence_activity = self._create_sequence_activity()#updated, create_versions,
##		                                                        shots_created, shots_deleted,
##		                                                        paths_edl)


		# Bizarre bug: Creating activities for shots appear to sometimes fail
		# the FIRST time but not the second!
		self.shot_activities = []
		try:
			for shotname in sorted(self.changes.keys()):
				shot_activity = self._create_shot_activity(shotname)
				self.shot_activities.append(shot_activity)
		except EOFError:
			activities = []
			for shotname in sorted(self.changes.keys()):
				shot_activity = self._create_shot_activity(shotname)
				self.shot_activities.append(shot_activity)

##		cache = Path(self.paths_edl).replace('.edl', '-activities.pickle')
##		cache.write(activities, pickle=True)
		if not self.dry_run:
			for ac in self.shot_activities:
				ac.add_to_session()
			Activity.commit()

	def _create_sequence_activity(self):#, updated, create_versions, shots_created, shots_deleted, paths_edl):
		seq = self.sequence
		updated = [x for x in self.changes.values() if len(x)>1]
		shots_created, shots_deleted, create_versions = '','', ''
		did_what = []
		if len(updated)-len(self.shots_new):
			did_what.append('updated %s shots' % (len(updated)-len(self.shots_new)))
		if self.shots_new:
			did_what.append('created %i shots' % len(self.shots_new))
		if self.shots_deleted:
			did_what.append('removed %i shots' % len(self.shots_deleted))
		if self.versions_new:
			did_what.append('created %i versions' % len(self.versions_new))
		did_what = ', '.join(did_what)
		did_what = did_what[0].upper()+did_what[1:]

		text = "%s - using '%s'" % (did_what, self.paths_edl.replace('\\','/'))

		seq_activity = dict(code = ("Imported sequence '%s' into project '%s'"
	                                % (seq.code, seq.projectname)),
	                        name          = 'Import Editorial',
	                        group         = 'import_edl',
	                        project_id    = seq.project_id,
	                        projectname   = seq.projectname,
	                        entity_type   = 'Sequence',
	                        entity_code   = seq.code,
	                        entity_id     = seq.id,
	                        sequence_id   = seq.id,
	                        sequence_code = seq.code,
	                        text          = text,
	                        data          = {
	                            'edl': self.paths_edl,
	                            'mov': self.paths_movie,
	                            'changes': self.changes}
		                    )
		seq_activity = Activity(**seq_activity)
		#activities.append(seq_activity)
		if not self.dry_run:
			seq_activity.add_to_session()
			seq_activity.commit()
		return seq_activity

	def _create_shot_activity(self, shotname):
		changes = self.changes[shotname]
		_log('Save activity for %s' % shotname)
		if len(changes) > 1:
			data = {
		        'sequence_activity': self.sequence_activity.id,
		        'edl': self.paths_edl,
		        'mov': self.paths_movie,
		        'changes': self.changes[shotname],
		        #'log': '\n'.join([x for x in LOG_TEXT if shotname in x])
			}
			shot = self.shots[shotname]
			text = ''
			if changes.get('create_shot'):
				text = 'Import edl - Create new shot'
			elif 'remove' in changes:
				text = 'Import edl - Remove shot'
			elif 'length' in changes and changes['length'][0] != changes['length'][1]:
				text = 'Import edl - Change shot length'
			else:
				text = 'Import edl'
			#_log('%s -- %s' % (text, text))
			text = '%s\n%s' % (text, self.sequence_activity.text)

			shot_activity = dict(code = ("Imported sequence '%s' into project '%s'"
		                                 % (self.sequence.code, shot.projectname)),
		                         name          = 'Import Editorial',
		                         group         = 'import_edl',
		                         project_id    = shot.project_id,
		                         projectname   = shot.projectname,
		                         entity_type   = 'Shot',
		                         entity_code   = shot.code,
		                         entity_id     = shot.id,
		                         shot_id       = shot.id,
		                         shotname      = shot.code,
		                         shot_code     = shot.code,
		                         text          = text,
		                         data          = data)
			shot_activity = Activity(**shot_activity)
			return shot_activity


class ImportEdlApp(object):
	id_2018 = ('Qshot','ImportEdlApp-%s' % qshot.__id2__)

	def __init__(self, project='', sequence='', import_dir = '',
		         custom_edit_name = False,
		         cut_range = None,
		         fps = 24,
		         path_audio = '',
		         path_movie = '',
		         path_edl = '',
		         enforce_start_on_zero = True):
		#super(ImportEdlApp, self).__init__(project=project)
		self.args = locals().copy()
		del(self.args['self'], self.args['path_movie'], self.args['path_edl'])
		self.project = {'code': project}
		self.sequence = sequence
		self.args['path_overrides'] = {'movie': path_movie,
				                       'edl': path_edl,
				                       'wav': path_audio}

		self.paths = self.get_editpaths()
		self.cuts = self.read_edl(fps, enforce_start_on_zero)
		self.importer = None
		self.html = Html(self)

	def get_importer(self, **kwargs):
		"""Init the ``Importer``. Override this method to use a custom version."""
		args = dict(app=self,
				    paths = self.paths,
				    project = self.project['code'],
				    sequence = self.sequence,
				    cuts = self.cuts,
				    custom_edit_name = self.args['custom_edit_name'],
				    cut_range = self.args['cut_range'],
				    enforce_start_on_zero = self.args['enforce_start_on_zero'],
				    fps = self.args['fps'],
				    import_dir = self.args['import_dir'],
				    path_audio = self.args['path_audio'],
				    path_overrides = self.args['path_overrides'])
		args.update(kwargs)
		importer = Importer(**args)
		isinstance(self.importer, Importer)
		return importer

	#@timing
	def import_sequence(self,
		                overwrite_data=True,
		                auto_name_shots=True,
		                dry_run=None,
		                create_thumbnails=True):
		if not self.importer:
			self.importer = self.get_importer()
		self.importer.execute(overwrite_data=overwrite_data,
				              auto_name_shots=auto_name_shots,
				              dry_run=dry_run,
				              create_thumbnails=create_thumbnails)
		return self.importer

	def save_activity(self):
		# FixMe: Move this somewhere else - its own class or just a standalone function
		_log('\nSAVE ACTIVITY')
		imp = self.importer
		self.activities = SaveActivities(
		    shots       = dict((s.code,s) for s in imp.shots_all),
		    sequence    = imp.sequence,
		    paths_edl   = self.paths.edl,
		    paths_movie = self.paths.movie,
		    changes     = imp.changes,
		    shots_new   = imp.shots_new,
		    shots_deleted=imp.shots_deleted,
		    versions_new= imp.versions_new,
		    dry_run     = imp.dry_run
		)

	#@timing
	def get_editpaths(self):
		"""Init ``EditPaths``. Override this method to use a custom version."""
		paths = EditPaths(self, self.project, self.sequence,
				          import_dir = self.args['import_dir'],
				          custom_edit_name = self.args['custom_edit_name'],
				          path_overrides = self.args['path_overrides'])
		return paths


	#@timing
	def read_edl(self, fps, enforce_start_on_zero, cut_range=None):
		self.cuts = cuts = edl.EditList(self.paths['edl'], fps=fps)
		if cut_range:
			assert len(cut_range)==2
			assert isinstance(cut_range, (list,tuple))
			cuts = cuts[cut_range[0]:cut_range[1]]
		if cuts[0].edit_in.frame > 0 \
		   and enforce_start_on_zero:
			print ('Cannot continue when edl starts on another number than 0.'
				   '\nInstance `ImportEdlApp` with `enforce_start_on_zero` to avoid this error')
			raise Exception('The sequence starts on %i, not 0' % cuts[0].edit_in.frame)
		return cuts


	#@timing
	def changelist(self, *args, **kwargs):
		#if not self.importer:
		#	self.importer = Importer(self, paths=self.paths, cuts=self.cuts)
		self._changelist = ChangeList(self, self.importer, *args, **kwargs)
		return self._changelist


	def create_thumbnails(self, overwrite=False):
		if not self.importer:
			self.importer = self.get_importer()
		if not self.importer.shots_all:
			if not self.importer.shots:
				self.importer._get_database_records()
			self.importer.shots_all = sorted(self.importer.shots.values(), key=lambda s: s.code) # hack
		self.importer.create_thumbnails(overwrite=overwrite)


	def export_audio(self, execute=True, overwrite=False, skip_existing=True, **kwargs):
		# (self, app, project, sequence, shots, import_dir, custom_edit_name=False,
		#        path_movie='', path_audio='', path_edl='', version = None):
		if not self.importer:
			self.importer = self.get_importer()
		if not self.importer.shots:
			self.importer._get_database_records()
		shots = sorted(self.importer.shots.values(), key=lambda s: s['code'])
		if not shots:
			warnings.warn('No shots found. Cannot create audio')
			return
		args = dict(project = self.importer.project,
				    sequence = self.importer.sequence,
		            shots = sorted(self.importer.shots.values(), key=lambda s: s['code']),
				    paths = self.paths,
				    #import_dir = self.args['import_dir'],
				    custom_edit_name = self.args['custom_edit_name'],
		            #path_movie = self.paths.movie,
		            #path_audio = self.paths.audio,
		            #path_edl = self.paths.edl,

		            version = None)
		args.update(kwargs)
		self.audio_exporter = ExportAudio(self, **args)
		if execute:
			self.audio_exporter.execute(overwrite=overwrite,
			                            skip_existing=skip_existing)
		return self.audio_exporter

	def create_version(self, *args, **kwargs):
		return create_version(self, *args, **kwargs)

	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		name = '{seqname}_s{num:03d}.0'.format(seqname=seqname, num=num)
		return name

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		name = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
		return name

	def set_shot_data(self, cut, shot, dry_run=False): # plugin/hook
		# set_shot_data() is located on App, not Importer. Kind'a stupid, but it
		# makes overriding the method easier. We should probably move it back to
		# Importer class, or have a separate data setter class. Also,
		# _apply_cutdata_to_shot is still on Importer, so theres no rhyme or
		# reason to this at all
		changes = {}
		imp = self.importer
		_update_attr(shot, 'code', cut.CODE, dry_run, changes)
		#_update_attr(shot, 'status', 'rdy', changes)
		_update_attr(shot, 'project', imp.project, dry_run, changes)
		_update_attr(shot, 'sequence', imp.sequence, dry_run, changes)
		return changes

	def preview(self):
		imp = self.importer or self.get_importer()
		project, sequence, shots = imp._get_database_records(auto_create=False, print_=False)
		self._changepreview = _ChangePreview(self, imp, project, sequence, shots)
		return self._changepreview



class Html(object):
	def __init__(self, app):
		self._app = app

	@property
	def shots(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		return self._app.preview()._repr_html_()

	@property
	def changes(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		changes = self._app.preview()
		if changes.edit_changes:
			return changes.edit_changes._repr_html_()
		else:
			return 'No changes. This may be because no shots exist yet'

	@property
	def cuts(self):
		return self._app.cuts._repr_html_()

	@property
	def paths(self):
		return self._app.paths._repr_html_()


def _update_attr(entity, key, value, dry_run=False, changes=None):
	"""
	Esto es tán rematadamente erroneo. Alguien ha debido estar borracho
	mientras editaba la animática"""
	assert dry_run	in (None, True, False, 0, 1), TypeError('dry_run')
	old_value = getattr(entity, key)
	if old_value != value:
		if not dry_run:
			setattr(entity, key, value)
		if changes is not None:
			assert isinstance(changes, dict)
			if isinstance(old_value, long):
				old_value = int(old_value)
			changes[key] = (old_value, value)
			_log('%s - %s = %s > %s' % (entity.code, key, old_value, value), spaces=4)
		return True
	return False


class KnertenImportApp(ImportEdlApp):
	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		imp = self.importer
		shotnum = cut.lines[0].split(' ')[0][2:]
		name = '%s %s %s' % (shotnum, cut.reel, cut.clip_name or '')
		return name.strip().replace('.MOV','')

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		return shot['code'] + '_picturelock'

	def set_shot_data(self, cut, shot): # plugin/hook
		super(KnertenImportApp, self).set_shot_data(cut, shot)
		shot.title = '%s %s' % (cut.reel, cut.clip_name)


def _extract_shotdata(shots, strip_thumbnails=False):
	pickleshots = {}
	if isinstance(shots, dict):
		shots = shots.values()
	for s in shots:
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots



def apply_audio_damnit():
	# Audio was created but Qshot not updated w audio info. Investigate later
	shots = Shot.find(Shot.projectname=='nsb_app_2017')
	for s in shots:
		s.audio = r"P:\nsb_app_2017\footage\%s\audio\%s_v001.wav" % (s.seqname, s.code)
		s.audio_offset = s.cut_in
	Shot.commit()
if __name__=='__main__':
	apply_audio_damnit()


if __name__=='__main__':
	SEQNAME = 'q000.2'
	PROJECTNAME = 'sabeltann'

	while not SEQNAME:
		seq = raw_input('Please enter sequence name:')
		import qconfig.naming
		if not qconfig.naming.is_seqname(seq):
			print('I dont think thats a correctly formatted sequence name')
		else:
			SEQNAME = seq

	ARGS = {
		'project':          PROJECTNAME,
		'sequence':         SEQNAME,
		'import_dir':       '',#r'G:\solan3\editorial\qshot_import\animatic2\q301.0_animatic4_v001',
		'enforce_start_on_zero': False,
		'fps':              24,
		# path override arguments are only needed when import folder contains more than one
		# file of that type. If only file exists, Qshot finds it automatically
		#'path_movie':      r'N:\sabeltann\editorial\main_edit\reels\2018-03-23_sabeltann_animatic2_Scene_Numbers.mov', # eg SEQNAME+'_animatic1_v001.mov',
		#'path_edl':        r'N:\sabeltann\editorial\main_edit\output\toQshot\2018-03-23\2018-03-23_sabeltann_animatic2_scnummerLESS_v004.edl',
		##'cut_range':       [0,20]
	}
##	SEQNAME = 'q006.0'
##	ARGS = {
##		'project':          'kutoppen',
##		'sequence':         SEQNAME,
##		'import_dir':       r'N:\kutoppen\editorial\qshot_import\%s_animatic_v001' % SEQNAME,
##		'enforce_start_on_zero': False,
##		'fps':              24,
##		# path override arguments are only needed when import folder contains more than one
##		# file of that type. If only file exists, Qshot finds it automatically
##		'path_movie':      '', # eg SEQNAME+'_animatic1_v001.mov',
##		'path_edl':        '', # eg x:/my_movie.edl
##		#'cut_range':       [0,20]
##	}
	logpath = Path(ARGS['import_dir'], 'logs/log.txt').append_date(now=True)
	logpath.parent.mkdir()
	#sys.stdout = Stdout(logpath)
	print __file__

	#---------------------------------------------------------------------------
	app = ImportEdlApp(**ARGS)
	#app.cuts
	#app.preview()
	DRY_RUN = False
	app.import_sequence(dry_run=DRY_RUN, create_thumbnails=DRY_RUN)
	app.show_shots()
	app.export_audio(execute=not DRY_RUN, overwrite=True)
	#app.create_thumbnails(overwrite=True)
	#---------------------------------------------------------------------------

	print '\n\n' + ('-=+=' * 50)
	print '\nSYS.PATH'
	print pprint.pformat(sys.path)

	print '\n\nCHANGES:'
	print pprint.pformat(app.importer.changes)

	print '\n\nAPP.ARGS:'
	print pprint.pformat(app.args)

	print '\n\nPATHS:'
	print pprint.pformat(app.paths.__dict__)

	print '\n\nAPP.IMPORTER'
	impr = {}
	for k,v in app.importer.__dict__.items():
		if isinstance(v, (list, dict, bool, basestring, int, float)):
			impr[k] = v
		#else:
		#	print k, v
	print pprint.pformat(impr)

"""
"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin\ffmpeg.exe" -i "N:\knerten4\editorial\qshot_import\q000.0_movie\KNERTEN_PICTURELOCK_20161118.mp4"  -vf scale=320:-1  N:\knerten4\editorial\qshot_import\q000.0_movie\img\knark_%07d.jpg
"""