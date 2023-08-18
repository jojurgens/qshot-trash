"""
Older version of the path template for stop motion movies - used on
Solan and akkebakke. While this tempate is shot/take based, the new
template for Kardemomme is slate based. Aditionally, this version supports
dialog xml's and audio, while all that stuff has been removed from the
Kardemomme template, since we don't need it, and will clean it all up on
the next SM movie

The paths module constructs all output paths for files and folders, as well
as some editorial and comp files.

With the exception of seq_audio and shot_audio, this does not do any database
access to look for the actual path to a take, so it won't work with takes that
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
plate_root          G:/solan3/footage/q004.0/shots/q004.0_s001.0/plate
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

import time, re
from socket import gethostname

import qshot
from qshot import Path, odict
from qshot.qsix import basestring
from qshot.qsix import map2

if qshot._LOCATION=='oslo':
	LOCALDIR = r'N:/{project}/footage/dragonframe/qshot_tests'
else:
	LOCALDIR = 'G:/My Drive/qshot_tests'
LOCAL_ROOT_UNC = r'//qfile02/{project}/footage/dragonframe/qshot_tests'
ROOT = 'N:/kardemommeby/FeaTurE'





def _get_db_audio(paths, shot, replacement_string):
	from  . import _GRINI_MOVIES
	dgn_parent = ROOT+'editorial/sequences/'
	#AUDIO_SEQ  = dgn_parent+"{0}/audio/q006.0_animatic1_v003_%s.wav".format(shot.seqname)
	AUDIO_SEQ  = shot['sequence']['audio']
	if not AUDIO_SEQ:
		return ('','')
	AUDIO_SEQ = AUDIO_SEQ.replace('VoMuFx', '%s').replace('VoMu', '%s').replace('Vo', '%s')
	if shot['projectname'] in _GRINI_MOVIES:
		AUDIO_SHOT = dgn_parent+"{0}/audio/shots/%s_v%03d_%s.wav".format(shot.seqname)
	else:
		AUDIO_SHOT = "{audio_output_dir}/%s_v%03d_%s.wav".format(**paths)

	audio_version = re.search( '_v[0-9][0-9][0-9]_', AUDIO_SEQ).group(0)
	audio_version = int(audio_version[2:5])
	return [AUDIO_SEQ % replacement_string,
	        AUDIO_SHOT % (shot['code'], audio_version, replacement_string)]


def __get_db_audio1(shot, x):
	dgn_parent = ROOT+'editorial/sequences/'
	#AUDIO_SEQ  = dgn_parent+"{0}/audio/q006.0_animatic1_v003_%s.wav".format(shot.seqname)
	AUDIO_SEQ  = shot['sequence']['audio']
	if not AUDIO_SEQ:
		return ('','')
	AUDIO_SEQ = AUDIO_SEQ.replace('VoMuFx', '%s').replace('VoMu', '%s').replace('Vo', '%s')
	AUDIO_SHOT = dgn_parent+"{0}/audio/shots/%s_v%03d_%s.wav".format(shot.seqname)
	audio_version = re.search( '_v[0-9][0-9][0-9]_', AUDIO_SEQ).group(0)
	audio_version = int(audio_version[2:5])
	return [AUDIO_SEQ % x,
	        AUDIO_SHOT % (shot['code'], audio_version, x)]

def __get_db_audio2(paths, shot, x):
	dgn_parent = ROOT+'editorial/sequences/'
	#AUDIO_SEQ  = dgn_parent+"{0}/audio/q006.0_animatic1_v003_%s.wav".format(shot.seqname)
	AUDIO_SEQ  = shot['sequence']['audio']
	if not AUDIO_SEQ:
		return ('','')
	AUDIO_SEQ = AUDIO_SEQ.replace('VoMuFx', '%s').replace('VoMu', '%s').replace('Vo', '%s')
	AUDIO_SHOT = "{audio_output_dir}/%s_v%03d_%s.wav".format(**paths)
	audio_version = re.search( '_v[0-9][0-9][0-9]_', AUDIO_SEQ).group(0)
	audio_version = int(audio_version[2:5])
	return [AUDIO_SEQ % x,
	        AUDIO_SHOT % (shot['code'], audio_version, x)]

# todo: FIX: Wrong if not shotname passed. Either raise or set everything below shotdir to none


class _TakePathCache(object):
	_cached_shots = {}
	def __init__(self):
		self.__dict__ = self._cached_shots

	def __getitem__(self, projectname):
		return self._cached_shots[projectname]
	___getattr__ = __getitem__

	def __setitem__(self, projectname, value):
		self._cached_shots[projectname] = value

	def get(self, projectname, shotname):
		return self._cached_shots.get(projectname, {}).get(shotname)

	def add_shot(self, projectname, shotname, data):
		self._cached_shots.setdefault(projectname, {})
		self._cached_shots[projectname][shotname] = data

CACHE = _TakePathCache()
TAKES_IN_SHOTDIR = True
def get_paths(projectname = '',
              seqname = '',
              shotname = '',
              layer = '',
              takenum = 1,
              exposure_num = 1,
              #dragon_only = False,
              local_shoot = False,
              hostname = False,
              machine = False,
              moved = False,
              shot = None,
              get_audio = False,
              use_path_cache = True,
              dont_use_db = False,
			  projectdir = '',
              **swallow):
	if not swallow.pop('goob', False) and projectname in (qshot.KARDEMOMMEBY, 'momme'):
		raise DeprecationWarning('Use qshot.sm.slatepaths')
	if use_path_cache:
		cached = _get_cached_paths(**locals())
		if cached:
			return cached

	tm = time.time()
	if isinstance(swallow.get('audio'), bool):
		raise TypeError('audio')

	if hostname and not machine:
		print('use machine, not hostname')
		machine = hostname
	if moved:
		local_shoot = False
	if not shotname:
		if 'code' in swallow and swallow.get('entity_type')!='Take':
			shotname = swallow['code']

	args = odict()
	args['_args'] = 'get_audio=%s, shot=%s' % (get_audio, shot)
	args['_cache_accessed'] = 0
	for k, v in locals().copy().items():
		if k not in ('args','swallow','hostname'):
			args[k] = v

	_orig_names = seqname, shotname

	if not seqname:
		seqname = shotname.split('_')[0]

	# need this for cache
	args['hostname'] = hostname
	args['shotname'] = shotname

	# qvisten naming convention
	# - todo: setting for whether to split shotname
	args['seq-name']       = seqname.replace('.','-')
	args['seqname']        = seqname.replace('-','.')

	# Get the shot's shortname. This will fail if the shot is named incorrectly.
	# Perhapos we should allow that and just skip the shortname then?
	if shotname:
		args['shot_shortname'] = shotname.replace('.','-').split('_')[1]
		args['scene_name']     = '{seq-name}_{shot_shortname}'.format(**args)
	else:
		args['shot_shortname'] = args['scene_name'] = 'SHOTNAME'

	# qvisten dgn_parent dir
	if projectdir:
		args['project_root']   = projectdir
	else:
		args['drive']          = 'N:/' # momme hacking
		args['project_root']   = '{drive}{projectname}/feature'.format(**args)

# qvisten pipeline specific
# seq/shot
	# The seq and shot templates are defined in projectpaths as well, but we're
	# kind'a refactoring this, you know
	args['footage_dir']   = '{project_root}/footage'.format(**args)
	args['seq_dir']       = '{footage_dir}/{seqname}'.format(**args)
	args['shot_dir']      = '{seq_dir}/shots/{shotname}'.format(**args)
	args['comp_dir']      = '{shot_dir}/comp'.format(**args)
	args['output_comp_root'] = '{shot_dir}/output_comp'.format(**args)
	args['output_comp']   = '{output_comp_root}/v%03d'.format(**args)
	args['plate_root']    = '{shot_dir}/plate'.format(**args)

# qvisten pipeline specific
# editorial/audio
	args['editorial_root'] = '{project_root}/editorial'.format(**args)
	args['editorial_dir']  = '{editorial_root}/sequences/{seqname}/'.format(**args)
	args['audio_dir']      = '{editorial_dir}audio'.format(**args)
##	args['default_audio_seq']  = '{audio_dir}/{seqname}_v001.wav'.format(**args)
##	args['default_audio_shot'] = '{audio_dir}/shots/{shotname}_v001.wav'.format(**args) # __%04d-%04d__%02d-%02d

	# --------------------------------------------------------------------------
	# dragon scenefolder dgn_parent
	if local_shoot and machine:
		args['dgn_parent'] = LOCAL_ROOT_UNC.format(project=projectname)
	elif local_shoot:
		args['dgn_parent'] = LOCALDIR.format(project=projectname)
	elif TAKES_IN_SHOTDIR:
		args['dgn_parent'] = '{shot_dir}/take'.format(**args)
	else:
		args['dgn_parent'] = '{seq_dir}/takes'.format(**args)

	# general dragon stuff
	args['scene_dir']      = '{dgn_parent}/{scene_name}.dgn'.format(**args)

	if layer:
		args['take_name']  = '{layer}-t{takenum:01d}'.format(**args)
	else:
		args['take_name']  = '{takenum:01d}'.format(**args)

	args['take_dir']   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)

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

	args['frame_feed_name']= 'feed_{shot_shortname}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_feed']     = '{feed_dir}/{frame_feed_name}'.format(**args)

	args['frame_hq']       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)
	args['frame_hq_x']     =  args['frame_hq'].replace('X1','X%i')

	args['plate_dir']      = '{shot_dir}/plate/{layer}_t{takenum}/v001'.format(**args)
	args['plate_name']     = '{shotname}_{layer}_t{takenum}_X{exposure_num}.%04d.%s'.format(**args)

	# xsheet
	if qshot.database_config().test_db:
		args['seq_dir_test']   = '{footage_dir}/.test/{seqname}'.format(**args)
		args['xsheet_root']    = '{seq_dir_test}/xsheets'.format(**args)
		args['audio_output_dir']='{seq_dir_test}/audio'.format(**args)
	else:
		args['xsheet_root']    = '{seq_dir}/xsheets'.format(**args)
		args['audio_output_dir']='{seq_dir}/audio'.format(**args)

	args['xsheet_dir']     = '{xsheet_root}/xsheet_{seqname}.dgn/xsheet_{seqname}_Take_{shot_shortname}'.format(**args)
	args['xsheet']         = '{xsheet_dir}/take.xml'.format(**args)

	args['xml']            = args['take_dir'] + '/take.xml'

	# hack haha
	if projectname in (qshot.KARDEMOMMEBY, 'momme'):
		get_audio = False
	elif projectname=='hakkebakke':
		args['nuke_denoise_template']    = "G:/hakkebakke/footage/templates/hakkebakke_denoise_template_J_OPS_v002.nk"
		args['nuke_denoise_template_5k'] = "G:/hakkebakke/footage/templates/hakkebakke_denoise_template_J_OPS_5k_v001.nk"
		args['nuke_cleanup_template']    = "G:/hakkebakke/footage/templates/hakkebakke_cleanup_template_v001.nk"
		args['nuke_comp_template']       = "G:/hakkebakke/footage/templates/hakkebakke_comp_template_v001.nk"
	else:
		args['nuke_denoise_template']    = "G:/solan3/footage/templates/solan3_denoise_template_J_OPS_v002.nk"
		args['nuke_denoise_template_5k'] = "G:/solan3/footage/templates/solan3_denoise_template_J_OPS_5k_v001.nk"
		args['nuke_cleanup_template']    = "G:/solan3/footage/templates/solan3_cleanup_template_v001.nk"
		args['nuke_geotrack_template']    = "G:/solan3/footage/templates/solan3_geotrack_template_v001.nk"
		args['nuke_comp_template']       = "G:/solan3/footage/templates/solan3_comp_template_v001.nk"

	# audio
	if get_audio and not dont_use_db:
		if not shot:
			from qshot.sql.model import Shot
			shot = Shot.find_one(Shot.projectname==projectname,
				                 Shot.code==shotname,
				                 joinedload=['sequence'],
			                     precommit=qshot._NOCOMMIT)
		audio_seq, audio_shot =  map2(Path, _get_db_audio(args, shot, '%s'))

		if not qshot.database_config().test_db:
			# check backwards compat
			if projectname in ('solan','solan2','hakkebakke'):
				test_audio_seq, test_audio_shot = map2(Path, __get_db_audio1(shot, '%s'))
			else:
				test_audio_seq, test_audio_shot = map2(Path, __get_db_audio2(args, shot, '%s'))
			assert audio_seq == test_audio_seq
			assert audio_shot == test_audio_shot

		args['audio_seq']  = audio_seq
		args['audio_shot'] = audio_shot


	for k,v in args.items():
		# end of hakkebakke hack
		if projectname == 'hakkebakke' and isinstance(v, basestring) and '.dgn' in v and 'G:' in v:
			args[k] = v.replace('G:','W:')
		if isinstance(v, str) and '/' in v:
			args[k] = Path(v)

	for k in ('seq-name',
	          #'shotname',
	          'tm'):
		args.pop(k)

##	if dragon_only:
##		print 'deprecated argument: dragon_only'
##		for k in [
##		    'audio_dir',
##		    'audio_seq',
##		    'audio_shot',
##		    'comp_dir',
##		    'editorial_dir',
##		    'editorial_root',
##		    'exposure_num',
##		    'footage_dir',
##		    'output_comp',
##		    'output_comp_root',
##		    'plate_root',
##		    'project_root',
##		    'projectname',
##		    'dgn_parent',
##		    'scene_name',
##		    'seq_dir',
##		    'seqname',
##		    'shot_dir',]:
##			del(args[k])
	#print 'GET TAKE PATHS', round(time.time()-tm, 3)
	CACHE.add_shot(projectname, shotname, args)

	# STUPID SUBSHOT HACK - improve later
	import qshot.api.shot as api_shot
	if api_shot.is_subshot(shotname):
		paths = api_shot._subshot_ugly_xsheet_hack(args)
	return args

# fixme: resolves takenum wrong
#G:\solan2\footage\q349.8\dragon_audio_test_01\xsheet_q349.8_Take_s001-0\xsheet_q349.8_s001-0_X1


def _get_cached_paths(**kwargs):
	cached = CACHE.get(kwargs['projectname'], kwargs['shotname'])
	if cached and not (kwargs['get_audio'] is True and 'audio_seq' not in cached):
		cached['_cache_accessed'] = cached['_cache_accessed'] + 1
		# make sure that all passed args match what has been cached
		match = True
		for k in ['layer', 'seqname', 'takenum', 'hostname', 'moved', 'machine',
		          'local_shoot', 'shotname', 'projectname', 'exposure_num']:
			if cached[k] != kwargs[k]:
				match = False
				del(CACHE._cached_shots[kwargs['projectname']][kwargs['shotname']])
				break
		if match:
			return cached


def resolve_takedata_from_path(takedir):#, exposure_dir=False):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming conventions."""
	x = {}
	if takedir.endswith('.dgn'):
		raise qshot.exc.ArgumentError('resolve_takedata_from_path() does not accept'
		                              ' the main Dragon dgn folder as argument')

	takedir = Path(takedir).fslash
	x['local_shoot'], x['hostname'] = False, ''

	# Here's a new bug on solan3/qshot 2.6.6 - we're getting the feed folder as
	# argument.
	if takedir.endswith('feed'):
		takedir = takedir.parent

	if takedir.isunc:
		# unc path
		basedir = Path(('/qvisten/' + takedir.splitroot()[1]).replace('//','/'))
		x['hostname'] = takedir.bslash[2:].split('\\')[0]
	else:
		basedir = Path(takedir)

	x['local_shoot'] = '/shooting/' in basedir.fslash.lower()

	if basedir[-3:-1] == '_X' and basedir[-1].isdigit():
		raise qshot.exc.ArgumentError('resolve_takedata_from_path() does not accept'
		                              ' the exposure folder as argument')

	# $93u3yh support extra letter in shotnames
	x.update(dict(
	    takedir      = takedir.bslash if takedir.isunc() else takedir,
	    projectname  = basedir.splitall()[1], # ugly hack
	    seqname      = basedir.name[:6].replace('-','.'),
	    shotname     = '{0}_{1}'.format(*basedir.name.split('_')).replace('-','.'),
	    layer        = basedir.split('Take_')[-1].split('-')[0],
	    takenum      = int(basedir[-1]),
	    code         = basedir.name.replace('_Take_', '_'),
	    xml          = Path(takedir, 'take.xml')
	))

	# Stupid Solan/Knerten incompatibility hack
	if x['local_shoot']:
		# Let's just assume this is Solan, and improve for next sm movie
		tokens = [t for t in takedir.split('/') if t]
		if ':' not in tokens[0] and tokens[1]!='qvisten':
			raise Exception('Tis does not look like a local shoot folder')
		x['projectname'] = tokens[2]

	x['name'] = x['code'][14:].lower()

	if 'xsheet' in basedir:
		#raise ArgumentError('resolve_takedata_from_path() does not accept the xsheet folder as argument')
		x.update(dict(
		    seqname  = basedir.name[7:13].replace('-','.'), # @SHOTNAME_FAIL
		    shotname = seqname + '_' + basedir.name[14:20].replace('-','.'), # @SHOTNAME_FAIL
		    layer    = 'xsheet',
		    takenum  = 0,
		    code     = shotname + '_xsheet',
		    name     = code,
		    exposure_num = 0
		))

	return x

