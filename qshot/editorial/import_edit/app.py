# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
from qshot.qsix import basestring
from qshot.qsix import long

__all__ = ['Importer', 'ImportEdl'] # , 'KnertenImportApp', 'SabeltannImportApp']

"""
TODO:

* Make sure project exists in db
* Make sure fps is set on project
* The implementation of Visitor pattern is stupid and confusing. Perhaps just
  use subclasses when customizing per-project import scripts (see _import_knerten5.py)
* Model childNumber bug AFTER deleting shots! (Bug 3873874)

2021> length not set on animatic versions
"""

import imp
import os
import pprint
import sys
import time
import datetime as dt
import warnings

if __name__=='__main__':
	# Python 3 go to hell. Fix later
	sys.path.insert(0, '..')
	from import_edit.app import ImportEdl
	app = ImportEdl(project='heltsuper',
					sequence = 'q023.0',
					version_number = 1,
					projectdir = r'N:/heltsuper/feature',
					import_dir = r'N:/{PROJECTNAME}/feature\editorial\qshot_import\animatic01\q023.0_animatic01_v001',
					edit_name = 'animatic01',
					cut_range = None,
					fps = 24,
					path_audio = 'q023.0_animatic01_v001.wav',
					path_movie = 'q023.0_animatic01_v001_h264.mov',
					path_edl = 'q023.0_animatic01_v001.edl',
					enforce_start_on_zero = True,
					auto_rename_shots = False,
					visitors = None,
					dry_run = True)
	app.import_sequence()
	app.export_audio(skip_existing=False, overwrite=True)
	app.export_thumbnails()
	sys.exit(0)




import qshot
from qshot import Path
import qshot.lib.ipython_helpers as ipy
import qshot.sql.model as m
import qshot.thumbnail
import qshot.lib.edl.EDL as edl

from .paths import EditPaths
from . import support
from .activity import SaveActivities

from qshot import loggers
loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)

MAIN_LOGGER = loggers.getLogger('qshot.editorial')
_LOGNAME = 'qshot.editorial.import_edit.app'
LOG = loggers.getLogger(_LOGNAME)
LOG.setLevel(loggers.DEBUG)
if not MAIN_LOGGER.handlers:
	loggers.addSocketHandler(MAIN_LOGGER)
	##loggers.addStdoutHandler(MAIN_LOGGER)

class _DEFAULTS:
	auto_rename_shots = 0

