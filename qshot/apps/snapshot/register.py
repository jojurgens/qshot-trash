import os, sys
import datetime as dt
import socket
import platform
import warnings
import qshot
import json
try:
	from yaml import safe_dump, safe_load
except ImportError:
	sys.path.append(qshot.ROOT_EXTERNAL)
	try:
		from yaml import safe_dump, safe_load
	except ImportError:
		safe_dump = None
	sys.path.pop(-1)

from qshot import Path, sdict
import qshot.api._base as api_base
import qshot.projectpaths.resolve_path2 as res
from qshot.thumbnail import DEFAULT_THUMBNAILS, DEFAULT_THUMBNAIL_FILES
import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))

class WriteMeta(object):
	_log = LOG

	def __init__(self, sourcefile,
	             snapshot_compressed,
	             extra_files=None,
	             snapshot_dir='',
	             message='',
	             screengrab_path = '',
	             #thumbnail_data = None,
	             default_screengrab = False,
	             #projectfile = None
	             metadata = None
	             ):
		self._log.info('')
		self._sourcefile = Path(sourcefile).fslash
		self._extra_files = extra_files
		self._metadata = metadata
		#self._projectfile = projectfile
		snapshot_compressed = Path(snapshot_compressed)
		self._snapshot_dir = (Path(snapshot_dir)
		                      if snapshot_dir else snapshot_compressed.parent)
		self._snapshot_dir = self._snapshot_dir.fslash
		snapshot_dir_base = unicode(self._snapshot_dir.replace(self._sourcefile.parent+'/', ''))

		userdata = self._get_user()
		##f os.getenv('PROJECT_DIR'):
		projectdir = os.getenv('PROJECTDIR','').replace('\\','/')
		#path_base = strip_projectdir(projectdir, self._sourcefile.parent)
		##else:
		##	projectdir = path_base = ''

		self.data = {
		    'filename':       self._sourcefile.name,
		    #'path_base':      path_base,# may still be full path. Fixed with db query later on
		    'path_full':      self._sourcefile, # full path including filename, for compatibility with ProjectFile.code
		    #'projectdir':     projectdir,
		    'message':        message,
		    'user':           userdata,
		    'code':           '%s/%s' % (self._sourcefile.name, self._snapshot_dir.name),
		    'snapshot_file':  Path(snapshot_compressed).name,
		    'snapshot_dir':   snapshot_dir_base,
		    #'screengrab_path':self.paths.screengrab_path,
		    #'snapshot_date':  self.paths.snapshot_date,
		    'sourcefile_date': self._get_filedate(self._sourcefile),
		    'snapshot_date':   self._get_filedate(snapshot_compressed),
		    'qshot_version':   qshot.__detailed_version__,
		    'snapshot':       True,
		    'publish':        False,
		    'default_screengrab': default_screengrab,
		    'qshot_version':  qshot.__detailed_version__,
		    'environment':   {
		        'os':             platform.platform(),
		        'hostname':       socket.gethostname(),
		        'login_name':     os.getenv('USERNAME', os.getenv('USER','')),
		        'python_version': sys.version,
		        'python_exe':     sys.executable},
		    'project': None,
		    'entity': {},
		    'projectfile': {},
		    'link_type':      '',
		    'link_code':      '',
		    'step':           '',
		    'data':           {},
		    'metadata':       metadata,
		    'software':       '',
		}
		if self._extra_files:
			self.data['extra_files'] = self._extra_files


		# 2.2.1 Fix:
		# Cheap hack to pass along Context from  qload `register_new_workfile` (without chabing any code between)
		if self._context:
			#projectname, entity_code, entity_type, step =\
			#    (self._context.project['code'], self._context.entity['code'],
			#     self._context.entity_type, self._context.step)
			self.data['project'] = self._context.project['_HASH']
			self.data['entity'] = self._context.entity['_HASH']
			self.data['link_type'] = self._context.entity_type
			self.data['link_code'] = self._context.entity['code']
			self.data['step'] = str(self._context.step)
		else:
			# Attempt to extract entity info from path. This may very well
			# fail with paths that are not totally Qvisten standard, so using
			# a proper Context instance is always better
			projectname, entity_code, entity_type, step = self._entities_from_path()

			if projectname:
				self.data['project'] = {'code': projectname}

			if entity_code:
				self.data['entity'] = {'code': entity_code, 'type': entity_type}
				self.data['link_type'] = entity_type
				self.data['link_code'] = entity
				self.data['step'] = step
		#else:
		#	self.data.update(dict((x,None) for x in ('entity','link_type','link_code','step')))

		if self._sourcefile.ext2=='ma':
			self.data['software'] = 'Maya' # in case we can't extract the exact version
			mayainfo = self._extract_maya_info()
			if mayainfo:
				self.data['data']['maya'] = mayainfo
				self.data['software'] = mayainfo['fileInfo'].get('product','')

				if not self.data['step'] and entity_type == 'Sequence':
					# We should be able to etract step for layout/block/anim from Maya FileInfo
					self.data['step'] = mayainfo.get('fileInfo',{}).get('step').lower()


