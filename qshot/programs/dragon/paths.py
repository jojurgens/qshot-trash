from socket import gethostname
from qshot import Path, ArgumentError
from qshot.config import FEATURE, COMMERCIAL, SYMLINK, TAKES_IN_SHOTDIR
if SYMLINK:
	DRIVE = SYMLINK
else:
	DRIVE = FEATURE
#LOCALDIR = 'C:/solan2/shooting/%s' % gethostname().lower()
LOCALDIR = 'C:/solan2/shooting'

FULLRES_FORMAT = 'cr2' # nef, tif etc
TAKE_PADDING = 1

def get_solan_audio(projectname, seqname, shotname):
	return DRIVE+'{projectname}/editorial/sequences/{seqname}/audio/{shotname}.wav' \
	       % (projectname, seqname, shotname)

# todo: FIX: Wrong if not shotname passed. Either raise or set everything below shotdir to none

def get_paths(projectname='', seqname='', shotname='',
              layer='', takenum=1, exposure_num=1,
              dragon_only=False, local_shoot=False,

              **swallow):
	if not local_shoot:
		local_shoot
	if not shotname:
		if 'code' in swallow and swallow.get('entity_type')!='Take':
			shotname = swallow['code']
	args = locals().copy()

	_orig_names = seqname, shotname

# qvisten naming convention
	# - todo: setting for whether to split shotname
	args['seq-name']       = seqname.replace('.','-')
	args['seqname']        = seqname.replace('-','.')
	if shotname:
		args['shot_shortname'] = shotname.replace('.','-').split('_')[1]
		args['scene_name']     = '{seq-name}_{shot_shortname}'.format(**args)
	else:
		args['shot_shortname'] = args['scene_name'] = 'SHOTNAME'

	# qvisten root dir
	args['project_root']   = DRIVE+'{projectname}'.format(**args)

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
	args['audio_seq']      = '{audio_dir}/{seqname}_v001.wav'.format(**args)
	args['audio_shot']     = '{audio_dir}/shots/{shotname}_v001.wav'.format(**args) # __%04d-%04d__%02d-%02d

	# --------------------------------------------------------------------------
	# dragon scenefolder root
	if local_shoot:
		args['root'] = LOCALDIR
	elif TAKES_IN_SHOTDIR:
		args['root']      = '{shot_dir}/take'.format(**args)
	else:
		args['root']      = '{seq_dir}/takes'.format(**args)

	# general dragon stuff
	args['scene_dir']      = '{root}/{scene_name}.dgn'.format(**args)

	if layer:
		args['take_name']  = '{layer}-t{takenum:01d}'.format(**args)
	else:
		args['take_name']  = '{takenum:01d}'.format(**args)

	args['take_dir']   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)

	# exposure
	args['exposure_name']  = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)
	args['exposure_dir']   = '{take_dir}/{exposure_name}'.format(**args)

	# backup
	args['backup_dir']     = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)

	# feed
	args['feed_dir']       = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)

	# hq
	args['hq_dir']         = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)

	# filenames
	args['frame_name']     = '{exposure_name}_%04d.%s'.format(**args)
	args['frame']          = '{exposure_dir}/{frame_name}'.format(**args)
	args['frame_feed_name']= 'feed_{shot_shortname}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_feed']     = '{feed_dir}/{frame_feed_name}'.format(**args)
	args['frame_hq']       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)

	# xsheet
	args['xsheet_root']    = '{seq_dir}/xsheets'.format(**args)
	args['xsheet_dir']     = '{xsheet_root}/xsheet_{seqname}.dgn/xsheet_{seqname}_Take_{shot_shortname}'.format(**args)
	args['xsheet']         = '{xsheet_dir}/take.xml'.format(**args)

	args['xml']            = args['take_dir'] + '/take.xml'

	for k,v in args.items():
		if isinstance(v, str) and '/' in v:
			args[k] = Path(v)

	for k in ('seq-name', 'swallow', 'dragon_only', 'layer',
	          'shotname', 'takenum'):
		del(args[k])

	if dragon_only:
		for k in [
	              'audio_dir',
	              'audio_seq',
	              'audio_shot',
	              'comp_dir',
	              'editorial_dir',
	              'editorial_root',
	              'exposure_num',
	              'footage_dir',
	              'output_comp',
	              'output_comp_root',
	              'plate_root',
	              'project_root',
	              'projectname',
	              'root',
	              'scene_name',
	              'seq_dir',
	              'seqname',
	              'shot_dir',]:
			del(args[k])
	return args

