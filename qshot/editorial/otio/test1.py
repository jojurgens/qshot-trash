try:
	import opentimelineio as otio
except ImportError:
	import sys
	sys.path.append(r'C:\qvisten_pipeline\python\OpenTimelineIO')
	import opentimelineio as otio

from  opentimelineio import adapters, schema, opentime
#from  opentimelineio. import adapters, schema
#timeline = adapters.read_from_file(r"N:\sabeltann\editorial\qshot_import\q000.0_v001\q000.0.edl")
#timeline
FPS = 24


def make_clips(track, cuts):
	for name, start, end, media in cuts:
		#length = opentime.RationalTime(end-start+1, FPS)
		rt_start = opentime.RationalTime(start, FPS)
		rt_end  = opentime.RationalTime(end, FPS)
		timerange2 = opentime.range_from_start_end_time(rt_start, rt_end)

		#timerange1 = opentime.TimeRange(start, length)
		##, end = map(opentime.RationalTime, (start, end))
		## BL: otio.schema.GeneratorReference
		source_range = opentime.TimeRange(
			    opentime.RationalTime(start, FPS),
			    opentime.RationalTime(end-start+1, FPS)
			)
		media = schema.ExternalReference(media)

		clip = schema.Clip(name=name, media_reference=media, source_range=timerange2)
		track.append(clip)

timeline = schema.Timeline(name='My "/movie/animatic1.mov"')

##track1 = schema.Track(name='Track1')
##timeline.tracks.append(track1)
##
##track2 = schema.Track(name='Track2')
##timeline.tracks.append(track2)


from qshot.sql.model import Playlist, PlayItem
playlists = Playlist.find(Playlist.projectname=='qshot_test_project',
                          joinedload=['playitems'])
PlayItem.find(PlayItem.projectname=='qshot_test_project',
              joinedload=['version'])

for playlist in playlists:
	track = schema.Track(name=playlist.code)
	timeline.tracks.append(track)

	shotlist = []
	for it in playlist.playitems:
		isinstance(it, PlayItem)
		shotlist.append((it.shotname, it.source_in, it.source_out, it.version.pathXX()))
	make_clips(track, shotlist)

##shotlist2 = (
##    ('s1', 1, 95,    "/movie/animatic2.mov"),
##    ('s2', 96, 205,  "/movie/animatic2.mov"),
##    ('s3', 206, 300, "/movie/animatic2.mov"))
##make_clips(track2, shotlist2)
##
##for clip in timeline.each_clip():
##	print clip

import gui
gui.main(timeline)