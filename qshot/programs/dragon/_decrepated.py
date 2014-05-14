

##		# a bit hacky: Replace the fullres cr2 with jpg, and the proxy with feed/hq
##		# this is just to make thumbnail creation easier, need to deal w in qshot as well
##		for fv in file_versions:
##			if fv._fullres:
##				for i,f in enumerate(fv._fullres):
##					fv._fullres[i].path = fv._fullres[i].path.replace('.cr2','.jpg')
##					fv._fullres[i].path_full = fv._fullres[i].path_full.replace('.cr2','.jpg')
##			if fv._proxy:
##				for i,f in enumerate(fv._proxy):
##					fv._proxy[i].path      = takepaths['hq'] +'/' + Path(fv._proxy[i].path).name
##					fv._proxy[i].path_full = takepaths['hq'] +'/' + Path(fv._proxy[i].path).name


if __name__=='__main__':
	#do_take_doodah(takedata)
	#print round(time.time()-tm, 3)
	HAKKE_ROOT = Path(r'H:\hakkebakke_pilot\HBS_001.dgn\HBS_001_Take_01\HBS_001_01_X1')
	HAKKE_ROOT = Path(r'R:\feature\hakkebakkeskogen_pilot\takes')
	for shotdir in HAKKE_ROOT.dirs('*.dgn'):
		for takedir in shotdir.dirs('*_Take_*'):
			for exposure in takedir.dirs('*_X*'):
				tm = time.time()
				takedata = paths.resolve_take_from_path_HAKKEBAKKE(exposure)
				do_take_doodah(takedata)
				print round(time.time()-tm, 3), exposure
	print 'DONE', round(time.time()-TM, 3)



def __create_take_folder(project, shot, layers, create_files=True, commit=True):
	#sqh.execute("DELETE FROM Take WHERE projectname='solan2'")
	#if commit:
	project = resolve_entity('Project', project)
	shot = resolve_entity('Shot', shot, project=project)
	takes = dict((t.code,t) for t in shot.takes)
	audio = shot.audio or get_solan_audio(project.code, shot.seqname, shot.code)
	take = None

	audio_length = 4124999
	head, tail = 6,6

	paths = get_paths(project.code, shot.seqname, shot.code)
	rootdir = paths['root']
	scene = paths['scene']

	rootdir, scene = get_paths(project.code, shot.seqname, shot.code)
	#rootdir = 'N:/%s/footage/%s/takes' % (project.code, shot.seqname)
	#scene = '{seq}_{shot}'.format(seq=shot.seqname, shot=shot.code.split('_')[1])

	if not create_files:
		return locals()

	for layer in layers:
		take_name = '{layer}_t{take_num}'.format(
		    layer=layer['code'], take_num=layer['take_num'])
		take_code = scene+'_'+take_name
		args = dict(rootdir = rootdir,
		            scene = scene,
		            take = take_name,
		            endFrame = shot.cut_duration,
		            head = head,
		            tail = tail,
		            soundFile = audio,
		            clipLength = 4124999)
		files = setup_dragon_scene(**args)

		if commit:
			if take_code not in takes:
				take = Take(code = take_code,
					        name = take_name,
					        project = project,
					        shots = [shot],
					        take = layer['code'],
					        layer = layer['take_num'],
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

			print '-'*80
			print shot, take
			print files
			print '-'*80

	Path(rootdir).startfile()

	return locals()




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

	if not scenedir_exists and os.name=='nt':
		os.system('attrib +s "%s"' % args['scene_dir'])
		os.system('attrib +s "%s"' % Path(tpl.FILES[-1]).parent)

	#return tpl.FRAME.format(**args) % (1, 'jpg')
	return files


if __name__=='__main__':
	if Path(r'N:\solan2\footage\q004.0\takes').exists():
		i = len(Path(r'N:\solan2\footage\q004.0\takes').dirs())
	else:
		i = 0
	create_take(project = 'solan2',
	            shot = 'q001.0_s00%i.0' % 4,#(i+1),
	            layers = [{'code': 'anim2',
	                       'comment': u'',
	                       'name': 'Anim',
	                       'take_num': 2},
	                      {'code': 'clean',
	                       'comment': u'',
	                       'name': 'CleanPlate',
	                       'take_num': 1}])