def _local_machine_hack(paths):
	"""
	QShot uses UNC paths by default for local take folder paths. If the dgn
	folder in question exists in local shoot folder, use that instead.
	"""
	import socket
	hostname = socket.gethostname().lower()
	unc = r'\\%s\qvisten' % hostname
	for k, v in	paths.items():
		if isinstance(v, basestring) and v.lower().startswith(unc):
			paths[k] = v.lower().replace(unc, r'C:\qvisten')
	return paths

if __name__=='__main__':
	get_paths('kardemommeby', slatecode='BAVIANBURGER',
			  layer='beauty', takenum=1, SLATE=True)

	get_slate_paths({'code': 'kardemommeby'})
	paths1 = resolve_takedata_from_path('C:/qvisten/solan3/SHOOTING/q019-0_s032-6b.dgn/q019-0_s032-6b_Take_anim1-t3')
	assert paths1['shotname'] == 'q019.0_s032.6b'
	#paths1 = resolve_takedata_from_path(r'G:\solan3\footage\q001.0\shots\q001.0_s001.0\take\q001-0_s001-0.dgn')
	#paths2 = resolve_takedata_from_path(r'G:\solan3\footage\q005.7\xsheets\xsheet_q005.7.dgn\xsheet_q005.7_Take_s049-0\xsheet_q005.7_s049-0_X1')
	#paths2 = resolve_takedata_from_path(r'G:\solan3\footage\q005.7\xsheets\xsheet_q005.7.dgn\xsheet_q005.7_Take_s049-0')
	paths2 = resolve_takedata_from_path(r'\\Smunit06\qvisten\hakkebakke\shooting\q008-0_s008-0.dgn\q008-0_s008-0_Take_anim1-t1')
	assert paths2['shotname'] == 'q008.0_s008.0'

	paths3 = resolve_takedata_from_path(r'G:\solan3\footage\q001.0\shots\q001.0_s001.0\take\q001-0_s001-0.dgn\q001-0_s001-0_Take_anim1-t1')
	assert paths3['shotname'] == 'q001.0_s001.0'



	import pprint
	pprint.pprint(paths2)


if __name__=='__main__':
	tpaths  = get_paths('XXX',
	                    seqname='q1',
	                    shotname='q1_s1',
	                    layer='anim1',
	                    local_shoot=True,
	                    hostname='MyComputer')
	tpaths = sorted(tpaths.items(), key=lambda x: x[0].lower())
	import sys
	import _qshot_bootstrap
	sys.path.append(_qshot_bootstrap.DOCS_API_DIR+'_build')
	import tabulate
	table = tabulate.tabulate(tpaths, tablefmt="rst")
	print(table)
