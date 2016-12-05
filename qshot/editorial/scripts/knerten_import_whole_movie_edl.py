import qshot.editorial.import_edit_08 as importedl




class KnertenImportApp(importedl.ImportEdlApp):
	def get_shotname_from_cut(self, cut, seqname, num): # plugin/hook
		imp = self.importer
		shotnum = cut.lines[0].split(' ')[0][2:]
		name = '%s %s %s' % (shotnum, cut.reel, cut.clip_name or '')
		return name.strip().replace('.MOV','')

	def get_versionname(self, project, sequence, shot, cut, paths, movie):
		return shot['code'] + '_picturelock'

	def set_shot_data(self, cut, shot): # plugin/hook
		super(KnertenImportApp, self).set_shot_data(cut, shot)
		shot.title = '%s %s' % (cut.reel, cut.clip_name)



if __name__=='__main__':
	SEQNAME = '000_movie'
	ARGS = {
	    'project':          'knerten4',
	    'sequence':         SEQNAME,
	    'import_dir':       r'N:\knerten4\editorial\qshot_import\q000.0_movie',
	    'enforce_start_on_zero': False,
	    'fps':              25,
	    # path override arguments are only needed when import folder contains more than one
	    # file of that type. If only file exists, Qshot finds it automatically
	    'path_movie':      'KNERTEN_PICTURELOCK_20161118.mp4', # eg SEQNAME+'_animatic1_v001.mov',
	    'path_edl':        'KNERTEN_PICTURELOCK_20161118  v2_spor1.edl',
	    #'cut_range':       [0,20]
	}
	app = KnertenImportApp(**ARGS)
	importer = app.import_sequence()
	#app.show_changes()
	#importer.analyze()
	#importer.paths._repr_html_()
	importer.execute(dry_run=True, create_thumbnails=False)
"""
"C:\qvisten_pipeline\programfiles\video\ffmpeg\ffmpeg\bin\ffmpeg.exe" -i "N:\knerten4\editorial\qshot_import\q000.0_movie\KNERTEN_PICTURELOCK_20161118.mp4"  -vf scale=320:-1  N:\knerten4\editorial\qshot_import\q000.0_movie\img\knark_%07d.jpg
"""