# fixme: resolves takenum wrong
#N:\solan2\footage\q349.8\dragon_audio_test_01\xsheet_q349.8_Take_s001-0\xsheet_q349.8_s001-0_X1
def resolve_takedata_from_path(takedir):#, exposure_dir=False):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming conventions."""
	if 'qshot_unittests' in takedir:
		takedir = takedir.splitroot()[1]

	takedir = Path(takedir)
	if takedir.contains('c:/qvisten'): # symlink hack
		takedir = Path(takedir[2:])

##	if exposure_dir and takedir[-2] != 'X':
##		raise ArgumentError('resolve_takedata_from_path() only accepts the exposure folder as argument')
##	elif not exposure_dir and takedir[-2] == 'X':
##		raise ArgumentError('resolve_takedata_from_path() does not accept the exposure folder as argument')
	if takedir[-3:-1] == '_X' and takedir[-1].isdigit():
		raise ArgumentError('resolve_takedata_from_path() does not accept the exposure folder as argument')

	projectname = takedir.splitall()[1] # ugly hack
	seqname      = takedir.name[:6].replace('-','.')
	shotname     = takedir.name[:13].replace('-','.')
##	if exposure_dir:
##		layer        = takedir.name[14:-6]
##		exposure_num = int(takedir[-1])
##		# BUG: This fails with more than 10 takes!
##		takenum      = int(takedir[-4])
##		code         = takedir.name[:-3]
##		name         = takedir.name[14:].lower()
##		xml          = takedir.parent / 'take.xml'
##
##	else:
	layer        = takedir.split('Take_')[-1].split('-')[0]
	takenum      = int(takedir[-1])
	code         = takedir.name.replace('_Take_', '_')
	name         = code[14:].lower()
	xml          = takedir / 'take.xml'

	if 'xsheet' in takedir:
		seqname = takedir.name[7:13].replace('-','.')
		shotname = seqname + '_' + takedir.name[14:20].replace('-','.')
		layer = 'xsheet'
		exposure_num = 0
		takenum = 0
		code = shotname + '_xsheet'
		name = code
	local_shoot = 'shooting' in takedir
	return locals()