##		(self._project, self._entity,
##		 self.data['step'], resolve_error) =  self._entities_from_path()
##		if resolve_error:
##			self.data['resolve_error'] = resolve_error

	def _entities_from_path(self):
		self._log.nag('')
		project, entity, entity_type, projectname, entity_code, step = {}, {}, '', '', ''
		try:
			# This is total shit, waiting for the big .config folder refactor
			projectname = unicode(res.project(self._sourcefile)) # os.getenv('PROJECT_DIR')
			if res.is_asset(self._sourcefile):
				entity_code   = unicode(res.asset(self._sourcefile))
				entity_type = 'Asset'
				step = unicode(res.asset_step(self._sourcefile))
			elif res.is_shot(self._sourcefile):
				entity_code = unicode(res.shot(self._sourcefile))
				entity_type = 'Shot'
				if '/comp/' in self._sourcefile:
					step = 'comp'
			elif res.is_sequence(self._sourcefile):
				entity_code = res.sequence(self._sourcefile)
				entity_type = 'Sequence'
		except Exception as err:
			print('ERROR - _entities_from_path:',repr(err))
			return project, entity, entity_type, step, repr(err)
		return project, entity, entity_type, step

	def _get_filedate(self, path):
		self._log.nag('')
		if path.exists():
			return path.modified().datetime
		return None

	def _extract_maya_info(self):
		self._log.nag('')
		import qshot.programs.maya.scene.read_ascii as read
		import qshot.programs.maya.scene.scene as scene
		references = read.readReferences(self._sourcefile)
		if references:
			references = sorted(set([unicode(x['path']).replace('//','/')
			                         for x in references.values()]))
		maya_info = {
	        'range': read.readRange(self._sourcefile),
	        'fileInfo': scene.FileInfoRead(self._sourcefile).all(),
	        'references': references,
		    'shots': [],
		}
		if qshot.MAYA:
			if 1:
				# Almost sam as publish_shots._maya_cache_to_cutlist
				keys = ('audio', 'published', 'qshotVersion', 'ratio')

				map_keys = [
			        ('sequenceStartFrame', 'edit_in'),
			        ('sequenceEndFrame',   'edit_out'),
			        ('currentCamera','camera'),
			        ('startFrame',   'cut_in'),
			        ('endFrame',     'cut_out'),
			        ('ratio',        'aspect_ratio'),
			        ('shotName',     'shotName'),
			        ('sceneName',    'sceneName'),
			        ('hResolution',  'height'),
			        ('shotName',     'code'),
			        ('audio_path',    'audio'), # deprecate audioPath
			        ('qshot_audio_offset', 'audio_offset') # audio_start
			    ]

				import qshot.programs.maya.commands as qcm
				shots = qcm.getAllShotData()
				shotdata = []
				for s in shots:
					data = {}
					for k in keys:
						if k in s:
							data[k] = s[k]

					for maya_key, qshot_key in map_keys:
						if maya_key in s:
							data[qshot_key] = s[maya_key]

					for k,v in data.items():
						if not isinstance(data[k], (int,long,float)):
							data[k] = str(data[k])

					maya_info['shots'].append(data)
			#except:
			#	pass
		return maya_info
		##except Exception as err:
		##	print repr(err)
		##	maya_info = None
		##return None

	def _get_user(self):
		self._log.nag('')
		try:
			user_record = qshot.LoggedInUser.user
			userdata = dict((k, user_record[k])
		                    for k in ('id','code','name','shortname'))
		except Exception as err:
			print repr(err)
			userdata = None
			user_record = None
		return userdata

	def _entities_from_path(self):
		self._log.nag('')
		projectname, entity_code, entity_type, step = ('', '', '', '')
		if 1:
			# This is total shit, waiting for the big .config folder refactor
			projectname = unicode(res.project(self._sourcefile))
			if res.is_asset(self._sourcefile):
				entity_code   = unicode(res.asset(self._sourcefile))
				entity_type = 'Asset'
				step = unicode(res.asset_step(self._sourcefile))
			elif res.is_shot(self._sourcefile):
				entity_code = unicode(res.shot(self._sourcefile))
				entity_type = 'Shot'
				if '/comp/' in self._sourcefile:
					step = 'comp'
			elif res.is_sequence(self._sourcefile):
				entity_code = res.sequence(self._sourcefile)
				entity_type = 'Sequence'
				if '/light/' in self._sourcefile:
					step = 'light'
		#except Exception as err:
		#	print('ERROR - _entities_from_path:',repr(err))
		return projectname, entity_code, entity_type, step

	def json_data(self, data=None):
		self._log.nag('')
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
		self._log.debug('')
		json_file = json_file or self._snapshot_dir / 'snapshot.json'
		yaml_file = yaml_file or self._snapshot_dir / 'snapshot.yml'
		data = self.json_data(self.data)
		if json:
			_write_json(data, json_file)
		if yaml:
			_write_yaml(data, yaml_file)

		self.saved_data = data
		self.json_file = json_file
		self.yaml_file = yaml_file
		return data, json_file, yaml_file


