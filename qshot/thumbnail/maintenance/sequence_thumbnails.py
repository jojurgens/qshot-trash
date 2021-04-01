from __future__ import print_function
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
import warnings
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
import qshot
from qshot import Path
import datetime
import qshot.api as api
import qshot.sql.model as m
import qshot.reader_new as read3
import qshot.thumbnail as thumbnail

def update_thumbnails(projectname):
	seqs = api._fnd('Sequence', project=projectname)
	seqs.fetch_shots()
	for seq in seqs:
		if not seq._thumbnail:
			print('Warning: No thumbnail has been set on %s' % seq)
			continue
		seq_thumbnail = seq.thumbnail

		seqthumb_sourceshot = Path(seq.thumbnail['thumbnail_path']).name[:13] # @SHOTNAME_FAIL
		try:
			read3.add_master_version_to_shot(seq.shots, 'date',
			                            caller='maintenance.sequence_thumbnail',
			                            inject=True, inject_thumbnail=False,)
		except qshot.exc.DebugError as err:
			warnings.warn(repr(err))
			continue

		shot_thumbnails = []
		for s in seq.shots:
			if s.version_latest:
				if s.version_latest['_thumbnail']:
					shot_thumbnails.append(qshot.thumbnail.extract_thumbnail(s.version_latest))
			if s.code == seqthumb_sourceshot and s.version_latest['_thumbnail']:
				seq_thumbnail = qshot.thumbnail.extract_thumbnail(s.version_latest)
			if len(shot_thumbnails)<3:
				continue

		thumbpath = qshot.thumbnail.get_thumbnail_paths('Sequence', seq.projectname, seq.id)
		#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
		filmstrip_path  = Path(thumbpath['path']).parent / seq.code+'_filmstrip_%i.jpg'
		#filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
		filmstrip_path.parent.mkdir()

		sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails]

		print('SEQ %s - %s shots > %s' % (seq.code, len(sourcefiles), filmstrip_path))
		strip = qshot.thumbnail.filmstrip_montage(None, 320, 180, sourcefiles[:50], filmstrip_path % 320)

		seq_thumbnail['filmstrip_frames'] = len(sourcefiles[:50])
		seq_thumbnail['filmstrip_gapsize'] = None
		seq_thumbnail['filmstrip_path'] = filmstrip_path
		seq_thumbnail.pop('filmstrip', None)
		seq_thumbnail.pop('thumbnail', None)
		seq._thumbnail = str(seq_thumbnail)

		db_seq = m.Sequence.find_one(m.Sequence.id==seq.id)
		db_seq._thumbnail = str(seq_thumbnail)
		db_seq.commit()
	return seqs

def set_default_thumbnail(projectname):
	import qshot.reader_new as read3
	seqs = m.Sequence.find(m.Sequence.projectname==projectname,
						   joined_load=['shots'])
	for q in seqs:
		if not q._thumbnail:
			if q.shots:
				latest_version = read3.add_master_version_to_shot([q.shots[0]],
																  map_entity=False,
																  caller='set_default_thumbnail')
				if latest_version:
					q._thumbnail = latest_version.values()[0]['_thumbnail']
	q.commit()

if __name__=='__main__':
	prj = 'kardemommeby'
	set_default_thumbnail(prj)
	update_thumbnails(prj)
	print('Done')
