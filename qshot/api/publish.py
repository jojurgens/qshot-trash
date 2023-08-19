from __future__ import print_function, absolute_import
from __future__ import division
from qshot.qsix import basestring

import datetime as dt
import qshot
from qshot import Path
from qshot import loggers
import qshot.sql.model as m
from qshot.sql.model import PublishEvent, ProjectFile, Project
import qshot.projectpaths.resolve_path2 as resolve_path2
import qshot.projectpaths.resolve as resolve2022
import qshot.lib.qtemplates as qtp
from . import entitylist
from . import _base

from qshot import loggers
LOG = loggers.getLogger(__name__)

# type chencking:
import qshot.sql.model as m


def register_workfile(entity_type = '',
                      project = None, # type: entitylist.ProjectEntity | m.Project | dict | None
                      entity = None, # type: entitylist.Entity | entitylist.EntityList | list[m.Base] | dict | list[dict] | None
                      category = '',
                      step = '',
                      workfile = '',
                      data = None,
                      thumbnail = '',
                      parent_file = None,
                      workfile_records  =  None,
                      add_to_session = True,
                      commit = True,
                      verbosity = 2 if qshot.DEBUGMODE else 1,
                      **kwargs):
	"""
	Get ProjectFile record for workfile (matches on project-relative path), or
	create new one. Normally, the workfile argument is just the path to file,
	but it can also be an actual WorkFile database record."""
	# Check arguments
	# Stupid Python doesn't understand positional args when they're passed through **kwargs
	if verbosity > 1:
		print("""qshot.api.register_workfile(
    entity_type = '{entity_type}',
    project = '{_project}',
    entity = '{_entity}',
    category = '{category}',
    step = '{step}',
    workfile = '{workfile}',
    data = {data},
    thumbnail = '{thumbnail}',
    parent_file = '{parent_file},
    workfile_records  =  {workfile_records},
    add_to_session = True,
    commit = True,
)""".format(
		_project = qshot._entity_hash(project),
		_entity = qshot._entity_hash(entity), # type: ignore
		**locals()
	))

	missing_args = [
	    x for x, y in (
	        ('entity_type', entity_type),
	        ('project', project),
	        ('entity', entity),
	        ('category', category),
	        ('step', step),
	        ('workfile', workfile),
	    )
	    if y in ('', None)
	]
	if missing_args:
		raise qshot.exc.ArgumentError(
		    'Missing required argument: %s' % ', '.join(missing_args)
		)
	if not isinstance(entity, (list, set, tuple, entitylist.EntityList)):
		# We allow passing list OR single entity. This is then set on
		# ProjectFile.shots, ProjectFile.assets etc. Should probably rename the argument.
		entity = [entity] # type: ignore
	assert isinstance(entity_type, (type(None), basestring)), TypeError('entity_type')
	assert isinstance(workfile, (basestring, m.ProjectFile)), TypeError('workfile')

	if isinstance(thumbnail, dict):
		thumbnail = str(thumbnail)

	if not add_to_session and commit:
		raise qshot.exc.ArgumentError(
		    '`add_to_session` cannot be False when `commit` is True'
		)
	#---------------------------------------------------------------------------

	if isinstance(workfile, ProjectFile):
		# User passed an existing ProjectFile instance, so just use that
		path = Path(project['path_root'], workfile.path_base)
		path_base = workfile.path_base
	else:
		# Create new ProjectFile record for given workfile path
		# Remove drive and project folder from path. This assumes that the path
		# is C:/big_commercial, N:/MyMovie or similar
		path = Path(workfile)
		path_base = qtp.resolve.split_projectdir(workfile)[1]

		if kwargs.get('force_create_new_record'):
			# Note: ONLY use `force_create_new_record` when testing, or when you are
			# absolutely certain that no record exists - or when you WANT to have
			# duplicate records for some reason (eg file existed at an earlier stage
			# and was deleted, but has now been recreated)
			workfile = None
		else:
			if workfile_records:
				# User passed a list of existing database records, so look for workfile
				# there first. This reduces the amount of database queries, and is highy
				# reccomended when batch adding workfiles
				raise NotImplementedError('workfile_records')

			# Search for existing record.
			# When using a version-control/snapshot workflow, the workfile is registered
			# more or less immediately after it has been created, and all publishes are
			# done from that one file.
			workfile = ProjectFile.find(
			    ProjectFile.path_base == path_base,
			    ProjectFile.project_id == project.id,
			    precommit = qshot._NOCOMMIT,
			)

		if workfile:
			workfile = workfile[0]  # huh, why list? Must be wrongness
		else:
			# No record exists - create it
			project_record = _base.resolve(
			    'Project', project, precommit=qshot._NOCOMMIT
			)
			entity_record = _base.resolve(
			    entity_type, entity, project, precommit=qshot._NOCOMMIT
			)

			# Try to extract version number from file name
			# Just an ugly temp hack
			try:
				version_number = int(
				    path.stem.split('-v')[1]
				    .split('_v')[0]
				    .split('.v')[0]
				    .split('_')[0]
				    .split('-')[0]
				)
			except:
				version_number = None

			project_record = _base.resolve_one(
			    'Project', project, precommit=qshot._NOCOMMIT
			)
			kwargs.update({
			    'code':       str(path),
			    'path_base':  path_base,
			    'file_name':  path.split('/')[-1],
			    'name':       path.stem.split('-v')[0],
			    'version':    version_number,
			    'step':       step,
			    'category':   category,
			    'project':    project_record,
			    '_thumbnail': thumbnail
			})

			workfile = ProjectFile(**kwargs)

			# Shot>PublishEvent needs to be m2m, since one file may contain
			# multiple shots. It is perhaps overkill for Sequence and Asset,
			# but we use m2m there as well for consistency
			# TODO: Add to existing records
			if entity_type == 'Asset':
				workfile.link_type = 'Asset'
				workfile.link_code = entity_record[0].code
				workfile.assets = entity_record
			elif entity_type == 'Shot':
				workfile.shots = entity_record
			print(
			    '\n%s\n%s'
			    % (workfile.assets[0], workfile.__repr__(['step', 'link_code']))
			)

	if parent_file:
		# 2016:
		# Should workfiles have parent files? If the file is v002, should v001
		# be the parent, or should that be the original parent file? Oh, and what
		# if the workfile has been defined previously? Decisions, decisions...
		# 2020-03: Still haven't figured this out...
		if parent_file not in workfile.parents:
			if not isinstance(parent_file, ProjectFile):
				raise TypeError(parent_file)
			workfile.parents.append(parent_file)

	# Add file creation date, size etc
	update_filedata(workfile, path)

	if add_to_session and workfile.id is None:
		workfile.add_to_session()

	if commit:
		workfile.commit()

	try:
		_msg = (
		    "register_workfile('{entity_type}', {project.code}, {entity[0].code}, "
		    "'{category}', '{step}, '{workfile.code}')"
		)
		LOG.info(_msg.format(**locals()))
	except:
		LOG.info("register_workfile(<{workfile}>)".format(**locals()))

	return workfile


