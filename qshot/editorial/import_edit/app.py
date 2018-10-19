# -*- coding: utf-8-*-
__all__ = ['Importer', 'ImportEdlApp'] # , 'KnertenImportApp', 'SabeltannImportApp'

"""
TODO:

Make sure project exists in db
Make sure fps is set on project

Model childNumber bug AFTER deleting shots! (Bug 3873874)
"""

import imp
import os
import pprint
import sys
import time
import warnings

# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot._ipython
reload(qshot._ipython)
import qshot.thumbnail_party
import qshot.lib.edl.EDL as edl
from qshot.sql.model import Project, Sequence, Shot, Version

from paths import EditPaths
import support

import qshot.loggers2 as loggers
loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)
_LOGNAME = loggers.getLogName(__file__)

MAIN_LOGGER = loggers.getLogger(loggers.getLogName(Path(__file__).parent))
LOG = loggers.getLogger(_LOGNAME)
if not MAIN_LOGGER.handlers:
	loggers.addSocketHandler(MAIN_LOGGER)
	##loggers.addStdoutHandler(MAIN_LOGGER)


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

	**`edit_name`**:
	Specify the edit's version name, if it's not simply ``{sequence}_animatic{n}_v00{n}``

	**`enforce_start_on_zero`**
	If True, raise an exception if edl does not start on 00:00:00:00
	"""
	# IMPORTANT: Some of the functionality in this class will be moved to the
	# App. We currently call App's methods - eventually this class will just
	# be fed the data it needs from the app.
	_repr_html_ = qshot._ipython.import_animatic__ImportSequence
	_log = loggers.getLogger(_LOGNAME+'.Importer')

	def __init__(self, app, project, sequence, edit_name, version_number, visitors,
	             cuts = None,
		         cut_range = None,
		         fps = 24,
		         paths = None,
		         enforce_start_on_zero = True,
		         **swallow):
		loc = locals().copy(); del(loc['self'])
		assert isinstance(app, ImportEdlApp)
		assert isinstance(project, basestring)
		assert sequence is None or isinstance(sequence, basestring)
		assert isinstance(edit_name, basestring)
		assert isinstance(version_number, int)

		self.__dict__ = loc
		self._initial_args = loc.copy()

		for k in ('projectname','seqname'):
			if k in swallow:
				raise qshot.exc.ArgumentError(k)
		##for k in ('self', 'project', 'sequence', 'app'):
		##	del(self.__dict__[k])
		self.app = app
		self.visitors = visitors
		isinstance(app, ImportEdlApp)
		isinstance(visitors, Visitors)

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
		self.version_number = version_number # VERSION!
		#self.args = {'enforce_start_on_zero': enforce_start_on_zero, 'fps': fps}

	def execute(self,
		        overwrite_data = True,
		        create_new_shots = True,
		        auto_name_shots = True,
		        dry_run = None,
		        create_thumbnails = True):
		# Todo: What args to pass to execute() and what to constructor
		msg = ('Importer.execute(overwrite_data={overwrite_data},'
		       ' auto_name_shots={auto_name_shots}, dry_run={dry_run},'
		       ' create_thumbnails={create_thumbnails})'.format(**locals()))
		self._log.notice(msg);
		print(msg)
		sys.stdout.flush()

		self.dry_run = dry_run
		if self.dry_run:
			# Make absolutely sure nothing is saved to db
			Project.session.DONT_EVEN_THINK_ABOUT_IT = True
			warnings.warn('`dry_run` is True, so no changes will be applied')
			self._log.warn('`dry_run` is True, so no changes will be applied')

		# Fetch entities from db. The sequence will be created automatically if it doesn't exist
		self.project, self.sequence, self.shots = self._get_database_records(auto_create_sequence=True)
		##if not self.dry_run: # ehhh?

		# Set the audio path on sequence. This will be the source file when
		# generating the shot audio later
		if not self.dry_run:
			if self.sequence.audio == self._paths.audio:
				self._log.nag("Sequence.audio is already correct (%s)" % self._paths.audio)
			else:
				self._log.nag("Set Sequence.audio='%s'" % self._paths.audio)
				self.sequence.audio = self._paths.audio

		if self.shots:
			self._shots_before_changes_applied = \
			    support._extract_shotdata(self.shots)
		else:
			self._shots_before_changes_applied = None

		if auto_name_shots:
			# Auto rename shots in cutlist according to Qvisten standard -
			# {seqname}_s001.0 etc
			# This should never be used when updating an existing edit
			# FixMe: How this works could be a lot clearer.
			# FixMe: Have some `update_only` argument or whatev
			if (len(self.cuts) == len(self.shots)
			    and all([s.id for s in self.shots.values()])):
				raise Exception("Can't set name automatically on shots that already exist")
			LOG.nag2('Call _set_shotnames')
			self._set_shotnames(self.cuts) # todo: set cut.ORPHAN

			if any(['{}' in x.CODE for x in self.cuts]):
				raise Exception('skdjskdksjd')
		else:
			# Attempt to figure out which shot corresponds with which cut.
			# This assumes that the footage in the edl contains the shot names
			# - eg q000.0_s000.0_anim.mov
			self.matches = self._match_cuts_to_shots()

		# ---------------------------------------------------------------------
		for i, cut in enumerate(self.cuts):
			# TODO: MOVE THIS TO APP OR NEW CLASS!
			self._log.debug('Handle cut %i of %i' % (i+1, len(self.cuts)))

			# Create shots in db if they don't exist; or update existing ones
			# with data from edl
			shot = self._create_or_update_shot(cut, create_new_shots, overwrite_data)
			##if shot is None:
			##	if create_new_shots:
			##		raise RuntimeError("We're supposed to create new shots, arent't we?") # NO! silly man
			##	continue

			# And create the corresponding version
			version = create_version(self.app,
						             self.project, self.sequence, shot,
						             cut, self._paths, self.dry_run,
						             self.changes[shot.code],
			                         self.edit_name, self.version_number,
			                         self.visitors)
			if not version.id:
				self.versions_new.append(version)

		if not dry_run:
			LOG.info('Commit to database')
			_commit()
		else:
			self._log.warn('dry_run is True. Nothing changed')

##		for c in self.changes.values():
##			c['version']['id'] = c['version'].pop('record').id

	def _get_database_records(self, auto_create_sequence=False, print_=True, preview=False):
		# FixMe: Importer shouldn't really do this. Perhaps create placeholder shot entries
		if not self.project: #self.app.api.find_one('Project', code=self._projectname)
			self.project = Project.find_one(Project.code==self._projectname,
						                    precommit=qshot._NOCOMMIT)
			self._log.debug('Found project %s' % self.project)

			sequences = Sequence.find(Sequence.project==self.project,
						              Sequence.code==self._seqname,
						              precommit=qshot._NOCOMMIT)
			if sequences:
				self._log.debug('Use existing sequence %s' % sequences[0])
				self.sequence = sequences[0]
			else:
				if not any([auto_create_sequence, self.dry_run, preview]):
					raise qshot.exc.NothingFoundError('Sequence')
				else:
					LOG.debug('Create new sequence')
					self.sequence = Sequence(code=self._seqname)
					##					     project=self.project, precommit=qshot._NOCOMMIT)
					if not (self.dry_run or preview):
						LOG.nag2('Add sequence to session: %s' % self.sequence)
						self.sequence.project = self.project
						_add_to_session(self.sequence)

						##self.sequence = _PlaceHolderSequence(code = self._seqname,
					##                                     id = 666666,
					##                                     project = self.project)
					## Create a sql.model.Sequence instance, but DO NOT add it to session
					##
					##self._log.info('Create placeholder sequence: %s' % self.sequence)

		if not self.sequence.id:
			if auto_create_sequence and not (self.dry_run or preview):
				# The sequence has already been created while running app.preview.
				# Since we're running for real this time, we need to add project
				# and add it to session, or it will just keep floating around in
				# space without ever getting into the movie
				self.sequence.project = self.project
				self.sequence.add_to_session()
				self.sequence.NEW = True
			self.shots = {}
			self._log.debug('No existing shots')
		elif not self.shots:
			##if self.shots:
			##	qshot.RAISE_HELL('shots have been passed or something, whaaat?')
			##else:
			# If sequence did exist, fetch shots on it. If sequence had to
			# be created, that means we will have to create shots as well
			self.shots = Shot.find(Shot.sequence_id==self.sequence.id,
		                           joinedload=['versions','project','sequence'],
		                           precommit=qshot._NOCOMMIT)
			self.shots = dict((s.code,s) for s in self.shots)
			self._log.debug('Found %i shots in db' % len(self.shots))

		return self.project, self.sequence, self.shots

	def _set_shotnames(self, cuts):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		#seqname = seqname or self._seqname
		names = []
		for i, cut in enumerate(cuts):
			name = self.visitors.get_shotname_from_cut(self.app, cut, self.sequence, i+1)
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
				self._log.debug('Shot exists: %s' % name)
				cut.CODE = name
				self.shots[name].CUT = cut # not needed
				cut.NEW = False
				x['matches'][name] = {'cut': cut, 'shot': self.shots[name]}
			else:
				self._log.debug('New cut: %s' % name)
				x['sourcelist_orphans'][name] = cut
				cut.CODE = name
				cut.NEW = True

		for s in self.shots.values():
			if not hasattr(s, 'CUT') and s.status != 'omt':
				self._log.debug('Orphan shot: %s' % name)
				if not self.dry_run:
					s.status = 'hld'
				self.shots_deleted.append(s)
				self.shots_all.append(s) # blehhrgg
				self._log.debug('Remove shot ' + s.code)
				msg = ('<font color=red>  Remove <b>%s</b><br>' % (s.code))
				self.messages[s.code] = msg
				x['targetlist_orphans'][s.code] =  s
		return x


	def _create_or_update_shot(self, cut, create_new_shots, overwrite_data):
		"""Create shots in db if they dont exist; update existing ones with data from edl"""
		# `cut.CODE` is the shotname as decided by `self._set_shotnames` or `self._match_cuts_to_shots`
		code = cut.CODE

		# Look up shot in list of existing db shots
		shot = self.shots.get(code)

		self.changes.setdefault(code, {'edl': self.paths['edl'],
				                       'edl_text': '\n'.join(cut.lines),
		                               'data': {}})
		if shot:
			# Use existing shot
			self._log.nag(code + ' - updating existing shot')
			self.changes[code]['create_shot'] = False
			changes = self.visitors.set_shotdata(self.app, cut, shot)
			if not changes:
				self._log.nag(code + ' - no changes')
			self.changes[code]['data'].update(changes)

		elif create_new_shots:
			# Create a new shot
			self.changes[code]['create_shot'] = True
			shot = Shot()
			self._log.info('CREATE SHOT %s' % code)
			print('CREATE SHOT %s' % code)
			sys.stdout.flush()

			# Let visitor set code, project and sequence on shot
			changes = self.visitors.set_shotdata(self.app, cut, shot)
			self.changes[code]['data'].update(changes)

			if not self.dry_run:
				LOG.nag2('Add shot to session: %s' % shot)
				_add_to_session(shot)
			self.shots_new.append(shot)
			##msg = ('<font color=blue>  Create <b>%s</b> (%s frames)</font><br>' % (shot.code, shot.cut_duration))
			self._log.nag('Created shot %s' % shot)

		else:
			return
		self.changes[code]['shot'] = shot

		if not shot.id or overwrite_data:
			# Always update shotdata if it's new - otherwise only if
			# `overwrite_data` (default True)
			changes = self._apply_cutdata_to_shot(shot, cut)
			self.changes[code]['data'].update(changes)

		if not shot.description and not self.dry_run:
			# Temp fix to make life easier - perhaps we should add this to
			# a note or something
			shot.description = '\n'.join(cut.lines)

		if len(self.changes[code]) > 1:
			changes['cut_text'] = '\n'.join(cut.lines)
		else:
			self._log.nag('No changes on ' + shot.code)
		self.shots_all.append(shot)
		return shot

	def _apply_cutdata_to_shot(self, shot, cut):
		# not sure if cut_in/out should be same
		# todo: Move to visitor method
		##if self._projectname=='knerten4': # move to override class
		##	change_values = {
		##		'cut_in':   cut.source_in.frame,
		##		'cut_out':  cut.source_out.frame-1,
		##		'edit_in':  cut.edit_in.frame,
		##		'edit_out': cut.edit_out.frame-1}
		change_values = {
	        'cut_in':   cut.edit_in.frame,
	        'cut_out':  cut.edit_out.frame-1,
	        'edit_in':  cut.edit_in.frame,
	        'edit_out': cut.edit_out.frame-1}

		changes = {}
		length = shot.cut_duration # store length BEFORE any cut changes are applied
		#changed['length'] =  [shot.cut_duration]
		self._log.debug('Apply cut data: %s' % ', '.join(
		    ['%s=%s' % (k,change_values[k]) for k in sorted(change_values.keys())]))

		for key, new_value in change_values.items():
			self.visitors.set_attr(self.app, shot, key, new_value,
			                       self.dry_run, changes)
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

		# This is run *after* applying default cut data to shot (cut_in/out, edit_in/out), in case user wants to make further changes
		self.visitors.after_update_shotdata(self.app, shot, cut)
		return changes


##assert f2t(900130, 25) == '10:00:05:05'
##EDL_START = 900130
##movie_start = t2f('09:59:55:00', 25)
##MOVIE_START = 899874
##VERSION_OFFSET = (EDL_START - MOVIE_START) + 2

def create_version(app, project, sequence, shot, cut, paths, dry_run, changes,
                   edit_name, version_number, visitors):
	# todo: Check if version exists
	import qshot.sql.model as m
	assert isinstance(app, ImportEdlApp)
	assert isinstance(edit_name, basestring)
	assert isinstance(version_number, int)
	assert all([isinstance(x, m.Base) for x in (project, sequence, shot)])
	#assert all([isinstance(x, types.ClassType) for x in (cut, paths, visitors)])

	movie = Path(paths['movie'])
	version_code = visitors.version_name(app, sequence, shot, movie) # oh god, what a mess
	#version_code.replace('_v001','') # why remove v001?
	#version_code = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack whore
	version = None
	if shot.versions: # Look for any existing version, matching by version_code
		for shot_version in shot.versions:
			if version_code == shot_version.code:
				version = shot_version
				break

	if not version:
		version = Version(version_code,
				          #project = project,
				          #sequence = sequence,
				          #shot = shot,
				          #layer = edit_name,
				          #oldest = paths['movie_date'],
				          #newest = paths['movie_date'],
				          #master = True)
		                  )
		changes['create_version'] = True
		LOG.info('Create version ' + version_code)
		print('Create version %s' % version_code)
		sys.stdout.flush()
	else:
		changes['create_version'] = False
		LOG.debug('Update version %s' % version)

	filetype = Path(paths['movie']).ext
	version_args = dict(code          = version_code,
		                name          = 'animatic3.5',
		                source_in     = cut.edit_in.frame,
		                source_out    = cut.edit_out.frame-1,
		                length        = cut.edit_length,
		                _filetypes    = filetype[1:],
		                path_root     = paths['root'],
		                path_base     = (paths['movie']).replace(paths['root']+'/', '').replace(filetype, '.%s'),
		                size          = movie.size_bytes(),
		                step          = 'animatic',
	                    project       = project,
	                    sequence      = sequence,
	                    shot          = shot,
	                    layer         = 'main',
	                    oldest        = paths['movie_date'],
	                    newest        = paths['movie_date'],
	                    master        = True,
		                _metadata = str({#'import_edit_version': IMPORT_ANIMATIC_VERSION,
		                                 'user':                qshot.LoggedInUser.name,
		                                 'qshot_version':       qshot.__detailed_version__})
		                )

	changes['version_data'] = {}
	changes['version'] = version
	for k, v in version_args.items():
		app.visitors.set_attr(app, version, k, v, dry_run, changes['version_data'])

	version_data = sorted(changes['version_data'].items())
	log_keys = ('_metadata','project','oldest','size','path_base','shot')
	LOG.debug('Set version data 1: %s' % ', '.join([('%s=%s' % (k, v[1]))
	                                for k,v in version_data if k not in log_keys]))
	LOG.debug('Set version data 2: %s' % ', '.join([('%s=%s' % (k, v[1]))
	                                for k,v in version_data if k in log_keys]))

	if not dry_run and not version.id:
		LOG.nag2('Add version to session: %s' % version)
		_add_to_session(version)
	return version


def create_thumbnails(shots, overwrite=False, dry_run=False):
	tm_total = time.time()
	import qshot.thumbnail_party as filmstrip
	for i, s in enumerate(shots): # new shots, changed shots?
		for v in s.versions:
			if not v._thumbnail or overwrite:
				tm = time.time()
				if not dry_run:
					qshot.thumbnail_party.create_filmstrip(v)
				LOG.debug('Created %s thumbnails in %s sec (%i of %i)'
			         % (s.code, round(time.time()-tm, 1),
			            i+1, len(shots)))
	LOG.info('Created all thumbnails in %s sec' % round(time.time() - tm_total, 1))

# ------------------------------------------------------------------------------


class ImportEdlApp(object):
	id_2018 = ('Qshot','ImportEdlApp-%s' % qshot.__id2__)
	_EditPaths = EditPaths

	def __init__(self, project='', sequence='', import_dir = '',
		         edit_name = '',
		         version_number = 1,
		         cut_range = None,
		         fps = 24,
		         path_audio = '',
		         path_movie = '',
		         path_edl = '',
		         enforce_start_on_zero = True,
	             visitors = None,
	             dry_run = False):
		#super(ImportEdlApp, self).__init__(project=project)
		"""__init__ sets a whole bunch of values on self () and instances visitors, Importer and reads edl."""
		LOG.notice('ImportEdlApp')

		self.args = locals().copy()
		del(self.args['self'], self.args['path_movie'], self.args['path_edl'])
		self.project = {'code': project}
		self.sequence = sequence
		self._html = None

		if visitors is None:
			# https://en.wikipedia.org/wiki/Visitor_pattern
			self.visitors = Visitors()
		else:
			self.visitors = visitors
		isinstance(self.visitors, Visitors)

		self.dry_run = dry_run
		self.args['path_overrides'] = {'movie': path_movie,
				                       'edl': path_edl,
				                       'audio': path_audio}

		#for k in sorted([k for k in self.paths.keys() if not k.startswith('_')]):
		#	print(('{}: {}').format(k, self.paths[k]))
		#	LOG.nag(('{}: {}').format(k, self.paths[k]))

	def init(self):
		if 'cuts' in self.__dict__:
			return

		self.paths = self._get_editpaths() # Init ``EditPaths``
		self.cuts = self.read_edl(self.args['fps'], self.args['enforce_start_on_zero']) # # Extract cut info from edl file using ``edl.EditList``
 		self.importer = self._get_importer() # Init `Importer`, but don't do anything yet

		##from preview import Html # avoid circular import
		##self._html = Html(self)

	@property
	def html(self):
		if not self._html:
			self.init()
		return self._html

	def _get_importer(self, **kwargs):
		"""Init the ``Importer``. Override this method to use a custom version."""
		LOG.debug('')
		args = dict(app=self,
				    paths          = self.paths,
				    project        = self.project['code'],
				    sequence       = self.sequence,
				    cuts           = self.cuts,
				    edit_name      = self.args['edit_name'],
				    version_number = self.args['version_number'],
				    cut_range      = self.args['cut_range'],
				    fps            = self.args['fps'],
				    import_dir     = self.args['import_dir'],
				    path_audio     = self.args['path_audio'],
				    path_overrides = self.args['path_overrides'],
		            visitors       = self.visitors,
				    enforce_start_on_zero = self.args['enforce_start_on_zero'],)
		args.update(kwargs)
		importer = Importer(**args)
		isinstance(importer, Importer)
		return importer

	def import_sequence(self,
		                overwrite_data = True,
		                auto_name_shots = True,
		                create_thumbnails = False,
	                    export_audio = False):

		##--**`overwrite_data`**: If `True` (default), changes will be applied to
		## shots that already exist in the database. If `False`, only new shots
		## will be created, while existing ones remain untouched.

		##**`dry_run`**: Test creating the database records, but do not actually
		## add them to the database.

		##**`create_thumbnails`**: By default, thumbnails are created immediately,
		## but here it is done in the next cell. This can take quite a while,
		##so you can also call ``execute(create_thumbnails=False)``, then simply
		## run the importer again later to update the thumbnails.

		self.init()
		self._setup_logfile()

		LOG.debug('import_sequence with %s' % self.importer)
		self.importer.execute(overwrite_data=overwrite_data,
				              auto_name_shots=auto_name_shots,
				              dry_run=self.dry_run)

		if self.importer.shots_new: # or updated
			self.save_activity()

		if export_audio:
			self.export_audio()

		if create_thumbnails:
			self.create_thumbnails()

		return self.importer

	def save_activity(self):
		# FixMe: Move this somewhere else - its own class or just a standalone function
		# Save an Activity record to db, and pickle files.
		# The ``result`` object can be html-printed in IPython
		#if not self.dry_run:
		changelist = self.changelist()
		#self.result = self.app.get_changelist(self, dry_run = self.dry_run,
	    #                                      shots_before = self.importer._shots_before_changes_applied)
		#changelist.save_activity()
		#changelist.save_pickle()

		imp = self.importer
		from activity import SaveActivities
		LOG.debug('Save Activity with %s' % SaveActivities)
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

	def _get_editpaths(self):
		"""Init ``EditPaths``. Override ``self._EditPaths`` to use a custom  ``EditPaths`` class."""
		EditPaths.__init__ # IDE navigation helper
		cls = self._EditPaths
		LOG.debug('_get_editpaths with %s' % cls)
		paths = cls(self.project, self.sequence,
		            import_dir = self.args['import_dir'],
		            edit_name = self.args['edit_name'],
		            version_number = self.args['version_number'],
		            path_overrides = self.args['path_overrides'])
		paths2 = self.visitors.process_paths(self, paths)
		return paths2

	def read_edl(self, fps, enforce_start_on_zero, cut_range=None): # Extract cut info from edl file using ``edl.EditList``
		LOG.debug('read_edl with %s' % edl.EditList)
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
		cuts2 = self.visitors.process_cutlist(self, cuts)
		return cuts2

	def changelist(self):
		self.init()
		import preview
		self._changelist = preview.ChangeList(self, self.importer)
		return self._changelist

	def export_audio(self, execute=True, overwrite=False, skip_existing=True, **kwargs):
		# (self, app, project, sequence, shots, import_dir, edit_name=False,
		#        path_movie='', path_audio='', path_edl='', version = None):
		self.init()

		from export_audio import ExportAudio
		##if not self.importer:
		##	self.importer = self._get_importer()
		##if not self.importer.shots:
		##	self.importer._get_database_records()
		#shots = sorted(self.importer.shots.values(), key=lambda s: s['code'])
		##if not shots:
		##	warnings.warn('No shots found. Cannot create audio')
		##	self._log.warn('No shots found. Cannot create audio')
		##	return
		shots = self.importer.shots_all
		if not shots:
			# Let's assume we've already created all the shots
			shots = self.importer.shots.values()

		args = dict(project = self.importer.project,
				    sequence = self.importer.sequence,
		            #shots = sorted(self.importer.shots.values(), key=lambda s: s['code']),
		            shots = sorted(shots, key=lambda s: s['code']),
				    paths = self.paths,
				    ##import_dir = self.args['import_dir'],
				    ##custom_edit_name = self.args['edit_name'],
		            ##path_movie = self.paths.movie,
		            ##path_audio = self.paths.audio,
		            ##path_edl = self.paths.edl,
		            ##version = None)
		            )
		args.update(kwargs)
		self.audio_exporter = ExportAudio(self, **args)
		if execute:
			self.audio_exporter.execute(overwrite = overwrite,
			                            skip_existing = skip_existing,
			                            dry_run = self.dry_run)
		return self.audio_exporter

	def create_version(self, *args, **kwargs):
		return create_version(self, *args, **kwargs)

##	def create_thumbnails(self, overwrite=False):
##		if not self.importer:
##			self.importer = self._get_importer()
##		if not self.importer.shots_all:
##			if not self.importer.shots:
##				self.importer._get_database_records()
##			self.importer.shots_all = sorted(self.importer.shots.values(), key=lambda s: s.code) # hack
##		self.importer.create_thumbnails(overwrite=overwrite)

	def create_thumbnails(self, overwrite=False):
		self.init()
		shots = self.importer.shots_all
		if not shots:
			# Let's assume we've already created all the shots
			shots = self.importer.shots.values()
		create_thumbnails(shots, dry_run=self.dry_run, overwrite=overwrite)

	def _set_shotdata(self, cut, shot, dry_run=None): # plugin/hook
		# _set_shotdata() is located on App, not Importer. Kind'a stupid, but it
		# makes overriding the method easier. We should probably move it back to
		# Importer class, or have a separate data setter class. Also,
		# _apply_cutdata_to_shot is still on Importer, so theres no rhyme or
		# reason to this at all
		if dry_run is None:
			dry_run = self.dry_run
		changes = {}
		imp = self.importer
		support._update_attr(shot, 'code', cut.CODE, dry_run, changes)
		#_update_attr(shot, 'status', 'rdy', changes)
		support._update_attr(shot, 'project', imp.project, dry_run, changes)
		support._update_attr(shot, 'sequence', imp.sequence, dry_run, changes)
		return changes

	def preview(self, show_properties=False, show_shots=True):
		"""For use in Jupyter. To get hold of the html output, call ``self.preview()._repr_html_()``"""
		self.init()
		from preview import _ChangePreview # avoid circular import
		imp = self.importer or self._get_importer()
		project, sequence, shots = imp._get_database_records(auto_create_sequence=False,
		                                                     preview=True, print_=False)
		self._changepreview = _ChangePreview(self, imp, project, sequence, shots,
		                                     show_properties, show_shots)
		return self._changepreview

	def changes(self):
		"""Pretty print a html list of changes that have been made"""
		text = []
		for code, ch in self._app.importer.changes.items():
			entry = [code]
			entry.append(('  CREATED shot %s' if ch['create_shot']
			              else 'Updated shot %s') % ch['shot_id'])

			entry.append(('  CREATED version %s' if ch['create_version']
			              else 'Updated version %s') % ch['version_id'])
			text.append('\n'.join(entry))
			text.append('-' * 60)
		print '\n'.join(text)

	def pickle(self):
		pickl = Path(self._logfile.replace('.log', '.pickle'))
		pickl.write(self, pickle=True)
		pickl2 = pickl.read(pickle=True)

	def _setup_logfile(self):
		dry_run_folder = 'dry_run/' if self.dry_run else ''
		self._logfile = Path(Path(self.paths.edl).parent, 'logs/'+dry_run_folder,
	                         self.paths.edl.stem+'.log').append_date(now=True)
		self._logfile.parent.mkdir()

		LOG.nag('Writing log to %s' % self._logfile)
		loggers.addFileHandler(MAIN_LOGGER, self._logfile)

class Visitors(object):
	"""https://en.wikipedia.org/wiki/Visitor_pattern"""
	def process_paths(self, app, paths):
		"""
		Apply custom path overrides here if you don't want to override
		actual ``EditPaths`` class."""
		return paths

	def process_cutlist(self, app, cuts):
		"""
		Apply custom cut (edl list) overrides here if you don't want to override
		actual ``CutList`` class."""
		LOG.debug('process_cutlist visitor (modify edl)')
		return cuts

	def version_name(self, app, seq, shot, movie):
		name = '%s-%s-v%03d' % (shot['code'], app.args['edit_name'], app.args['version_number'])
		LOG.nag2('Version name: '+name)
		return name

	def get_shotname_from_cut(self, app, cut, seq, number):
		name = '{seq.code}_s{number:03d}.0'.format(**locals())
		LOG.nag2('Shot name: '+name)
		return name

	def set_attr(self, app, entity, key, value, dry_run=False, changes=None):
		return support._update_attr(entity, key, value, dry_run, changes)

	def set_shotdata(self, app, cut, shot, dry_run=False):
		"""Set code, project and sequence on shot"""
		changes = {}
		importer = app.importer
		support._update_attr(shot, 'code',     cut.CODE, dry_run, changes)
		support._update_attr(shot, 'project',  importer.project, dry_run, changes)
		support._update_attr(shot, 'sequence', importer.sequence, dry_run, changes)
		return changes

	def after_update_shotdata(self, app, cut, shot):
		self


def _add_to_session(record):
	# Make this easier to locate/set breakpoint
	record.add_to_session()

class _PlaceHolderProject(qshot.sdict):
	def __repr__(self):
		return "<%s '%s' at %s>" % (self.__class__.__name__, self.code,
		                            str(hex(id(self)).upper().replace('X', 'x'))[0:-1])

class _PlaceHolderSequence(_PlaceHolderProject):
	pass

class _PlaceHolderShot(_PlaceHolderProject):
	pass

def _commit():
	# Make this easier to locate/set breakpoint
	session = Project.session
	LOG.debug('%i dirty records' % len(session.dirty))
	LOG.debug('%i new records' % len(session.new))
	Project.commit()