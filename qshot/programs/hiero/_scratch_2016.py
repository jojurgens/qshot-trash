EDL = r'G:\hakkebakke\editorial\publish\reel\2016-09-05_hakkebakke_v076 comp.edl'

import qshot.apps.conform.load_edl as load_edl
import qshot.programs.hiero.build_reel as hbuild
reload(load_edl)
#cutlist = load_edl.load('hakkebakke', EDL)

#wing()
reload(hbuild)
hbuild.build_reel(cutlist, 'hakkebakke', 'reel_1',
                    steps=['denoise','cleanup','comp'], proxy=False)


"""
project = hc.newProject()
bin1 = hc.Bin("Bin 1")
clipsBin = project.clipsBin()
clipsBin.addItem(bin1)
sequence = hc.Sequence('shitfuck')
clipsBin.addItem(hc.BinItem(sequence))
track = hc.VideoTrack('comp')
sequence.addTrack(track)

mediaSource = hc.MediaSource('G:/hakkebakke/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.jpeg')
clip = hc.Clip(mediaSource)
clipsBin.addItem(hc.BinItem(clip))
trackItem = track.createTrackItem('q001.0_s001.0_comp_v001')

trackItem.setSource(clip)
trackItem.setSourceIn(0)
trackItem.setSourceOut(89)
trackItem.setTimelineOut(88284)
trackItem.setTimelineIn(88192)

track.addTrackItem(trackItem)

"""





""""
mediaSource = hc.MediaSource('G:/hakkebakke/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.jpeg')
clip = hc.Clip(mediaSource)
clipsBin.addItem(hc.BinItem(clip))
trackItem = track.createTrackItem('q001.0_s001.0_comp_v001')

trackItem.setSource(clip)
#trackItem.trimIn(33)
#trackItem.trimOut(42)
trackItem.setTimelineIn(88192)
#trackItem.setTimelineOut(88284)

track.addTrackItem(trackItem)
"""