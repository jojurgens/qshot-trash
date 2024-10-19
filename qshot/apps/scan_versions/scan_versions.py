"""
Main module for scanning sequences and shots within a project for new
or updated versions. It interacts with the qshot API to resolve projects
and shots, detects filesystem changes, updates the database with new
versions, manages thumbnail creation, and updates version and task
statuses based on specified parameters.

Functions:
- scan_sequence: Scans a sequence for new versions of a specified step.
- scan_shot: Scans a single shot for new or updated versions.
- _extract_data_from_manifest: Extracts and updates metadata from a manifest file.
- _set_statuses: Updates version and task statuses.
- I_HATE_THUMBNAILS: Manages thumbnail creation and refreshing.
- create_refresh_thumbnails: Creates or refreshes thumbnails for versions.
"""


from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring

SAVED_NEW = []
import os, sys, time
import datetime

import qshot
from qshot import Path
from qshot.sql.model import Version
import qshot.api._base as api
import qshot.sql.model as m
import qshot.thumbnail

from .find_versions_on_disk import get_render_rootdir, find_filesystem_versions, get_subdirs
from .save_versions import save_versions

from qshot import loggers
LOG = loggers.getLogger(__name__)
LOG._important = LOG.info # temp hack
LOG._notice = LOG.info


if qshot.TYPE_CHECKING:
	from qshot._typing import *

# deprecate? __main__.py should do this
def scan_sequence(projectname, step='', seqname='', shotnames=None, callback=None):
	# type: (str, str, str, list[str], callable) -> list
	"""Scans a sequence for new versions of the given step (anim, render, comp) etc
	**DEPRECATED**"""

	# find given project in db
	project = api.resolve('Project', projectname)

	if shotnames and isinstance(shotnames, basestring):
		shotnames = [shotnames]
	if shotnames == ['']:
		shotnames = []

	# find ALL versions belonging to project. TODO: Restrict to given shots
	db_versions = m.Version.query().filter(
		m.Version.project == project, m.Version.step == step
	)

	if shotnames:
		shot_ids = (
			m.Shot.query(m.Shot.id)
			.filter(
				m.Shot.project == project,
				m.Shot.code.in_(shotnames)
			)
		)
		shot_ids = [s[0] for s in shot_ids]
		db_versions.filter(m.Version.shot_id.in_(shot_ids))

	db_versions = dict((v.path_base, v) for v in db_versions.all())

	# find ALL seqs belonging to project. TODO: Restrict to given shots
	seqs = (
		m.Sequence.query(joinedload=['shots'])
		.filter(m.Sequence.project == project)
	)
	if seqname:
		seqs = seqs.filter(m.Sequence.code==seqname)
	# todo: limit seq query if shotnames

	seqs = seqs.order_by(m.Sequence.code).all()

	found_versions = [] # only used for return
	for seq in seqs:
		# run scan_sequence on each seq
		updated_and_new_versions = scan_sequence(
			project, step, seq, db_versions, shotnames, callback=None
		)
		if updated_and_new_versions:
			found_versions.extend(updated_and_new_versions)

	return found_versions

def _failwhale(msg, instafail):
	# type: (str, bool) -> str
	# Tried to report all render errors to RollBar for a while, but we had such a
	# humongous amount of errors on some movie jobs that we got almost 100 000 messages
	# in a less than day. Will need to do some kind of filtering of reports here...
	##if instafail:
	##	try:
	##		raise RuntimeError(msg)
	##	except:
	##		qshot.report_exception(force=True)
	##	raise RuntimeError(msg)
	return msg

