from qshot import Path
from qshot.config import FEATURE, COMMERCIAL, SYMLINK
if SYMLINK:
	DRIVE = SYMLINK
else:
	DRIVE = FEATURE

FULLRES_FORMAT = 'cr2' # nef, tif etc
TAKE_PADDING = 1

def get_solan_audio(projectname, seqname, shotname):
	return DRIVE+'{projectname}/editorial/sequences/{seqname}/audio/{shotname}.wav' \
	       % (projectname, seqname, shotname)


NEW_NAMES = True
def get_paths(projectname='', seqname='', shotname='',
              layer='', takenum=1, exposure_num=1, dragon_only=False, **swallow):
	args = locals().copy()
	if not shotname:
		if 'code' in swallow and swallow.get('entity_type')!='Take':
			shotname = swallow['code']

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
	args['root']           = '{project_root}/footage/{seqname}/takes'.format(**args)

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

	# general dragon stuff
	if NEW_NAMES:
		args['scene_dir']      = '{root}/{scene_name}.dgn'.format(**args)
	else:
		args['scene']          = '{root}/{scene_name}.dgn'.format(**args)
		args['scene_dir']      = args['scene']


	if layer:
		args['take_name']  = '{layer}-t{takenum:01d}'.format(**args)
	else:
		args['take_name']  = '{takenum:01d}'.format(**args)

	if NEW_NAMES:
		args['take_dir']   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)
	else:
		args['take']   = '{scene_dir}/{scene_name}_Take_{take_name}'.format(**args)
		args['take_dir']   = args['take']

	args['exposure_name']  = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)

	# exposure
	if NEW_NAMES:
		args['exposure_dir']   = '{take_dir}/{exposure_name}'.format(**args)
	else:
		args['exposure']       = '{take_dir}/{exposure_name}'.format(**args)
		args['exposure_dir']   = args['exposure']

	# backup
	if NEW_NAMES:
		args['backup_dir']     = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)
	else:
		args['backup']         = '{take_dir}/{scene_name}_{take_name}_backup'.format(**args)
		args['backup_dir']     = args['backup']

	# feed
	if NEW_NAMES:
		args['feed_dir']       = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)
	else:
		args['feed']           = '{take_dir}/{scene_name}_{take_name}_feed'.format(**args)
		args['feed_dir']       = args['feed']

	# hq
	if NEW_NAMES:
		args['hq_dir']         = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)
	else:
		args['hq']             = '{take_dir}/{scene_name}_{take_name}_feed/hq'.format(**args)
		args['hq_dir']         = args['hq']

	args['frame_name']     = '{exposure_name}_%04d.%s'.format(**args)
	args['frame']          = '{exposure_dir}/{frame_name}'.format(**args)

	args['frame_feed_name']= 'feed_{shot_shortname}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_feed']     = '{feed_dir}/{frame_feed_name}'.format(**args)
	args['frame_hq']       = '{hq_dir}/{exposure_name}_%04d.%s'.format(**args)

	# xsheet
	args['xsheet_root']    = '{seq_dir}/xsheets'.format(**args)
	if NEW_NAMES:
		args['xsheet_dir']     = '{xsheet_root}/xsheet_{seqname}.dgn/xsheet_{seqname}_Take_{shot_shortname}'.format(**args)
		args['xsheet']         = '{xsheet_dir}/take.xml'.format(**args)
	else:
		args['xsheet']         = '{xsheet_root}/xsheet_{seqname}.dgn/xsheet_{seqname}_Take_{shot_shortname}'.format(**args)
		args['xsheet_dir']     = args['xsheet']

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
def resolve_takedata_from_path(takedir):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming conventions."""
	takedir_orig_arg = takedir
	#if takedir.endswith('.jpg') or
	if 'qshot_unittests' in takedir:
		takedir = takedir.splitroot()[1]

	if takedir[-2] != 'X':
		raise ArithmeticError('resolve_takedata_from_path() only accepts the exposure folder as argument')

	takedir = Path(takedir)
	if takedir.contains('c:/qvisten'): # symlink hack
		takedir = Path(takedir[2:])
		               
	projectname = takedir.splitall()[1] # ugly hack
	seqname      = takedir.name[:6].replace('-','.')
	shotname     = takedir.name[:13].replace('-','.')
	layer        = takedir.name[14:-6]
	exposure_num = int(takedir[-1])
	# BUG: This fails with more than 10 takes!
	takenum      = int(takedir[-4])
	#takestr      = 't%0'+str(1)+'d'
	code         = takedir.name[:-3]
	name         = takedir.name[14:].lower()
	xml          = takedir.parent / 'take.xml'

	if 'xsheet' in takedir:
		seqname = takedir.name[7:13].replace('-','.')
		shotname = seqname + '_' + takedir.name[14:20].replace('-','.')
		layer = 'xsheet'
		exposure_num = 0
		takenum = 0
		code = shotname + '_xsheet'
		name = code
	
	result = locals().copy()
	svekling2 = resolve_takedata_from_path3(takedir_orig_arg, True)
	for k,v in svekling2.items():
		if k in result:
			assert result[k] == svekling2[k]
			#print 'p1', result[k] == svekling2[k], result[k], svekling2[k]

	return result


def resolve_takedata_from_path2(takedir):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming conventions."""
	takedir_orig_arg = takedir

	if takedir[-2] == 'X':
		raise ArithmeticError('resolve_takedata_from_path2() does not accept the exposure folder as argument')

	takedir = Path(takedir)
	if takedir.contains('c:/qvisten'): # symlink hack
		takedir = Path(takedir[2:])
		               
	projectname = takedir.splitall()[1] # ugly hack
	seqname      = takedir.name[:6].replace('-','.')
	shotname     = takedir.name[:13].replace('-','.')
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
	
	result = locals().copy()
	svekling2 = resolve_takedata_from_path3(takedir_orig_arg, False)
	for k,v in svekling2.items():
		if k in result:
			#print 'p2', result[k] == svekling2[k], result[k], svekling2[k]
			assert result[k] == svekling2[k]
	return result