class Importer(object):
	"""
	**`project`**:
	The project's name. This must match the `Project.code` property on
	an existing Qshot project.

	**`sequence`**:
	The name of an existing sequence, or the new sequence that we want to create.

	**`animatic_version`**:
	By default *animatic1*

	**`edit_version`**:
	The version number used by the edl and corresponding movie

	**`edit_name`**:
	Specify the edit's version name, if it's not simply ``{sequence}_animatic{n}_v00{n}``

	**`enforce_start_on_zero`** (default False):
	If True, raise an exception if edl does not start on 00:00:00:00

	**`auto_rename_shots`** (default False):
	The default beahviour is to use the same names for shots as the names of the
	source clips in the EDL. When `auto_rename_shots` is True, shots are renamed
	according to Qvisten standard, starting at s001.0

	""" # auto_rename_shots
	# IMPORTANT: Some of the functionality in this class will be moved to the
	# App. We currently call App's methods - eventually this class will just
	# be fed the data it needs from the app.
	_repr_html_ = ipy.import_animatic__ImportSequence
	_log = loggers.getLogger(_LOGNAME+'.Importer')

	def __init__(self, app, project, sequence, edit_name, version_number, visitors,
                 cuts = None,
                 cut_range = None,
                 fps = 24,
                 paths = None,
				 auto_rename_shots = _DEFAULTS.auto_rename_shots,
                 enforce_start_on_zero = True):
		loc = locals().copy(); del(loc['self'])
		assert isinstance(app, ImportEdl)
		assert isinstance(project, basestring)
		assert sequence is None or isinstance(sequence, basestring)
		assert isinstance(edit_name, basestring)
		assert isinstance(version_number, int)
		assert isinstance(auto_rename_shots, bool)

		self.__dict__ = loc
		self.app = app
		self.visitors = visitors
		isinstance(app, ImportEdl)
		isinstance(visitors, Visitors)

		self.projectname = project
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
		self.auto_rename_shots = auto_rename_shots
		self.version_number = version_number # VERSION!
		##self.args = {'enforce_start_on_zero': enforce_start_on_zero, 'fps': fps}

	def execute(self,
                create_new_shots = True,
                overwrite_data = True,
                auto_rename_shots = None,
	            create_versions = True,
                dry_run = None,
                export_thumbnails = True):
		# FixMe: What args to pass to execute() and what to constructor
		if auto_rename_shots is None:
			auto_rename_shots = self.auto_rename_shots
		msg = ('Importer.execute(create_new_shots={create_new_shots},'
		       ' overwrite_data={overwrite_data}, create_versions={create_versions},'
               ' auto_rename_shots={auto_rename_shots}, dry_run={dry_run},'
               ' export_thumbnails={export_thumbnails})'.format(**locals()))
		self._log.notice(msg);
		print(msg)
		sys.stdout.flush()

		self.dry_run = dry_run
		if self.dry_run:
			# Make absolutely sure nothing is saved to db
			m.Project.session.DONT_EVEN_THINK_ABOUT_IT = True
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

		if auto_rename_shots:
			# Auto rename shots in cutlist according to Qvisten standard -
			# {seqname}_s001.0 etc
			# This should never be used when updating an existing edit
			# FixMe: How this works could be a lot clearer.
			# FixMe: Have some `update_only` argument or whatev
			if (len(self.cuts) == len(self.shots)
                and all([s.id for s in self.shots.values()])):
				raise Exception("Can't set name automatically on shots that already exist")
			self._log.nag2('Call _set_shotnames')
			self._set_shotnames(self.cuts) # todo: set cut.ORPHAN

			if any(['{}' in x.CODE for x in self.cuts]):
				raise Exception("any(['{}' in x.CODE for x in self.cuts])")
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
			if create_versions:
				# And create the corresponding version
				version = self.create_version(shot, cut, self._paths, self.dry_run,
				                              self.changes[shot.code],
				                              self.edit_name, self.version_number,
				                              self.visitors)
				if not version.id:
					self.versions_new.append(version)
			else:
				self.changes[shot.code]['create_version'] = None

		if not dry_run:
			self._log.info('Commit to database')
			_commit()
		else:
			self._log.warn('dry_run is True. Nothing changed')

	def _get_database_records(self, auto_create_sequence=False, print_=True, preview=False):
		# FixMe: Importer shouldn't really do this. Perhaps create placeholder shot entries
		if not self.project: #self.app.api.find_one('m.Project', code=self.projectname)
			self.project = m.Project.find_one(m.Project.code==self.projectname,
			                                  precommit=qshot._NOCOMMIT)
			self._log.debug('Found project %s' % self.project)

			sequences = m.Sequence.find(m.Sequence.project==self.project,
			                            m.Sequence.code==self._seqname,
			                            precommit=qshot._NOCOMMIT)
			if sequences:
				self._log.debug('Use existing sequence %s' % sequences[0])
				self.sequence = sequences[0]
			else:
				if not any([auto_create_sequence, self.dry_run, preview]):
					raise qshot.exc.NothingFoundError('Sequence')
				else:
					self._log.debug('Create new sequence')
					self.sequence = m.Sequence(code=self._seqname)
					##					     project=self.project, precommit=qshot._NOCOMMIT)
					if not (self.dry_run or preview):
						self._log.nag2('Add sequence to session: %s' % self.sequence)
						self.sequence.project = self.project
						_add_to_session(self.sequence)

		if not self.sequence.id:
			if auto_create_sequence and not (self.dry_run or preview):
				# The sequence has already been created while running app.preview.
				# Since we're running for real this time, we need to add project
				# and add it to session, or it will just keep floating around in
				# space without ever getting into the movie
				self.sequence.project = self.project
				_add_to_session(self.sequence)
				self.sequence.NEW = True
			self.shots = {}
			self._log.debug('No existing shots')

		elif not self.shots:
			# If sequence did exist, fetch shots on it. If sequence had to
			# be created, that means we will have to create shots as well

			shots = m.Shot.find(m.Shot.sequence_id==self.sequence.id,
								m.Shot.project_id==self.project.id, # sabeltann q502 error! local db fuckup?
								joinedload=['versions', 'project', 'sequence'],
								precommit=qshot._NOCOMMIT)
			#shotnames = [s.code for s in self.shots]
			if (len(shots)==1
				and shots[0].code.endswith('s000.0')
				and (shots[0].cut_duration==0)):
				# HACK: We'll assume this is a placeholder shot used for asset assignments
				self._log.warn('Found 1 placeholder shot - renaming from s000.0 to s000.1')
				shots[0].code = shots[0].code.replace('s000.0', 's001.0')
			else:
				self._log.debug('Found %i shots in db' % len(shots))
			self.shots = {s.code: s for s in shots}
		return self.project, self.sequence, self.shots

	def _set_shotnames(self, cuts):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		## seqname = seqname or self._seqname
		names = []
		for i, cut in enumerate(cuts):
			name = self.visitors.get_shotname_from_cut(self.app, cut, self.sequence, i+1)
			cut.CODE = name
			names.append(name)
		return names

	def _match_cuts_to_shots(self, match_by='code'):# match_by='code'):
		"""
		Match cuts to shots that have already been created in db.

		Pass `match_by` to specify how to find matches:

		* *'code'* - Match by cut/shot name. This asumes that the edit uses movs with the same names as in the database
		* *'edit'* - Math by cut/edit in/out values.
		"""
		# fixMe: Should this be a visitor?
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

		self.changes.setdefault(code, {'edl': str(self.paths['edl']),
                                       'edl_text': '\n'.join(cut.lines),
                                       'data': {}})
		changes = self.changes[code]['data']
		if shot:
			# Use existing shot
			self._log.nag(code + ' - updating existing shot')
			self.changes[code]['create_shot'] = False
			changes.update(self._set_main_shotdata(cut, shot))
			if not changes:
				self._log.nag(code + ' - no changes')

		elif create_new_shots:
			# Create a new shot
			self.changes[code]['create_shot'] = True
			self._log.info('CREATE SHOT %s' % code)
			shot = m.Shot() # Create db record
