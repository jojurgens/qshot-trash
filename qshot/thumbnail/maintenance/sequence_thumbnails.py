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
from qshot import Path, _extract_thumbnail
import datetime
import qshot.api as api
import qshot.sql.model as m
import qshot.reader_new as read3
import qshot.thumbnail_party as thumbnail_party
import qshot._shameful_hacks as shame

def go_baby(projectname):
	seqs = api.find('Sequence', project=projectname)
	seqs.fetch_shots()
	for seq in seqs:
		if not seq._thumbnail:
			print 'Warning: No thumbnail has been set on %s' % seq
			continue
		seq_thumbnail = seq.thumbnail

		seqthumb_sourceshot = Path(seq.thumbnail['thumbnail_path']).name[:13] # @SHOTNAME_FAIL
		try:
			read3.add_master_version_to_shot(seq.shots, 'date',
			                            caller='maintenance.sequence_thumbnail',
			                            inject=True, inject_thumbnail=False,)
		except (qshot.FUCK_THIS_SHIT, qshot.DebugError) as err:
			warnings.warn(repr(err))
			continue

		shot_thumbnails = []
		for s in seq.shots:
			if s.version_latest:
				if s.version_latest['_thumbnail']:
					shot_thumbnails.append(_extract_thumbnail(s.version_latest))
			if s.code == seqthumb_sourceshot and s.version_latest['_thumbnail']:
				seq_thumbnail = _extract_thumbnail(s.version_latest)
			if len(shot_thumbnails)<3:
				continue

		thumbpath = shame.thumbnail_path_2015('Sequence', seq.projectname, seq.id)
		#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
		filmstrip_path  = Path(thumbpath['path']).parent / seq.code+'_filmstrip_%i.jpg'
		#filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
		filmstrip_path.parent.mkdir()

		sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails]

		print 'SEQ %s - %s shots > %s' % (seq.code, len(sourcefiles), filmstrip_path)
		strip = thumbnail_party.filmstrip_montage(None, 320, 180, sourcefiles, filmstrip_path % 320)

		seq_thumbnail['filmstrip_frames'] = len(sourcefiles)
		seq_thumbnail['filmstrip_gapsize'] = None
		seq_thumbnail['filmstrip_path'] = filmstrip_path
		seq_thumbnail.pop('filmstrip', None)
		seq_thumbnail.pop('thumbnail', None)
		seq._thumbnail = str(seq_thumbnail)

		db_seq = m.Sequence.find_one(m.Sequence.id==seq.id)
		db_seq._thumbnail = str(seq_thumbnail)
		db_seq.commit()
	return seqs


if __name__=='__main__':
	go_baby('solan3')
	go_baby('kutoppen')
	print 'Done'
