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
elif gethostname().lower()=='stasjon109---':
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

def get_paths(arg = '',
			  slatecode = '',
              layer = '',
              takenum = 1,
              exposure_num = 1,
              #dragon_only = False,
              local_shoot = True,
              hostname = False,
              moved = False):
	_initial_args = locals().copy()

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

	args = odict()
	for k, v in locals().items():
		if k not in ('args', '_initial_args'):
			args[k] = v
	del k, v

	args['scene_name'] = slatecode
	args['slate_name'] = slatecode

	# qvisten dgn_parent dir
	args['drive']          = 'N:/' # momme hacking
	args['project_root']   = '{drive}{projectname}/feature'.format(**args)

	# qvisten pipeline specific
	# seq/shot
	# The seq and shot templates are defined in projectpaths as well, but we're
	# kind'a refactoring this, you know
	args['footage_dir']   = '{project_root}/footage'.format(**args)

	# --------------------------------------------------------------------------
	# dragon scenefolder dgn_parent
	#if local_shoot and hostname and hostname.lower() != gethostname().lower():
	#	args['dgn_parent'] = LOCAL_ROOT_UNC % (hostname, projectname)
	#elif local_shoot:
	#	args['dgn_parent'] = SLATE_DIR.format(project=projectname)
	#elif SHOT_BASED:
	#	args['dgn_parent'] = '{shot_dir}/SLATES'.format(**args)
	#else:
	#	args['dgn_parent'] = '{project_root}/footage/slates/{slate_name}'.format(**args)
	args['dgn_parent'] = SLATE_DIR
	# general dragon stuff
	args['scene_dir']  = '{dgn_parent}/{scene_name}.dgn'.format(**args)
	#args['_scene_dir'] = PathEntry('{dgn_parent}/{scene_name}.dgn', 'dragon', **args)

	if layer:
		args['take_name']  = '{layer}-t{takenum:01d}'.format(**args)
		#args['_take_name'] = PathEntry('{layer}-t{takenum:01d}', 'dragon', **args)
	else:
		args['take_name']  = '{takenum:01d}'.format(**args)

	args['take_dir']   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)
	args['usd_file']   = '{take_dir}/rtshoot/camera.usda'.format(**args)

	# Note: we're phasing out any use of X1 in exposure name and paths - use X%i instead
	# exposure
	args['exposure_name']  = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)
	args['exposure_name_x']= '{scene_name}_{take_name}_X%i'.format(**args)
	args['exposure_dir']   = '{take_dir}/{exposure_name}'.format(**args)
	args['exposure_dir_x'] = '{take_dir}/{exposure_name_x}'.format(**args)

	# backup
	args['backup_dir']     = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)

	# feed
	args['feed_dir']       = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)

	# hq
	args['hq_dir']         = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)

	# filenames
	args['frame_name']     = '{exposure_name}_%04d.%s'.format(**args)
	args['frame']          = '{exposure_dir}/{frame_name}'.format(**args)

	args['frame_x']        =  args['frame'].replace('X1','X%i')
	args['frame_name_x']   =  args['frame_name'].replace('X1','X%i')

	args['frame_feed_name']= 'feed_{slate_name}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_feed']     = '{feed_dir}/{frame_feed_name}'.format(**args)

	args['frame_hq']       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)
	args['frame_hq_x']     =  args['frame_hq'].replace('X1','X%i')

	args['plate_dir']      = '{dgn_parent}/plate'.format(**args)
	args['plate_name']     = '{slate_name}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)


	args['xml'] = args['take_dir'] + '/take.xml'
	args['json'] = args['take_dir'] + '/qshot.json'


	for k,v in args.items():
		if isinstance(v, str) and '/' in v:
			args[k] = Path(v)

	for k in ('_initial_args', 'args', '_cache_accessed', 'dont_use_db',
			  'local_shoot', 'machine', 'use_path_cache'):
		args.pop(k)
	if 'dev' in __file__:
		return SlatePaths(args.__dict__)
	return args

class SlatePaths(qshot.sdict):
	def __init__(self, paths):
		# Declare everything first, so that we get syntax completion
		## print('; '.join(["self.%s=''" % k for k in sorted(paths)]))
		self.backup_dir=''
		self.dgn_parent=''
		self.drive=''
		self.exposure_dir='';
		self.exposure_dir_x=''
		self.exposure_name=''
		self.exposure_name_x=''
		self.exposure_num=''
		self.feed_dir=''
		self.footage_dir=''
		self.frame=''
		self.frame_feed=''
		self.frame_feed_name=''
		self.frame_hq=''
		self.frame_hq_x=''
		self.frame_name=''
		self.frame_name_x=''
		self.frame_x=''
		self.hostname=''
		self.hq_dir=''
		self.layer=''
		self.plate_dir=''
		self.plate_name=''
		self.project_root=''
		self.projectname=''
		self.scene_dir=''
		self.scene_name=''
		self.slate_name=''
		self.slatecode=''
		self.take_dir=''
		self.take_name=''
		self.takenum=''
		self.usd_file=''
		self.xml=''
		self.__dict__ = paths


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

if __name__=='__main__':
	pth = get_paths('kardemommeby', 'myslate',
					layer='beauty', takenum=1,
					local_shoot=True)
	print(paths_table(pth.__dict__))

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
		'xml':            SLATE_DIR + '/myslate.dgn/myslate_Take_beauty-t1/take.xml'
	}
	for k , v in EXPECT.items():
		assert pth[k] == v
##	dildo = {}
##	for k in sorted(pth):
##		v = pth[k]
##		if isinstance(v, basestring) and '/' in v:
##			dildo[k] = str(v)
##dildo