##			sys.stdout.flush()

			# Let visitor set code, project and sequence on shot
			changes.update(self._set_main_shotdata(cut, shot))
			changes = self.visitors.set_shotdata(self.app, cut, shot)
			self.changes[code]['data'].update(changes)

			if not self.dry_run:
				self._log.nag2('Add shot to session: %s' % shot)
				_add_to_session(shot)
			self.shots_new.append(shot)
			##msg = ('<font color=blue>  Create <b>%s</b> (%s frames)</font><br>' % (shot.code, shot.cut_duration))
			self._log.nag('Created shot %s' % shot)

		else:
			return
		self.changes[code]['shot'] = shot

		if not shot.id or overwrite_data:
			# Ste cut/edit in/out on shot
			# Always update shotdata if it's new - otherwise only when `overwrite_data` (default True)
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

	def _set_main_shotdata(self, cut, shot):
		# Set the most important attrs. Note that these may have been set already on a previous run
		changes = {}
		self.visitors.set_attr(self.app, shot, 'code',     cut.CODE,      changes, self.dry_run)
		self.visitors.set_attr(self.app, shot, 'project',  self.project,  changes, self.dry_run)
		self.visitors.set_attr(self.app, shot, 'sequence', self.sequence, changes, self.dry_run)

		# We should always get this from the corresponding cut, but whatev
		cut_data = dict((k, cut[k]) for k in ('clip_name', 'reel', 'number'))
		cut_data['edl'] = str(self.paths.edl)
		if getattr(self.paths, 'logfile'):
			cut_data['log'] = str(self.paths.logfile)
		self.visitors.set_attr(self.app, shot, 'cut_data', cut_data, changes, self.dry_run)

		overrides = self.visitors.set_shotdata(self.app, cut, shot)
		changes.update(overrides)

		return changes

	def _apply_cutdata_to_shot(self, shot, cut, preview=False):
		# not sure if cut_in/out should be same
		# When importing animatic it shouldn't, but with Knerten and stuff it should
		# todo: Move to visitor method

		changes = {}
		change_values = self._get_cut_points(cut)
		length = shot.cut_duration # store length BEFORE any cut changes are applied
		#changed['length'] =  [shot.cut_duration]
		self._log.debug('Apply cut data: %s' % ', '.join(
            ['%s=%s' % (k, change_values[k]) for k in sorted(change_values.keys())]))

		for key, new_value in change_values.items():
			self.visitors.set_attr(self.app, shot, key, new_value,
			                       changes, self.dry_run,
                                   this_is_a_preview_for_fucks_sake=preview)

		if changes and not self.dry_run:
			if isinstance(length, long):
				length = int(length)
			changes['length'] = (length, shot.cut_duration)

		# This is run *after* applying default cut data to shot (cut_in/out,
		# edit_in/out), in case user wants to make further changes
		self.visitors.after_update_shotdata(self.app, shot, cut)
		return changes

	def _get_cut_points(self, cut):
		if self.project.code=='knerten5':
			#hackety boing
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
		return change_values

	def create_version(self, shot, cut, paths, dry_run, changes,
	                   edit_name, version_number, visitors):
