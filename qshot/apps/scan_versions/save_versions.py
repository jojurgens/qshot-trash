from __future__ import division

import qshot
from qshot import Path
from qshot.sql.model import Version
import qshot.thumbnail
from .helpers import CODE, _timing, _make_path_relative_HACK, get_version_names_2023
##from qshot.lib.qdebug import typecheck
from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info

if qshot.TYPE_CHECKING:
	from qshot._typing import *
	from .filesystem_version import FileSystemVersion

@_timing
def save_versions(
        projectdir, # type: str
        filesystem_versions, # type: list[FileSystemVersion]
        db_versions = None, # type: list[Version]
        code = None, # type: str | None
        name = None, # type: str | None
        layer = None, # type: str | None
        step = None, # type: str | None
        project = None, # type: Project
        sequence = None, # type: Sequence
        shot = None, # type: Shot
        take = None, # type: Take | None
        master = False,
        rotate = 0,
        commit = True
    ):
	if isinstance(db_versions, dict):
		qshot.RAISE_HELL('So this is going on too, heh')
	LOG.debug('Saving versions...')
	if not isinstance(db_versions, dict):
		db_version_dict = {}
		for v in db_versions:
			if not v.path_base:
				LOG.debug('path_base not set on %s' % v)
			else:
				# 2022: key used to be all of path_base, but changing this to only
				# match on parent folder, since registered filename may have changed
				parentdir = Path(v.path_base).parent.lower()
				parentdir2 =_make_path_relative_HACK(parentdir)
				db_version_dict.setdefault(parentdir2, [])
				db_version_dict[parentdir2].append(v)
	else:
		db_version_dict = db_versions
	del(db_versions)

	db_versions_new = []
	db_versions_updated = []

	for v in filesystem_versions: # for v in filesystem_versions: print(Path(v.files[0]).name, v.render_passes)
		LOG.debug('Handling %s' % v)
		db_version = save_version(
			filesystem_version = v,
		    data = {
		        'project': project,
		        'sequence': sequence,
		        'shot': shot,
		        'take': take,
		        'code': code,
		        'name': name,
				'layer': layer,
				'rotate': rotate,
				'step': step
		        },
		    db_version_dict = db_version_dict
		)
		if not db_version:
			continue
		if db_version.__NEW__:
			db_versions_new.append(db_version)
		else:
			db_versions_updated.append(db_version)

		if commit:
			# 2024: Commit right away, so that if the process dies, at least the
			# versions we've found so far have been registered.
			# Maybe recycle sessions if this is a huge scan where we may get disconnected
			Version.session.commit()

##	LOG.info('save_versions_4 %s %s %s' % (step, take, commit))
	versions = db_versions_new + db_versions_updated

	if not versions:
		return [], []

	#if db_versions_new:
	#	set_master(versions, step, take)

	versions_wo_dimensions = [v for v in versions if not v.width]
	from qshot.entities.version.mediainfo import set_version_info
	for v in versions_wo_dimensions:
		set_version_info(v)

	if commit:
		Version.session.commit()
##		LOG.info('\n'.join(['[SCAN_VERSIONS] Created %s' % v for v in db_versions_new]))

	return db_versions_new, db_versions_updated


