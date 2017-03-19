import sys
from qshot import Path

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)

import datetime as dt
import qshot
from qshot import Path
import _all as api
import qshot.sql.model as m
from qshot.sql.model import PublishEvent, ProjectFile, Project
import qshot.projectpaths.resolve_path as resolve_path

"""
SELECT sequence_code, id,projectname,sequence_code,project_id,TEXT FROM Activity WHERE `name`='Import Editorial' AND entity_type='Sequence'

##seqname  id	    sequence_id	project_id	text
##q001.0	 27913   2946	        1000	    Updated 23 shots, created 4 shots, removed 1 shots, created 26 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q001.0_animatic4_v001/q001.0_animatic4_v001.edl'
##q003.0	 27941   2947	        1000	    Updated 27 shots, created 3 shots, removed 4 shots, created 30 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q003.0_animatic4_v001/q003.0_animatic4_v001.edl'
##q004.0	 27976   2948	        1000	    Updated 6 shots, created 2 shots, removed 12 shots, created 8 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q004.0_animatic4_v001/q004.0_animatic4_v001.edl'
##q005.0	 27997   2949	        1000	    Updated 44 shots, created 33 shots, removed 18 shots, created 77 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q005.0_animatic4_v001/q005.0_animatic4_v001.edl'
##q007.0	 28093   2951	        1000	    Updated 45 shots, created 16 shots, removed 28 shots, created 61 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q007.0_animatic4_v001/q007.0_animatic4_v001.edl'
##q006.0	 61705   2950	        1000	    Updated 19 shots, created 4 shots, removed 4 shots, created 23 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q006.0_animatic4_v001/q006.0_animatic4_v001.edl'
##q009.0	 61733   2953	        1000	    Updated 37 shots, created 4 shots, removed 5 shots, created 41 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q009.0_animatic4_v001/q009.0_animatic4_v001.edl'
##q010.0	 61780   2954	        1000	    Updated 4 shots, created 8 shots, removed 4 shots, created 12 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q010.0_animatic4_v001/q010.0_animatic4_v001.edl'
##q011.0	 61797   2955	        1000	    Updated 78 shots, created 36 shots, removed 31 shots, created 114 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q011.0_animatic4_v001/q011.0_animatic4_v001.edl'
##q012.0	 61943   2956	        1000	    Updated 66 shots, created 24 shots, removed 25 shots, created 90 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q012.0_animatic4_v001/q012.0_animatic4_v001.edl'
##q013.0	 62059   2957	        1000	    Updated 39 shots, created 6 shots, removed 6 shots, created 45 versions - using 'N:/solan3/editorial/qshot_import/animatic4/q013.0_animatic4_v001/q013.0_animatic4_v001.edl'
##
##
###for seq, act, seqid in
##register_workfile(entity_type = 'Sequence',
##                  project = 'solan3',
##                  entity = 'q001.0',
##                  category = 'sourcefile',
##                  step = 'editorial',
##                  workfile = r"G:\solan3\editorial\qshot_import\animatic4\q001.0_animatic4_v001\q001.0_animatic4_v001.edl",
##                  data = {'activity': 27913}
##                  thumbnail = '',
##                  parent_file = None,
##                  workfile_records = None,
##                  add_to_session = True,
##                  commit = True)
"""
##register_workfile(entity_type = 'Sequence',
##                  project = 'solan3',
##                  entity = 'q001.0',
##                  category = 'sourcefile',
##                  step = 'editorial',
##                  workfile = r"G:\solan3\editorial\qshot_import\animatic4\q001.0_animatic4_v001\q001.0_animatic4_v001.edl",
##                  data = {'activity': 27913}
##                  thumbnail = '',
##                  parent_file = None,
##                  workfile_records = None,
##                  add_to_session = True,
##                  commit = True)
def register_workfile(entity_type='', project='', entity='', category='', step='',
                      workfile='',  data=None, thumbnail='', parent_file=None,
                      workfile_records = None, add_to_session=True, commit=True,
                      **kwargs):
	"""
	Get ProjectFile record for workfile (matches on project-relative path), or
	create new one. Normally, the workfile argument is just the path to file,
	but it can also be an actual WorkFile database record."""
	# kwargs['force_create_new_record'] = True  # debug danger!

	# Check arguments
	# Stupid Python doesn't understand positional args when they're passed through **kwargs
	missing_args = [x for x,y in (('entity_type',entity_type), ('project',project),
	                              ('entity',entity), ('category',category), ('step',step),
	                              ('workfile',workfile)) if y in ('',None)]
	if missing_args:
		raise qshot.ArgumentError('Missing required argument: %s' % ', '.join(missing_args))
	if not isinstance(entity, (list,set,tuple, api.EntityList)):
		entity = [entity]
	assert isinstance(entity_type, (type(None), basestring)), TypeError('entity_type')
	#assert api.is_resolveable(project), TypeError('project')
	#assert isinstance(entity[0], m.Asset), TypeError('entity')
	assert isinstance(workfile, (basestring, m.ProjectFile)), TypeError('workfile')
	if isinstance(thumbnail, dict):
		thumbnail = str(thumbnail)
	if not add_to_session and commit:
		raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')
	#---------------------------------------------------------------------------

	if isinstance(workfile, ProjectFile):
		# User passed an existing ProjectFile instance, so just use that
		path = Path(project.path_root, workfile.path_base)
		path_base = workfile.path_base
	else:
		# Create new ProjectFile record for given workfile path
		# Remove drive and project folder from path. This assumes that the path
		# is C:/myProject, N:/mahMoovi or similar
		path = Path(workfile)
		path_base = resolve_path.chop_project(workfile, project.path_root)
		path_base = path_base.replace('\\','/')

		if  kwargs.get('force_create_new_record'):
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
			workfile = ProjectFile.find(ProjectFile.path_base==path_base,
			                            ProjectFile.project_id==project.id,
			                            precommit=False)

		if workfile:
			workfile = workfile[0] # huh, why list? Must be wrongness
		else:
			# No record exists - create it
			project = api.resolve('Project', project, precommit=False)
			entity  = api.resolve(entity_type, entity, project, precommit=False)

			# Try to extract version number from file name
			# Just an ugly temp hack
			try:
				version_number = int(path.stem.split('-v')[1].split('_v')[0].split('.v')[0]\
				                     .split('_')[0].split('-')[0])
			except:
				version_number = None

			project_record = api.resolve_one('Project', project, precommit=False)
			kwargs.update({'code':       str(path),
			               'path_base':  path_base,
			               'file_name':  path.split('/')[-1],
			               'name':       path.stem.split('-v')[0],
			               'version':    version_number,
			               'step':       step,
			               'category':   category,
			               'project':    project_record,
			               '_thumbnail': thumbnail})

			workfile = ProjectFile(**kwargs)
			if add_to_session:
				workfile.add_to_session()

			# Shot>PublishEvent needs to be m2m, since one file may contain
			# multiple shots. It is perhaps overkill for Sequence and Asset,
			# but we use m2m there as well for consistency
			# TODO: Add to existing records
			if entity_type=='Asset':
				workfile.link_type = 'Asset'
				workfile.link_code = entity[0].code
				workfile.assets = entity
			if entity_type == 'Shot':
				work22222file.shots = entity # not implemented

	if parent_file:
		# Should workfiles have parent files? What if it's v002, should
		# v001 be the parent? Oh, and what if workfile has been defined previously?
		# Decisions, decisions...
		if parent_file not in workfile.parents:
			workfile.parents.append(parent_file)

	# Add file creation date, size etc
	update_filedata(workfile, path)
	if commit:
		workfile.commit()
		print 'COMMIT WORKFILE'

	try:
		_msg = ("register_workfile('{entity_type}', {project.code}, {entity[0].code}, "
		        "'{category}', '{step}, '{workfile.code}')")
		print(_msg.format(**locals()))
	except:
		print("register_workfile(<{workfile}>)".format(**locals()))

	return workfile



