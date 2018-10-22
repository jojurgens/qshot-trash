import os, time
import datetime as dt
from qshot.sql.model import Shot, Playlist, PlayItem

import qshot
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test

shots = Shot.find(Shot.projectname=='sabeltann',
                  Shot.seqname=='q030.0',
                  joinedload=['versions'],
                  order_by=Shot.cut_in)


items = []
for i, shot in enumerate(shots):
	version = [v for v in shot.versions if v.step=='animatic']
	if version:
		version = version[0]
	else:
		continue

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

Playlist = Playlist(code='q030.0_animatic_v000',
                    name = 'q030.0_animatic_v000',
                    project = shots[0].project,
                    shots = shots,
                    sequences = [shots[0].sequence],
                    playitems = items,
                    _thumbnail = items[0]._thumbnail)
Playlist.add_to_session(True)
Playlist

def run():
	_Test_base()

if __name__=='__main__':
	run()