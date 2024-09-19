from __future__ import division
from qshot.qsix import long, basestring
import datetime as dt
import qshot
from qshot import Path
from qshot.sql.model import Version
import qshot.thumbnail
from .helpers import CODE, _timing, _make_path_relative_HACK, get_version_names_2023
from qshot import loggers

METADATA_FUCKED = True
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
	"""
    Create or update multiple versions in the database.

    Processes a list of filesystem versions and either creates new database versions
    or updates existing ones.
    Args:
        projectdir (*str*): The project directory.
        filesystem_versions (*list[FileSystemVersion]*): List of filesystem versions.
        db_versions (*list[Version], optional*): List of database versions.
        code (*str, optional*): Optional version code.
        name (*str, optional*): Optional version name.
        layer (*str, optional*): Layer name for the version.
        step (*str, optional*): Pipeline step (*e.g., 'render'*).
        project (*Project, optional*): The project object.
        sequence (*Sequence, optional*): The sequence object.
        shot (*Shot, optional*): The shot object.
        take (*Take, optional*): The take object.
        master (*bool, optional*): Whether this is the master version. Default is False.
        rotate (*int, optional*): Rotation angle. Default is 0.
        commit (*bool, optional*): Whether to commit changes to the database. Default is True.
    ::

        save_versions(
            projectdir = 'N:/kardemommeby/feature',
            step = 'render',
            filesystem_versions = [
                FileSystemVersion("output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.%s"),
                FileSystemVersion("output/render/q027.0/shots/q027.0_s001.0/char-v002/q027.0_s001.0-char-v002.%05d.%s")
            ]
            db_versions = [
                Version('kardemommeby/q027.0_s001.0-animatic00-v001', id=148111),
                Version('kardemommeby/q027.0_s001.0_comp_v002', id=214924)
            ]
            project = Project(code='kardemommeby', id=1008, name='Kardemommeby')
            sequence = Sequence('kardemommeby/q027.0', id=3645)
            shot = Shot('kardemommeby/q027.0_s001.0', id=45182)
        )
	"""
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

	for v in filesystem_versions: ## for v in filesystem_versions: print(Path(v.files[0]).name, v.render_passes)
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
			# Commit right away, so that if the process dies, at least the
			# versions we've found so far have been registered.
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


