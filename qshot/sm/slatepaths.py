<<<<<<< HEAD
"""
The paths module constructs all output paths for files and folders, as well
as some editorial and comp files.

With the exception of seq_audio and shot_audio, this does not do any database
access to look for the actual path to a SHOT_BASED, so it won't work with takes that
have been created directly with DragonFrame, rather than QTake. ::

    get_paths('kardemommeby',
	          'myslate',
               layer='beauty',
               takenum=1)

+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|             key | value                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|      backup_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_backup                                                                                                                                                                                                                                                                                                                                                                          |
|      dgn_parent | N:/kardemommeby/feature/output/shoot                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|           drive | N:/                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
|    exposure_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1                                                                                                                                                                                                                                                                                                                                                                              |
|  exposure_dir_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i                                                                                                                                                                                                                                                                                                                                                                             |
|   exposure_name | myslate_beauty-t1_X1                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| exposure_name_x | myslate_beauty-t1_X%i                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|    exposure_num | 1                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        feed_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed                                                                                                                                                                                                                                                                                                                                                                            |
|     footage_dir | N:/kardemommeby/feature/footage                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|           frame | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1/myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                 |
|      frame_feed | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/feed_myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                          |
| frame_feed_name | feed_myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        frame_hq | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                            |
|      frame_hq_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                           |
|      frame_name | myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|    frame_name_x | myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                             |
|         frame_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i/myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                               |
|          hq_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq                                                                                                                                                                                                                                                                                                                                                                         |
|           layer | beauty                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
|       plate_dir | N:/kardemommeby/feature/output/shoot/plate                                                                                                                                                                                                                                                                                                                                                                                                                                |
|      plate_name | myslate_beauty_t1_X1.%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|    project_root | N:/kardemommeby/feature                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
|     projectname | kardemommeby                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|       scene_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn                                                                                                                                                                                                                                                                                                                                                                                                                          |
|      scene_name | myslate                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
|        take_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1                                                                                                                                                                                                                                                                                                                                                                                                   |
|       take_name | beauty-t1                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
|         takenum | 1                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        usd_file | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/rtshoot/camera.usda                                                                                                                                                                                                                                                                                                                                                                               |
|             xml | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/take.xml                                                                                                                                                                                                                                                                                                                                                                                          |
+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

"""
from __future__ import print_function
import time, re
import socket

import qshot
from qshot import odict
from qshot.lib.qpath import Path2 as Path

ROOT = 'N:/kardemommeby/feature'
SLATE_DIR_KRSAND = 'G:/My Drive/dragonframe'
if socket.gethostname().lower()=='stasjon109':
	SLATE_DIR_KRSAND = 'G:/.shortcut-targets-by-id/1wrtXa7W3JnURfPxE5h5o2PNeVJWpMaRV/Dragonframe'
SLATE_DIR_OSLO = ROOT + '/output/shoot'
SLATE_DIR_LOCAL = 'D:/LocalShoot'
OSLO = qshot._KARDEMOMME_FIXES

FULLRES_FORMAT = 'cr2' # nef, tif etc

class PathEntry(Path):
	def __new__(cls, template='', *args, **kwargs):
		pth = template.format(**kwargs)
		return unicode.__new__(cls, pth)

	def __init__(self, template, category='', **kwargs):
		self.template = template
		self._template_args = {}
		for k in kwargs:
			if '{%s}' % k in kwargs:
				self._template_args[k] = kwargs[k]
		super(PathEntry, self).__init__(self, backslash=False)

