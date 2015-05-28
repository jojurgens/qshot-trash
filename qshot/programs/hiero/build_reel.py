"""
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
import qshot.programs.hiero._hiero_scripteditor_run
import qshot.programs.hiero.build_reel as build_reel

import qshot.apps.conform.load_edl as load_edl
cutlist = load_edl.load('x')

build_reel.build_reel('x1', cutlist)

import copy
cutlist2 = copy.deepcopy(cutlist)
build_reel.build_reel('x2', cutlist2)
"""
import time
import copy
import qshot.programs.hiero as hhiero

##import qshot.programs.hiero as hhiero
##hhiero.PROJECT  = hiero.selectedItems
##hhiero.SEQUENCE  = hiero.selectedItems

try:
	import hiero
	import hiero.core as hc
except:
	import qshot.programs.hiero._dummy_hiero as hc

CLIPS = hhiero.CLIPS
def build_reel(cutlist, project=None, sequence=None, proxy=True, comp_only=True):
	tm = time.time()
	#project = None
	result = {'trackItems':[],'clips':[],'mediaSources':[]}#, 'qshot_rows': []}
	#name = 'knutsen_reel_01'
	#project, sequence, subBin = hiero.selectedItems
##	project = project or hc.newProject()
##	clipsBin = project.clipsBin() # help(project.clipsBin)
##
	subBin = project.bins()[0]
##	clipsBin.addItem(subBin)
##
##	# create the sequence
##	sequence = sequence or hc.Sequence(name)
##	clipsBin.addItem(hc.BinItem(sequence))

	compTrack = hc.VideoTrack('comp')
	sequence.addTrack(compTrack)
	renderTrack, miscTrack = None, None
##	renderTrack = hc.VideoTrack('render')
##	miscTrack = hc.VideoTrack('misc')
##	sequence.addTrack(renderTrack)
##	sequence.addTrack(miscTrack)
##	print project, subBin, sequence
	for i, cut in enumerate(cutlist):#[20:30]):
		version = cut['version_latest']
		if version:
			footage = version['path_proxy']# + '/' + version['path_base']
			if not proxy:
				footage = version['path_proxy'].replace('jpeg','dpx')
				footage = footage.replace('jpg','dpx')
			#footage = footage.replace('%s','jpeg')
##			if 'anim' in footage:
##				footage
			print '%i/%i - %s' %  (i+1, len(cutlist), footage)

			mediaSource, clip, trackItem = createClip(cut, footage, subBin, compTrack, renderTrack, miscTrack)
##			mediaSource = hc.MediaSource(footage)
##
##			clip = hc.Clip(mediaSource)
##			subBin.addItem(hc.BinItem(clip))
##
##			trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['id']))
##			trackItem.setSource(clip)
##			trackItem.setTimelineIn(cut['edit_in'])
##			trackItem.setTimelineOut(cut['edit_out'])
##			trackItem.setSourceIn(cut['edit_source_in'])
##			trackItem.setSourceOut(cut['edit_source_out'])
##			track.addTrackItem(trackItem)
##
####			result['trackItems'].append(trackItem)
####			result['clips'].append(clip)
####			result['mediaSources'].append(mediaSource)
##
####			result['qshot_rows'].append({
####			    'data': copy.deepcopy(cut),
####			    'trackItem': trackItem,
####			    'clip': clip,
####			    'mediaSource': mediaSource})
##
##	#sequence.QSHOT = result['qshot_rows']

##	for k in ('project','clipsBin','sequence','track'):
##		result[k] = locals()[k]
	print 'Added %i cuts in %s seconds' % (len(result['clips']), round(time.time()-tm, 3))
	return project, sequence
##			if 'anim' in footage:
##				footage
def createClip(cut, footage, subBin, compTrack, renderTrack, miscTrack):
	print cut['code'], footage#if 'anim' in footage:
	if footage in CLIPS:
		mediaSource = CLIPS[footage]
	else:
		print 1
		mediaSource = hc.MediaSource(footage)
		CLIPS[footage] = mediaSource

	print 2
	clip = hc.Clip(mediaSource)

	print 3
	subBin.addItem(hc.BinItem(clip))

	print 4
	if cut['step']=='comp':
		track = compTrack
	elif cut['step'] in ('render','denoise','cleanup'):
		track = renderTrack
	else:
		track = miscTrack

	trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['id']))
	print 5
	trackItem.setSource(clip)
	trackItem.setTimelineIn(cut['edit_in'])
	trackItem.setTimelineOut(cut['edit_out'])
	if 'anim' in footage:
		trackItem.setSourceIn(cut['qshot_in'])
		trackItem.setSourceOut(cut['qshot_out'])
	else:
		trackItem.setSourceIn(cut['edit_source_in'])
		trackItem.setSourceOut(cut['edit_source_out'])

	print 6
	track.addTrackItem(trackItem)
	return mediaSource, clip, trackItem


##def createClip(cut, footage, subBin, track):
##	print cut['code'], footage
##	if footage in CLIPS:
##		mediaSource, clip, trackItem = CLIPS[footage]
##	else:
##		print 1
##		mediaSource = hc.MediaSource(footage)
##
##		print 2
##		clip = hc.Clip(mediaSource)
##
##		print 3
##		subBin.addItem(hc.BinItem(clip))
##
##		print 4
##		trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['id']))
##		print 5
##		trackItem.setSource(clip)
##		trackItem.setTimelineIn(cut['edit_in'])
##		trackItem.setTimelineOut(cut['edit_out'])
##		trackItem.setSourceIn(cut['edit_source_in'])
##		trackItem.setSourceOut(cut['edit_source_out'])
##
##		CLIPS[footage] = [mediaSource, clip, trackItem]
##
##	print 6
##	track.addTrackItem(trackItem)
##	return mediaSource, clip, trackItem