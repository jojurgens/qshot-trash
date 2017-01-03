import os,sys,imp,time
import datetime as dt
from random import randint
import pprint
import warnings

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
import qshot.thumbnail_party
import qshot.lib.edl.EDL as edl
reload(edl)
reload(qshot._ipython)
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
    'olsenbanden_2016': 'P:/olsenbanden_2016',
    'elias': 'N:/elias',
    'solan3': 'N:/elias',
    'knerten4': 'N:/knerten4'
}
PRINT_CREATE_VERSION = False
PRINT_CREATE_SHOT = False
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
		self.__dict__ = locals().copy()
		for k in ('projectname','seqname'):
			if k in swallow:
				raise qshot.ArgumentError(k)
		for k in ('self', 'project', 'sequence', 'app'):
			del(self.__dict__[k])
		self.APP = app
		isinstance(app, ImportEdlApp)

		self._projectname = project
		self._seqname = sequence
		self._paths = paths
		self.cuts = cuts

		self.new_shots = []
		self.all_shots = []
		self.new_versions = []
		self.all_versions = []
		self.changes = {}
		self.messages = {}
		self.dry_run = False
		self.project = None
		self.sequence = None
		self.result = None
		self.shots = []
		self.fps = fps

	def execute(self,
	            overwrite_data = True,
	            auto_name_shots = True,
	            dry_run = None,
	            create_thumbnails = True):
		# Todo: What args to pass to execute() and what to constructor
		self.dry_run = dry_run
		if self.dry_run:
			Project.session.DONT_EVEN_THINK_ABOUT_IT = True
			warnings.warn('dry_run is True, so no changes will be applied')

		self.project, self.sequence, self.shots = self._get_database_records(auto_create=True)
		if not self.dry_run: # ehhh?
			self.sequence.audio = self._paths.audio

		self._shots_before_changes_applied = _extract_shotdata(self.shots)

		if auto_name_shots:
			# Auto rename shots in cutlist according to Qvisten standard - {seqname}_s001.0 etc
			# This should never be used when updating an existing edit
			# This could be a lot clearer - and we should have some update_only argument or whatev, i
			self._set_shotnames(self.cuts) # todo: set cut.ORPHAN
			if any(['{}' in x.CODE for x in self.cuts]): # [x.CODE for x in self.cuts]
				#if any(['{}' in x.CODE for x in self.cuts]):
				raise Exception('skdjskdksjd')
		else:
			self._match_cuts_to_shots()

		for i, cut in enumerate(self.cuts):
			# Create shots in db if they dont exist; update existing ones with data from edl
			shot = self._create_or_update_shot(cut, overwrite_data)
			version = create_version(self.APP,
			                         self.project, self.sequence, shot,
			                         cut, self._paths, self.dry_run,
			                         self.changes[shot.code])
			if not version.id:
				self.new_versions.append(version)

##		for i, v in enumerate(self.new_versions):
##			v.code = 'animatic3'
##			v.name = 'animatic3'

		#print '\n'.join(sorted(self.messages.values()))
		if not dry_run:
			Project.commit() # print [x for x in s.dirty]
		else:
			print 'dry_run is True. Nothing changed'

		# Save an Activity record to db, and pickle files.
		# The ``result`` object can be html-printed in IPython
		if not self.dry_run:
			self.result = self.APP.get_changelist(self, dry_run = self.dry_run,
			                                      shots_before = self._shots_before_changes_applied)
			self.result.save_activity()
			self.result.save_pickle()

		if not dry_run and create_thumbnails:
			self.create_thumbnails()


	def _get_database_records(self, auto_create=False, print_=True):
		if not self.sequence:
			self.project = Project.find_one(Project.code==self._projectname)

			sequences = Sequence.find(Sequence.project==self.project,
			                          Sequence.code==self._seqname)
			if sequences:
##				if print_:
##					print 'Use existing sequence %s' % sequences[0]
				self.sequence = sequences[0]
				self.shots = Shot.find(Shot.sequence==self.sequence)
				self.shots = dict((s.code,s) for s in self.shots)
			else:
				self.shots = {}
				if auto_create:
					self.sequence = Sequence(code=self._seqname, project=self.project)
					if not self.dry_run:
						self.sequence.add_to_session()
					if print_:
						print 'Create new sequence: %s' % self.sequence
				else:
					self.sequence = None

		return self.project, self.sequence, self.shots


	def _set_shotnames(self, cuts, seqname=''):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		seqname = seqname or self._seqname
		names = []
		for i, cut in enumerate(cuts):
			name = self.APP.get_shotname_from_cut(cut, seqname, i+1)
			cut.CODE = name
