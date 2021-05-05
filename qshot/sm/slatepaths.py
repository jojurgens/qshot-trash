"""
The paths module constructs all output paths for files and folders, as well
as some editorial and comp files.

With the exception of seq_audio and shot_audio, this does not do any database
access to look for the actual path to a SHOT_BASED, so it won't work with takes that
have been created directly with DragonFrame, rather than QTake. ::

   get_paths('solan3',
             seqname = 'q004.0',
             shotname = 'q004.0_s001.0',
             layer = 'anim1',
             local_shoot = True,
             hostname = 'MyComputer')

==================  ===================================================================================================================================================
key                 value
==================  ===================================================================================================================================================
audio_dir           G:/solan3/editorial/sequences/q004.0/audio
audio_seq           G:/solan3/editorial/sequences/q004.0/audio/q004.0_v001.wav
audio_shot          G:/solan3/editorial/sequences/q004.0/audio/shots/q004.0_s001.0_v001.wav
backup_dir          \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_backup
comp_dir            G:/solan3/footage/q004.0/shots/q004.0_s001.0/comp
DRIVE               G:/
editorial_dir       G:/solan3/editorial/sequences/q004.0/
editorial_root      G:/solan3/editorial
exposure_dir        \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_X1
exposure_name       q004-0_s001-0_anim1-t1_X1
exposure_num        1
feed_dir            \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_feed
footage_dir         G:/solan3/footage
frame               \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_X1\q004-0_s001-0_anim1-t1_X1_%04d.%s
frame_feed          \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_feed\feed_s001-0_anim1-t1_X1_%04d.%s
frame_feed_name     feed_s001-0_anim1-t1_X1_%04d.%s
frame_hq            \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_feed\hq\q004-0_s001-0_anim1-t1_X1_%04d.%s
frame_name          q004-0_s001-0_anim1-t1_X1_%04d.%s
hq_dir              \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\q004-0_s001-0_anim1-t1_feed\hq
machine             MyComputer
moved               False
output_comp         G:/solan3/footage/q004.0/shots/q004.0_s001.0/output_comp/v%03d
output_comp_root    G:/solan3/footage/q004.0/shots/q004.0_s001.0/output_comp
plate_dir           G:/solan3/footage/q004.0/shots/q004.0_s001.0/plate/anim1_t1/v001
plate_name          q004.0_s001.0_anim1_t1_X1.%04d.%s
project_root        G:/solan3
projectname         solan3
dgn_parent          \\MyComputer\qvisten\solan3\shooting
scene_dir           \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn
scene_name          q004-0_s001-0
seq_dir             G:/solan3/footage/q004.0
seqname             q004.0
shot_dir            G:/solan3/footage/q004.0/shots/q004.0_s001.0
shot_shortname      s001-0
take_dir            \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1
take_name           anim1-t1
xml                 \\MyComputer\qvisten\solan3\shooting\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim1-t1\take.xml
xsheet              G:/solan3/footage/q004.0/xsheets/xsheet_q004.0.dgn/xsheet_q004.0_Take_s001-0/take.xml
xsheet_dir          G:/solan3/footage/q004.0/xsheets/xsheet_q004.0.dgn/xsheet_q004.0_Take_s001-0
xsheet_root         G:/solan3/footage/q004.0/xsheets
==================  ===================================================================================================================================================


"""
from __future__ import print_function
from qsix import *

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
else:
	SLATE_DIR = r'N:/kardemommeby/feature/output/shoot'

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
              seqname = '',
              shotname = '',
              layer = '',
              takenum = 1,
              exposure_num = 1,
              #dragon_only = False,
              local_shoot = True,
              hostname = False,
              moved = False):
	_initial_args = locals().copy()
	if shotname:
		if slatecode:
			raise qshot.ArgumentError('Cannot use slate and shot simultaneously')
		SHOT_BASED = True
	else:
		SHOT_BASED = False

	if not isinstance(arg, basestring):
		if SHOT_BASED:
			raise qshot.ArgumentError('First arg must be projectname')
		else:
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
	for k, v in viewitems(locals().copy()):
		if k in ('SHOT_BASED','args', '_initial_args'):
			continue
		elif SHOT_BASED and k=='slatecode':
			del slatecode
		elif not SHOT_BASED and k in ('shotname', 'seqname'):
			continue
		else:
			args[k] = v
	del k, v
	if not SHOT_BASED:
		del shotname, seqname

	if SHOT_BASED:
		if not seqname:
			seqname = shotname.split('_')[0]
		# qvisten naming convention
		# - todo: setting for whether to split shotname
		#args['seqname']  = seqname.replace('-','.')

		# Get the shot's shortname. This will fail if the shot is named incorrectly.
		# Perhaps we should allow that and just skip the shortname then?
		if shotname:
			args['shot_shortname'] = shotname.replace('.','-').split('_')[1]
			args['scene_name']     = '{shotname}'.format(**args).replace('.','-')
		else:
			args['shot_shortname'] = args['scene_name'] = 'SHOTNAME'
	else:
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
	if SHOT_BASED:
		args['seq_dir']          = '{footage_dir}/{seqname}'.format(**args)
		args['shot_dir']         = '{seq_dir}/shots/{shotname}'.format(**args)

		# qvisten pipeline specific
		# editorial/audio
		args['editorial_root'] = '{project_root}/editorial'.format(**args)
		args['editorial_dir']  = '{editorial_root}/sequences/{seqname}/'.format(**args)
		args['audio_dir']      = '{editorial_dir}audio'.format(**args)