def register_publish(workfile, release_files, public_files, snapshot_file='',
                     name='', message='', data=None, step='',
                     use_workfile_date = True,
                     add_to_session = True,
                     thumbnail = '',
                     commit = True,
                     **swallow):
	"""
	* **workfile** A ``ProjectFile`` record or resolvable path
	* **release_files** Paths to published mb, ass etc files
	* **snapshot_file** Path to snapshot of file being saved. Zip compression usually happens afterwards.
	"""
	if snapshot_file and '/' in snapshot_file or '\\' in snapshot_file:
		snapshot_file = Path(snapshot_file).name
		print(("WARNING: 'snapshot_file' should be filename only, not complete path. "
		       "Extracting filename '%s' from path") % snapshot_file)
	try:
		_msg = ("register_publish('{workfile.code}', {release_files}, {public_files}, "
		        "'{snapshot_file}', '{name}', '{message}, '{step}')")
		print(_msg.format(**locals()))
	except:
		print("register_workfile(<{workfile}>)".format(**locals()))

	# expects user to pass path_base; need to handle full paths:
	workfile  = api.resolve('ProjectFile', workfile, precommit=False)

	def check_args(what, data):
		if data:
			if not isinstance(data, (list, set, tuple, api.EntityList)):
				raise TypeError(what+' must be list, set, tuple or api.EntityList')
			return api.resolve('ProjectFile', data, precommit=False)
		else:
			return []

	release_files = check_args('release_files', release_files)
	public_files   = check_args('public_files', public_files)

	path = Path(workfile.code)
	isinstance(workfile, ProjectFile) # WingIDE

	snapshot = (snapshot_file not in ('',None)
	            and not release_files and not public_files)
	if not snapshot:
		workfile.published = True