def register_publish(workfile,
                     release_files,
                     public_files,
                     snapshot_file = '',
                     name = '',
                     message = '',
                     data = None,
                     step = '',
                     use_workfile_date  =  True,
                     add_to_session  =  True,
                     thumbnail  =  '',
                     commit  =  True,
                     **swallow):
	"""
	* **workfile** A ``ProjectFile`` record or resolvable path
	* **release_files** Paths to published mb, ass etc files
	* **snapshot_file** Path to snapshot of file being saved. Zip compression usually happens afterwards.
	"""
	from .entitylist import EntityList  # HUH?

	if snapshot_file and '/' in snapshot_file or '\\' in snapshot_file:
		snapshot_file = Path(snapshot_file).name
		LOG.info(
		    "WARNING: 'snapshot_file' should be filename only, not complete path. "
		    "Extracting filename '%s' from path" % snapshot_file
		)
	try:
		_msg = (
		    "register_publish('{workfile.code}', {release_files}, {public_files}, "
		    "'{snapshot_file}', '{name}', '{message}, '{step}')"
		)
		LOG.info(_msg.format(**locals()))
	except:
		LOG.info("register_workfile(<{workfile}>)".format(**locals()))

	# expects user to pass path_base; need to handle full paths:
	workfile = _base.resolve('ProjectFile', workfile, precommit=qshot._NOCOMMIT)

	def check_args(what, data):
		if data:
			if not isinstance(data, (list, set, tuple, entitylist.EntityList)):
				raise TypeError(what + ' must be list, set, tuple or EntityList')
			return _base.resolve('ProjectFile', data, precommit=qshot._NOCOMMIT)
		else:
			return []

	release_files = check_args('release_files', release_files)
	public_files = check_args('public_files', public_files)

	path = Path(workfile.code)
	isinstance(workfile, ProjectFile)  # WingIDE

	snapshot = (
	    snapshot_file not in ('', None)
		and not release_files and not public_files
	)
	if not snapshot:
		workfile.published = True
	##	for f in release_files:
	##		f.published = True
	##	if public_files:
	##		if not isinstance(public_files, (list, EntityList)):
	##			public_files = [public_files]
	##		for f in release_files:
	##			f.published = True

	# TODO: Single/multi version workflow - raise if re-publishing with multi workflow
	##if workfile.publish_event:
	##    raise qshot.exc.DatabaseError('WorkFile %s has already been published')

	if not add_to_session and commit:
		raise qshot.exc.ArgumentError(
		    '`add_to_session` cannot be True when `commit` is False'
		)
	path = Path(workfile.code)

	if isinstance(thumbnail, dict):
		thumbnail = str(thumbnail)

	pub = PublishEvent(path.name,
	                   name       = name,
	                   step       = step or workfile.step,
	                   link_type  = workfile.link_type, # gabba gabba
	                   link_code  = workfile.assets[0].code, # gabba gabba
	                   project    = workfile.project,
	                   assets     = workfile.assets, # gabba gabba,
	                   release    = release_files not in (None, []),
	                   public     = public_files not in (None, []),
	                   snapshot   = snapshot,
	                   snapshot_file = snapshot_file or '',
	                   message    = message,
	                   data       = data,
	                   _thumbnail = thumbnail)
	pub.files = [workfile]

	for x in [release_files, public_files]:
		pub.files.extend(x)

	if add_to_session:
		pub.add_to_session()
	if commit:
		pub.commit()
	return pub