##	args['default_audio_seq']  = '{audio_dir}/{seqname}_v001.wav'.format(**args)
##	args['default_audio_shot'] = '{audio_dir}/shots/{shotname}_v001.wav'.format(**args) # __%04d-%04d__%02d-%02d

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

	if SHOT_BASED:
		args['frame_feed_name']= 'feed_{shot_shortname}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	else:
		args['frame_feed_name']= 'feed_{slate_name}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_feed']     = '{feed_dir}/{frame_feed_name}'.format(**args)

	args['frame_hq']       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)
	args['frame_hq_x']     =  args['frame_hq'].replace('X1','X%i')

	if SHOT_BASED:
		args['plate_dir']      = '{shot_dir}/plate/{layer}_t{takenum}/v001'.format(**args)
		args['plate_name']     = '{shotname}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)
	else:
		args['plate_dir']      = '{dgn_parent}/plate'.format(**args)
		args['plate_name']     = '{slate_name}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)
		# N:/kardemommeby/feature/footage/slates/slate_0001/usd
		# N:/kardemommeby/feature/footage/slates/slate_0001/imageplane

	if SHOT_BASED:
		# xsheet and audio - not needed on Kardemommeby
		if qshot.database_config.test_db:
			args['seq_dir_test']   = '{footage_dir}/.test/{seqname}'.format(**args)
			args['xsheet_root']    = '{seq_dir_test}/xsheets'.format(**args)
			args['audio_output_dir']='{seq_dir_test}/audio'.format(**args)
		else:
			args['xsheet_root']    = '{seq_dir}/xsheets'.format(**args)
			args['audio_output_dir']='{seq_dir}/audio'.format(**args)

		args['xsheet_dir']     = '{xsheet_root}/xsheet_{seqname}.dgn/xsheet_{seqname}_Take_{shot_shortname}'.format(**args)
		args['xsheet']         = '{xsheet_dir}/take.xml'.format(**args)

	args['xml'] = args['take_dir'] + '/take.xml'
	args['json'] = args['take_dir'] + '/qshot.json'

	args['plate_dir'] = '{project_root}/output/plate/{scene_name}/{scene_name}_{take_name}_X%i'.format(**args)
	args['plate_exr'] = '{plate_dir}/footage/{scene_name}_{take_name}_X%i_%04d.exr'.format(**args)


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
		## print('; '.join(["self.%s=''" % k for k in sorted(takepaths)]))
		self.audio_dir=''; self.audio_output_dir=''; self.backup_dir=''; self.dgn_parent=''; self.drive=''; self.editorial_dir='';
		self.editorial_root=''; self.exposure_dir=''; self.exposure_dir_x=''; self.exposure_name=''; self.exposure_name_x='';
		self.exposure_num=''; self.feed_dir=''; self.footage_dir=''; self.frame=''; self.frame_feed=''; self.frame_feed_name='';
		self.frame_hq=''; self.frame_hq_x=''; self.frame_name=''; self.frame_name_x=''; self.frame_x=''; self.hostname='';
		self.hq_dir=''; self.layer=''; self.plate_dir=''; self.plate_name=''; self.project_root=''; self.projectname='';
		self.scene_dir=''; self.scene_name=''; self.seq_dir=''; self.seqname=''; self.shot_dir=''; self.shot_shortname='';
		self.shotname=''; self.take_dir=''; self.take_name=''; self.takenum=''; self.usd_file=''; self.xml=''; self.xsheet='';
		self.xsheet_dir=''; self.xsheet_root=''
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

