import os, sys
import datetime as dt
import socket
import platform

import qshot
import json
try:
	from yaml import safe_dump
except ImportError:
	sys.path.append(qshot.ROOT_EXTERNAL)
	try:
		from yaml import safe_dump
	except ImportError:
		safe_dump = None
	sys.path.pop(-1)

from qshot import Path, sdict
import qshot.api._base as api_base
import qshot.projectpaths.resolve_path2 as res
from qshot.thumbnail import DEFAULT_THUMBNAILS, DEFAULT_THUMBNAIL_FILES


class WriteMeta(object):
	def __init__(self, sourcefile,
	             snapshot_compressed,
	             snapshot_dir='',
	             message='',
	             screengrab_path = '',
	             #thumbnail_data = None,
	             default_screengrab = False,
	             #workfile = None
	             ):
		self._sourcefile = Path(sourcefile)
		#self._workfile = workfile
		snapshot_compressed = Path(snapshot_compressed)
		self._snapshot_dir = (Path(snapshot_dir)
		                      if snapshot_dir else snapshot_compressed.parent)
##		if thumbnail_data:
##			self._thumbnail_data = thumbnail_data
##			self._screengrab_path = None
##		else:
##			self._thumbnail_data = None
##			self._screengrab_path = screengrab_path or self._snapshot_dir / 'screengrab.png'

		userdata = self._get_user()

		self.data = {
		    'sourcefile':     self._sourcefile.fslash.str, # db sourcefile - what if multi/folder?
		    'message':        message,
		    'user':           userdata,
		    #'paths':          dict((k, unicode(v) for k,v in paths.__dict__.items())
		    #'user_record':    user_record,
		    #'hostname':       socket.gethostname(),
		    #'os':             socket.gethostname(),

		    'code':           '%s/%s' % (self._sourcefile.name, self._snapshot_dir.name),
		    'link_type':      '',
		    'link_code':      '',
		    'step':           '',
		    'projectname':    '',
		    'project':        None,
		    'entity':         None,
		    'data':           {},
		    'snapshot_file':  Path(snapshot_compressed).name,
		    'snapshot_dir':   unicode(snapshot_dir),
		    #'screengrab_path':self.paths.screengrab_path,
		    #'snapshot_date':  self.paths.snapshot_date,
		    'sourcefile_date': self._get_filedate(self._sourcefile),
		    'snapshot_date':   self._get_filedate(snapshot_compressed),
		    'qshot_version':   qshot.__detailed_version__,
		    'snapshot':       True,
		    'publish':        False,
		    'software':       '',
		    'default_screengrab': default_screengrab,
		    'qshot_version':  qshot.__detailed_version__,
		    'environment':   {
		        'os':             platform.platform(),
		        'hostname':       socket.gethostname(),
		        'login_name':     os.getenv('USERNAME', os.getenv('USER','')),
		        'python_version': sys.version,
		        'python_exe':     sys.executable,}
		}
		if default_screengrab:
			self.data['default_screengrab'] = True

		if self._sourcefile.ext2=='ma':
			self.data['software'] = 'Maya' # in case we can't extract the exact version
			mayainfo = self._extract_maya_info()
			if mayainfo:
				self.data['data']['maya'] = mayainfo
				self.data['software'] = mayainfo['fileInfo'].get('product','')

		self._project, self._entity, self.data['step'] =  self._resolve_entities()
