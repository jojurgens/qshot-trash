from qshot import sdict
import qshot.api._base as api_base

class SnapshotData(sdict):
	def __init__(self, filepath, paths):
		self.filepath = filepath
		self.paths = paths

		self

def register_snapshot(filepath, snapshot_file, context, message='', thumbnail=None):
	""" for example:
	CONTEXT:
	{'_ID': {'entity': ['Asset', u'dog', 7048],
         'project': ['Project', u'qshot_test_project', 943],
         'step': '',
         'task': [],
         'version': []},
		 '_projectpaths': None,
		 'entity': {'code': u'dog',
					'entity_type': 'Asset',
					'id': 7048L,
					'path_ref': u'fitta',
					'path_root': None,
					'project': <CachedEntity (Project/qshot_test_project/943) at 0x22f7717a6a0L>,
					'type': u'Animal'},
		 'entity_type': 'Asset',
		 'filepath': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
		 'path': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
		 'project': <CachedEntity (Project/qshot_test_project/943) at 0x22f7717a6a0L>,
		 'project_root': Path(u'S:/pipeline/test_projects/qshot_test_project'),
		 'step': model,
		 'task': None,
		 'version': None}

	# PASSED TO THIS
	{'context': Context(),
		'filepath': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
		'message': u'sdasdasd',
		'snapshot_file': Path(u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/snapshots/dog_model__2017-11-15_02.34.54/dog_model.ma'),
		'thumbnail': u'C:\\Users\\jo\\AppData\\Local\\Temp\\blast2.0001.jpg'}

	PASSED TO api_publish.create_db_record
	{'add_to_session': True,
	'commit': True,
	'data': None,
	'message': u'sdasdasdasd',
	'name': '',
	'public_files': None,
	'release_files': None,
	'snapshot_file': Path(u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/snapshots/dog_model__2017-11-15_02.38.53/dog_model.ma'),
	'step': '',
	'swallow': {},
	'thumbnail': '',
	'use_workfile_date': True,
	'workfile': ProjectFile(code='S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma', id=394)}

	"""
	#LOG.debug("register_new_workfile: '%s' '%s'" % (filepath, context))

	workfile = api_base.resolve_one('ProjectFile', filepath,
		                            project=context.project)

	pub_record = create_db_record(workfile,
	                              snapshot_file = snapshot_file,
	                              release_files = None,
	                              public_files = None,
	                              #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
	                              message = message)
	LOG.debug("register_snapshot done: workfile: %s, %s, publish=%s" \
		      % (filepath, snapshot_file, pub_record))
	#self.loadFileList([self.currentEntity]) # reload


	if thumbnail:
		# thumbnail will be done in QThread eventually
		create_thumbnail(pub_record, workfile, context, thumbnail)

	return pub_record

def create_db_record(workfile, release_files, public_files, snapshot_file='',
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
		_msg = ("create_db_record('{workfile.code}', {release_files}, {public_files}, "
		        "'{snapshot_file}', '{name}', '{message}, '{step}')")
		print(_msg.format(**locals()))
	except:
		print("register_workfile(<{workfile}>)".format(**locals()))

	# expects user to pass path_base; need to handle full paths:
	workfile  = _base.resolve('ProjectFile', workfile, precommit=False)

	def check_args(what, data):
		if data:
			if not isinstance(data, (list, set, tuple, EntityList)):
				raise TypeError(what+' must be list, set, tuple or EntityList')
			return _base.resolve('ProjectFile', data, precommit=False)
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
##		if not isinstance(public_files, (list, EntityList)):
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

# Passed to thumbnail __convert_image():
"""
{'crop': False,
 'errors': 'strict',
 'fill': False,
 'fit': '',
 'rotate': 0,
 'source': Path(u'C:\\Users\\jo\\AppData\\Local\\Temp\\blast2.0001.jpg'),
 'source_height': 562,
 'source_width': 999,
 'target': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/PublishEvent/2525/thumbnail_320.jpg',
 'target_height': 320,
 'target_width': 320}
"""
# returns
"""
u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/PublishEvent/2525/thumbnail_320.png'
"""

# thumbnail dict
"""
{'thumbnail_date': '2017-11-15 03:15:25',
 'thumbnail_fit': '',
 'thumbnail_origin': 'C:\\Users\\jo\\AppData\\Local\\Temp\\blast2.0001.jpg',
 'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/qshot_test_project/PublishEvent/2525/thumbnail_320.png',
 'thumbnail_sizes': [(320, 180)],
 'thumbnail_source': 'C:\\Users\\jo\\AppData\\Local\\Temp\\blast2.0001.jpg',
 'thumbnail_source_date': '2017-11-15 03:12:47',
 'thumbnail_source_dimensions': (999, 562),
 'thumbnail_source_filesize': 187.16}
"""
def create_thumbnail(publish_record, workfile, context, thumbnail):
	thumbnail = thumb.create_workfile_thumbnail(entity = publish_record,
		                                        projectname = context.project.code,
		                                        entity_type = 'PublishEvent',
		                                        source = thumbnail,
		                                        save_to_database = True)

	# the thumbnail is created for the api_publishEvent recod. In order to always
	# show the latest thumbnail on the WorkFile, just copy the data from
	# api_publish to WorkFile
	workfile._thumbnail = publish_record._thumbnail
	workfile.commit()
	return thumbnail