class RegisterDb(object):
	_log = LOG

	def __init__(self, data, screengrab_path, thumbnail_data,
	             json_path, yaml_path, lazy=False):
		self._log.info('')
		self.metadata = data
		self._screengrab_path = screengrab_path
		self._thumbnail_data = thumbnail_data
		self._project = None
		self._entity = None
		self._scene = None
		self._projectfile = None
		self._json_path = json_path
		self._yaml_path = yaml_path
		if not lazy:
			self.main()

	def main(self):
		self._log.debug('')
		from qshot.sql.model import PublishEvent
		metadata = self.metadata
		# todo: Everything should use forward slash
		self.dbdata =  {}
		for k in ['code',
		          #'data',
		          #'default_screengrab',
		          #'entity',
		          #'environment',
		          'filename',
		          'link_code',
		          'link_type',
		          'message',
		          'path_full',
		          #'project',
		          #'projectfile',
		          'publish',
		          'qshot_version',
		          'snapshot',
		          'snapshot_date',
		          'snapshot_dir',
		          'snapshot_file',
		          'software',
		          'sourcefile_date',
		          'step',
		          #'user'
		          ]:
			self.dbdata[k] = metadata.get(k)
##		              dict(#projectfile      = self._sourcefile,
##		                   filename        = metadata['filename'],
##		                   path_full       = metadata['path_full'],
##		                   snapshot_dir    = metadata['snapshot_dir'], # sql
##		                   snapshot_file   = metadata['snapshot_file'],
##		                   code            = metadata['code'],
##		                   message         = metadata['message'],
##		                   step            = metadata['step'],
##		                   #link_type       = 'Asset', #metadata['link_type']
##		                   #link_code       = metadata['entity']['code'],
##		                   #projectname     = metadata['project']['code'],
##		                   software        = metadata['software'],
##		                   sourcefile_date = metadata['sourcefile_date'],
##		                   snapshot_date   = metadata['snapshot_date'],
##		                   qshot_version   = qshot.__detailed_version__
##		                   )

		self._resolve_entities()

		self.dbdata['data'] = {'environment': metadata['environment']}
		if 'data' in metadata:
			self.dbdata['data'].update(metadata['data']) # hah - data data data!

		reconstruct_path = Path(self._project.path_root + \
		                        '/{path_base}/{snapshot_dir}/{snapshot_file}'.format(**self.dbdata))
		if not reconstruct_path.exists():
			warnings.warn('Zip File reconstruct_path: %s' % reconstruct_path)

		columns = PublishEvent._get_column_info()
		for k in self.dbdata.keys():
			if k not in columns:
				print 'NOT COLUMN', k

		publish_record = PublishEvent(**self.dbdata)
		publish_record.add_to_session()
		publish_record.commit()

		if self._screengrab_path:
			self._add_thumbnail(publish_record)
			publish_record.commit()

		self.publishevent = publish_record
		self.write_more_jsondata()
