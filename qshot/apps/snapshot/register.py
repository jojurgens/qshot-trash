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
	             #projectfile = None
	             ):
		self._sourcefile = Path(sourcefile)
		#self._projectfile = projectfile
		snapshot_compressed = Path(snapshot_compressed)
		self._snapshot_dir = (Path(snapshot_dir)
		                      if snapshot_dir else snapshot_compressed.parent)

		userdata = self._get_user()
		self.data = {
		    'sourcefile':     self._sourcefile.fslash.str, # db sourcefile - what if multi/folder?
		    'message':        message,
		    'user':           userdata,
		    'code':           '%s/%s' % (self._sourcefile.name, self._snapshot_dir.name),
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
		        'python_exe':     sys.executable},
		    'project': None,
		    'entity': {},
		    'projectfile': {},
		    'link_type':      '',
		    'link_code':      '',
		    'step':           '',
		    'data':           {},
		}

		project, entity, entity_type, step = self._entities_from_path()
		if project:
			self.data['project'] = {'code': project}

		if entity:
			self.data['entity'] = {'code': entity, 'type': entity_type}
			self.data['link_type'] = entity_type
			self.data['link_code'] = entity
			self.data['step'] = step

		if self._sourcefile.ext2=='ma':
			self.data['software'] = 'Maya' # in case we can't extract the exact version
			mayainfo = self._extract_maya_info()
			if mayainfo:
				self.data['data']['maya'] = mayainfo
				self.data['software'] = mayainfo['fileInfo'].get('product','')

##		(self._project, self._entity,
##		 self.data['step'], resolve_error) =  self._entities_from_path()
##		if resolve_error:
##			self.data['resolve_error'] = resolve_error

	def _entities_from_path(self):
		project, entity, entity_type, projectname, entity_code, step = {}, {}, '', '', ''
		try:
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
		except Exception as err:
			print('ERROR - _entities_from_path:',repr(err))
			return project, entity, entity_type, step, repr(err)
		return project, entity, entity_type, step

	def _get_filedate(self, path):
		if path.exists():
			return path.modified().datetime
		return None

	def _extract_maya_info(self):
		##try:
		import qshot.programs.maya.scene.read_ascii as read
		import qshot.programs.maya.scene.scene as scene
		references = read.readReferences(self._sourcefile)
		if references:
			references = sorted(set([unicode(x['path']).replace('//','/')
			                         for x in references.values()]))
		maya_info = {
	        'range': read.readRange(self._sourcefile),
	        'fileInfo': scene.FileInfoRead(self._sourcefile).all(),
	        'references': references}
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

	def _entities_from_path(self):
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
		#except Exception as err:
		#	print('ERROR - _entities_from_path:',repr(err))
		return projectname, entity_code, entity_type, step

	def json_data(self, data=None):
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
		json_file = json_file or self._snapshot_dir / 'snapshot.json'
		yaml_file = yaml_file or self._snapshot_dir / 'snapshot.yaml'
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
	def __init__(self, data, screengrab_path, thumbnail_data,
	             json_path, yaml_path, lazy=False):
		self.data = data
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
		from qshot.sql.model import PublishEvent
		metadata = self.data
		# todo: Everything should use forward slash
		dbdata = dict(#projectfile      = self._sourcefile,
		              snapshot_dir    = metadata['snapshot_dir'], # sql
		              snapshot_file   = metadata['snapshot_file'],
		              code            = metadata['code'],
		              message         = metadata['message'],
		              #link_type       = 'Asset', #metadata['link_type']
		              #link_code       = metadata['entity']['code'],
		              #projectname     = metadata['project']['code'],
		              software        = metadata['software'],
		              sourcefile      = metadata['sourcefile'],
		              sourcefile_date = metadata['sourcefile_date'],
		              snapshot_date   = metadata['snapshot_date'],
		              qshot_version   = qshot.__detailed_version__
		              )

		self._resolve_entities(metadata, dbdata)

		dbdata['data'] = {'environment': metadata['environment']}
		if 'data' in metadata:
			dbdata['data'].update(metadata['data']) # hah - data data data!

		columns = PublishEvent._get_column_info()
		for k in dbdata.keys():
			if k not in columns:
				print 'NOT COLUMN', k

		publish_record = PublishEvent(**dbdata)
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

	def _resolve_entities(self, metadata, dbdata):
		"""
		Fetch database records for project and asset, seq or shot - as well as
		scene and projectfile where such exists. We currently use only the file
		paths to figure out which entities to get, which is far from perfect, but
		it will have to do for now.
		"""
		if metadata.get('project'):

			self._project = api_base.resolve('Project', metadata['project']['code'])
			dbdata['project'] = self._project
			dbdata['path_base'] = self._get_basepath()
		else:
			dbdata['path_base'] = metadata['sourcefile']

		if metadata.get('entity'):
			dbdata['link_type'] = metadata['link_type']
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
					scenename = res.scene(metadata['sourcefile'])
					self._scene = api_base.resolve('Scene', scenename,
				                                   project = self._project,
				                                   errors='ignore')
					if self._scene:
						dbdata['scenes'] = [self._scene]

		# Attempt to add projectfile link, if it wasn't passed to this class.
		# There will be a lot of cases where either the projectfile hasn't been
		# registered, or the user is snapshotting an arbitrary file, but that
		# doesn't matter all that much
		##if not self._projectfile:
		self._projectfile  = api_base.resolve('ProjectFile',
	                                   self.data['sourcefile'],
	                                   precommit=False, errors='ignore')
		if self._projectfile:
			dbdata['files'] = [self._projectfile]

	def _add_thumbnail(self, publish_record):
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
		self.data = self.data.copy()
		self.data['publishevent'] = {
		    'type': 'PublishEvent',
		    'id': self.publishevent.id,
		    'code': self.publishevent.code}
		self.data['thumbnail'] = self.publishevent.thumbnail.get('thumbnail_path')

		if self._projectfile:
			self.data['projectfile'] = {'type': 'ProjectFile',
			                            'id': self._projectfile.id,
			                            'code': self._projectfile.code}

		if self._project:
			self.data['project'] = {'type': 'Project',
			                        'code': self._project['code'],
			                        'name': self._project['name'],
			                        'id':   self._project['id']}

		if self._entity:
			self.data['link_type'] = self._entity['entity_type']
			self.data['link_code'] = self._entity['code']

		if self._scene:
			self.data['scene'] = {'type': 'Scene',
			                      'code': self._scene['code'],
			                      'id':   self._scene['id']}

		_write_json(self.data, self._json_path)
		_write_yaml(self.data, self._yaml_path)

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
	with open(filepath, 'w') as f:
		json.dump(data, f, indent=4, sort_keys=True)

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


