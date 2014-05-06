from qshot import Path
from qshot.api._base import resolve_entity
import qshot.programs.dragon.path_template as tpl

def create_take(project, shot, layers):
	#project = resolve_entity(project)
	#shot = resolve_entity(shot. project=project)
	project = {'code': project}
	shot = {'code': shot, 'seqname': shot.split('_')[0]}
	length = 99
	audio_length = 4124999
	audio = 'kumbaya.wav'

	rootdir = 'N:/%s/footage/%s/takes' % (project['code'], shot['code'])

	for layer in layers:
		setup_dragon_scene(rootdir,
		                   shot['code'],
		                   layer,
		                   length,
		                   audio)
	pass

def setup_dragon_scene(rootdir, shotname, layer, endFrame, soundFile):
	args = {
	    'rootdir': rootdir,
	    'seq': shotname.split('_')[0].replace('.','-'),
	    'shot': shotname.split('_')[1].replace('.','-'),
	    'takenum': layer['num_takes'],
	    'layer': layer['code']
	    }

	file_template = tpl.SCENE_ROOT + tpl.FILES

	args['scene_dir'] = tpl.SCENE_ROOT[0].format(**args)
	files = []
	for f in file_template:
		f = Path(f.replace(' / ','/').format(**args))
		files.append(f)
		if 'Desktop.ini' in f:
			print 'skip ', f
			continue
		elif f.endswith('.xml'):
			print 'write', f
			f.write(tpl.XML.format(**args))
		else:
			print 'mkdir', f
			f.mkdir()
	print '\n'.join(files)
	return files

if __name__=='__main__':
	create_take(project = 'solan2',
	            shot = 'q001.0_s001.0',
	            layers = [{'code': 'anim',
	                       'comment': u'',
	                       'name': 'Anim',
	                       'num_takes': 1},
	                      {'code': 'clean',
	                       'comment': u'',
	                       'name': 'CleanPlate',
	                       'num_takes': 1}])