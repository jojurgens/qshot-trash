import qshot.programs.dragon.paths as tpaths


if __name__=='__main__':
	EXPECT = {
	          'exposure_num':     1,
	          'projectname':      'solan2',
	          'scene_name':       'q004-0_s001-0',
	          'seqname':          'q004.0',
	          'shot_shortname':   's001-0',
	          'take_name':        '1',
	          'hostname':          None,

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
	          'xsheet_root':      'C:/qvisten/solan2/footage/q004.0/xsheets'
	}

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
	          'root':             tpaths.LOCALDIR,
	          'scene_dir':        tpaths.LOCALDIR+'/q004-0_s001-0.dgn',
	          'take_dir':         tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1',
	          'backup_dir':       tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_backup',
	          'exposure_dir':     tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1',
	          'feed_dir':         tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed',
	          'frame':            tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_X1/q004-0_s001-0_1_X1_%04d.%s',
	          'frame_feed':       tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/feed_s001-0_1_X1_%04d.%s',
	          'frame_hq':         tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq/q004-0_s001-0_1_X1_%04d.%s',
	          'hq_dir':           tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/q004-0_s001-0_1_feed/hq',
	          'xml':              tpaths.LOCALDIR+'/q004-0_s001-0.dgn/q004-0_s001-0_Take_1/take.xml',
	          'local_shoot':      True
	}

	paths = tpaths.get_paths('solan2', 'q004.0', 'q004.0_s001.0')
	for k in sorted(paths.keys()):
		print k.ljust(15),paths[k]

	for k,v in paths.items():
		if k in EXPECT:
			assert v == EXPECT[k], k
		elif k in EXPECT_GLOBAL:
			assert v == EXPECT_GLOBAL[k], k
		else:
			raise Exception('you whore')

	print '='*80
	paths = tpaths.get_paths('solan2', 'q004.0', 'q004.0_s001.0', local_shoot=True)
	for k in sorted(paths.keys()):
		if k in EXPECT_LOCAL:
			print k.ljust(15),paths[k]
	for k,v in paths.items():
		if k in EXPECT:
			assert v == EXPECT[k], k
		elif k in EXPECT_LOCAL:
			assert v == EXPECT_LOCAL[k], k
		else:
			raise Exception('you whore')

	print '='*80
	paths = tpaths.get_paths('solan2', 'q004.0', 'q004.0_s001.0',
	                         local_shoot=True, hostname='shabbang')
	for k in sorted(paths.keys()):
		if k in EXPECT_LOCAL:
			print k.ljust(15),paths[k]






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