class SlatePaths(odict):
	def __init__(self,
				 arg = '',
				 slatecode = '',
				 layer = '',
				 takenum = 1,
				 exposure_num = 1,
				 #dragon_only = False,
				 local_shoot = None,
				 hostname = '',
				 moved = None,
				 dgn_parent = '',
				 oslo = qshot._LOCATION=='oslo'):
		self._keys = []
		self._initial_args = locals().copy()
		args = self.__dict__
		if oslo is None:
			oslo = not socket.gethostname().lower().startswith('kr')

		if not isinstance(arg, basestring):
			projectname = arg['projectname']
			slatecode = arg['code']
			if not hostname:
				hostname = arg.get('hostname', socket.gethostname())
			#if moved is None:
			#	moved = arg['moved']
			if local_shoot is None:
				local_shoot = arg['local_shoot']
		else:
			projectname = arg
		if not isinstance(slatecode, basestring):
			slatecode = slatecode['code']

		#if moved:
		#	local_shoot = False
		#del arg, moved

		self.projectname = projectname
		self.layer = layer
		self.takenum = takenum
		self.exposure_num = exposure_num
		del projectname, takenum, exposure_num #  layer,

		##args = odict()
		#for k, v in locals().items():
		#	if k not in ('args', '_initial_args'):
		#		self[k] = v
		#del k, v

		self.scene_name = slatecode
		self.slate_name = slatecode

		# qvisten dgn_parent dir
		self.drive          = 'N:/' # momme hacking
		self.project_root   = '{drive}{projectname}/feature'.format(**args)

		# qvisten pipeline specific
		# seq/shot
		# The seq and shot templates are defined in projectpaths as well, but we're
		# kind'a refactoring this, you know
		self.footage_dir   = '{project_root}/footage'.format(**args)

		# --------------------------------------------------------------------------
		# dragon scenefolder dgn_parent
		#if local_shoot and hostname and hostname.lower() != gethostname().lower():
		#	self.dgn_parent = LOCAL_ROOT_UNC % (hostname, projectname)
		#elif local_shoot:
		#	self.dgn_parent = SLATE_DIR.format(project=projectname)
		#elif SHOT_BASED:
		#	self.dgn_parent = '{shot_dir}/SLATES'.format(**args)
		#else:
		#	self.dgn_parent = '{project_root}/footage/slates/{slate_name}'.format(**args)
		self.dgn_parent = SLATE_DIR
		# general dragon stuff
		self.scene_dir  = '{dgn_parent}/{scene_name}.dgn'.format(**args)
		#self._scene_dir = PathEntry('{dgn_parent}/{scene_name}.dgn', 'dragon', **args)

		if layer:
			self.take_name  = '{layer}-t{takenum:01d}'.format(**args)
			#self._take_name = PathEntry('{layer}-t{takenum:01d}', 'dragon', **args)
		else:
			self.take_name  = '{takenum:01d}'.format(**args)

		self.take_dir   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)
		self.usd_file   = '{take_dir}/rtshoot/camera.usda'.format(**args)

		# Note: we're phasing out any use of X1 in exposure name and paths - use X%i instead
		# exposure
		self.exposure_name  = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)
		self.exposure_name_x= '{scene_name}_{take_name}_X%i'.format(**args)
		self.exposure_dir   = '{take_dir}/{exposure_name}'.format(**args)
		self.exposure_dir_x = '{take_dir}/{exposure_name_x}'.format(**args)

		# backup
		self.backup_dir     = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)

		# feed
		self.feed_dir       = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)

		# hq
		self.hq_dir         = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)

		# filenames
		self.frame_name     = '{exposure_name}_%04d.%s'.format(**args)
		self.frame          = '{exposure_dir}/{frame_name}'.format(**args)

		self.frame_x        =  self.frame.replace('X1','X%i')
		self.frame_name_x   =  self.frame_name.replace('X1','X%i')

		self.frame_feed_name= 'feed_{slate_name}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
		self.frame_feed     = '{feed_dir}/{frame_feed_name}'.format(**args)

		self.frame_hq       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)
		self.frame_hq_x     =  self.frame_hq.replace('X1','X%i')

		self.plate_dir      = '{dgn_parent}/plate'.format(**args)
		self.plate_name     = '{slate_name}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)

		self.xml            = self.take_dir + '/take.xml'


		for k,v in args.items():
			if isinstance(v, str) and '/' in v:
				args[k] = Path(v)

		#self.__dict__['_args'] = {
		#	'machine': hostname,
		#	'local_shoot': local_shoot,

		for k in ('_initial_args', 'args', '_cache_accessed', 'dont_use_db',
				  'local_shoot', 'machine', 'use_path_cache'):
			args.pop(k, None)
		#if 'dev' in __file__:
		#	return SlatePaths(args.__dict__)
		args

def get_paths(*args, **kwargs):
	return SlatePaths(*args, **kwargs)

def _get_paths_from_take(take):
	from qshot import api
	slate = api.find_one('Slate', id=take['slate_id'])
	pth = get_paths(slate, layer=take['layer'], takenum=take['takenum'])
	return pth

def paths_table(paths):
	from qshot.lib.prettytable import PrettyTable
	t = PrettyTable(['key', 'value'])
	t.align['key'] = 'r'
	t.align['value'] = 'l'
	for k in sorted(paths):
		t.add_row((k, str(paths[k])))
	return t

