import os
from qshot import Path
from qshot.api._base import resolve_entity
import qshot.programs.dragon.path_template as tpl
import qshot.programs.dragon.paths as take_paths
##import qshot.sql.helpers as sqh
##from qshot.sql.model import Take

DESKTOP_INI = 1

def create_scene_folder(projectname='', seqname='', shotname='', paths=None,
                        **swallow):
	paths = paths or get_paths(projectname, seqname, shotname)
	paths['scene'].mkdir()
	if DESKTOP_INI:
		Path(paths['scene'], 'Desktop.ini').write(tpl.DESKTOP_INI_SCENE)
	os.system('attrib +s "%s"' % paths['scene'])
	return paths['scene']


def create_take_folder(projectname='', seqname='', shotname='',
                       layer='', takenum=1, exposure_num=1, paths=None, **swallow):
	paths = paths or get_paths(projectname, seqname, shotname,
	                           layer, takenum, exposure_num)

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


def create_take(projectname='solan2', seqname='', shotname='',
                layer='', takenum=1, exposure_num=1,
                length=24, head=0, tail=0,
                audio='', audio_length=0,
                overwrite=False, paths=None,
                create_files=True, db=False):
	paths = paths or take_paths.get_paths(projectname, seqname, shotname,
	                                      layer, takenum)
	args = locals().copy()
	if create_files:
		create_scene_folder(paths=paths)
		create_take_folder(paths=paths)
		write_take_xml(paths['take'], **args)

	if db:
		import qshot.api.take as take_api
		reload(take_api)
		takedata = take_paths.resolve_takedata_from_path(paths['exposure'])
		take = take_api.create_if(**takedata)
		args['take'] = take
		args['take_new'] = take.NEW
	return args

def create_xsheet(projectname='', seqname='', shotname='',
                  paths=None, overwrite=False, db=True, **swallow):
	reload(take_paths)
	paths = paths or take_paths.get_paths(projectname, seqname, shotname, **swallow)
	write_take_xml(paths['xsheet'], 100)
	return Path(paths['xsheet'])


if __name__=='__main__':
	create_take('solan2', 'q001.0', 'q001.0_s001.0', 'skrekk', 2,
	            length=66, overwrite=True, db=True)
##	paths = get_paths('solan2', 'q001.0', 'q001.0_s001.0', 'anim2', 2)
##	create_scene_folder('solan2', 'q001.0', 'q001.0_s001.0').startfile()
##	create_take_folder('solan2', 'q001.0', 'q001.0_s001.0', 'anim2', 2)
##	write_take_xml(paths['take'], length=66, overwrite=True)