def scan_shot(
		project,  # type: ResolvableProject
		shot,  # type: list[ResolvableEntity]
		step,  # type: str
		callback=None,  # type: callable
		metadata=None,  # type: dict or None
		dirname_match='',  # type: str
		render_rootdir='',  # type: str
		render_dirs=None,  # type: list[str]
		set_version_status='',  # type: str
		set_task_status='',  # type: str
		manifest='',  # type: str
		create_thumbnails=None,  # type: bool or None
		refresh_thumbnail=None,  # type: bool or None
		skip_thumbnails=False,  # type: bool
		thumbnails_only=False,  # type: bool
		instafail=False  # type: bool
	):  # type: (...) -> list
	"""
    Search for new versions of a given step (anim, render, comp, etc) on a single shot.
    ::

        scan_shot(
            project = 1008, # Resolvable project (dict/entity, code or id)
            shot = 45182, # Resolvable shot (dict/entity or id)
            step = 'anim', # pipeline step
            callback = lambda versions: foo(versions), # callable that takes list of versions
            metadata = {'someRandomInfo': 1},  # Will be saved to Version._metadata in Qshot
            set_version_status = 'view',  # What status to set on nEW versions
            set_task_status = 'rev',  # What status to set on related render tasks
            create_thumbnails = True,  # Create thumbnails for *new* versions.
            refresh_thumbnail = False,  # Refresh thumbnails for the existing versions.
            skip_thumbnails = False,  # Don't create OR refresh thumbnails
            thumbnails_only=False,  # Don't save versions or set status- only do thumbnails
            instafail=False  # type: bool

            # String with wildcards to match renderdir against.
            # If provided, only render folders that match will be included in scan
            dirname_match='*-FG',

            # The render rootfolder - usually dexided based on path tenmplate
            # defaults, but can be overridden here
            render_rootdir='K:/render',

            # Specific render dirs to scan.
            # Default is scanning all folders under render_rootdir
            render_dirs = ['K:/render/render1', 'K:/render/render2'],

            # Path to Deadline metadata file containing tons of job info
            manifest = 'K:/render/render1/manifest.txt',
            ):  # type: (...) -> list

    Args:
        project (mixed):
           The project to scan. Can be specified by either its id, code - or a qshot
           project entity or record.
        shot (mixed):
           The shot to scan. Can be specified by either its id, a code - or qshot
            shot entities or records.
        step (str):
            The name of the step to scan, e.g. "anim", "render", or "comp".
        callback (function, optional):
            A function to call after the scan completes.
        metadata (dict, optional):
            A dict of metadata to include with the versions.
        dirname_match (str, optional):
            A pattern to match directory names against when searching for versions.
        render_rootdir (str, optional):
            The root directory to search for versions in.
        render_dirs (list[str], optional):
            A list of directories to search for versions in.
        set_version_status (str, optional):
            The status to set for the versions in the database.
        set_task_status (str, optional):
            The status to set for the tasks associated with the versions.
        manifest (str, optional):
            The path to a manifest file to extract data from.
        create_thumbnails (bool, optional):
            Whether to create thumbnails for the new versions.
        refresh_thumbnail (bool, optional):
            Whether to refresh thumbnails for the existing versions.
        skip_thumbnails (bool, optional):
            Whether to skip thumbnail creation and refreshing.
        thumbnails_only (bool, optional):
            Whether to only create or refresh thumbnails.

    Returns:
        A list of the new and updated versions (``qshot.sql.model.Version``).
    """
	msg = (u"scan_shot(project='{project}', shot='{shot}, step={step}),"
           u" render_rootdir='{render_rootdir}', render_dirs={render_dirs}").format(**locals())
	LOG._important(msg)
	# --------------------------------------------------------------------------
	tm = time.time()

	# Resolve name strings, ids or dicts to db_records, or use given db_record
	if project:
		project = api.resolve_one_strict(
			'Project', project
	) # type: Project
	shot = api.resolve_one_strict(
		'Shot', shot, project=project, joinedload=['versions']
	) # type: m.Shot
	if not project:
		project = shot.project # type: Project

	LOG.debug('Resolved project: %s' % project)
	LOG.debug('Resolved shot: %s' % shot)

	if not render_dirs:
		# If render dirs not provided, figure out the paths by first decicing
		# the render root dir based on Qvisten's file structure conventions,
		# then scan that root folder for any folder that matches the expected
		# name formatting of version folders
		if not render_rootdir:
			render_rootdir = get_render_rootdir(
				projectname = shot.project.code,
				seqname = shot.sequence.code,
				shotname = shot.code,
				projectdir = shot.project.path_root,
				path_template = shot.project.path_template,
				step = step
			)
			if not render_rootdir: # doesn't exist
				LOG.warn(
					_failwhale(
						'Could not find render rootdir: %s' % render_rootdir, instafail
				))
				return []

		# look for version folders in render_rootdir
		render_dirs = get_subdirs(
			step,
			render_rootdir,
			dirname_match,
			path_template=shot.project.path_template,
		)

	if not render_dirs:
		LOG.warn(
			_failwhale('Could not find subdirs in ' + render_rootdir, instafail)
		)
		return []

	metadata = {
		'project':  qshot._entity_hash(shot.project),
		'sequence': qshot._entity_hash(shot.sequence, include_projectname=False),
		'shot':     qshot._entity_hash(shot, include_projectname=False,
									   extra_columns=['cut_in', 'cut_out']),
		'step':     step
	}

	filesystem_versions, files = find_filesystem_versions(
		step, render_subdirs=render_dirs, metadata=metadata
	)
	# [(fv.path_base, fv.filetypes) for fv in filesystem_versions]

	sys.stdout.flush()

	if not filesystem_versions:
		LOG.warn(
			_failwhale('No %s versions on %s' % (step, shot), instafail)
		)
		return []

	# save versions on current shot
	db_versions_new, db_versions_updated = save_versions(
		projectdir = project.path_root,
		filesystem_versions = filesystem_versions,
		db_versions = shot.versions,
		step = step,
		project = project,
		sequence = shot.sequence,
		shot = shot
	)
	sys.stdout.flush()
	all_versions = db_versions_new + db_versions_updated

	if thumbnails_only:
		for v in all_versions:
			create_refresh_thumbnails(v, 'Bigtime thumbnail refactor, ho hey')
		Version.commit()
		return

	if set_version_status or set_task_status:
		_set_statuses(all_versions, set_version_status, set_task_status, step, shot)

	if manifest:
		_extract_data_from_manifest(all_versions, manifest)

	if any([set_version_status, set_task_status, manifest]):
		Version.commit()

	if callable(callback):
		callback(shot, db_versions_new + db_versions_updated)

	if not skip_thumbnails and not (
		create_thumbnails, refresh_thumbnail
		) == (False, False):
		I_HATE_THUMBNAILS(
			create_thumbnails, refresh_thumbnail, db_versions_new, db_versions_updated
		)

	return db_versions_new + db_versions_updated