_NEW_VERSIONS = [] # [v.code for v in _NEW_VERSIONS]
def save_version(
        filesystem_version, # type: FileSystemVersion
        data,  # type: dict
        db_version_dict # type: dict
    ):
	"""
	Save the given filesystem version to the database. Returns the saved
	or updated database version.

	Depending on whether the database version for the parent directory
	already exists or not, this either creates a new database version or
	updates the existing one. The updates may include changes to the version
	code, frame numbers, and other attributes. Matching is done on the relative path
	to the version's parent folder.
	"""
	fv = v = filesystem_version
	if 'q002.0_s009.0-render-main-v003' in v.path_full:
		v
	args = data
	sequence, shot, step = args['sequence'], args['shot'], args['step']

	"""
	db_version_dict` is a dict (duh) of all versions registered on
	current shot. The dict is keyed by lowercase relative version folder
	path. Get the same on current Get the same on current FileSystemVersion's
	parentdir, so that we can try to maytch it agaisnt existing db versions.
	"""
	parentdir = Path(fv.path_base).parent.lower()
	parentdir2 = _make_path_relative_HACK(parentdir) #2022-08 fix

	# Look for corresponding database version
	db_version = db_version_dict.get(parentdir2)

	# Check if there are duplicate versions for the same parent directory
	from qshot.apps.scan_versions import SCAN_ERRORS
	if db_version and len(db_version)>1:
		LOG.critical('Duplicate version: %s' % fv.path_full)
		qshot.report_message('Duplicate version: %s' % fv.path_full, level='error')
		msg = (
			'Found duplicate versions: %s - delete all but one in Qshot, then try again'
			% ', '.join([v.code for v in db_version])
		)
		SCAN_ERRORS.append((msg, qshot._entity_hash(db_version)))
		return

	if 1:
		BEFORE = {}
		# List to store updates to the version

		# FixMe: This is a mess - some things are put into the UPDATES list, some into the version_args dict
		UPDATES = [] # type: list[ tuple[ str, Any ]]
		version_args = {}

		if db_version is None:
			# no db version matching current FileSystemVersion found, so creating a new one...
			LOG.debug('Creating new version...')
			# Create a new database version
			fv.metadata.update({
				'projectname': args['project'].code,
				'shotname': args['shot'].code
			})
			db_version = create_new_version(
				args['project'], args['sequence'],
			    args['shot'], args['take'],
				fv, args['code'], args['name'],
			    args['layer'], step
			)

			# Add the version to the list of new versions
			db_version.__NEW__ = True
			_NEW_VERSIONS.append(db_version.code)
		else:
			db_version = db_version[0]

			# The database version exists, save its state in BEFORE
			BEFORE = db_version.DATA.copy()

			code = name = layer = ''
			if (args['project'].path_template or 0) > 2020:
				code, name, layer = get_version_names_2023(fv.path_full)
			elif step == "crowdsim" and "_v" not in db_version.code:
				# 2023 hack: Check if the step is 'crowdsim' and the version code doesn't
				# contain '_v'. If so, update the version code, name, and layer
				code, name, layer = CODE(
					args['project'].code, step, shot.code, fv.path_base
				)
			if code:
				version_args.update({
				    'code': code,
					'name': name,
					'layer': layer
				})

			db_version.__NEW__ = False

		# Prepare arguments to update the version
		version_args.update(dict(
		    source_out   = fv.end,
		    _errors      = ','.join(fv.errors),
		    length       = fv.length,
		    missing_frameranges = v.missing_frameranges,
		    path_base    = fv.path_base,
		    source_in    = fv.start,
		    size         = fv.size,
		    rotate       = args['rotate']
		))

		def set_filetypes(fv, db_version, UPDATES):
			# Starting to move stuff into separate functions
			if isinstance(fv.filetypes, (list, tuple)):
				filetypes = ','.join(fv.filetypes)
			else:
				filetypes =  fv.filetypes

			# Add 'mov' to the filetypes where applicable. Probably deprecating this
			if db_version.path_movie and 'mov' not in filetypes:
				if filetypes:
					filetypes += ',mov'
				else:
					filetypes = 'mov'
			if filetypes !=	db_version._filetypes:
				LOG.debug(
				    "   Change _filetypes: '%s' -> '%s'"
				    % (db_version._filetypes or '', filetypes or '')
				)
				UPDATES['_filetypes'] = filetypes
		set_filetypes(fv, db_version, version_args)

		if not sequence and shot:
			# If the database version's sequence ID is different from the shot's sequence ID,
			# update the sequence ID
			if db_version.sequence_id != shot.sequence_id:
				version_args['sequence_id'] = shot.sequence_id
				UPDATES.append(['sequence_id', shot.sequence_id])

		# If 'sequence' is present in version_args but 'sequence_id' is also present and
		# the sequence is not provided, delete 'sequence' from version_args (old bugfix)
		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			del (version_args['sequence'])


		def set_dates(v, db_version, UPDATES):
			# Update the newest and oldest dates of the version if they differ from the current values
			if v.dates['newest']: # str(v.dates['newest']).split('.')[0], str(db_version.newest)
				if not db_version.newest or (
					v.dates['newest'].strftime('%Y-%m-%d %H.%M.%S')
					!= db_version.newest.strftime('%Y-%m-%d %H.%M.%S')
				):
					LOG.debug(
						"   Change newest: '%s' -> '%s'"
					    % (db_version.newest or '', v.dates['newest'])
					)
					UPDATES.append(('newest', v.dates['newest']))

			if v.dates['oldest']: # str(v.dates['oldest']).split('.')[0], str(db_version.oldest)
				if not db_version.oldest or (
					v.dates['oldest'].strftime('%Y-%m-%d %H.%M.%S')
					!= db_version.oldest.strftime('%Y-%m-%d %H.%M.%S')
				):
					LOG.debug(
						"   Change oldest: '%s' -> '%s'"
					    % (db_version.newest or '', v.dates['oldest'])
					)
					UPDATES.append(('oldest', v.dates['oldest']))
		set_dates(fv, db_version, UPDATES)

		# v.render_passes = {'foo':[], 'barf':[]}
		def set_passes(v, db_version, UPDATES):
			# If the file system version has render passes, join them into a string
			# and check if it differs from the database version's render passes
			if v.render_passes:
				passes_str = ','.join(sorted(v.render_passes.keys()))
			else:
				passes_str = ''
			if db_version._render_passes != passes_str:
				# todo: Something has changed with sm render passes_str (X1, X2)
				if not (str(db_version._render_passes).startswith('X')\
				        and passes_str in ('', None)):
					if db_version._render_passes not in (None,'') \
					   or passes_str not in ('',None):
						UPDATES.append(('render_passes', passes_str))
						LOG.debug(
							"   Change passes_str: '%s' -> '%s'"
						    % (db_version._render_passes or '', passes_str)
						)
						#db_version._render_passes = passes_str
		set_passes(v, db_version, UPDATES)

		# Da fok was this good for?
		"""
		if db_version._filetypes in ('exr', 'jpg') and fv.filetypes==[u'exr', u'jpg']:
			# 2022 shithack
			db_version.REFRESH_FUCKING_THUMBNAIL = True
		"""
		# Update the database version with the values from version_args
		for key, value in version_args.items():
			if key in ('_errors',):# '_filetypes'):
				if isinstance(value, (list, tuple)):
					raise TypeError(key)

				# Check if the current database version value for the key is different from the value
				# and if both values are not empty (not None or empty strings)
				if (db_version[key] != value
				    and not (not db_version[key] and not value)):
					# Set new value on db version
					db_version[key] = value
					UPDATES.append((key, value))
			else:
				value_db = db_version[key]
				if value_db != value:
					# Set new value on db version
					db_version[key] = value
					# If the key is not 'master' and the value is not empty (not None or empty string)
					# or the current value in the database version is not empty, add the update to UPDATES
					if value not in (None,'') or value_db not in (None,''):
						LOG.debug(
							"   Change %s: '%s' -> '%s'"
						    % (key, value_db or '', value)
						)
						UPDATES.append((key, value))

		# Log the key-value pairs that were updated
		#if UPDATES and db_version.id:
		#	keys_values = ['%s=%s' % (key,value) for (key,value) in sorted(UPDATES)]
		#	if not db_version.__NEW__:
		#		LOG._important('UPDATED %s' % db_version)
		#	LOG.info('    %s' % ', '.join(keys_values))
		if UPDATES:
			LOG.info('Applying %i changes on %s' % (len(UPDATES), db_version))
			for key, value in UPDATES:
				db_version[key] = value
		else:
			LOG.info('No changes on %s' % db_version)

		# Compare the state of the database version before the update to the state after the update
		AFTER = {}
		for k, v in BEFORE.items():
			if v != db_version[k]:
				LOG.debug('Set %s=%s' % (k, v))
				AFTER[k] = (v, db_version[k])

		# If there are changes after the update, print the details of the changes
		if AFTER:
			print('UPDATED VERSION:\n %s' % db_version)
			import pprint
			print(pprint.pformat(AFTER))

			# Add scan metadata for the database version after the update
			_add_scan_metadata(db_version, AFTER)
	return db_version