##if __name__=='__main__':
##	takepaths = get_paths('kardemommeby',
##						  seqname='q001.0', shotname='q001.0_s001.0',
##						  layer='beauty', takenum=1,
##						  local_shoot=True)
##	print(paths_table(takepaths.__dict__))
##	ppp = SlatePaths('')
##	ppp.editorial_dir
##
##	import qshot.sm.takepaths as tpaths
##	oldpaths = tpaths.get_paths('kardemommeby',
##								seqname='q001.0', shotname='q001.0_s001.0',
##								layer='beauty', takenum=1,
##								goob = True,
##								local_shoot=True)
##
##	for k in sorted(takepaths.keys()):
##		if k in ('SHOT_BASED', 'slatecode') or k.startswith('_'):
##			continue
##		elif k not in oldpaths:
##			print('Missing %s' % k)
##		elif takepaths[k] != oldpaths[k]:
##			print('Mismatch: %s\n\t%s\n\t%s' % (k, takepaths[k], oldpaths[k]))

def get_plates(project, slate, exr=False):
	"""
	>>> from qshot.sm.slatepaths import get_paths, get_plates
	>>> paths = get_paths('kardemommeby', 'slate_0714',
	... 				  layer='beauty', takenum=1)
	>>>
	>>> paths.plate_dir
	Path(u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_beauty-t1_X%i')
	>>> paths.plate_dir % 1 # exposure number
	u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_beauty-t1_X1'
	>>>
	>>> paths.plate_exr
	Path(u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_beauty-t1_X%i/footage/slate_0714_beauty-t1_X%i_%04d.exr')
	>>> paths.plate_exr % (1, 1, 1) # exposure, exposure, frame number
	u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_beauty-t1_X1/footage/slate_0714_beauty-t1_X1_0001.exr'
	>>>
	>>> get_plates('kardemommeby', 'slate_0714')
	[u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Beauty-t1_X1',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Beauty-t1_X2',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_DummyRef-t1_X1',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_LightRef-t1_X1',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Black-t1_X1']
	>>>
	>>> get_plates('kardemommeby', 'slate_0714', exr=True)
	[u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Beauty-t1_X1/footage/slate_0714_Beauty-t1_X1_0001.exr',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Beauty-t1_X2/footage/slate_0714_Beauty-t1_X2_0001.exr',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_DummyRef-t1_X1/footage/slate_0714_DummyRef-t1_X1_0001.exr',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_LightRef-t1_X1/footage/slate_0714_LightRef-t1_X1_0001.exr',
	 u'N:/kardemommeby/feature/output/plate/slate_0714/slate_0714_Black-t1_X1/footage/slate_0714_Black-t1_X1_0001.exr']
	"""
	from qshot import api
	slate = api.resolve('Slate', slate, project=project, joinedload=['takes'])
	plates = []
	for t in slate.takes:
		for exp in range(1, t.exposures+1):
			paths = get_paths('kardemommeby', 'slate_0714',
							 layer=t.layer, takenum=t.takenum)
			if exr:
				plate = paths.plate_exr % (exp, exp, t.cut_in or 1)
			else:
				plate = paths.plate_dir % exp
			plates.append(plate)
	return plates

if __name__=='__main__':
	from qshot.sm.slatepaths import get_paths, get_plates

	paths = get_paths('kardemommeby', 'slate_0714',
					  layer='beauty', takenum=1)
	print(paths.plate_dir)
	print(paths.plate_dir % 1) # exposure number

	print(paths.plate_exr)
	print(paths.plate_exr % (1, 1, 1)) # exposure, exposure, frame number

	plates = get_plates('kardemommeby', 'slate_0714')
	plates = get_plates('kardemommeby', 'slate_0714', True)


	paths = get_paths('kardemommeby', 'slate_0714',
					  layer='beauty', takenum=1)
	platedir = Path(paths.plate_dir % 1)
	exr = Path(paths.plate_exr % (1, 1, 1))
	print(platedir.exists(), platedir)
	print(exr.exists(), exr)
	qshot._BREAKPOINT