if __name__=='__main__':
	ARGS = {
	    'tempfile': {
	        'default_screengrab': True,
	        'message': u'',
	        'screengrab_path': '',
	        'snapshot_compressed': Path(r'N:\kutoppen\temp\jo\_snapshots\fisk_model.ma\2017-11-24_16.04.20\fisk_model.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\temp\jo\_snapshots\fisk_model.ma\2017-11-24_16.04.20'),
	        'sourcefile': Path(r'N:\kutoppen\temp\jo\fisk_model.ma')},

	    'klara_model': {
	        'default_screengrab': True,
	        'message': u'analsex',
	        'screengrab_path': '',
	        'snapshot_compressed': Path(r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-25_03.57.58\klara_model.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\asset\char\klara\model\dev\_snapshots\klara_model.ma\2017-11-25_03.57.58'),
	        'sourcefile': Path(r'N:\kutoppen\asset\char\klara\model\dev\klara_model.ma')},

	    'shot': {
	        'default_screengrab': None,
	        'message': '',
	        'screengrab_path': '',
	        'snapshot_compressed': Path(r'N:\kutoppen\footage\q001.0\shots\q001.0_s001.0\comp\_snapshots\q001.0_s001.0_comp_v001_jj.nk\2017-11-25_14.12.54\q001.0_s001.0_comp_v001_jj.nk.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\footage\q001.0\shots\q001.0_s001.0\comp\_snapshots\q001.0_s001.0_comp_v001_jj.nk\2017-11-25_14.12.54'),
	        'sourcefile': Path(r'N:\kutoppen\footage\q001.0\shots\q001.0_s001.0\comp\q001.0_s001.0_comp_v001_jj.nk')},

	    'scene': {
	        'snapshot_compressed': Path(r'N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-25_15.23.20\q001.0_s004.0_s007.0_anim.ma.7z'),
	        'snapshot_dir': Path(r'N:\kutoppen\footage\q001.0\anim\_snapshots\q001.0_s004.0_s007.0_anim.ma\2017-11-25_15.23.20'),
	        'sourcefile': Path(r'N:\kutoppen\footage\q001.0\anim\q001.0_s004.0_s007.0_anim.ma')}
	    }

	meta = WriteMeta(**ARGS['scene'])
	saved_data, json_file, yaml_file = meta.save()
	print yaml_file

	reg = RegisterDb(data = saved_data,
	                 screengrab_path = '',
	                 thumbnail_data = None,
	                 json_path = json_file,
	                 yaml_path = yaml_file)
	print yaml_file