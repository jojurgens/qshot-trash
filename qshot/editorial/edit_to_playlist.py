import os, time
import datetime as dt
from qshot.sql.model import Shot, Playlist, PlayItem, Version

import qshot
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test

def create_playlist(projectname, seqname, version_number, paths=None):
	shotlist = Shot.find(Shot.projectname==projectname,
		                 Shot.seqname==seqname,
		                 order_by=Shot.cut_in)

	import qshot.reader_new as read4
	versions = read4.add_master_version_to_shot(shotlist)
	versions = Version.find(Version.id.in_([v['id'] for v in versions.values()]))
	versions = dict((v.shot_id, v) for v in versions)

	items = []
	for i, shot in enumerate(shotlist):
		version = versions.get(shot.id)

		item = PlayItem(code       = version.code,
			            project    = shot.project,
			            shot       = shot,
			            sequence   = shot.sequence,
			            version    = version,
			            link_type  = 'Version',
			            _thumbnail = version._thumbnail,
			            cut_order  = (i+1)*100,
			            cut_in     = shot.cut_in,
			            cut_out    = shot.cut_out,
			            edit_in    = shot.edit_in,
			            edit_out   = shot.edit_out,
			            source_in  = version.source_in,
			            source_out = version.source_out,
			            audio      = shot.audio,
			            audio_offset = shot.audio_offset,
			            cut_duration = shot.cut_duration,
			            )
		items.append(item)
		print item, 'Shot/Version:', item.shot.code, '/', item.version.code

	if not paths:
		paths = {}

	playlist = Playlist(code = '%s_edit_v%03d' % (seqname, version_number),
		                name = '%s_edit_v%03d' % (seqname, version_number),
		                project = shotlist[0].project,
		                shotlist = shotlist,
		                sequences = [shotlist[0].sequence],
		                versions = versions.values(),
		                playitems = items,
		                playlist_type = 'editorial',
		                _thumbnail = items[0]._thumbnail,
		                source_audio = paths.get('audio',''),
		                source_movie = paths.get('movie',''),
		                edl = paths.get('edl','')
	                    )
	playlist.add_to_session(True)
	return playlist

if __name__=='__main__':
	create_playlist('sabeltann', 'q014.0', 1)