def _test_slatepaths():
	pth = get_paths('kardemommeby', 'myslate',
					layer='beauty', takenum=1,
					local_shoot=True)

	EXPECT = {
		'backup_dir':     SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_backup',
		'dgn_parent':     SLATE_DIR + '',
		'drive':          'N:/',
		'exposure_dir':   SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1',
		'exposure_dir_x': SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i',
		'feed_dir':       SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed',
		'footage_dir':    'N:/kardemommeby/feature/footage',
		'frame':          SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1/myslate_beauty-t1_X1_%04d.%s',
		'frame_feed':     SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_hq':       SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X1_%04d.%s',
		'frame_hq_x':     SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X%i_%04d.%s',
		'frame_x':        SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i/myslate_beauty-t1_X%i_%04d.%s',
		'hq_dir':         SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq',
		'plate_dir':      SLATE_DIR + '/plate',
		'project_root':  'N:/kardemommeby/feature',
		'scene_dir':      SLATE_DIR + '/myslate.dgn',
		'take_dir':       SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1',
		'usd_file':       SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/rtshoot/camera.usda',
		'xml':            SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/take.xml',

		'exposure_name':   'myslate_beauty-t1_X1',
		'exposure_name_x': 'myslate_beauty-t1_X%i',
		'exposure_num':    1,
		'frame_feed_name': 'feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_name':      'myslate_beauty-t1_X1_%04d.%s',
		'frame_name_x':    'myslate_beauty-t1_X%i_%04d.%s',
		#'hostname':        '',
		'layer':           'beauty',
		'plate_name':      'myslate_beauty_t1_X1.%04d.%s',
		'projectname':     'kardemommeby',
		'scene_name':      'myslate',
		'slate_name':      'myslate',
		#'slatecode':       'myslate',
		'take_name':       'beauty-t1',
		'takenum':         1

	}
	wrongnesses = []
	for k , v in EXPECT.items():
		if pth[k] != v:
			print("%s = %s - expected %s" % (k, pth[k], v))
	if wrongnesses:
		raise AssertionError('%i wrongnesses' % len(wrongnesses))
	return pth


if __name__=='__main__':
	pth = _test_slatepaths()
=======
"""
The paths module constructs all output paths for files and folders, as well
as some editorial and comp files.

With the exception of seq_audio and shot_audio, this does not do any database
access to look for the actual path to a SHOT_BASED, so it won't work with takes that
have been created directly with DragonFrame, rather than QTake. ::

    get_paths('kardemommeby',
	          'myslate',
               layer='beauty',
               takenum=1)

+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|             key | value                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|      backup_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_backup                                                                                                                                                                                                                                                                                                                                                                          |
|      dgn_parent | N:/kardemommeby/feature/output/shoot                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|           drive | N:/                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
|    exposure_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1                                                                                                                                                                                                                                                                                                                                                                              |
|  exposure_dir_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i                                                                                                                                                                                                                                                                                                                                                                             |
|   exposure_name | myslate_beauty-t1_X1                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| exposure_name_x | myslate_beauty-t1_X%i                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|    exposure_num | 1                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        feed_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed                                                                                                                                                                                                                                                                                                                                                                            |
|     footage_dir | N:/kardemommeby/feature/footage                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|           frame | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1/myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                 |
|      frame_feed | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/feed_myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                          |
| frame_feed_name | feed_myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        frame_hq | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                            |
|      frame_hq_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                           |
|      frame_name | myslate_beauty-t1_X1_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|    frame_name_x | myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                             |
|         frame_x | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i/myslate_beauty-t1_X%i_%04d.%s                                                                                                                                                                                                                                                                                                                                               |
|          hq_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq                                                                                                                                                                                                                                                                                                                                                                         |
|           layer | beauty                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
|       plate_dir | N:/kardemommeby/feature/output/shoot/plate                                                                                                                                                                                                                                                                                                                                                                                                                                |
|      plate_name | myslate_beauty_t1_X1.%04d.%s                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|    project_root | N:/kardemommeby/feature                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
|     projectname | kardemommeby                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
|       scene_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn                                                                                                                                                                                                                                                                                                                                                                                                                          |
|      scene_name | myslate                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
|        take_dir | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1                                                                                                                                                                                                                                                                                                                                                                                                   |
|       take_name | beauty-t1                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
|         takenum | 1                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|        usd_file | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/rtshoot/camera.usda                                                                                                                                                                                                                                                                                                                                                                               |
|             xml | N:/kardemommeby/feature/output/shoot/myslate.dgn/myslate_Take_beauty-t1/take.xml                                                                                                                                                                                                                                                                                                                                                                                          |
+-----------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

"""
from __future__ import print_function
import time, re
from socket import gethostname