def resolve_takedata_from_path3(takedir, exposure_dir):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming conventions."""
	if 'qshot_unittests' in takedir:
		takedir = takedir.splitroot()[1]
	
	takedir = Path(takedir)
	if takedir.contains('c:/qvisten'): # symlink hack
		takedir = Path(takedir[2:])
		               
	if exposure_dir and takedir[-2] != 'X':
		raise ArithmeticError('resolve_takedata_from_path() only accepts the exposure folder as argument')
	elif not exposure_dir and takedir[-2] == 'X':
		raise ArithmeticError('resolve_takedata_from_path2() does not accept the exposure folder as argument')
	
	projectname = takedir.splitall()[1] # ugly hack
	seqname      = takedir.name[:6].replace('-','.')
	shotname     = takedir.name[:13].replace('-','.')
	if exposure_dir:
		layer        = takedir.name[14:-6]
		exposure_num = int(takedir[-1])
		# BUG: This fails with more than 10 takes!
		takenum      = int(takedir[-4])
		code         = takedir.name[:-3]
		name         = takedir.name[14:].lower()
		xml          = takedir.parent / 'take.xml'

	else:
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
	return locals()


if __name__=='__main__':
	takepath = 'C:/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1'
	p1a = resolve_takedata_from_path(takepath+'/q002-0_s001-0_anim1-t1_X1')
	p1b = resolve_takedata_from_path3(takepath+'/q002-0_s001-0_anim1-t1_X1',True)
	for k,v in p1a.items():
		if k in p1b:
			if p1b[k] != v:
				print 'FAIL', k,  p1b[k], v
	
	p2a = resolve_takedata_from_path2(takepath)
	p2b = resolve_takedata_from_path3(takepath, False)
	for k,v in p2a.items():
		if k in p2b:
			if p2b[k] != v:
				print 'FAIL', k,  p2b[k], v
	
	
	expect = {'code': u'q002-0_s001-0_anim1-t1',
	          'layer': u'anim1',
	          'name': u'anim1-t1',
	          'projectname': u'solan2',
	          'seqname': u'q002.0',
	          'shotname': u'q002.0_s001.0',
	          'takedir': (u'/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1'),
	          'takenum': 1,
	          'xml': (u'/qvisten/solan2/footage/q002.0/takes/q002-0_s001-0.dgn/q002-0_s001-0_Take_anim1-t1/take.xml')}	
	for k, v in expect.items():
		assert p1a[k] == v, (k, p1a[k], v) 
			
	paths = get_paths('solan2', 'q004.0')
	pth = r'D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1\q004-0_s001-0_anim-t1_X1'
	takedata = resolve_takedata_from_path(pth)
	#takedata_hakke = resolve_take_from_path_HAKKEBAKKE(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_02\HBS_001_02_X1')
	paths = get_paths(**takedata)
	paths