##		args = locals().copy(); del args['self']
##		return create_version(self.app, self.project, self.sequence, **args)
##
##	def create_version(app, project, sequence, shot, cut, paths, dry_run, changes,
##		               edit_name, version_number, visitors):
##		# todo: Check if version exists
		import qshot.sql.model as m
##		assert isinstance(app, ImportEdl)
		assert isinstance(edit_name, basestring)
		assert isinstance(version_number, int)
##		assert all([isinstance(x, m.Base) for x in (project, sequence, shot)])
		##assert all([isinstance(x, types.ClassType) for x in (cut, paths, visitors)])

		movie = Path(paths['movie'])
		version_code = self.visitors.version_name(self.app, self.sequence, shot, movie) # oh god, what a mess
		##version_code.replace('_v001','') # why remove v001?
		##version_code = '%s_%s' % (shot['code'], movie.stem[7:]) # goddamn hack bunny
		#version_code =
		version = None
		if shot.versions:
			# Look for any existing version, matching by version_code
			for shot_version in shot.versions:
				if version_code == shot_version.code:
					version = shot_version
					break

		if not version:
			version = m.Version(version_code)
			changes['create_version'] = True
			self._log.info('Create version ' + version_code)
			print('Create version %s' % version_code)
			sys.stdout.flush()
		else:
			changes['create_version'] = False
			self._log.debug('Update version %s' % version)

		filetype = Path(paths['movie']).ext
		version_args = dict(code          = version_code,
			                name          = 'animatic3.5',
			                source_in     = cut.edit_in.frame,
			                source_out    = cut.edit_out.frame-1,
			                length        = cut.edit_length,
			                _filetypes    = filetype[1:],
			                path_root     = paths['projectdir'],
			                path_base     = (paths['movie']).replace(paths['projectdir']+'/', '').replace(filetype, '.%s'),
			                size          = movie.size_bytes(),
			                step          = 'animatic',
			                project       = self.project,
			                sequence      = self.sequence,
			                shot          = shot,
			                layer         = 'main',
			                oldest        = paths['movie_date'],
			                newest        = paths['movie_date'],
			                master        = True,
			                _metadata = str({##'import_edit_version': IMPORT_ANIMATIC_VERSION,
			                                 'user':                qshot.LoggedInUser.name,
			                                 'qshot_version':       qshot.__version__})
			                )

		changes['version_data'] = {}
		changes['version'] = version
		for k, v in version_args.items():
			self.visitors.set_attr(None, version, k, v, changes['version_data'], dry_run)

		version_data = sorted(changes['version_data'].items())
		log_keys = ('_metadata','project','oldest','size','path_base','shot')
		self._log.debug('Set version data 1: %s' % ', '.join([('%s=%s' % (k, v[1]))
			                                            for k,v in version_data if k not in log_keys]))
		self._log.debug('Set version data 2: %s' % ', '.join([('%s=%s' % (k, v[1]))
			                                            for k,v in version_data if k in log_keys]))

		if not dry_run and not version.id:
			self._log.nag2('Add version to session: %s' % version)
			_add_to_session(version)
		return version

# ------------------------------------------------------------------------------