def _extract_data_from_manifest(versions, manifest):
	# type: (list, str) -> None
	"""
	locals()
	{'manifest': '//storage.qvisten.no/film/sabeltann2/feature/output/render/q055.0/q055.0_s016.0/FG/_submitdata_2024-10-09_20.14.09.json',
	 'versions': [Version('sabeltann2/q055.0_s016.0-render-FG-v001', id=322237)]}"""
	import json
	manifest = Path(manifest)
	if not manifest.exists():
		LOG.debug('Manifest does not exist (%s)' % manifest.bslash)
		manifest_data = {}
	else:
		try:
			with open(manifest, 'r') as f:
				manifest_data = json.load(f)
		except Exception as err:
			LOG.error('Failed to read manifest: %s' % repr(err))
			manifest_data = {}

	qshot_info = manifest_data.get('qshot_info', {})
	qshot_info['qshot'] = qshot.__version__

	for v in versions:
		if v._metadata: # version._metadata
			try:
				metadata = v._version_get_metadata() # type: dict #version._metadata
			except:
				metadata = {'metadata_decode_error': True}
			metadata.setdefault('rendersubmit', [])
			if not any([
					x.get('arnold_job', x.get('arnjob'))
					== qshot_info.get('arnold_job', qshot_info.get('arnjob'))
					for x in metadata['rendersubmit']
				]):
				# Only store complete data for the last submit - metadata just gets too big otherwise
				metadata['rendersubmit'] = [
					{'arnold_job': x.get('arnold_job'), 'date': x.get('date')}
					for x in metadata['rendersubmit']
				]
				metadata['rendersubmit'].append(qshot_info)
		else:
			metadata = {'rendersubmit': [qshot_info]}
		v._version_set_metadata(metadata) # Set version._metadata