##if __name__=='__main__':
##	takepath = 'C:/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1'
####	p1a = resolve_takedata_from_path(takepath+'/q002-0_s001-0_anim1-t1_X1')
####	p1b = resolve_takedata_from_path3(takepath+'/q002-0_s001-0_anim1-t1_X1',True)
####	for k,v in p1a.items():
####		if k in p1b:
####			if p1b[k] != v:
####				print 'FAIL', k,  p1b[k], v
####
####	p2a = resolve_takedata_from_path2(takepath)
####	p2b = resolve_takedata_from_path3(takepath, False)
####	for k,v in p2a.items():
####		if k in p2b:
####			if p2b[k] != v:
####				print 'FAIL', k,  p2b[k], v
##	p1a = resolve_takedata_from_path('C:/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1')
##
##	expect = {'code': u'q002-0_s001-0_anim1-t1',
##	          'layer': u'anim1',
##	          'name': u'anim1-t1',
##	          'projectname': u'solan2',
##	          'seqname': u'q002.0',
##	          'shotname': u'q002.0_s001.0',
##	          'takedir': (u'/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1'),
##	          'takenum': 1,
##	          'xml': (u'/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1/take.xml')}
##	for k, v in expect.items():
##		assert p1a[k] == v, (k, p1a[k], v)
##
##	paths = get_paths('solan2', 'q004.0')
##	pth = r'D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1'
##	takedata = resolve_takedata_from_path(pth)
##	#takedata_hakke = resolve_take_from_path_HAKKEBAKKE(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_02\HBS_001_02_X1')
##	paths = get_paths(**takedata)
##	paths
if __name__=='__main__':
	paths = get_paths('solan2', 'q004.0', 'q004.0_s001.0')
	for k in sorted(paths.keys()):
		print k.ljust(15),paths[k]
	EXPECT = {
	          'exposure_num':     1,
	          'projectname':      'solan2',
	          'scene_name':       'q004-0_s001-0',
	          'seqname':          'q004.0',
	          'shot_shortname':   's001-0',
	          'take_name':        '1',
	          'audio_dir':        'C:/qvisten/solan2/editorial/sequences/q004.0/audio',
	          'audio_seq':        'C:/qvisten/solan2/editorial/sequences/q004.0/audio/q004.0_v001.wav',
	          'audio_shot':       'C:/qvisten/solan2/editorial/sequences/q004.0/audio/shots/q004.0_s001.0_v001.wav',
	          'comp_dir':         'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/comp',
	          'editorial_dir':    'C:/qvisten/solan2/editorial/sequences/q004.0/',
	          'editorial_root':   'C:/qvisten/solan2/editorial',
	          'exposure_name':    'q004-0_s001-0_1_X1',
	          'footage_dir':      'C:/qvisten/solan2/footage',
	          'frame_feed_name':  'feed_s001-0_1_X1_%04d.%s',
	          'frame_name':       'q004-0_s001-0_1_X1_%04d.%s',
	          'output_comp':      'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/output_comp/v%03d',
	          'output_comp_root': 'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/output_comp',
	          'plate_root':       'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/plate',
	          'project_root':     'C:/qvisten/solan2',
	          'seq_dir':          'C:/qvisten/solan2/footage/q004.0',
	          'shot_dir':         'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0',
	          'xsheet':           'C:/qvisten/solan2/footage/q004.0/xsheets/xsheet_q004.0.dgn/xsheet_q004.0_Take_s001-0/take.xml',
	          'xsheet_dir':       'C:/qvisten/solan2/footage/q004.0/xsheets/xsheet_q004.0.dgn/xsheet_q004.0_Take_s001-0',
	          'xsheet_root':      'C:/qvisten/solan2/footage/q004.0/xsheets'}
	EXPECT_GLOBAL = {
	          'root':             'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take',
	          'scene_dir':        'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn',
	          'take_dir':         'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1',
	          'backup_dir':       'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_backup',
	          'exposure_dir':     'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1',
	          'feed_dir':         'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed',
	          'frame':            'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1/q004-0_s001-0_1_X1_%04d.%s',
	          'frame_feed':       'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/feed_s001-0_1_X1_%04d.%s',
	          'frame_hq':         'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq/q004-0_s001-0_1_X1_%04d.%s',
	          'hq_dir':           'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq',
	          'xml':              'C:/qvisten/solan2/footage/q004.0/shots/q004.0_s001.0/take/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/take.xml',
	          'local_shoot':      False
	}
	EXPECT_LOCAL = {
	          'root':             LOCALDIR,
	          'scene_dir':        LOCALDIR+'/q004-0_s001-0.dgn',
	          'take_dir':         LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1',
	          'backup_dir':       LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_backup',
	          'exposure_dir':     LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1',
	          'feed_dir':         LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed',
	          'frame':            LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1/q004-0_s001-0_1_X1_%04d.%s',
	          'frame_feed':       LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/feed_s001-0_1_X1_%04d.%s',
	          'frame_hq':         LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq/q004-0_s001-0_1_X1_%04d.%s',
	          'hq_dir':           LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq',
	          'xml':              LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/take.xml',
	          'local_shoot':      True
	}

	for k,v in paths.items():
		if k in EXPECT:
			assert v == EXPECT[k], k
		elif k in EXPECT_GLOBAL:
			assert v == EXPECT_GLOBAL[k], k
		else:
			raise Exception('you whore')

	paths = get_paths('solan2', 'q004.0', 'q004.0_s001.0', local_shoot=True)
	for k in sorted(paths.keys()):
		print k.ljust(15),paths[k]
	for k,v in paths.items():
		if k in EXPECT:
			assert v == EXPECT[k], k
		elif k in EXPECT_LOCAL:
			assert v == EXPECT_LOCAL[k], k
		else:
			raise Exception('you whore')