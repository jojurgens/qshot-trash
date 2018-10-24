import os, time
import datetime as dt

import qshot
from qshot import Path
from qshot.sql.model import Sequence, Shot, Playlist, PlayItem, Version, EditVersion
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.reader_new as read4

IMPORT_DIR = (r'N:\sabeltann\editorial\qshot_import\animatic3.5'
              r'\{SEQNAME}_animatic3.5_v{VERSION:03d}')

def create_sabel_playlist(project, sequence, version_number):
	shotlist = Shot.find(Shot.project_id==project.id,
		                 Shot.sequence_id==sequence.id,
		                 order_by=Shot.cut_in)
	if not shotlist:
		return
	versions = read4.add_master_version_to_shot(shotlist)
	versions = Version.find(Version.id.in_([v['id'] for v in versions.values()]))
	versions = dict((v.shot_id, v) for v in versions)

	items = []
	for i, shot in enumerate(shotlist):
		version = versions.get(shot.id)
		item = PlayItem(code       = version.code if version else shot.code+' (no version)',
			            project    = project,
			            shot       = shot,
			            sequence   = sequence,
			            version    = version,
			            link_type  = 'Version',
			            _thumbnail = version._thumbnail if version else '',
			            cut_order  = (i+1)*100,
			            cut_in     = shot.cut_in,
			            cut_out    = shot.cut_out,
			            edit_in    = shot.edit_in,
			            edit_out   = shot.edit_out,
			            source_in  = version.source_in if version else None,
			            source_out = version.source_out if version else None,
			            audio      = shot.audio,
			            audio_offset = shot.audio_offset,
			            cut_duration = shot.cut_duration,
			            )
		items.append(item)

	import_dir = IMPORT_DIR.format(SEQNAME=seq.code,  VERSION=version_number)

	playlist = Playlist(code = '%s_edit_v%03d' % (seq.code, version_number),
		                name = '%s_edit_v%03d' % (seq.code, version_number),
		                project = shotlist[0].project,
		                shotlist = shotlist,
		                sequences = [shotlist[0].sequence],
		                versions = versions.values(),
		                playitems = items,
		                playlist_type = 'editorial',
		                _thumbnail = items[0]._thumbnail
	                    )

	paths = {
	    'audio': import_dir + r"\q030.0_animatic3.5_v001.wav",
	    'movie': import_dir + r"\q030.0_animatic3.5_v001_stb.mov",
	    'edl':   import_dir + r"\q030.0_animatic3.5_v001.edl",
	    'xml':   import_dir + r"\q030.0_animatic3.5_v001.xml"
	}
	for k, path in paths.items():
		path = Path(path)
		if path.exists():
			paths[k+'_date'] = path.modified().datetime
		else:
			del paths[k]

	editversion = EditVersion(code='%s_edit_v%03d' % (seq.code, version_number),
	                          number=version_number,
	                          project=project,
	                          sequence=sequence,
	                          playlist=playlist,
	                          _thumbnail=playlist._thumbnail,
	                          **paths)
	editversion.add_to_session(commit=True)
	return editversion

if __name__=='__main__':
	#create_sabel_playlist({'code': 'sabeltann'}, 'q014.0', 1)
	seqs = Sequence.find(Sequence.projectname=='sabeltann')
	for seq in seqs:
		create_sabel_playlist(seq.project, seq, 1)