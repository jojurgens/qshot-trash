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
from qshot.qsix import map2
from qshot import Path
import datetime
import qshot.api as api
##import qshot.sql.model as m
import qshot.sql.events
import qshot.gui.readers as rd
import qshot.thumbnail as thumbnail
import qshot.sql.helpers as sqh

def update_thumbnails(projectname, overwrite=True):
	no_events = qshot.sql.events.NO_EVENTS2
	qshot.sql.events.NO_EVENTS2 = True

	seqs = api._fnd('Sequence', project=projectname)
	seqs.fetch_shots() # prefetch

	for seq in seqs:
		if not seq.shots:
			continue
		if not seq._thumbnail:
			print('Warning: No thumbnail has been set on %s' % seq)
			continue
		seq_thumbnail = seq.thumbnail
		previous_sources = seq_thumbnail.get('source_versions')

		if not seq.thumbnail or not seq.thumbnail.get('thumbnail_path'):
			continue
		seqthumb_sourceshot = Path(seq.thumbnail['thumbnail_path']).name[:13] # @SHOTNAME_FAIL
		if not seq.shots:
			continue
		try:
			rd.add_latest_version_to_shots(seq.shots, 'date',
										   caller='maintenance.sequence_thumbnail',
										   inject=True, inject_thumbnail=False,)
		except qshot.exc.DebugError as err:
			warnings.warn(repr(err))
			continue

		shot_thumbnails = []
		source_versions = []

		for s in seq.shots:
			if s.version_latest:
				if s.version_latest['_thumbnail']:
					shot_thumbnails.append(qshot.thumbnail.extract_thumbnail(s.version_latest))
					source_versions.append(s.version_latest['id'])
			if (s.code == seqthumb_sourceshot
				and s.version_latest
				and s.version_latest['_thumbnail']):
				# This is the shot that is used for the thumbnail (not filmstrip).
				# Update it with the latest version's thumbnail
				seq_thumbnail = qshot.thumbnail.extract_thumbnail(s.version_latest)

		if previous_sources == source_versions:
			# nothing new here, moving right along
			print('No changes on %s' % seq.code)
			continue
		elif len(shot_thumbnails)==1:
			thumbnail_json = sqh.json_encode(seq_thumbnail)
			seq.setattr('_thumbnail', thumbnail_json)
			seq.commit()
		else:
			print('Updating %s' % seq.code)
			thumbpath = qshot.thumbnail.get_thumbnail_paths('Sequence', seq.projectname, seq.id)
			#filmstrip_path = (thumbdir+'/'+thumbfile.format('jpg')).replace('//','/')
			filmstrip_path  = Path(thumbpath['path']).parent / seq.code+'_filmstrip_%i.jpg'
			#filmstrip_path = '%s/%s_filmstrip_%s.jpg' % (filmstrip_path, seq.code, '%i')
			filmstrip_path.parent.mkdir()

			sourcefiles = [t['thumbnail_path'] % 320 for t in shot_thumbnails
						   if 'thumbnail_path' in t]

			print('SEQ %s - %s shots > %s' % (seq.code, len(sourcefiles), filmstrip_path))
			strip = qshot.thumbnail.filmstrip_montage(None, 320, 180, sourcefiles[:50], filmstrip_path % 320)

			seq_thumbnail['filmstrip_frames'] = len(sourcefiles[:50])
			seq_thumbnail['filmstrip_gapsize'] = None
			seq_thumbnail['filmstrip_path'] = filmstrip_path
			seq_thumbnail['source_versions'] = map2(int, source_versions)
			seq_thumbnail.pop('filmstrip', None)
			seq_thumbnail.pop('thumbnail', None)

			thumbnail_json = sqh.json_encode(seq_thumbnail)
			seq.setattr('_thumbnail', thumbnail_json)
			seq.commit()
	if seqs:
		seqs[0].commit()

	qshot.sql.events.NO_EVENTS2 = no_events
	return seqs


def set_default_thumbnail(projectname):
	seqs = api._fnd('Sequence', project=projectname)
	seqs.shots # prefetch all shots

	for q in seqs:
		if not q._thumbnail and q.shots:
			versions = rd.add_latest_version_to_shots(q.shots,
													  map_entity=False,
													  caller='set_default_thumbnail')
			for v in sorted(versions.values(), key=lambda x: x['code']):
				if v['_thumbnail']:
					q.setattr('_thumbnail', v['_thumbnail'])
					break

	if seqs:
		q.commit()

def run(projectname):
	set_default_thumbnail(projectname)
	update_thumbnails(projectname)

if __name__=='__main__':
	run(sys.argv[1])
	print('Done')