import qshot
from qshot import odict
from qshot.lib.qpath import Path2 as Path
from qshot.config import drives, SYMLINK, TAKES_IN_SHOTDIR

##if qshot._LOCATION=='oslo':
##	SLATE_DIR = r'N:/kardemommeby/footage/dragonframe/qshot_tests'
##else:
if gethostname().lower().startswith('kr'):
	SLATE_DIR = 'G:/My Drive/dragonframe'
elif gethostname().lower()=='stasjon109':
	SLATE_DIR = 'G:/.shortcut-targets-by-id/1wrtXa7W3JnURfPxE5h5o2PNeVJWpMaRV/Dragonframe'
else:
	SLATE_DIR = r'N:/kardemommeby/feature/output/shoot'
SLATE_DIR_LOCAL = 'D:/LocalShoot'

FULLRES_FORMAT = 'cr2' # nef, tif etc
TAKE_PADDING = 1
ROOT = 'N:/kardemommeby/feature'

class PathEntry(Path):
	def __new__(cls, template='', *args, **kwargs):
		pth = template.format(**kwargs)
		return unicode.__new__(cls, pth)

	def __init__(self, template, category='', **kwargs):
		self.template = template
		self._template_args = {}
		for k in kwargs:
			if '{%s}' % k in kwargs:
				self._template_args[k] = kwargs[k]
		super(PathEntry, self).__init__(self, backslash=False)

class SlatePaths(odict):
	def __init__(self,
				 arg = '',
				 slatecode = '',
				 layer = '',
				 takenum = 1,
				 exposure_num = 1,
				 #dragon_only = False,
				 local_shoot = True,
				 hostname = '',
				 moved = False):
		self._keys = []
		self._initial_args = locals().copy()
		args = self.__dict__

		if not isinstance(arg, basestring):
			projectname = arg['projectname']
			slatecode = arg['code']
			if not hostname:
				hostname = arg.get('hostname', gethostname())
			if moved is None:
				moved = arg['moved']
		else:
			projectname = arg
		if not isinstance(slatecode, basestring):
			slatecode = slatecode['code']

		if moved:
			local_shoot = False
		del arg, moved

		self.projectname = projectname
		self.layer = layer
		self.takenum = takenum
		self.exposure_num = exposure_num
		del projectname, takenum, exposure_num

		self.scene_name = slatecode
		self.slate_name = slatecode

		# qvisten dgn_parent dir
		self.drive          = 'N:/' # momme hacking
		self.project_root   = '{drive}{projectname}/feature'.format(**args)
		self.footage_dir   = '{project_root}/footage'.format(**args)

		# --------------------------------------------------------------------------
		if dgn_parent:
			self.dgn_parent = dgn_parent
		elif local_shoot:
			# FixMe - unc paths
			self.dgn_parent = SLATE_DIR_LOCAL
		elif oslo:
			self.dgn_parent = SLATE_DIR_OSLO
		else:
			self.dgn_parent = SLATE_DIR_KRSAND

		# general dragon stuff
		self.scene_dir  = '{dgn_parent}/{scene_name}.dgn'.format(**args)

		if layer:
			self.take_name  = '{layer}-t{takenum:01d}'.format(**args)
		else:
			self.take_name  = '{takenum:01d}'.format(**args)

		self.take_dir   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)
		self.usd_file   = '{take_dir}/rtshoot/camera.usda'.format(**args)

		# exposure
		# Note: we're phasing out any use of X1 in exposure name and paths - use X%i instead
		self.exposure_name  = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)
		self.exposure_name_x= '{scene_name}_{take_name}_X%i'.format(**args)
		self.exposure_dir   = '{take_dir}/{exposure_name}'.format(**args)
		self.exposure_dir_x = '{take_dir}/{exposure_name_x}'.format(**args)

		# backup
		self.backup_dir     = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)

		# feed
		self.feed_dir       = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)

		# hq
		self.hq_dir         = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)

		# filenames
		self.frame_name     = '{exposure_name}_%04d.%s'.format(**args)
		self.frame          = '{exposure_dir}/{frame_name}'.format(**args)

		self.frame_x        =  self.frame.replace('X1','X%i')
		self.frame_name_x   =  self.frame_name.replace('X1','X%i')

		self.frame_feed_name= 'feed_{slate_name}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
		self.frame_feed     = '{feed_dir}/{frame_feed_name}'.format(**args)

		self.frame_hq       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)
		self.frame_hq_x     =  self.frame_hq.replace('X1','X%i')

		self.plate_dir      = '{dgn_parent}/plate'.format(**args)
		self.plate_name     = '{slate_name}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)

		self.xml            = self.take_dir + '/take.xml'


		for k,v in args.items():
			if isinstance(v, str) and '/' in v:
				args[k] = Path(v)

		#self.__dict__['_args'] = {
		#	'machine': hostname,
		#	'local_shoot': local_shoot,

		for k in ('_initial_args', 'args', '_cache_accessed', 'dont_use_db',
				  'local_shoot', 'machine', 'use_path_cache'):
			args.pop(k, None)

	def __repr__(self):
		return '<SlatePaths %s at %s>' % (self.take_dir, hex(id(self)).upper().replace('X', 'x'))


