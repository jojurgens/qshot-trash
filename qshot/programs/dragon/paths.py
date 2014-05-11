from qshot import Path

FULLRES_FORMAT = 'cr2' # nef, tif etc
TAKE_PADDING = 1

CONFIG = {
    'hakkebakke_pilot': {
        'take_padding': 1,
        'head': 0,
        'tail': 0,
        'format_fullres': 'cr2',
        'format_proxy': 'jpg'
    },
    'solan2': {
        'take_padding': 1,
        'head': 0,
        'tail': 0,
        'format_fullres': 'cr2',
        'format_proxy': 'jpg'
    }
}

DRIVE = 'D'


def get_solan_audio(project_name, seq_name, shot_name):
	return DRIVE+':/{project_name}/editorial/sequences/{seq_name}/audio/{shot_name}.wav' \
	       % (project_name, seq_name, shot_name)

def get_paths(project_name, seq_name, shot_name, layer='',
              take_num=1, exposure_num=1, **swallow):
	args = locals().copy()
	args['root'] = DRIVE+':/{project_name}/footage/{seq_name}/takes'.format(**args)

	_orig_names = seq_name, shot_name
	args['seq-name'] = seq_name.replace('.','-')
	args['shot_shortname'] = shot_name.replace('.','-').split('_')[1]

	# todo: settingfor whether to split shot_name

	args['scene_name'] = '{seq-name}_{shot_shortname}'.format(**args)
	args['scene'] = '{root}/{scene_name}.dgn'.format(**args)

	if layer:
		args['take_name'] = '{layer}-t{take_num:01d}'.format(**args)
	else:
		args['take_name'] = '{take_num:01d}'.format(**args)
	args['take'] = '{scene}/{scene_name}_Take_{take_name}'.format(**args)

	args['exposure_name'] = '{scene_name}_{take_name}_X{exposure_num}'.format(**args)
	args['exposure'] = '{take}/{exposure_name}'.format(**args)

	args['backup'] = '{take}/{scene_name}_{take_name}_backup'.format(**args)
	args['feed'] = '{take}/{scene_name}_{take_name}_feed'.format(**args)
	args['hq'] = '{take}/{scene_name}_{take_name}_feed/hq'.format(**args)

	args['frame'] = '{exposure}/{exposure_name}_%04d.%s'.format(**args)
	args['frame_feed'] = '{feed}/feed_{shot_shortname}_{take_name}_X{exposure_num}_%04d.%s'.format(**args)
	args['frame_hq'] = '{hq}/{exposure_name}_%04d.%s'.format(**args)

	for k in ('root', 'scene', 'take', 'exposure'):
		args[k] = Path(args[k])
		#print k.ljust(8), Path(args[k]).exists(), args[k]

	for k in ('frame', 'frame_feed', 'frame_hq'):
		args[k] = Path(args[k])
		#print k.ljust(8), Path(args[k]).exists(), args[k]
	args['xml'] = args['take'] / 'take.xml'
	del(args['seq-name'])

	return args

def resolve_take_from_path_HAKKEBAKKE(takedir):
	"""Example of extracting relevant data from a different folder structure.
	This is for the Hakkebakke pilot, where takes were named
	``HBS_001.dgn/HBS_001_Take_01`` etc."""
	takedir      = Path(takedir)
	project_name = 'hakkebakke_pilot'
	config       = CONFIG[project_name]
	seq_name     = 'q001.0'
	shot_name    = 'q001.0_s%03d.0' % int(takedir.name[4:7])
	take_num     = int(takedir[-1])
	take_str     = 't%0'+str(config['take_padding'])+'d'
	layer        = 'anim'
	exposure     = int(takedir[-1])
	xml          = takedir.parent / 'take.xml'

	code = takedir.name#.lower()#'%s_%s_t%02d_x%i' % (shotname, layer, take_num, exposure)
	name = ('%s_{0}_x%i'.format(take_str)) % (layer, take_num, exposure)

	return locals()

##	data = {'project_name': project_name,
##	        'shotname': shotname,
##	        'code': code,
##	        'name': name,
##	        'takedir': takedir,
##	        'xml': take_xml,
##	        'camera': take_xml['X%i'%exposure]['cameraSettings'],
##	        #'audio': take_xml[]['cameraSettings'],
##	        'files_proxy': takedir.files('*.'+config['format_proxy']),
##	        'files_fullres': takedir.files('*.'+config['format_fullres']),
##	        'layer': layer,
##	        'take_num': int(take_num),
##	        'exposure': exposure,
##	    }
##	if 'audio' in take_xml:
##		data['audio'] = {'path': take_xml['audio']['soundFile']}
##		data['audio'].update(take_xml['audio']['segment'])
##	else:
##		data['audio'] = None





def resolve_takedata_from_path(takedir):
	"""Extracts data from the path to a Dragon take folder.
	This *only* works with Qvisten naming convetions."""
	takedir      = Path(takedir)
	project_name = takedir.splitall()[1]
	config       = CONFIG.get(project_name, {})
	seq_name     = takedir.name[:6]
	shot_name    = takedir.name[:13]
	layer        = takedir.name[14:-6]
	exposure     = int(takedir[-1])
	takenum      = int(takedir[-4])
	takestr      = 't%0'+str(config['take_padding'])+'d'
	code         = takedir.name
	name         = takedir.name[14:].lower()
	xml          = takedir.parent / 'take.xml'

	return locals()

if __name__=='__main__':
	pth = r'D:\solan2\footage\q004.0\takes\q004-0_s001-0.dgn\q004-0_s001-0_Take_anim-t1\q004-0_s001-0_anim-t1_X1'
	takedata = resolve_takedata_from_path(pth)
	takedata_hakke = resolve_take_from_path_HAKKEBAKKE(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_02\HBS_001_02_X1')
	paths = get_paths(**takedata)
	paths