_NEW_VERSIONS = []  # Global list to keep track of new versions
def save_version(
        filesystem_version, # type: FileSystemVersion
        data,  # type: dict
        db_version_dict # type: dict
    ):
	"""
    Create or update a ``qshot.sql.model.Version`` based on the given ``FileSystemVersion``.

    If the version has already been registered, multiple values may be updated - including
    changes to the version code, frame numbers, and other attributes. ::

        save_version(
            filesystem_version = FileSystemVersion("output/render/q055.0/q055.0_s016.0/FG/v001/q055.0_s016.0-render-FG-v001.%05d.%s")
            data = {
                'project': Project(code='sabeltann2', id=1476, name='Sabeltann 2'),
                'sequence': Sequence('sabeltann2/q055.0', id=5109),
                'shot': Shot('sabeltann2/q055.0_s016.0', id=59866),
                'step': 'render', 'code': None, 'name': None, 'layer': None, 'rotate': 0, 'take': None
            }
            db_version_dict = {
                'output/render/q055.0/q055.0_s016.0/FG/v001': [Version('sabeltann2/q055.0_s016.0-render-FG-v001', id=322154)]
                # ... other versions
            }
        )
	"""
	fv = v = filesystem_version
	args = data
	sequence, shot, step = args['sequence'], args['shot'], args['step']

	"""Get FileVersion's parentdir, convert to lowercase, and make relative
	by strippoing projectdir. We will find matching FileSystemVersion and Version
	pairs by matching on parent folder. Registered filename may
	have changed, so won\t sim0ply match on that
	"""
	parentdir = Path(fv.path_base).parent.lower()
	parentdir2 = _make_path_relative_HACK(parentdir) #2022-08 fix

	# Look for a matching database version
	db_version = db_version_dict.get(parentdir2)

	# Check if there are duplicate versions for the same parent directory
	from qshot.apps.scan_versions import SCAN_ERRORS
	if db_version and len(db_version)>1:
		# Handle duplicate versions
		LOG.critical('Duplicate version: %s' % fv.path_full)
		qshot.report_message('Duplicate version: %s' % fv.path_full, level='error')
		msg = (
			'Found duplicate versions: %s - delete all but one in Qshot, then try again'
			% ', '.join([v.code for v in db_version])
		)
		SCAN_ERRORS.append((msg, qshot._entity_hash(db_version)))
		return

	if 1:
		BEFORE = {}  # Dictionary to store the state before updates
		UPDATES = []  # List to store updates to the version
		version_args = {}  # Arguments to update the version

		if db_version is None:
			# No existing version found; create a new one
			LOG.debug('Creating new version...')
			# Create a new database version
			fv.metadata.update({
				'projectname': args['project'].code,
				'shotname': args['shot'].code
			})
			db_version = create_new_version(
				args['project'], args['sequence'], args['shot'], args['take'],
				fv, args['code'], args['name'], args['layer'], step
			)

			# Mark as new (internal use only) and add the version to the list of new versions
			db_version.__NEW__ = True
			_NEW_VERSIONS.append(db_version.code)
		else:
			db_version = db_version[0]

			# The database version exists, save its state in BEFORE
			BEFORE = db_version.DATA.copy()
			ballz = {}
			for key, val in BEFORE.copy().items():
				# eh, this is sqlalchemy now? 2024
				if val is not None and not isinstance(
					val, (basestring, int, long, bool, float, dt.date, dt.datetime)
				):
					ballz[key] = BEFORE.pop(key)
			##in ('DATA', 'ID', '_sa_instance_state', 'shot'):
			#	BEFORE.pop(k, None)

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

		# Prepare arguments to update the version - for example...
		"""{
		    '_errors': '',
		    'length': 85,
		    'missing_frameranges': '',
		    'path_base': 'output/render/q055.0/q055.0_s016.0/FG/v001/q055.0_s016.0-render-FG-v001.%05d.%s',
		    'rotate': 0,  'size': 13267368710,
		    'source_in': 16001, 'source_out': 16085
		}"""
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

		# ..............................................................................
		def set_filetypes(fv, db_version):
			# type: (FileSystemVersion, Version) -> tuple[ str, str ] | None
			# Update filetypes based on filesystem version
			if isinstance(fv.filetypes, (list, tuple)):
				filetypes = ','.join(fv.filetypes)
			else:
				filetypes =  fv.filetypes

			# Add 'mov' to the filetypes where applicable. Probably deprecating this
			if db_version.path_movie and 'mov' not in filetypes:
				filetypes = filetypes + ',mov' if filetypes else 'mov'
			if filetypes !=	db_version._filetypes:
				LOG.debug(
				    "   Change _filetypes: '%s' -> '%s'"
				    % (db_version._filetypes or '', filetypes or '')
				)
				UPDATES['_filetypes'] = filetypes
		set_filetypes(fv, db_version)

		if not sequence and shot:
			# Ensure sequence id matches the shot's sequence
			if db_version.sequence_id != shot.sequence_id:
				version_args['sequence_id'] = shot.sequence_id
				UPDATES.append(['sequence_id', shot.sequence_id])

		if 'sequence' in version_args and 'sequence_id' in version_args and not sequence:
			del (version_args['sequence'])

		def set_dates(v, db_version, UPDATES):
			# Update the newest and oldest dates of the version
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

			if v.dates['oldest']:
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

		## Log the key-value pairs that were updated
		##if UPDATES and db_version.id:
		##	keys_values = ['%s=%s' % (key,value) for (key,value) in sorted(UPDATES)]
		##	if not db_version.__NEW__:
		##		LOG._important('UPDATED %s' % db_version)
		##	LOG.info('    %s' % ', '.join(keys_values))
		if UPDATES:
			# UPDATES example:
			"""[
				  ('newest', datetime.datetime(2024, 10, 10, 5, 4, 16, 3)),
			      ('oldest', datetime.datetime(2024, 10, 9, 21, 17, 13, 2)),
			      ('render_passes', 'AMB,BNC,FILL,KEY,N,P,RIM,TOP,albedo,crypto_asset,crypto_material,crypto_object,diffuse,specular,sss,transmission'),
			      ('source_out', 16085),
			      ('length', 85),
			      ('path_base', 'output/render/q055.0/q055.0_s016.0/FG/v001/q055.0_s016.0-render-FG-v001.%05d.%s'),
			      ('source_in', 16001),
			      ('size', 13267368710),
			      ('rotate', 0),
			      ('_filetypes', 'exr,jpg')
			 ]"""

			LOG.info('Applying %i changes on %s' % (len(UPDATES), db_version))
			for key, value in UPDATES:
# ############# Set value on Version!!!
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
			if not METADATA_FUCKED:
				# Add scan metadata for the database version after the update
				_add_scan_metadata(db_version, BEFORE)
	return db_version

def _add_scan_metadata(db_version, data):
	"""Something's gone wrong here!"""
	if METADATA_FUCKED:
		return {}
	else:
		from qshot.lib.qpath.pathstr import size_pretty
		if 'size' in data:
			if isinstance(data['size'], (int, long)):
				# Seems something changed elsewhere, so size is suddenly int, not tuple
				data['size'] = size_pretty('', data['size'])
			else:
				try:
					data['size'] = (
						size_pretty('', data['size'][0]) if data['size'][0] else None,
						size_pretty('', data['size'][1]) if data['size'][1] else None
					)
				except:
					pass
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
	"""
    Create a new database version based on the filesystem version.

    Args:
        project (*Project*): The project object.
        sequence (*Sequence*): The sequence object.
        shot (*Shot*): The shot object.
        take (*Take*, optional): The take object.
        filesystem_version (*FileSystemVersion*): The filesystem version.
        code (*str*): The version code.
        name (*str*): The version name.
        layer (*str*): The layer name.
        step (*str*): The pipeline step (*e.g., 'render'*).
    ::

        create_new_version(
            project = Project(code='sabeltann2', id=1476, name='Sabeltann 2'),
            sequence = Sequence('sabeltann2/q055.0', id=5109),
            shot = Shot('sabeltann2/q055.0_s016.0', id=59866),
            filesystem_version = FileSystemVersion("output/render/q055.0/q055.0_s016.0/FG/v001/q055.0_s016.0-render-FG-v001.%05d.%s"),
            code = 'q055.0_s016.0-render-FG-v001',
            name = 'q055.0_s016.0-render-FG',
            layer = 'FG',
            step = 'render'
        )
	 """

	if (code, name, layer) == (None, None, None):
		if (project.path_template or 0) > 2020:
			# For example:
			"""
			>>> get_version_names_2023(filesystem_version.path_full)
			('q055.0_s016.0-render-FG-v001', 'q055.0_s016.0-render-FG', 'FG')
			"""
			code, name, layer = get_version_names_2023(filesystem_version.path_full)
		else:
			name, code, layer = CODE(
				project.code, step, shot.code,
				filesystem_version.path_base,
			)
	# For example:
	"""{'code': 'q055.0_s016.0-render-FG-v001',
	'layer': 'FG',
	'master': True,
	'name': 'q055.0_s016.0-render-FG',
	'project': Project(code='sabeltann2', id=1476, name='Sabeltann 2'),
	'sequence': Sequence('sabeltann2/q055.0', id=5109),
	'shot': Shot('sabeltann2/q055.0_s016.0', id=59866),
	'step': 'render',
	'take': None}"""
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