class ImportEdl(object):
	id_2018 = ('Qshot','ImportEdl-%s' % qshot.__id2__)
	_path_class = EditPaths
	_importer_class = Importer
	_log = loggers.getLogger(_LOGNAME+'.ImportEdl')

	def __init__(self, project='',
	             sequence = '',
                 version_number = None,
                 projectdir = '',
                 import_dir = '',
                 edit_name = '',
                 cut_range = None,
                 fps = 24,
                 path_audio = '',
                 path_movie = '',
                 path_edl = '',
                 enforce_start_on_zero = True,
				 auto_rename_shots = _DEFAULTS.auto_rename_shots,
                 visitors = None,
                 dry_run = False):
		##super(ImportEdl, self).__init__(project=project)
		"""__init__ sets a whole bunch of values on self () and instances visitors, Importer and reads edl."""
		loc = dict((k, v) for k, v in locals().copy().items()
				   if k not in ('self',) and v not in (None, ''))
		LOG.info('ImportEdl(**%s)' % loc)

		msg = ("""
ImportEdl(project='{project}',
          sequence = '{sequence}',
          version_number = {version_number},
          projectdir = r'{projectdir}',
          import_dir = r'{import_dir}',
          edit_name = '{edit_name}',
          cut_range = {cut_range},
          fps = {fps},
          path_audio = r'{path_audio}',
          path_movie = r'{path_movie}',
          path_edl = r'{path_edl}',
          enforce_start_on_zero = {enforce_start_on_zero},
          auto_rename_shots = {auto_rename_shots},
          visitors = {visitors},
          dry_run = {dry_run})""".format(**locals()))
		if qshot.DEBUGMODE==12:
			print(msg)
		else:
			print(' '.join([x.strip() for x in msg.strip().split('\n')]).replace(' = ', '='))

		# Todo: Passing project/sequence as text, id, entity or record
		assert isinstance(projectdir, basestring), TypeError('projectdir must be string')
		assert isinstance(project, basestring), TypeError('project must be string')
		assert isinstance(sequence, basestring), TypeError('sequence must be string')
		if version_number is None:
			raise qshot.ArgumentError('Missing required argument: version_number')

		self.args = self._initial_args = locals().copy()
		[self.args.pop(k) for k in ('self', 'path_movie', 'path_edl', 'path_audio',
		                            'project', 'sequence', 'visitors', 'dry_run')]
		self.args['projectdir'] = projectdir
		self.args['projectname'] = project
		self.args['seqname'] = sequence
		self.args['path_overrides'] = {'movie': path_movie,
                                       'edl':   path_edl,
                                       'audio': path_audio}
		self._html = None
		self.dry_run = dry_run
		self._started = dt.datetime.now()

		if visitors is None:
			# https://en.wikipedia.org/wiki/Visitor_pattern
			self.visitors = Visitors()
		else:
			self.visitors = visitors
		isinstance(self.visitors, Visitors)

	def init(self):
		"""Instances paths and edl classes, reads the edl and extracts cut data from it"""
		if 'cuts' in self.__dict__:
			# Looks like app has been inited already
			return
		self.paths = self.get_editpaths() # type: EditPaths

		# Extract cut info from edl file using ``edl.EditList``
		self.cuts = self.read_edl(self.args['fps'],
		                          self.args['enforce_start_on_zero'])

		# Init `Importer`, but don't do anything yet
		self.importer = self._get_importer()

		from .preview import Html # avoid circular import
		self._html = Html(self)

	def _get_importer(self, **kwargs):
		"""Init the ``Importer``. Override this method to use a custom version."""
		LOG.debug('')
		args = dict(
		    app=self,
		    paths          = self.paths,
		    project        = self.args['projectname'],
		    sequence       = self.args['seqname'],
		    cuts           = self.cuts,
		    edit_name      = self.args['edit_name'],
		    version_number = self.args['version_number'],
		    cut_range      = self.args['cut_range'],
		    fps            = self.args['fps'],
			auto_rename_shots = self.args['auto_rename_shots'],
		    visitors       = self.visitors,
		    enforce_start_on_zero = self.args['enforce_start_on_zero'],)
		args.update(kwargs)
		importer = self._importer_class(**args)
		isinstance(importer, Importer)
		return importer

	def import_sequence(self,
	                    create_new_shots = True,
                        overwrite_data = True,
	                    create_versions = True,
                        export_thumbnails = False,
                        export_audio = False,
	                    create_cutlist = False):
		args = locals().copy()
		args.pop('self')
		self.init()
		self._setup_logfile()

		LOG.debug('import_sequence with %s' % self.importer)
		self.importer.execute(create_new_shots = create_new_shots,
		                      overwrite_data = overwrite_data,
		                      create_versions = create_versions,
		                      export_thumbnails = export_thumbnails,
                              dry_run=self.dry_run)

		if self.importer.shots_new: # or updated
			self.save_activity()

		if export_audio:
			self.export_audio()

		if export_thumbnails:
			self.export_thumbnails()

		if create_cutlist:
			if not export_audio and not export_thumbnails:
				raise qshot.ArgumentError(
				    ('Cannot create cutlist when audio and thumbnails have not'
				     ' been exported. Call ImportEdl.create_cutlist() directly'
				     ' to bypass this limitation'))
			self.create_cutlist()

		return self.importer

	def save_activity(self):
		# FixMe: Move this somewhere else - its own class or just a standalone function
		# Save an Activity record to db, and pickle files.
		# The ``result`` object can be html-printed in IPython
		#if not self.dry_run:
		changelist = self.changelist()
		imp = self.importer

		# Need to reduce list of data/changes - it's too big for the db!
		changes2 = {}
		for shotname, change in imp.changes.items():
			entry = dict((k, change[k])
                         for k in ('create_shot','create_version','data'))
			entry['shotname'] = shotname
			entry['shot_id'] = change['shot'].id
			if change.get('version'):
				entry['version_id'] = change['version'].id
			else:
				entry['version_id'] = None
			changes2[shotname] = entry

		LOG.debug('Save Activity with %s' % SaveActivities)
		self.activities = SaveActivities(
		                        shots       = dict((s.code, s) for s in imp.shots_all),
                                sequence    = imp.sequence,
                                paths_edl   = self.paths.edl,
                                paths_movie = self.paths.movie,
                                paths_logfile = self.paths.logfile,
                                changes     = changes2,
                                shots_new   = imp.shots_new,
                                shots_deleted=imp.shots_deleted,
                                versions_new= imp.versions_new,
                                dry_run     = imp.dry_run)

	def get_editpaths(self):
		"""Init ``EditPaths``. Override ``self._path_class`` to use a custom  ``EditPaths`` class."""
		cls = self._path_class
		LOG.debug('get_editpaths with %s' % cls)
		paths = cls(self.args['projectname'], self.args['seqname'],
					projectdir = self.args['projectdir'],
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
			print('Cannot continue when edl starts on another number than 0.'
                   '\nInstance `ImportEdl` with `enforce_start_on_zero` to avoid this error')
			raise Exception('The sequence starts on %i, not 0' % cuts[0].edit_in.frame)

		cuts2 = self.visitors.process_cutlist(self, cuts)
		return cuts2

	def export_audio(self, execute=True, overwrite=False, skip_existing=True, **kwargs):
		LOG.info('Export audio')
		self.init()
		from .export_audio import ExportAudio
		shots = self.importer.shots_all
		if not shots:
			# Let's assume we've already created all the shots
			shots = list(self.importer.shots.values())

		args = dict(project = self.importer.project,
                    sequence = self.importer.sequence,
                    shots = sorted(shots, key=lambda s: s['code']),
                    paths = self.paths)
		args.update(kwargs)

		self.audio_exporter = ExportAudio(self, **args)
		if execute:
			self.audio_exporter.execute(overwrite = overwrite,
                                        skip_existing = skip_existing,
                                        dry_run = self.dry_run)
		return self.audio_exporter

	def create_version(self, *args, **kwargs):
		return create_version(self, *args, **kwargs)

	def export_thumbnails(self, overwrite=False):
		LOG.info('Export thumbnails')
		# FIXME: `overwrite` is lame when importing new edit versions,
		# as we end up regenerating ALL thumnbnails
		self.init()
		shots = self.importer.shots_all
		if not shots:
			# Let's assume we've already created all the shots
			shots = list(self.importer.shots.values())

		tm_total = time.time()
		from qshot.thumbnail import create_filmstrip2
		for i, s in enumerate(shots): # new shots, changed shots?
			for v in s.versions:
				if not v[qshot.constants.THUMBNAIL]:# or overwrite:
					tm = time.time()
					if not self.dry_run:
						# DO IT!
						result = create_filmstrip2(v, refresh=overwrite, print_=False)

					msg = ('Created %s thumbnails in %s sec (%i of %i)'
                           % (s.code, round(time.time()-tm, 1), i+1, len(shots)))
					LOG.debug(msg); print(msg)

		LOG.info('Created all thumbnails in %s sec' % round(time.time() - tm_total, 1))
		print('Created all thumbnails in %s sec' % round(time.time() - tm_total, 1))

	def create_cutlist(self):
		from qshot.editorial import create_cutlist
		create_cutlist(self.importer.project,
		               self.importer.sequence,
		               self.importer.shots_all,
		               self.args['version_number'],
		               self.paths)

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
		self.visitors.set_attr(shot, 'code', cut.CODE, changes, dry_run)
		#self.visitors.set_attr(shot, 'status', 'rdy', changes)
		self.visitors.set_attr(shot, 'project', imp.project, changes, dry_run)
		self.visitors.set_attr(shot, 'sequence', imp.sequence, changes, dry_run)
		return changes

	@property
	def html(self):
		if not self._html:
			self.init()
		return self._html

	def preview(self, show_properties=False, show_shots=True):
		"""For use in Jupyter. To get hold of the html output, call ``self.preview()._repr_html_()``"""
		self.init()
		from .preview import _ChangePreview # avoid circular import
		imp = self.importer or self._get_importer()
		project, sequence, shots = imp._get_database_records(auto_create_sequence=False,
                                                             preview=True, print_=False)
		self._changepreview = _ChangePreview(self, imp, project, sequence, shots,
                                             show_properties, show_shots,
											 self.args['auto_rename_shots'])
		return self._changepreview

	def changelist(self):
		self.init()
		from . import preview
		self._changelist = preview.ChangeList(self, self.importer)
		return self._changelist

	def print_changes(self):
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
		print('\n'.join(text))

	def _setup_logfile(self):
		dry_run_folder = 'dry_run/' if self.dry_run else ''
		edl = Path(self.paths.edl)
		logfile = Path(edl.parent, 'logs/'+dry_run_folder,
                             edl.stem, 'import_edit.log').append_date(now=True)
		#logfile.parent.mkdir()
		self.paths['logfile'] = logfile

		LOG.nag('Writing log to %s' % logfile)
		loggers.addFileHandler(MAIN_LOGGER, logfile)

	def dump(self, filepath=''):
		import pprint, socket
		text = """# {user}/{machine}, {date}
# {qs_version}
ARGS = {args}

PATHS = {paths}

CHANGES = {changes}""".format(user = os.getenv('USER', os.getenv('USERNAME')),
		                      machine = socket.gethostname(),
		                      date = self._started,
		                      qs_version = qshot.__version__,
		                      args = pprint.pformat(self._initial_args),
		                      paths = pprint.pformat(self.paths.__dict__),
		                      changes = pprint.pformat(self.importer.changes))

		dump = Path(self.paths.logfile.parent,
		            self.paths.logfile.stem+'_dump.py')
		dump.write(text)




class Visitors(object):
	"""https://en.wikipedia.org/wiki/Visitor_pattern"""
	_log = loggers.getLogger(_LOGNAME+'.Visitors')

	def process_paths(self, app, paths):
		"""
		Apply custom path overrides here if you don't want to override
		actual ``EditPaths`` class."""
		return paths

	def process_cutlist(self, app, cuts):
		"""
		Apply custom cut (edl list) overrides here if you don't want to override
		actual ``CutList`` class."""
		self._log.debug('process_cutlist visitor (modify edl)')
		return cuts

	def version_name(self, app, seq, shot, movie):
		name = '%s-%s-v%03d' % (shot['code'], app.args['edit_name'], app.args['version_number'])
		self._log.nag2('Version name: '+name)
		return name

	def get_shotname_from_cut(self, app, cut, seq, number):
		name = '{seq.code}_s{number:03d}.0'.format(**locals())
		self._log.nag2('Shot name: '+name)
		return name

	def set_attr(self, app, entity, key, value, changes, dry_run,
                 this_is_a_preview_for_fucks_sake=False):
		"""Set a column value on a shot over version entity"""
		assert isinstance(key, basestring)
		assert isinstance(value, (int, long, basestring, bool, dict, dt.datetime, dt.date,
		                          m.Project, m.Sequence, m.Shot))
		assert isinstance(changes, dict)
		return support._update_attr(entity, key, value, dry_run, changes,
                                    this_is_a_preview_for_fucks_sake=this_is_a_preview_for_fucks_sake)

	def set_shotdata(self, app, cut, shot, dry_run=False):
		"""Set code, project and sequence on shot"""
		changes = {}
		importer = app.importer
		# for example:
		# support._update_attr(shot, 'code',   app.importer.project+'-'+cut.CODE,
		#                      dry_run, changes)
		return changes

	def after_update_shotdata(self, app, cut, shot):
		self


def _add_to_session(record):
	# Make this easier to locate/set breakpoint
	record.add_to_session()

def _commit():
	# Make this easier to locate/set breakpoint
	session = m.Project.session
	LOG.debug('%i dirty records' % len(session.dirty))
	LOG.debug('%i new records' % len(session.new))
	m.Project.commit()