def get_paths(*args, **kwargs):
	return SlatePaths(*args, **kwargs)

def _get_paths_from_take(take):
	from qshot import api
	slate = api.find_one('Slate', id=take['slate_id'])
	pth = SlatePaths(slate, layer=take['layer'], takenum=take['takenum'])
	return pth

def paths_table(paths):
	if isinstance(paths, SlatePaths):
		paths = paths.__dict__
	from qshot.lib.prettytable import PrettyTable
	t = PrettyTable(['key', 'value'])
	t.align['key'] = 'r'
	t.align['value'] = 'l'
	for k in sorted(paths):
		t.add_row((k, str(paths[k])))
	return t

def _test_slatepaths(local_shoot, slate_root):
	pth = get_paths('kardemommeby', 'myslate',
					layer='beauty', takenum=1,
					local_shoot=local_shoot)

	EXPECT = {
		'backup_dir':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_backup',
		'dgn_parent':     slate_root + '',
		'drive':          'N:/',
		'exposure_dir':   slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1',
		'exposure_dir_x': slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i',
		'feed_dir':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed',
		'footage_dir':    'N:/kardemommeby/feature/footage',
		'frame':          slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X1/myslate_beauty-t1_X1_%04d.%s',
		'frame_feed':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_hq':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X1_%04d.%s',
		'frame_hq_x':     slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq/myslate_beauty-t1_X%i_%04d.%s',
		'frame_x':        slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_X%i/myslate_beauty-t1_X%i_%04d.%s',
		'hq_dir':         slate_root + '/myslate.dgn/myslate_Take_beauty-t1/myslate_beauty-t1_feed/hq',
		'plate_dir':      slate_root + '/plate',
		'project_root':  'N:/kardemommeby/feature',
		'scene_dir':      slate_root + '/myslate.dgn',
		'take_dir':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1',
		'usd_file':       slate_root + '/myslate.dgn/myslate_Take_beauty-t1/rtshoot/camera.usda',
		'xml':            slate_root + '/myslate.dgn/myslate_Take_beauty-t1/take.xml',

		'exposure_name':   'myslate_beauty-t1_X1',
		'exposure_name_x': 'myslate_beauty-t1_X%i',
		'exposure_num':    1,
		'frame_feed_name': 'feed_myslate_beauty-t1_X1_%04d.%s',
		'frame_name':      'myslate_beauty-t1_X1_%04d.%s',
		'frame_name_x':    'myslate_beauty-t1_X%i_%04d.%s',
		#'hostname':        '',
		'layer':           'beauty',
		'plate_name':      'myslate_beauty_t1_X1.%04d.%s',
		'projectname':     'kardemommeby',
		'scene_name':      'myslate',
		'slate_name':      'myslate',
		#'slatecode':       'myslate',
		'take_name':       'beauty-t1',
		'takenum':         1

	}
	wrongnesses = []
	for k , v in EXPECT.items():
		if pth[k] != v:
			print("%s = %s - expected %s" % (k, pth[k], v))
	if wrongnesses:
		raise AssertionError('%i wrongnesses' % len(wrongnesses))
	return pth


if __name__=='__main__':
	if socket.gethostname().lower().startswith('kr-'):
		pth = _test_slatepaths(local_shoot=False, slate_root=SLATE_DIR_KRSAND)
	else:
		pth = _test_slatepaths(local_shoot=False, slate_root=SLATE_DIR_OSLO)
		print(paths_table(pth))

	pth_local = _test_slatepaths(local_shoot=True, slate_root=SLATE_DIR_LOCAL)
	print(paths_table(pth_local))