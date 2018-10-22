import os, time
import datetime as dt
from qshot.sql.model import Shot, Playlist, PlayItem, Version

import qshot
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test

SEQ = 'q001.0'
shotlist = Shot.find(Shot.projectname=='sabeltann',
                     Shot.seqname==SEQ,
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
	print item, item.shot.code, '/', item.version.code

Playlist = Playlist(code = SEQ+'_edit_v001',
                    name = SEQ+'_edit_v001',
                    project = shotlist[0].project,
                    shotlist = shotlist,
                    sequences = [shotlist[0].sequence],
                    versions = versions.values(),
                    playitems = items,
                    _thumbnail = items[0]._thumbnail)
Playlist.add_to_session(True)
Playlist

def run():
	_Test_base()

if __name__=='__main__':
	run()