##		if self._project:
##			self.data['project'] = {'type': 'Project',
##			                        'code': self._project.code,
##			                        'name': self._project.name,
##			                        'id': self._project.id}
##
##		if self._entity:
##			self.data['entity'] = {'type': 'Asset',
##			                       'code': self._entity.code,
##			                       'id': self._entity.id}
##			self.data['link_type'] = self._entity.entity_type
##			self.data['link_code'] = self._entity.code

	def _get_filedate(self, path):
		if path.exists():
			return path.modified().datetime
		return None

	def _extract_maya_info(self):
		##try:
		import qshot.programs.maya.scene.read_ascii as read
		import qshot.programs.maya.scene.scene as scene
		maya_info = {
	        'range': read.readRange(self._sourcefile),
	        'fileInfo': scene.FileInfoRead(self._sourcefile).all(),
	        'references': read.readReferences(self._sourcefile)}
		return maya_info
		##except Exception as err:
		##	print repr(err)
		##	maya_info = None
		##return None

	def _get_user(self):
		try:
			user_record = qshot.LoggedInUser.user
			userdata = dict((k, user_record[k])
		                    for k in ('id','code','name','shortname'))
		except Exception as err:
			print repr(err)
			userdata = None
			user_record = None
		return userdata

	def _resolve_entities(self):
		project, entity, projectname, entity_code, step = None, None, '', '', ''
		try:
			projectname = unicode(res.project(self._sourcefile)   )
			entity_code   = unicode(res.asset(self._sourcefile))
			step        = unicode(res.asset_step(self._sourcefile))
		except Exception as err:
			print('ERROR - _resolve_entities:',repr(err))
			return

		import qshot.api as api
		if projectname:
			project = api.find('Project', code=projectname)
			project = project[0] if project else None
		if entity_code:
			entity = api.find('Asset', code=entity_code, projectname=projectname)
			entity = entity[0] if entity else None
		return project, entity, step

	def json_data(self, data=None):
		if not data:
			data = self.data
		data = data.copy()
		for k, v in data.items():
			if isinstance(v, Path):
				data[k] = unicode(v)
			elif isinstance(v, dt.datetime):
				data[k] = v.strftime('%Y-%m-%d %H.%M.%S')
			elif isinstance(v, dict) and v:
				data[k] = self.json_data(v)
			elif isinstance(v, sdict):
				data[k] = self.json_data(v.__dict__)
		return data

	def save(self, json=True, yaml=True, json_file='', yaml_file=''):
		data = self.json_data(self.data)
		self.json_file = self.yaml_file = ''
		self._db_record = None
		if json:
			self.json_file = self._write_json(data, json_file)
		if yaml:
			self.yaml_file = self._write_yaml(data, yaml_file)
		return self.json_file, self.yaml_file

	def _write_json(self, data=None, filepath=''):
		data = data or self.json_data(self.data)
		filepath = filepath or self._snapshot_dir / 'snapshot.json'
		with open(filepath, 'w') as f:
			json.dump(data, f, indent=4)
		return filepath

	def _write_yaml(self, data, filepath='', errors='strict'):
		filepath = filepath or self._snapshot_dir / 'snapshot.yml'
		if safe_dump is not None:
			try:
				with open(filepath, 'w') as f:
					safe_dump(data, f, default_flow_style=False)
				return filepath
			except Exception as err:
				if errors=='warn':
					print('Dumping Yaml failed: %s' % repr(err))
				else:
					raise err

