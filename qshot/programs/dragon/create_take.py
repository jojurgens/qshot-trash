import os
from qshot import Path
from qshot.api._base import resolve_entity
import qshot.programs.dragon.path_template as tpl


def get_solan_audio(projectname, seqname, shotname):
	return 'N:/{projectname}/editorial/sequences/{seqname}/audio/{shotname}.wav' \
	       % (projectname, seqname, shotname)

def create_take(project, shot, layers):
	project = resolve_entity('Project', project)
	shot = resolve_entity('Shot', shot, project=project)
	#project = {'code': project}
	#shot = {'code': shot, 'seqname': shot.split('_')[0]}
	#length = 99
	audio_length = 4124999
	audio = shot.audio or get_solan_audio(project.code, shot.seqname, shot.code)
	head, tail = 6, 6


	rootdir = 'N:/%s/footage/%s/takes' % (project.code, shot.seqname)
	scene = '{seq}_{shot}'.format(seq=shot.seqname, shot=shot.code.split('_')[1])
	takes = []
	for layer in layers:
		take = '{layer}_t{takenum}'.format(
		    layer=layer['code'], takenum=layer['num_takes'])
		files = setup_dragon_scene(rootdir = rootdir,
		                           scene = scene,
		                           take = take,
		                           endFrame = shot.cut_duration,
		                           head = head,
		                           tail = tail,
		                           soundFile = audio,
		                           clipLength = 4124999)
		files
	Path(rootdir).startfile()
	pass


def setup_dragon_scene(rootdir,
                       scene,
                       take,
                       endFrame, head, tail,
                       soundFile, clipLength):
	args = locals().copy()

	file_template = tpl.SCENE_ROOT + tpl.FILES
	args['scene_dir'] = tpl.SCENE_ROOT[0].format(**args)
	scenedir_exists = Path(args['scene_dir']).exists()

	files = []
	for f in file_template:
		f = Path(f.replace(' / ','/').format(**args))
		files.append(f)
		if 'DESKTOP_INI_SCENE' in f:
			f = Path(f.replace('DESKTOP_INI_SCENE', 'Desktop.ini'))
			if not f.exists():
				print 'write',f
				f.write(tpl.DESKTOP_INI_SCENE)
				os.system('attrib +s "%s"' % f.parent)

		elif 'DESKTOP_INI_TAKE' in f:
			f = Path(f.replace('DESKTOP_INI_TAKE', 'Desktop.ini'))
			if not f.exists():
				print 'write',f
				f.write(tpl.DESKTOP_INI_TAKE)
				os.system('attrib +s "%s"' % f.parent)

		elif f.endswith('.xml'):
			print 'write', f
			f.write(tpl.XML.format(**args))

		else:
			print 'mkdir', f
			f.mkdir()
	print '\n'.join(files)

##	if not scenedir_exists and os.name=='nt':
##		os.system('attrib +s "%s"' % args['scene_dir'])
##		os.system('attrib +s "%s"' % Path(tpl.FILES[-1]).parent)

	return tpl.FRAME.format(**args) % (1, 'jpg')


if __name__=='__main__':
	i = len(Path(r'N:\solan2\footage\q004.0\takes').dirs())
	create_take(project = 'solan2',
	            shot = 'q004.0_s00%i.0' % 4,#(i+1),
	            layers = [{'code': 'anim',
	                       'comment': u'',
	                       'name': 'Anim',
	                       'num_takes': 1},
	                      {'code': 'clean',
	                       'comment': u'',
	                       'name': 'CleanPlate',
	                       'num_takes': 1}])