##		if projectname:
##			project = api.find('Project', code=projectname)
##			project = project[0] if project else None
##		if entity_code:
##			entity = api.find('Asset', code=entity_code, projectname=projectname)
##			entity = entity[0] if entity else None

	def _resolve_entities(self):
		"""
		Fetch database records for project and asset, seq or shot - as well as
		scene and projectfile where such exists. We currently use only the file
		paths to figure out which entities to get, which is far from perfect, but
		it will have to do for now.
		"""
		self._log.nag('')
		metadata, dbdata = self.metadata, self.dbdata
		if metadata.get('project'):
			self._project = api_base.resolve('Project', metadata['project']['code'])
			dbdata['project'] = self._project
			dbdata['path_base'] = self._get_basepath()
		else:
			dbdata['path_base'] = Path(metadata['path_full']).parent

		if metadata.get('entity'):
##			dbdata['link_type'] = metadata['link_type']
			self._entity = api_base.resolve(dbdata['link_type'],
		                                    metadata['entity']['code'],
		                                    project=self._project)
			if self._entity:
				if dbdata['link_type']=='Asset':
					dbdata['assets'] = [self._entity]
				elif dbdata['link_type']=='Shot':
					dbdata['shots'] = [self._entity]
				elif dbdata['link_type']=='Sequence':
					dbdata['sequences'] = [self._entity]

				if dbdata['link_type'] in ('Sequence','Shot'):
					# Maya files containing shots are logged as Scene, so try
					# to find the scene corresponding to current file
					scenename = res.scene(metadata['filename'])
					self._scene = api_base.resolve('Scene', scenename,
				                                   project = self._project,
				                                   errors='ignore')
					if self._scene:
						dbdata['scenes'] = [self._scene]
##				dbdata['link_code'] = self._entity.code

		# Attempt to add projectfile link, if it wasn't passed to this class.
		# There will be a lot of cases where either the projectfile hasn't been
		# registered, or the user is snapshotting an arbitrary file, but that
		# doesn't matter all that much
##		if not self._projectfile:
		self._projectfile  = api_base.resolve('ProjectFile',
	                                   self.metadata['path_full'],
	                                   precommit=False, errors='ignore')
		if self._projectfile:
			dbdata['files'] = [self._projectfile]

	def _add_thumbnail(self, publish_record):
		self._log.nag('')
		if self._thumbnail_data:
			# Thumbnail data has been passed to SnapShot class (usually when
			# registering a new ProjectFile), so just use that
			self._thumbnail_data.pop('thumbnail',None)
			self._thumbnail_data.pop('filmstrip',None)
			publish_record._thumbnail = str(self._thumbnail_data)

		elif self._screengrab_path and self._screengrab_path.exists():
			# fixme: We should use WriteMeta class to create the thumbnail - no point doing it here
			import qshot.thumbnail_party as thumb
			self._thumbnail_data = \
			    thumb.create_workfile_thumbnail(entity = publish_record,
			                                    projectname = self._project.get('code'),
			                                    entity_type = 'PublishEvent',
			                                    source = self._screengrab_path,
			                                    save_to_database = True)
		# Screw copying thumbnails to snapdir; we dont need them more places,
		# since any additional guis will just use Qshot thumbfile. Can always
		# create thumbnals later

		# The thumbnail is created for the PublishEvent record. We may want
		# to automatically show the latest thumbnail on the ProjectFile as well.
		# We won't do that yet, though, since user may have set nice thumbnails
		# manually already. So for now, only replace if ProjectFile has no
		# thumbnail or is using default thumbnail.
		if self._projectfile:
			workfile_thumb = self._projectfile.thumbnail
			if not workfile_thumb\
			   or ('maya_default_thumbnail' in workfile_thumb.get('thumbnail_source')
			       and workfile_thumb.get('thumbnail_source') != self._thumbnail_data.get('thumbnail_source')):
				# cheap hack for default thumbnails for now
				self._projectfile._thumbnail = publish_record._thumbnail

	def write_more_jsondata(self):
		self._log.debug('')
		metadata = self.metadata.copy()
		metadata['path_base'] = self.dbdata['path_base']

		for k,v in self.dbdata.items():
			if k not in metadata:
				print 'Not in meta:  ',k,v
		for k,v in metadata.items():
			if k not in self.dbdata:
				print 'Not in dbdata:',k,v

		metadata['publishevent'] = {
		    'type': 'PublishEvent',
		    'id': self.publishevent.id,
		    'code': self.publishevent.code}
		metadata['thumbnail'] = self.publishevent.thumbnail.get('thumbnail_path')

		if self._projectfile:
			metadata['projectfile'] = {'type': 'ProjectFile',
			                            'id': self._projectfile.id,
			                            'code': self._projectfile.code}

		if self._project:
			metadata['project'] = {'type': 'Project',
			                        'code': self._project['code'],
			                        'path_root': self._project['path_root'],
			                        'name': self._project['name'],
			                        'id':   self._project['id']}

		if self._entity:
			metadata['entity']['id'] = self._entity['id']
			metadata['link_type'] = self._entity['entity_type']
			metadata['link_code'] = self._entity['code']

		if self._scene:
			metadata['scene'] = {'type': 'Scene',
			                     'code': self._scene['code'],
			                     'id':   self._scene['id']}


		_write_json(metadata, self._json_path)
		_write_yaml(metadata, self._yaml_path)

	@qshot.catch_errors
	def _get_basepath(self):
		self._log.debug('')
		##if not projectdir:
		##	return path
		##projectdir = projectdir.replace('\\','/').replace('//','/')
		##path = path.replace('\\','/').path('//','/')
		##if not projectdir.endswith('/'):
		##	projectdir += '/'
		##return unicode(path.replace(projectdir, ''))
		filepath = Path(self.metadata['path_full'])
		if self._project:
			projdir, basepath = res.split_project(filepath.parent,
			                                      self._project['path_root'])
		else:
			projdir, basepath = res.split_project(filepath.parent)
		if basepath:
			return basepath
		else:
			return ''

