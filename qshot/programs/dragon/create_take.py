import os
from qshot import Path
from qshot.api._base import resolve_entity
import qshot.programs.dragon.path_template as tpl
import qshot.sql.helpers as sqh
from qshot.sql.model import Take

DESKTOP_INI = 1


def get_solan_audio(projectname, seqname, shotname):
	return 'N:/{projectname}/editorial/sequences/{seqname}/audio/{shotname}.wav' \
	       % (projectname, seqname, shotname)

def create_take(project, shot, layers):
	sqh.execute("DELETE FROM Take WHERE projectname='solan2'")
	project = resolve_entity('Project', project)
	shot = resolve_entity('Shot', shot, project=project)
	takes = dict((t.code,t) for t in shot.takes)
	audio_length = 4124999
	audio = shot.audio or get_solan_audio(project.code, shot.seqname, shot.code)
	head, tail = 10,10

	rootdir = 'N:/%s/footage/%s/takes' % (project.code, shot.seqname)
	scene = '{seq}_{shot}'.format(seq=shot.seqname, shot=shot.code.split('_')[1])

	for layer in layers:
		take_name = '{layer}_t{takenum}'.format(
		    layer=layer['code'], takenum=layer['num_takes'])
		take_code = scene+'_'+take_name
		files = setup_dragon_scene(rootdir = rootdir,
		                           scene = scene,
		                           take = take_name,
		                           endFrame = shot.cut_duration,
		                           head = head,
		                           tail = tail,
		                           soundFile = audio,
		                           clipLength = 4124999)
		if take_code not in takes:
			take = Take(code = take_code,
			            name = take_name,
			            project = project,
			            shots = [shot],
			            take = layer['code'],
			            layer = layer['num_takes'],
			            exposure = 'X1',
			            seqname = shot.seqname,
			            shotname = shot.code)
		else:
			take = takes[take_code]

		take.length = shot.cut_duration + head + tail
		take.head = head
		take.tail = tail
		take.status = 'created'
		take.path_root = files[-1].parent
		take.add_to_session()
		take._thumbnail = tpl.THUMBNAIL
		take.commit()
		#take.path_xml = files[-1]


		print '-'*80
		print shot, take
		print files
		print '-'*80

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
		if 'DESKTOP_INI_SCENE' in f:
			if DESKTOP_INI:
				f = Path(f.replace('DESKTOP_INI_SCENE', 'Desktop.ini'))
				if not f.exists():
					print 'write',f
					f.write(tpl.DESKTOP_INI_SCENE)
					os.system('attrib +s "%s"' % f.parent)
					files.append(f)

		elif 'DESKTOP_INI_TAKE' in f:
			if DESKTOP_INI:
				f = Path(f.replace('DESKTOP_INI_TAKE', 'Desktop.ini'))
				if not f.exists():
					print 'write',f
					f.write(tpl.DESKTOP_INI_TAKE)
					os.system('attrib +s "%s"' % f.parent)
					files.append(f)

		elif f.endswith('.xml'):
			print 'write', f
			f.write(tpl.XML.format(**args))
			files.append(f)

		else:
			print 'mkdir', f
			f.mkdir()
			files.append(f)
	print '\n'.join(files)

##	if not scenedir_exists and os.name=='nt':
##		os.system('attrib +s "%s"' % args['scene_dir'])
##		os.system('attrib +s "%s"' % Path(tpl.FILES[-1]).parent)

	#return tpl.FRAME.format(**args) % (1, 'jpg')
	return files


if __name__=='__main__':
	if Path(r'N:\solan2\footage\q004.0\takes').exists():
		i = len(Path(r'N:\solan2\footage\q004.0\takes').dirs())
	else:
		i = 0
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