def update_filedata(filedata, path, prefix='file'):
	# if not isinstance(dbfile, ProjectFile):
	# 	raise TypeError('dbfile must be an instance of qshot.sql.model.ProjectFile')
	with Path(path) as f:
		if f.exists():
			size = f.size_bytes()
			filedata[prefix+'_exists']     = True
			filedata[prefix+'_created']    = f.created().datetime
			filedata[prefix+'_modified']   = f.modified().datetime
			filedata[prefix+'_last_seen']  = dt.datetime.now()
			filedata[prefix+'_size_bytes'] = size
			filedata[prefix+'_size_mb']    = size // 1024 // 1024
		else:
			filedata[prefix+'_exists'] = False
		filedata[prefix+'_ext'] = f.ext[1:]


def get_fucking_filedata(path, check_file=True): # @faen3812
	if not check_file:
		filedata = {
		    k: None for k in [
		        'age', 'created', 'created_str', 'created_str_short', 'exists',
		        'ext','last_seen', 'modified', 'modified_str', 'modified_str_short',
		        'path', 'size_bytes', 'size_mb'
		    ]
		}
		filedata['path'] = Path(u'N:/kutoppen/asset/char/rosa/rig/dev/rosa_rig.ma')
		filedata['ext'] = filedata['path'].ext[1:]
	else:
		import qshot.lib.helpers as h

		filedata = {}
		with Path(path) as f:
			if f.exists():
				size = f.size_bytes()
				filedata['exists']     = True
				filedata['created']    = f.created().datetime
				filedata['modified']   = f.modified().datetime
				filedata['last_seen']  = dt.datetime.now()
				filedata['size_bytes'] = size
				filedata['size_mb']    = size // 1024 // 1024
				filedata['age']        = h.time_ago(filedata['modified'])

				if filedata['modified'].year < dt.datetime.now().year:
					filedata['modified_str']       = filedata['modified'].strftime('%b %d, %Y')
					filedata['modified_str_short'] = filedata['modified'].strftime('%b %d, %Y')
				else:
					filedata['modified_str']       = filedata['modified'].strftime('%b %d, %H:%M')
					filedata['modified_str_short'] = filedata['modified'].strftime('%b %d')

				if filedata['created'].year < dt.datetime.now().year:
					filedata['created_str']        = filedata['created'].strftime('%b %d, %Y')
					filedata['created_str_short']  = filedata['created'].strftime('%b %d, %Y')
				else:
					filedata['created_str']        = filedata['created'].strftime('%b %d, %H:%M')
					filedata['created_str_short']  = filedata['created'].strftime('%b %d')
			else:
				filedata['exists'] = False
				for k in ['created','modified','modified_str','last_seen',
				          'size_bytes','size_mb','age']:
					filedata[k] = None
			filedata['ext'] = f.ext[1:]
			filedata['path'] = f
	return filedata