def _set_statuses(versions, set_version_status, set_task_status, step, shot):
	"""
	locals()
	{'set_task_status': 'view',
	 'set_version_status': 'rev',
	 'shot': Shot('sabeltann2/q055.0_s016.0', id=59866),
	 'step': 'render',
	 'versions': [Version('sabeltann2/q055.0_s016.0-render-FG-v001', id=322237)]}
	 """
	# type: (list, str, str, str, Shot) -> None
	for v in versions:
		if set_version_status:
			assert isinstance(set_version_status, basestring), TypeError(
				'set_task_status (%s) should have been a string'
				)
			LOG.info("INFO: Set version status to '%s' on %s" % (set_version_status, v))
			v.status = set_version_status

		if set_task_status:
			tasks = [t for t in v.shot.tasks if t.step==step and not t.retired]
			if tasks:
				if len(tasks) > 1:
					LOG.warn('More than one task exists - cannot set status: %s' % tasks)
					break
				task = tasks[0]
				LOG.debug('INFO: Updating existing task')
			else:
				from qshot.api.task import create
				task = create(shot, step=step)
				LOG.info('INFO: Created new task')

			if task.status == set_task_status:
				LOG.info("INFO: %s already has status %s" % (task, set_task_status))
			else:
				from qshot.sql import events
				events.NO_EVENTS2 = True

				LOG.info("INFO: Set task status to '%s'" % set_task_status)
				assert isinstance(set_task_status, basestring), TypeError(
					'set_task_status (%s) should have been a string'
				)
				task.status = set_task_status

				if hasattr(task, 'comment'):
					if os.getenv('ID'):
						task.comment = (
							"Status set to {status} by job {job_id}/qshot-scan_versions"
							" ({qshot_version}) on {now}"
						).format(
							status=set_task_status,
							job_id=os.getenv('ID'),
							qshot_version=qshot.__version__,
							now=datetime.datetime.now(),
						)
					elif task.comment and task.comment.startswith('Status set by Deadline'):
						task.comment = ''

				events.NO_EVENTS2 = False
			LOG.info('INFO: Finished updating %s' % task)


def I_HATE_THUMBNAILS(
	    create_thumbnails,  # type: bool | None
	    refresh_thumbnail,  # type: bool | None
	    db_versions_new,  # type: list[Version]
	    db_versions_updated  # type: list[Version]
	):
	if create_thumbnails is not False and db_versions_new:
		for v in db_versions_new:
			create_refresh_thumbnails(v, 'New version')

	if refresh_thumbnail is True:
		for v in db_versions_updated:
			create_refresh_thumbnails(v, 'Force refresh')

	elif refresh_thumbnail is not False:
		for v in db_versions_updated:
			if hasattr(v, 'REFRESH_FUCKING_THUMBNAIL'):
				create_refresh_thumbnails(v, 'Fix exr/jpg')
			else:
				thumb = qshot.thumbnail.extract_thumbnail(v)
				if not thumb:
					# Not sure, but something's awfully scwewy awound here
					thumb = qshot.thumbnail.extract_thumbnail(v) # da fok what
				if not thumb:
					create_refresh_thumbnails(v, 'No thumbnail data')
				elif 'filmstrip_path' not in thumb and v.length > 1:
					create_refresh_thumbnails(v, 'filmstrip_path missing')
				elif 'thumbnail_path' not in thumb:
					create_refresh_thumbnails(v, 'thumbnail_path missing')
				else:
					if v.length > 1:
						filmstrip = Path(thumb['filmstrip_path'] % 320)
						if not filmstrip.exists():
							create_refresh_thumbnails(v, 'filmstrip does not exist')
							continue
					thumb128 = Path(thumb['thumbnail_path'] % 128)
					if not thumb128.exists():
						create_refresh_thumbnails(v, 'thumbnail does not exist')

def create_refresh_thumbnails(v, why):
	print('-' * 100)
	LOG.info('Create/refresh thumbnail: %s on %s' % (why, v.code))
	import qshot.thumbnail as thumbnail_party
	try:
		result = thumbnail_party.create_filmstrip2([v], refresh=True)
	except Exception as err:
		print(repr(err))
		qshot.RAISE_HELL(err)
	print('-' * 100)
	sys.stdout.flush()