##	for f in release_files:
##		f.published = True
##	if public_files:
##		if not isinstance(public_files, (list, api.EntityList)):
##			public_files = [public_files]
##		for f in release_files:
##			f.published = True


	# TODO: Single/multi version workflow - raise if re-publishing with multi workflow
	##if workfile.publish_event:
	##    raise qshot.DatabaseError('WorkFile %s has already been published')

	if not add_to_session and commit:
		raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')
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
		print 'COMMIT PUBLISH'
	return pub




def update_filedata(filedata, path, prefix='file'):
	#if not isinstance(dbfile, ProjectFile):
	#	raise TypeError('dbfile must be an instance of qshot.sql.model.ProjectFile')
	with Path(path) as f:
		if f.exists():
			size = f.size_bytes()
			filedata[prefix+'_exists']     = True
			filedata[prefix+'_created']    = f.created().datetime
			filedata[prefix+'_modified']   = f.modified().datetime
			filedata[prefix+'_last_seen']  = dt.datetime.now()
			filedata[prefix+'_size_bytes'] = size
			filedata[prefix+'_size_mb']    = size / 1024 / 1024
		else:
			filedata[prefix+'_exists'] = False
		filedata[prefix+'_ext'] = f.ext[1:]


def get_fucking_filedata(path): # @faen3812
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
			filedata['size_mb']    = size / 1024 / 1024
			filedata['age'] = h.time_ago(filedata['modified'])

			if filedata['modified'].year < dt.datetime.now().year:
				filedata['modified_str'] = filedata['modified'].strftime('%b %d, %Y')
				filedata['modified_str_short'] = filedata['modified'].strftime('%b %d, %Y')
			else:
				filedata['modified_str'] = filedata['modified'].strftime('%b %d, %H:%M')
				filedata['modified_str_short'] = filedata['modified'].strftime('%b %d')

			if filedata['created'].year < dt.datetime.now().year:
				filedata['created_str'] = filedata['created'].strftime('%b %d, %Y')
				filedata['created_str_short'] = filedata['created'].strftime('%b %d, %Y')
			else:
				filedata['created_str'] = filedata['created'].strftime('%b %d, %H:%M')
				filedata['created_str_short'] = filedata['created'].strftime('%b %d')
		else:
			filedata['exists'] = False
			for k in ['created','modified','modified_str','last_seen',
			          'size_bytes','size_mb','age']:
				filedata[k] = None
		filedata['ext'] = f.ext[1:]
		filedata['path'] = f
	return filedata


##def register_new_workfile(filepath, context, operation, message='', thumbnail_path=''):
##	LOG.debug("register_new_workfile: '%s' '%s'" % (filepath, context))
##	import qshot.api.publish as publish
##
##	message = message.strip()
##	if operation=='register_default_file':
##		message = message or 'Default file created by Qshot Loader'
##	elif operation=='register_existing_file':
##		message = message or 'Registered already existing file'
##	elif operation=='SaveShitBang':
##		pass
##	else:
##		raise qshot.ArgumentError('Unknown operation: %s' % operation)
##
##
##	wf_record = publish.register_workfile(entity_type = context.entity_type,
##	                                      project = context.project,
##	                                      entity = context.entity,
##	                                      category = 'workfile',
##	                                      step = context.step,
##	                                      workfile = filepath)
##
##	pub_record = publish.register_publish(workfile = wf_record,
##	                                      release_files = None,
##	                                      public_files = None,
##	                                      #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
##	                                      message = message)
##
##	LOG.debug("register_new_workfile done: workfile: %s, publish=%s" % (wf_record, pub_record))
##	#self.loadFileList([self.currentEntity]) # reload
##	if thumbnail_path:
##		# thumbnail will be done in QThread eventually
##		create_thumbnail(pub_record, wf_record, context, thumbnail_path)
##	else:
##		wf_record._thumbnail = str(_DEFAULT_THUMBNAIL)
##		pub_record._thumbnail = str(_DEFAULT_THUMBNAIL)
##
##	return wf_record, pub_record


if __name__=='__main__':
	register_workfile(entity_type='Sequence',
project='', entity='', category='',
	                 step='', workfile='', data=None,
	                 thumbnail='', parent_file=None,
	                 workfile_records=None,
	                 add_to_session=True, commit=True)