class RegisterDb(object):
	def __init__(self, data, screengrab_path, thumbnail_data, project,
	             entity, json_path, yaml_path, workfile=None, lazy=False):
		self.data = data
		self._screengrab_path = screengrab_path
		self._thumbnail_data = thumbnail_data
		self._project = project
		self._entity = entity
		self._workfile = workfile
		self._json_path = json_path
		self._yaml_path = yaml_path
		if not lazy:
			self.main()
	"""
	ALTER TABLE `qshot4`.`publishevent`
	   ADD COLUMN `snapshot_dir` VARCHAR(256) NULL AFTER `project_id`,
	   CHANGE `snapshot` `snapshot` TINYINT(1) DEFAULT 0 NULL AFTER `snapshot_file`,
	   ADD COLUMN `sourcefile_date` DATETIME NULL AFTER `snapshot`,
	   ADD COLUMN `snapshot_date` DATETIME NULL AFTER `sourcefile_date`,
	   ADD COLUMN `qshot_version` VARCHAR(32) NULL AFTER `_thumbnail2`;
	"""
	def main(self):
		from qshot.sql.model import PublishEvent
		datax = self.data
		# todo: Everything should use forward slash
		dbdata = dict(#workfile      = self._sourcefile,
		              snapshot_dir    = datax['snapshot_file'], # sql
		              snapshot_file   = datax['snapshot_file'],
		              code            = datax['code'],
		              message         = datax['message'],
		              link_type       = 'Asset', #datax['link_type']
		              #link_code       = datax['entity']['code'],
		              #projectname     = datax['project']['code'],
		              software        = datax['software'],
		              path_base       = self._get_basepath(),
		              sourcefile_date = datax['sourcefile_date'],
		              snapshot_date   = datax['snapshot_date'],
		              qshot_version   = qshot.__detailed_version__
		              )

		if self._project:
			dbdata['projectname'] = self._project['code']
			# We fetch the project and entity initially with the api, to avoid
			# having the json write fail due to stale SqlAlchemy sessions, but
			# now we need the actual db records in order to link to them
			dbdata['project'] = api_base.resolve('Project', self._project)

		if self._entity:
			if dbdata['link_type']=='Asset':
				dbdata['assets'] = [api_base.resolve('Asset', self._entity)]
			elif dbdata['link_type']=='Shot':
				dbdata['shots'] = [api_base.resolve('Shot', self._entity)]

		# Attempt to add workfile link, if it wasn't passed to this class.
		# There will be a lot of cases where either the workfile hasn't been
		# registered, or the user is snapshotting an arbitrary file, but that
		# doesn't matter all that much
		if not self._workfile:
			self._workfile  = api_base.resolve('ProjectFile',
			                                   self.data['sourcefile'],
			                                   precommit=False, errors='ignore')
		if self._workfile:
			dbdata['files'] = [self._workfile]

		dbdata['data'] = {'environment': datax['environment']}
		if 'data' in datax:
			dbdata['data'].update(datax['data']) # hah - data data data!

		columns = PublishEvent._get_column_info()
		for k in dbdata.keys():
			if k not in columns:
				print 'NOT COLUMN', k

		publish_record = PublishEvent(**dbdata)
		publish_record.add_to_session()
		publish_record.commit()

		self._add_thumbnail(publish_record)
		publish_record.commit()
		self.publishevent = publish_record
		self.write_more_jsondata()

	def _add_thumbnail(self, publish_record):
		if self._thumbnail_data:
			self._thumbnail_data.pop('thumbnail',None)
			self._thumbnail_data.pop('filmstrip',None)
			publish_record._thumbnail = str(self._thumbnail_data)
		else:
			import qshot.thumbnail_party as thumb
			self._thumbnail_data = \
			    thumb.create_workfile_thumbnail(entity = publish_record,
			                                    projectname = self.data['project']['code'],
			                                    entity_type = 'PublishEvent',
			                                    source = self._screengrab_path,
			                                    save_to_database = True)

		# The thumbnail is created for the api_publishEvent record. In order to
		# always show the latest thumbnail on the WorkFile. If the WorkFile
		# record exists and itasddcweq 3rt3qw qr3 t53tg
		# TODO: Only if Maya?
		if self._workfile:
			workfile_thumb = self._workfile.thumbnail
			if workfile_thumb.get('thumbnail_source') != self._thumbnail_data.get('thumbnail_source')\
			   and 'maya_default_thumbnail_16.9' not in workfile_thumb.get('thumbnail_source'):
				# cheap hack for default thumbnails for now
				workfile._thumbnail = publish_record._thumbnail

	def write_more_jsondata(self):
		self.data = self.data.copy()
		self.data['publishevent'] = {
		    'type': 'PublishEvent',
		    'id': self.publishevent.id,
		    'code': self.publishevent.code}

		if self._workfile:
			self.data['projectfile'] = {'type': 'ProjectFile',
			                            'id': self._workfile.id,
			                            'code': self._workfile.code}

		if self._project:
			self.data['project'] = {'type': 'Project',
			                        'code': self._project['code'],
			                        'name': self._project['name'],
			                        'id':   self._project['id']}

		if self._entity:
			self.data['entity'] = {'type': self._entity['entity_type'],
			                       'code': self._entity['code'],
			                       'id':   self._entity['id']}
			self.data['link_type'] = self._entity.entity_type
			self.data['link_code'] = self._entity.code

		_write_json(self.data, self._json_path)
		_write_yaml(self.data, self._json_path)



	@qshot.catch_errors
	def _get_basepath(self):
		if self._project:
			projdir, basepath = res.split_project(self.data['sourcefile'],
			                                      self._project['path_root'])
		else:
			projdir, basepath = res.split_project(self.data['sourcefile'])
		if basepath:
			return basepath
		else:
			return ''