##			num = i + 1
##			if self._projectname=='knerten4':
##				cut.CODE = '%s %s %s' % (cut.lines[0].split(' ')[0], cut.reel, cut.clip_name)
##			else:
##				num = i + 1
##				cut.CODE = '{seqname}_s{num:03d}.0'.format(**locals())
			names.append(name)
		return names


	def _match_cuts_to_shots(self):# match_by='code'):
		cuts_by_name = dict((x.clip_name[:13],x) for x in self.cuts)
		if len(cuts_by_name) != len(self.cuts):
			raise Exception('duplicate names in edl')
		x = {'sourcelist_orphans': {},
		     'targetlist_orphans': {},
		     'matches': {}}

		for name, cut in cuts_by_name.items():
			if name in self.shots.keys():
				cut.CODE = name
				self.shots[name].CUT = cut # not needed
				cut.NEW = False
				x['matches'][name] = {'cut': cut, 'shot': self.shots[name]}
			else:
				x['sourcelist_orphans'][name] = cut
				cut.CODE = name
				cut.NEW = True

		for s in self.shots.values():
			if not hasattr(s, 'CUT') and s.status != 'omt':
				s.status = 'omt'
				msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
				self.messages[s.code] = msg
				x['targetlist_orphans'][s.code] =  s
		return x


	def _create_or_update_shot(self, cut, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		code = cut.CODE#clip_name[:13]
##		print code, cut.edit_in.frame, cut.edit_out.frame

		SHOT = self.shots.get(code)
		self.changes.setdefault(code, {})
		if SHOT:
##			print 'Use existing shot %s' % SHOT
			self.changes[code]['create_shot'] = False
			self.APP.set_shot_data(cut, SHOT)
		else:
			self.changes[code]['create_shot'] = True
			SHOT = Shot()
			self.APP.set_shot_data(cut, SHOT)
			if not self.dry_run:
##				SHOT.project  = self.project
##				SHOT.sequence = self.sequence
##				if self._projectname=='knerten4':
##					SHOT.title = '%s %s' % (cut.reel, cut.clip_name)
##				SHOT.description = '\n'.join(cut.lines)
				SHOT.add_to_session()
			self.new_shots.append(SHOT)
##			#msg = ('<font color=blue>  Create <b>%s</b> (%s frames)</font><br>' % (SHOT.code, SHOT.cut_duration))
			if PRINT_CREATE_SHOT:
				print 'Create %s' % SHOT

		if not SHOT.id or overwrite_data:
			update_data = self._apply_cutdata_to_shot(SHOT, cut, self.dry_run)
			self.changes[code]['shot'] = update_data
		self.all_shots.append(SHOT)
		return SHOT


	def _apply_cutdata_to_shot(self, shot, cut, dry_run):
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
		changed = {}
		changed['length'] =  [shot.cut_duration]

		for k, new_value in change_values.items():
			old_value = getattr(shot, k)
			if old_value != new_value:
				changed[k] = [old_value, new_value]
				if not dry_run or shot.id is None:
##					print('setattr',shot, k, new_value)
					setattr(shot, k, new_value)

		if len(changed) == 1:
			changed = {}
		else:
			changed['length'].append(shot.cut_out-shot.cut_in+1)
##		print shot['code'], changed
		return changed


	def create_thumbnails(self, overwrite=False):
		#if USE_MOVIE:
		#	raise Exception('using movie, bitch')
		tm_total = time.time()
		import qshot.thumbnail_party as filmstrip
		for i, s in enumerate(self.all_shots): # new shots, changed shots?
			for v in s.versions:
				if not v._thumbnail or overwrite:
					tm = time.time()
					qshot.thumbnail_party.create_filmstrip(v)
					print ('Created %s thumbnails in %s sec (%i of %i)'
					       % (s.code, round(time.time()-tm, 1),
					          i+1, len(self.all_shots)))
		print '-' * 80
		print 'Created all thumbnails in %s sec' % round(time.time()-tm_total, 1)



from qshot.lib.edl import t2f, f2t
#assert f2t(900130, 25) == '10:00:05:05'
EDL_START = 900130
#movie_start = t2f('09:59:55:00', 25)
MOVIE_START = 899874
VERSION_OFFSET = (EDL_START - MOVIE_START) + 2

def create_version(app, project, sequence, shot, cut, paths, dry_run, changes):
	# todo: Check if version exists
	movie = Path(paths['movie'])
	version_code = app.get_versionname(project, sequence, shot, cut, paths, movie)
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
		                  layer = 'movie',
		                  oldest = paths['date_movie'],
		                  newest = paths['date_movie'],
		                  master = True)
		changes['create_version'] = True
		if PRINT_CREATE_VERSION:
			print 'Create', version
	else:
