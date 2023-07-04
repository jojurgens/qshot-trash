from __future__ import print_function
try:
	import opentimelineio as otio
except ImportError:
	import sys
	sys.path.append(r'C:\qvisten_pipeline\python\OpenTimelineIO')
	import opentimelineio as otio

from  opentimelineio import adapters, schema, opentime
try:
	import qshot
except ImportError:
	import sys
	sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')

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
		media = schema.ExternalReference(media,
		                                 available_range=source_range)

		clip = schema.Clip(name=name, media_reference=media, source_range=timerange2)
		track.append(clip)

timeline = schema.Timeline(name='boig')

track1 = schema.Track(name='Track1')
timeline.tracks.append(track1)

track2 = schema.Track(name='Track2')
timeline.tracks.append(track2)

shotlist2 = (
    ('s1', 1, 163, r"N:\kardemommeby\fea"+r"ture\movies\shots\comp\q002.5\dnxhd\q002.5_s001.0_comp_v002.mov"),
    ('s2', 1, 85,  r"N:\kardemommeby\fea"+r"ture\movies\shots\comp\q002.5\dnxhd\q002.5_s002.0_comp_v001.mov"),
    ('s3', 1, 53,  r"N:\kardemommeby\fea"+r"ture\movies\shots\comp\q002.5\dnxhd\q002.5_s003.0_comp_v001.mov"))
make_clips(track1, shotlist2)
#make_clips(track2, shotlist2)

for clip in timeline.each_clip():
	print(clip)

adapters.write_to_file(timeline, r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\editorial\otio\test1.otio")
#adapters.write_to_file(timeline, r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-master\qshot\editorial\otio\test1.xml")

import gui
gui.main(timeline)

timeline.range_of_child
#from qshot.sql.model import Cutlist, CutItem
#Cutlists = Cutlist.find(Cutlist.projectname=='qshot_test_project',
                          #joinedload=['cut_items'])
#CutItem.find(CutItem.projectname=='qshot_test_project',
              #joinedload=['version'])

#for Cutlist in Cutlists:
	#track = schema.Track(name=Cutlist.code)
	#timeline.tracks.append(track)

	#shotlist = []
	#for it in Cutlist.playitems:
		#isinstance(it, PlayItem)
		#shotlist.append((it.shotname, it.source_in, it.source_out, it.version.path()))
	#make_clips(track, shotlist)