def _write_json(data=None, filepath=''):
	with open(filepath, 'w') as f:
		json.dump(data, f, indent=4)

def _write_yaml(data, filepath='', errors='strict'):
	if safe_dump is not None:
		try:
			with open(filepath, 'w') as f:
				safe_dump(data, f, default_flow_style=False)
			return filepath
		except Exception as err:
			if errors=='warn':
				print('Dumping Yaml failed: %s' % repr(err))
			else:
				raise err


def __create_db_record(workfile, release_files, public_files, snapshot_file='',
                       #use_workfile_date = True,
                       add_to_session = True,
                       thumbnail = '',
                       commit = True,
                       **db_data):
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

	# The old version: We MUST get the WorkFile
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

if __name__=='__main__':
	#biff = WriteMeta(sourcefile = r'N:\kutoppen\asset\char\klara\model\dev\klara_model.ma',
	#                    snapshot_compressed = r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-16_15.03.13\klara_model.ma.7z',
	#                    snapshot_dir = r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-16_15.03.13',
	#                    message = 'My Funky Message')

	ARGS = {'message': u'I made this one, all by myself',
	        'snapshot_compressed': Path(u'S:\\pipeline\\test_projects\\qshot_test_project\\asset\\animal\\dog\\shapes\\dev\\_snapshots\\dog_shapes.ma\\2017-11-17_16.23.21\\dog_shapes.ma.7z'),
	        'snapshot_dir': Path(u'S:\\pipeline\\test_projects\\qshot_test_project\\asset\\animal\\dog\\shapes\\dev\\_snapshots\\dog_shapes.ma\\2017-11-17_16.23.21'),
	        'sourcefile': Path(u'S:\\pipeline\\test_projects\\qshot_test_project\\asset\\animal\\dog\\shapes\\dev\\dog_shapes.ma')}
	biff = WriteMeta(**ARGS)
	biff.save()
	biff

def register_snapshot(sourcefile, snapshot_file, context, message='', thumbnail=None):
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
		 'sourcefile': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
		 'path': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
		 'project': <CachedEntity (Project/qshot_test_project/943) at 0x22f7717a6a0L>,
		 'project_root': Path(u'S:/pipeline/test_projects/qshot_test_project'),
		 'step': model,
		 'task': None,
		 'version': None}

	# PASSED TO THIS
	{'context': Context(),
		'sourcefile': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/dog/model/dev/dog_model.ma',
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
	#LOG.debug("register_new_workfile: '%s' '%s'" % (sourcefile, context))

	workfile = api_base.resolve_one('ProjectFile', sourcefile,
		                            project=context.project)

	pub_record = create_db_record(workfile,
	                              snapshot_file = snapshot_file,
	                              release_files = None,
	                              public_files = None,
	                              #name = '{step}-{i:>03d}'.format(code=code, step=step,i=i+1),
	                              message = message)
	LOG.debug("register_snapshot done: workfile: %s, %s, publish=%s" \
		      % (sourcefile, snapshot_file, pub_record))
	#self.loadFileList([self.currentEntity]) # reload


	if thumbnail:
		# thumbnail will be done in QThread eventually
		create_thumbnail(pub_record, workfile, context, thumbnail)

	return pub_record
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