def _add_scan_metadata(db_version, data):
	from qshot.lib.qpath.pathstr import size_pretty
	if 'size' in data:
		data['size'] = (
		    size_pretty('', data['size'][0]) if data['size'][0] else None,
		    size_pretty('', data['size'][1]) if data['size'][1] else None)
	if 'path_base' in data:
		data['filenames'] = (
		    Path(data['path_base'][0]).name if data['path_base'][0] else None,
		    Path(data['path_base'][1]).name if data['path_base'][1] else None)
		# some new bug, boohoo
		data['filenames'] = sorted(set(data['filenames']))
		data.pop('path_base')
	if db_version._metadata: # version._metadata
		metadata = db_version._version_get_metadata()
		metadata['scan'] = data
	else:
		metadata = {'scan': data}
	db_version._version_set_metadata(metadata)
	return metadata

# the auto setting of master is COMPLEYTELY broken. Disabled 2024-08
"""
def set_master DEPRECATED FUCK OFF (versions, step, take=None, commit=False):
	# This is COMPLETELY broken,
	shot_ids = [v.shot_id for v in versions]
	shot_ids = [v.shot_id for v in versions if v.shot_id is not None]
	if len(set(shot_ids)) > 1:
		raise qshot.exc.ArgumentError('Versions belong to more than one shot')

	versions = sorted(versions, key=lambda x: x.code)
	versions.reverse()

	if step == 'render':
		##exclude = ('purge','purged','omt','missing')
		# todo, master per layer
		found_master = False
		current_master = None
		main_versions = [v for v in versions if v.layer == 'main']
		extra_layers = [v for v in versions if v.layer != 'main']

		if any([v.master is True for v in extra_layers]):
			for v in extra_layers:
				LOG.info('set_master: Version is master, but is not master layer: %s' % v)
				v.master = False
		if all([v.status in ('purge','purged','omt','missing') for v in main_versions])\
		   and not any([v.master for v in main_versions]):
			if main_versions:
				LOG.info('set_master: All master layer versions are purge/omit; use last one: %s' % v)
				# silly man, maybe there ISNT any main folder - knutsen q087.0_s029.0
				main_versions[0].master = True
				if commit:
					Version.commit()
			else:
				LOG.info('set_master: Found no master versions on shot %s' % versions[0].shot_id)

			return

		for v in main_versions:
			if v.layer == 'main':
				if v.status in ('purge','purged','omt','missing'):
					if v.master:
						LOG.info(
							'set_master: Unset master on version with status %s: %s)'
							% (v.status, v)
						)
				else:
					if found_master:
						if v.master is True:
							LOG.info(
								'set_master: Unset old master on %s; new master is %s'
								% (v, current_master)
							)
							v.master = False
					else:
						# first decent version
						# todo: check length
						if v.master in (False, None):
							LOG.info('set_master: Set MASTER: %s' % v)
							v.master = True
						found_master = True
						current_master = v
	else:
		if versions[0].project.technique.lower() == 'stop motion' and take:
			# Always set master version to the main take.
			try:
				versions[0].master = take.main
			except:
				LOG.info('set_master: Failed to set version.master to Take.main (%s)' % take.main)
		##elif v.step=='sim':
		##	versions[0].master = None
		else:
			if not versions[0].master:
				versions[0].master = True # hnggggh, takes
	if commit:
		Version.commit()
"""


def create_new_version(
	    project, # type: Project
	    sequence, # type: Sequence
	    shot, # type: Shot
	    take, # type: Take | None
	    filesystem_version, # type: FileSystemVersion
	    code,  # type: str
	    name,  # type: str
	    layer,  # type: str
	    step  # type: str
	):
	# type: (...) -> Version

	if (name, code, layer) == (None, None, None):
		if (project.path_template or 0) > 2020:
			code, name, layer = get_version_names_2023(filesystem_version.path_full)
		else:
			name, code, layer = CODE(
				project.code, step, shot.code,
				filesystem_version.path_base,
			)
	db_version_args = dict(
	    code = code,
	    name = name,
	    layer = layer,
	    step = step,
	    project = project,
	    sequence = sequence,
	    shot = shot,
	    take = take,
		master = True
	)
	db_version = Version(**db_version_args)

	LOG.info(
		"CREATE VERSION: code='{code}', layer='{layer}', step='{step}',"
		" project='{project.code}', shot='{shot.code}', take={take}"
	    .format(**db_version_args)
	)

	Version.session.add(db_version)
	return db_version
