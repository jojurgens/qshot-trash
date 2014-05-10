import os
from qshot import Path
from qshot.api._base import resolve_entity
import qshot.programs.dragon.path_template as tpl
import qshot.sql.helpers as sqh
from qshot.sql.model import Take

DESKTOP_INI = 1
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


def create_scene_folder(project_name='', seq_name='', shot_name='', paths=None, **swallow):
	paths = paths or get_paths(project_name, seq_name, shot_name)
	paths['scene'].mkdir()
	if DESKTOP_INI:
		Path(paths['scene'], 'Desktop.ini').write(tpl.DESKTOP_INI_SCENE)
	os.system('attrib +s "%s"' % paths['scene'])
	return paths['scene']


def create_take_folder(project_name='', seq_name='', shot_name='',
                       layer='', take_num=1, exposure_num=1, paths=None, **swallow):
	paths = paths or get_paths(project_name, seq_name, shot_name,
	                           layer, take_num, exposure_num)

	create_scene_folder(paths=paths)
	#paths['take'].mkdir()
	if DESKTOP_INI:
		Path(paths['take'], 'Desktop.ini').write(tpl.DESKTOP_INI_TAKE)
		Path(paths['exposure'], 'Desktop.ini').write(tpl.DESKTOP_INI_FRAME)
		os.system('attrib +s "%s"' % paths['take'])
		os.system('attrib +s "%s"' % paths['exposure'])
	else:
		paths['take'].mkdir()
		paths['exposure'].mkdir()


def write_take_xml(takedir, length, head=0, tail=0,
                   audio='', audio_length=0, overwrite=False, **swallow):
	xml = Path(takedir, 'take.xml')
	if not overwrite and xml.exists():
		raise OSError('%s already exists'%xml)
	xml.write(tpl.XML.format(endFrame=length+head+tail,
	                         clipLength = audio_length,
	                         soundFileRelative = audio))
	return xml


def create_take(project_name='', seq_name='', shot_name='',
                layer='', take_num=1, exposure_num=1,
                length=24, head=0, tail=0,
                audio='', audio_length=0,
                overwrite=False, paths=None):
	paths = paths or get_paths(project_name, seq_name, shot_name, layer, take_num)
	create_scene_folder(paths=paths)
	create_take_folder(paths=paths)
	args = locals().copy()
	write_take_xml(paths['take'], **args)


if __name__=='__main__':
	create_take('solan2', 'q001.0', 'q001.0_s002.0', 'anim2', 2,
	            length=66, overwrite=True)
##	paths = get_paths('solan2', 'q001.0', 'q001.0_s001.0', 'anim2', 2)
##	create_scene_folder('solan2', 'q001.0', 'q001.0_s001.0').startfile()
##	create_take_folder('solan2', 'q001.0', 'q001.0_s001.0', 'anim2', 2)
##	write_take_xml(paths['take'], length=66, overwrite=True)