##	def _resolve_entities(self):
##		import qshot.api as api
##		if projectname:
##			project = api.find('Project', code=projectname)
##			project = project[0] if project else None
##		if entity_code:
##			entity = api.find('Asset', code=entity_code, projectname=projectname)
##			entity = entity[0] if entity else None
##		return project, entity, step


def _write_json(data=None, filepath=''):
	LOG.debug('Write json file to %s' % filepath)
	with open(filepath, 'w') as f:
		json.dump(data, f, indent=4, sort_keys=True)

def _write_yaml(data, filepath='', errors='strict'):
	LOG.debug('Write yaml file to %s' % filepath)
	if safe_dump is not None:
		try:
			with open(filepath, 'w') as f:
				safe_dump(data, f, default_flow_style=False)
			return filepath
		except Exception as err:
			if errors=='warn':
				msg('Dumping Yaml failed: %s' % repr(err))
				print(msg); LOG.warn(msg)
			else:
				raise err

def _test_read_yaml(path):
	path = path or r'N:/kutoppen/footage/q001.0/anim/_snapshots/q001.0_s004.0_s007.0_anim.ma/2017-11-27_13.29.23/snapshot.yml'
	import yaml
	with open(path, 'r') as f:
		data = safe_load(f)
	path_template = '{project[path_root]}/{path_base}/{snapshot_dir}/{snapshot_file}'
	assert Path(path_template.format(**data)).exists()

if __name__=='__main__':
	ARGS = {
	    'tempfile': {
	        'snapshot_compressed': Path(r'N:\kutoppen\temp\jo\_snapshots\fisk_model.ma\2017-11-24_16.04.20\fisk_model.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\temp\jo\_snapshots\fisk_model.ma\2017-11-24_16.04.20'),
	        'sourcefile': Path(r'N:\kutoppen\temp\jo\fisk_model.ma')},

	    'klara_model': {
	        'snapshot_compressed': Path(r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-25_03.57.58\klara_model.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-25_03.57.58'),
	        'sourcefile': Path(r'N:\kutoppen\asset\char\klara\model\dev\klara_model.ma')},

	    'scene': {
	        'snapshot_compressed': Path(r"N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-27_13.29.23\q001.0_s004.0_s007.0_anim.ma.7z"),
	        'snapshot_dir': Path(r"N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-27_13.29.23"),
	        'sourcefile': Path(r"N:\kutoppen\footage\q001.0\anim\q001.0_s004.0_s007.0_anim.ma")},

	    'SHOT COMP DUR': {
	        'snapshot_compressed': Path(r'N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-25_15.23.20\q001.0_s004.0_s007.0_anim.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-25_15.23.20'),
	        'sourcefile': Path(r"N:\kutoppen\footage\q001.0\anim\q001.0_s004.0_s007.0_anim.ma")}
	    }

	meta = WriteMeta(**ARGS['scene'])
	saved_data, json_file, yaml_file = meta.save()
	print yaml_file

	reg = RegisterDb(data = saved_data,
	                 screengrab_path = '',
	                 thumbnail_data = None,
	                 json_path = json_file,
	                 yaml_path = yaml_file)

	_test_read_yaml(yaml_file)