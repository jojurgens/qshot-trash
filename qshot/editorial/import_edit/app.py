# -*- coding: utf-8-*-
__all__ = ['Importer', 'ImportEdlApp', 'KnertenImportApp', 'SabeltannImportApp']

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
from support import _log, _update_attr, _extract_shotdata


USE_MOVIE = True
OVERWRITE_MOV = True
#DRY_RUN = True
PRINT_CREATE_VERSION = False
PRINT_CREATE_SHOT = False
PRINT_CHANGE_SHOT_VALUES = False
PRINT_PATHS = False
PATH_VERSION = 2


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

	def _set_shotnames(self, cuts):
		"""Auto rename shots in cut list according to Qvisten standard - {seqname}_s001.0 etc"""
		# TODO: Check if names are correct already
		#seqname = seqname or self._seqname
		names = []
		for i, cut in enumerate(cuts):
			name = self.visitors.get_shotname_from_cut(self.app, self, cut, self.sequence, i+1)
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
				_log('Remove shot ' + s.code)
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
		_log('Created all thumbnails in %s sec' % round(time.time() - tm_total, 1))


#assert f2t(900130, 25) == '10:00:05:05'
EDL_START = 900130
#movie_start = t2f('09:59:55:00', 25)
MOVIE_START = 899874
VERSION_OFFSET = (EDL_START - MOVIE_START) + 2

def create_version(app, project, sequence, shot, cut, paths, dry_run, changes):
	# todo: Check if version exists
	movie = Path(paths['movie'])
	version_code = visitors.version_name(app, app.importer, sequence, shot, movie) # oh god, what a mess
	#version_code.replace('_v001','') # why remove v001?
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
		_log('Create version ' + version_code, spaces=2)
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
		                _metadata = str({#'import_edit_version': IMPORT_ANIMATIC_VERSION,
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
	             visitors = None):
		#super(ImportEdlApp, self).__init__(project=project)
		self.args = locals().copy()
		del(self.args['self'], self.args['path_movie'], self.args['path_edl'])
		self.project = {'code': project}
		self.sequence = sequence
		if visitors is None:
			self.visitors = Visitors()
		else:
			self.visitors = visitors
		self.args['path_overrides'] = {'movie': path_movie,
				                       'edl': path_edl,
				                       'wav': path_audio}

		self.paths = self.get_editpaths()
		self.cuts = self.read_edl(fps, enforce_start_on_zero)
		self.importer = None

		from preview import Html # avoid circular import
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
		from activity import SaveActivities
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
		paths = EditPaths(self.project, self.sequence,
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
		from preview import ChangeList # avoid circular import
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
		import export_audio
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
		from preview import _ChangePreview # avoid circular import
		imp = self.importer or self.get_importer()
		project, sequence, shots = imp._get_database_records(auto_create=False, print_=False)
		self._changepreview = _ChangePreview(self, imp, project, sequence, shots)
		return self._changepreview


class Visitors(object):
	"""https://en.wikipedia.org/wiki/Visitor_pattern"""
	def version_name(self, app, importer, seq, shot, movie):
		name = '%s-%s-v%03d' % (shot['code'], app.args['edit_name'], app.args['version_number'])
		LOG.nag('Version name: '+name)
		return name

	def get_shotname_from_cut(self, app, importer, cut, seq, number):
		name = '{seq.code}_s{number:03d}.0'.format(**locals())
		LOG.nag('Shot name: '+name)
		return name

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


class SabeltannImportApp(ImportEdlApp):
	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		imp = self.importer
		# Fix for silly naming in EDL - '* FROM CLIP NAME: q001.0.png'
		shotnum = cut.lines[1].split(' ')[-1][1:-4]
		name = '%s_s%s' % (seqname, shotnum)
		return name

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		return shot['code'] + '_animatic2_v001'


if __name__=='__main__':
	SEQNAME = 'q000.3'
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
		'path_movie':      r'N:\sabeltann\editorial\main_edit\reels\2018-03-23_sabeltann_animatic2_Scene_Numbers.mov', # eg SEQNAME+'_animatic1_v001.mov',
		'path_edl':        r'N:\sabeltann\editorial\qshot_import\q000.0_v001\q000.0.edl',
		##'cut_range':       [0,20]
	}
	logpath = Path(ARGS['import_dir'], 'logs/log.txt').append_date(now=True)
	logpath.parent.mkdir()
	#sys.stdout = Stdout(logpath)
	print __file__

	#---------------------------------------------------------------------------
	app = SabeltannImportApp(**ARGS)
	#app.cuts
	#app.preview()
	DRY_RUN = True
	app.import_sequence(dry_run=DRY_RUN, create_thumbnails=DRY_RUN)
	app.save_activity()
	app.changelist()
	app.preview()
##	app.show_shots()
##	app.export_audio(execute=not DRY_RUN, overwrite=True)
##	#app.create_thumbnails(overwrite=True)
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
