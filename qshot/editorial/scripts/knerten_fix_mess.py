import qshot.api as api
import qshot.editorial.import_edit_08 as imped
####from qshot.sql.model import Shot
####
####
####
##if __name__=='__main__':
##	shots = api.find('Shot',projectname='knerten4')
##	SHITSHOTS = [x for x in shots if x.seqname=='000_movie']
##	NICESHOTS = [x for x in shots if x.seqname!='000_movie']
##	SHITSHOTS_DICT = {}#dict((x.edit_in,x) for x in SHITSHOTS)
##	NICESHOTS_DICT = {}
##
##	for x in SHITSHOTS:
##		if '0165 A059R10R' in x.code:
##			continue
##		if x.edit_in in SHITSHOTS_DICT:
##			print 'DUPE', SHITSHOTS_DICT[x.edit_in], x
##		else:
##			SHITSHOTS_DICT[x.edit_in] = x
##
##	for x in NICESHOTS:
##		if '000_ALL_TAKES' in x.seqname:
##			continue
##		if x.edit_in in NICESHOTS_DICT:
##			print 'DUPE', NICESHOTS_DICT[x.edit_in], x
##		else:
##			NICESHOTS_DICT[x.edit_in] = x
##
##	MATCHES = []
##	ORPHANS = []
##	for c in SHITSHOTS:
##		edit_in = c.edit_in
##		if edit_in in NICESHOTS_DICT:
##			MATCHES.append((SHITSHOTS_DICT.pop(edit_in,None), NICESHOTS_DICT.pop(edit_in)))
##		else:
##			ORPHANS.append(SHITSHOTS_DICT.pop(edit_in, None))
##
##	assert len(NICESHOTS) == len(NICESHOTS_DICT), str([len(NICESHOTS),len(NICESHOTS_DICT)])
##	assert len(SHITSHOTS) == len(SHITSHOTS_DICT), str([len(NICESHOTS),len(SHITSHOTS_DICT)])
##	NICESHOTS_DICT
##
####	SEQNAME = 'pisspunk'
####	ARGS = {
####	    'project':          'knerten4',
####	    'sequence':         SEQNAME,
####	    'import_dir':       r'N:\knerten4\editorial\qshot_import\q000.0_movie',
####	    'enforce_start_on_zero': False,
####	    'fps':              25,
####	    # path override arguments are only needed when import folder contains more than one
####	    # file of that type. If only file exists, Qshot finds it automatically
####	    'path_movie':      'KNERTEN_PICTURELOCK_20161118.mp4', # eg SEQNAME+'_animatic1_v001.mov',
####	    'path_edl':        'KNERTEN_PICTURELOCK_20161118  v2_spor1.edl',
####	    #'cut_range':       [0,20]
####	}
####	app = imped.KnertenImportApp(**ARGS)
####	importer = app.import_sequence()
####	CUTS = importer.cuts
####
####	shots_by_edit = {}
####	for s in SHOTS:
####		shots_by_edit.setdefault(s.edit_in, [])
####		shots_by_edit[s.edit_in].append(s)
####
####	MATCHES = []
####	ORPHANS = []
####	for c in CUTS:
####		edit_in = c.edit_in.frame
####		if edit_in in shots_by_edit:
####			MATCHES.append([c])
####			MATCHES[-1].extend(shots_by_edit[edit_in])
####			for ss in shots_by_edit[edit_in]:
####				ss._CUTTTTT = c
####			c._SHOTTTS =	shots_by_edit[edit_in]
####		else:
####			ORPHANS.append(c)
####	CUTS

SEQNAME = 'pisspunk'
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
app = imped.KnertenImportApp(**ARGS)
importer = app.import_sequence()
CUTS = importer.cuts
SHOTS = api.find('Shot',projectname='knerten4')

shots_by_edit = {}
for s in SHOTS:
	shots_by_edit.setdefault(s.edit_in, [])
	shots_by_edit[s.edit_in].append(s)

MATCHES = []
ORPHANS = []
MISMATCH = []
for c in CUTS:
	edit_in = c.edit_in.frame
	if edit_in in shots_by_edit:
		#s = shots_by_edit[edit_in]
		#for x in ('cut_in','cut_out','edit_out'):
		#	if
		MATCHES.append([c])
		MATCHES[-1].extend(s)
		for ss in shots_by_edit[edit_in]:
			ss._CUTTTTT = c
			if ss.cut_in != c.source_in.frame \
			   or ss.cut_out != c.source_out.frame-1 \
			   or ss.edit_out != c.edit_out_fr-1:
				print int(ss.cut_in) == c.source_in.frame, (int(ss.cut_in), c.source_in.frame)
				print int(ss.cut_out) == c.source_out.frame-1, (int(ss.cut_out), c.source_out.frame-1)
				print int(ss.edit_out) == c.edit_out_fr-1, (int(ss.edit_out), c.edit_out_fr-1)
				MISMATCH.append(ss)

		c._SHOTTTS =	shots_by_edit[edit_in]
	else:
		ORPHANS.append(c)
print MISMATCH