"""
import sys
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
sys.path.append(r'S:\pipeline\external\python\site-packages')
import qshot.api.shot as api_shot
shots = api_shot.find(project='rulletrappen', master_versions='comp')
"""

import hiero.core as hc
name = 'rulletrappen'

project = hc.newProject()
clipsBin = project.clipsBin()
sequence = hc.Sequence(name)
clipsBin.addItem(hc.BinItem(sequence))
videoTrack = hc.VideoTrack(name)
sequence.addTrack(videoTrack)
bin = hc.Bin(name+' bin')
clipsBin.addItem(bin)
mainBin = bin

seqnames = sorted(set([s.seqname for s in shots]))

bins = {}
for seqname in seqnames:
    bins[seqname] = hc.Bin(seqname)
    mainBin.addItem(bins[seqname])


mediasources, clips = {},[]

#shot =  shots[0]
offset = 0
prev_seq = 'q001.0'
for i, shot in enumerate(shots):
    if not shot.version_latest:
        continue
    if shot.seqname != prev_seq:
        offset += shots[-i].edit_out
        prev_seq = shot.seqname
    #print shot.code, shot.edit_in, shot.edit_out, '-', shot.cut_in, shot.cut_out
    path =  shot.version_latest.pathXX()
    mediaSource = hc.MediaSource(path)
    clip = hc.Clip(mediaSource)
    bin = bins[shot['seqname']]
    bin.addItem(hc.BinItem(clip))

    trackItem = videoTrack.createTrackItem(shot['code'])
    trackItem.setSource(clip)

    offset += shot['cut_duration']

    """
    trackItem.setSourceIn(   offset + int(shot['edit_in']))
    trackItem.setSourceOut(  offset + int(shot['edit_out']))
    trackItem.setTimelineIn( int(shot['cut_in']))
    trackItem.setTimelineOut(int(shot['cut_out']))
    """
    trackItem.setSourceIn(   int(shot['cut_in']))
    trackItem.setSourceOut(  int(shot['cut_out']-1))
    trackItem.setTimelineIn( offset + int(shot['edit_in']))
    trackItem.setTimelineOut(offset + int(shot['edit_out'])-1)

    videoTrack.addTrackItem(trackItem)
    print shot.code, shot.edit_in, shot.edit_out, '-', shot.cut_in, shot.cut_out












"""
import os
from hiero.core import *
myProject = projects()[-1]
clipsBin = myProject.clipsBin()
sequences = clipsBin.sequences()

for seq in sequences:
    for track in seq.activeItem().videoTracks():
        for item in track.items():
            # Create a clip with the new media source
            #print item, item.source()
            newPath = switchPath(item)
            print newPath

            newClip = Clip(MediaSource(newPath))
            #newClip.setSourceIn(
            # Add clip to bin.
            clipsBin.addItem(BinItem(newClip))
            # Replace the source of the track item with new clip
            item.setSource( clip );
"""
item.sourceIn()
item.sourceOut()


    """
    trackItem.setSourceIn(   int(shot['cut_in']))
    trackItem.setSourceOut(  int(shot['cut_out']-1))
    trackItem.setTimelineIn( offset + int(shot['edit_in']))
    trackItem.setTimelineOut(offset + int(shot['edit_out'])-1)



def switchPath(item):
    origClip = item.source()
    origMediaSource = origClip.mediaSource()
    mediaSource = item.source().mediaSource()
    versionDir = os.path.dirname(mediaSource.firstpath())
    filename = mediaSource.filenameHead()
    newPath = '%s/%s%%04d.dpx' % (versionDir, filename)
    return newPath


"""