##		print 'Use existing version', version
		changes['create_version'] = False

	filetype = Path(paths['movie']).ext
	version_args = dict(code          = version_code,
	                    name          = 'KNERTEN_09_20161027_TC_spor1.mp4', # knerten4 hack - or maybe always source movie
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

	# knerten movie tc hack
	source_in  = version_args['source_in'] - MOVIE_START
	source_out = version_args['source_out'] - MOVIE_START
	#print version_code, '%i - %i = %i' % (version_args['source_in'], MOVIE_START, source_in)
	version_args['source_in'] = source_in
	version_args['source_out'] = source_out

	changes['version'] = {}
	for k, v in version_args.items():
		current_value = getattr(version, k)
		if current_value != v:
			changes['version'][k] = [current_value, v]
			setattr(version, k, v)

	if not dry_run and not version.id:
		version.add_to_session()
	return version


# ------------------------------------------------------------------------------

class EditPaths(sdict):
	""" par example: ::

	  {'audio': '',
	  'audio_output': 'N:/knerten4/footage/000_movie/audio/SHOTNAME_v001.wav',
	  'date_edl': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
	  'date_movie': datetime.datetime(2016, 11, 1, 14, 44, 33, 1),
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

	def __init__(self, app, projectname, seqname, import_dir,
	             custom_edit_name = False,
	             path_overrides = None,
	             version = 1,
	             **swallow):
		if custom_edit_name and version:
			raise qshot.ArgumentError('Cannot pass both `custom_edit_name` and `version`')
		self.path_overrides = path_overrides = (path_overrides or {})
		self.version = version

		self.APP = app
		isinstance(app, ImportEdlApp)

		self._args = locals().copy()
		self._args.pop('self')

		import_dir = Path(import_dir).fslash
		if '{' in import_dir:
			import_dir = import_dir.format(**self._args)
		#elif not import_dir.parent.endswith('editorial/qshot_import'):
		#	raise Exception('import_dir is not located in editorial/qshot_import')

		files_by_type = import_dir.files()
		files_by_type = {'edl':[], 'xml':[], 'mov':[], 'wav':[], 'prproj':[]}
		for f in Path(import_dir).files():
			ext = f.ext2
			if ext in files_by_type:
				files_by_type[ext].append(f)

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

		paths = {'root':        PROJECT_ROOT_HACKBANG[projectname],\
		         'projectname': projectname,
		         'seqname':     seqname,
		         'import_dir':  import_dir.str,
		         'edl':         files_by_type['edl'].str,
		         'movie':       files_by_type['mov'].str,
		         'premiere':    files_by_type['prproj'].str if files_by_type.get('premiere') else '',
		         'date_movie':  files_by_type['mov'].modified().datetime,
		         'date_edl':    files_by_type['edl'].modified().datetime}

		for ext in ('xml','wav'):
			if files_by_type[ext]:
				paths.update({ext: files_by_type[ext].str,
				              'date_'+ext: files_by_type[ext].modified().datetime})
			else:
				paths.update({ext: '', 'date_'+ext: None})
		paths['audio'] = paths['wav']

		self._set_edit_version(paths, custom_edit_name, version, import_dir)

		paths['seq_dir']    = '{root}/editorial/sequences/{seqname}'.format(**paths)

		# audio_output path for stop motion projects is completely different and will be set elsewhere
		paths['audio_output']  = '{root}/footage/{seqname}/audio/SHOTNAME_{edit_version}.wav'.format(**paths)
		paths['shot_output']   = '{seq_dir}/animatic/SHOTNAME_{edit_version}.mov'.format(**paths)

		self.__dict__.update(paths)


	def _set_edit_version(self, paths, custom_edit_name, version, import_dir):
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
			# If this is a stop motion project, we may have muruiple audio files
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
		self.APP = app
		isinstance(app, ImportEdlApp)

		self.data.update({
		    'qshot_version': qshot.__detailed_version__,
		    'qshot_user':    qshot.LoggedInUser.name,
		    'shots_after':   _extract_shotdata(importer.shots),
		    'new_shots':     [{'code':x.code,
		                       'id': x.id} for x in importer.new_shots],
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
		self.activity = activity


class _ChangePreview(sdict):
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence

	def __init__(self, app, importer, project, sequence, shots):
		self.APP = app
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
		self.create_shots = edl.EditList(create_shots)._repr_html_()

		self.get_edit_changes(shots, cuts)

	def get_edit_changes(self, shots, cuts):
		changes = {}
		for c in cuts:
			if c.CODE in shots:
				s = sdict(shots[c.CODE].extract())
				x =  self._importer._apply_cutdata_to_shot(s, c, dry_run=True)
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
	def __init__(self, app, project, sequence, shots, import_dir, custom_edit_name=False,
	             path_movie='', path_audio='', path_edl='', version = None):
		self.APP = app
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

		self.import_dir = import_dir
		self.paths = self.APP.get_editpaths(self.project.code, self.sequence.code,
		                                    import_dir,
		                                    custom_edit_name=False,
		                                    path_overrides = {'mov': path_movie,
		                                                      'wav': path_audio,
		                                                      'edl': path_edl},
		                                    version = version)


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
			args = {'shotname':      s.code,
			        'audio_seq':     self.paths.audio,
			        'audio_shot':    self.paths.audio_output.replace('SHOTNAME', s.code),
			        'start':         s.edit_in,
			        'end':           s.edit_out+1,
			        'length_audio':  s.cut_duration,
			        'fps':           self.project.fps,
			        'offset_sec':    float(s.edit_in) / self.project.fps * -1,
			        'overwrite':     overwrite,
			        'skip_existing': skip_existing,
			        'dry_run':       dry_run,
			        'print_':        False}

			if verbosity==1:
				print ('Export "{audio_shot}" - {start}-{end}'
				       ' (length: {length_audio})- offset_sec: {offset_sec}').format(**args)
			elif verbosity==2:
				args['print_'] = True
				print '-'*100
				print '\nEXPORTING',s.code
				print '{start}-{end} (length: {length_audio})- offset_sec: {offset_sec}'.format(**args)
				args['print_'] = True

			export_result = self.export_shot(**args)
			reload(export_audio)

			if dry_run:
				export_result['id'] = None
			elif save_db:
				result_db = export_audio._create_audiofile_db_record(s, export_result,
				                                                     commit=True)
				export_result['id'] = result_db.id
			self.result.append(export_result)
		if dry_run:
			print 'WARNING: `dry_run` is True. Nothing has been changed'
		return self._AudioExportResult(self.result)


	def export_shot(self, shotname, audio_seq='', audio_shot='',
	                start=None, end=None, length_audio=None, offset_sec=None, fps=None,
	                skip_existing=True, overwrite=False,
	                callback=None, dry_run=False, print_=True):
		args = locals().copy()
		del(args['self'])
		reload(export_audio)
		return export_audio.export_single_shot_audio(**args)

	class _AudioExportResult(object):
		def __init__(self, data):
			self.data = data

		def _repr_html_(self):
			import jinja2
			headers = ['id','shotname','start','end','fps','offset_sec',
			           'result','result_message','audio_shot']

			#data = data or self.result
			data = [[row[k] for k in headers] for row in self.data]

			html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
			html = html.render(headers=headers, rows=data)
			return html


class ImportEdlApp(object):
	def __init__(self, project='', sequence='', import_dir = '',
	             custom_edit_name = False,
	             cut_range = None,
	             fps = 24,
	             path_movie = '',
	             path_edl = '',
	             enforce_start_on_zero = True):
		self.args = locals().copy()
		del(self.args['self'], self.args['path_movie'], self.args['path_edl'])

		self.project = project
		self.sequence = sequence
		self.args['path_overrides'] = {'mov': path_movie,
		                               'edl': path_edl}

		self.paths = self.get_editpaths()
		self.cuts = self.read_edl(fps, enforce_start_on_zero)

	#@timing
	def import_sequence(self, **kwargs):
		"""Init the ``Importer``. Override this method to use a custom version."""
		args = self.args.copy()
		args.update(kwargs)
		self.importer = Importer(self, paths=self.paths, cuts=self.cuts, **args)
		return self.importer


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
			raise Exception('WARNING: The sequence starts on %i, not 0' % cuts[0].edit_in.frame)
		return cuts


	#@timing
	def get_changelist(self, *args, **kwargs):
		self._changelist = ChangeList(self, *args, **kwargs)
		return self._changelist

	def export_audio(self, *args, **kwargs):
		self.audio_exporter = ExportAudio(self, *args, **kwargs)
		return self.audio_exporter

	def create_version(self, *args, **kwargs):
		return create_version(self, *args, **kwargs)

	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		name = '{seqname}_s{num:03d}.0'.format(seqname=seqname, num=num)
		return name

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		name = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
		return name

	def set_shot_data(self, cut, shot): # plugin/hook
		imp = self.importer
		#SHOT = Shot()
		#if not imp.dry_run:
		shot.code = cut.CODE
		shot.status = 'rdy'
		shot.project  = imp.project
		shot.sequence = imp.sequence
		shot.description = '\n'.join(cut.lines)

	# IPython pretty print methods

	def _get_changepreview(self):
		imp = self.importer
		project, sequence, shots = imp._get_database_records(auto_create=False, print_=False)
		self._changepreview = _ChangePreview(self, imp, project, sequence, shots)
		return self._changepreview

	#@timing
	def show_shots(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		return self._get_changepreview()

	#@timing
	def show_changes(self):
		"""Pretty print a html list of changes that will be made"""
		##project, sequence, shots = \
		##    self.importer._get_database_records(auto_create=False, print_=False)
		return self._get_changepreview().edit_changes

	def show_cuts(self):
		return self.cuts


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


class SolanImportApp(ImportEdlApp):
	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		imp = self.importer
		shotnum = cut.lines[0].split(' ')[0][2:]
		name = '%s %s %s' % (shotnum, cut.reel, cut.clip_name or '')
		return name.strip().replace('.MOV','')

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		return shot['code'] + '_picturelock'

	def set_shot_data(self, cut, shot): # plugin/hook
		super(SolanImportApp, self).set_shot_data(cut, shot)
		shot.title = '%s %s' % (cut.reel, cut.clip_name)


def _extract_shotdata(shots, strip_thumbnails=False):
	pickleshots = {}
	for k,s in shots.items():
		s = s.extract()
		#s['CUT'] = s['CUT'].__dict__
		s.pop('CUT', None)
		s.pop('thumbnail', None)
		s['sequence'] = s.get('sequence',{}).get('ID')
		s['project'] = s['project']['ID']
		s['versions'] = [v['id'] for v in s.get('versions', {})]
		pickleshots[s['code']] = s
	return pickleshots

if __name__=='__main__':
	SEQNAME = 'q001.0'
	ARGS = {
	    'project':          'solan3',
	    'sequence':         SEQNAME,
	    'import_dir':       r'N:\solan3\editorial\qshot_import\animatic4\{seqname}_animatic4_v001',
	    'enforce_start_on_zero': False,
	    'fps':              24,
	    # path override arguments are only needed when import folder contains more than one
	    # file of that type. If only file exists, Qshot finds it automatically
	    #'path_movie':      'KNERTEN_PICTURELOCK_20161118.mp4', # eg SEQNAME+'_animatic1_v001.mov',
	    #'path_edl':        'KNERTEN_PICTURELOCK_20161118  v2_spor1.edl',
	    #'cut_range':       [0,20]
	}
	app = SolanImportApp(**ARGS)
	importer = app.import_sequence()
	app.show_changes()
	#importer.analyze()
	#importer.paths._repr_html_()
	importer.execute(dry_run=True,
	                 auto_name_shots=False,
	                 create_thumbnails=False)
"""
"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin\ffmpeg.exe" -i "N:\knerten4\editorial\qshot_import\q000.0_movie\KNERTEN_PICTURELOCK_20161118.mp4"  -vf scale=320:-1  N:\knerten4\editorial\qshot_import\q000.0_movie\img\knark_%07d.jpg
"""