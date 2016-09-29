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


"""DENOSIE MASTER FAIL
q006.0_s023.0
q008.7_s054.0
q009.0_s005.0
q009.7_s073.0
q017.0_s034.0
q017.0_s040.0
q020.4_s044.0
q020.4_s050.0
q020.4_s079.5
q021.0_s004.0
q021.0_s016.0
q021.0_s036.0
q021.0_s046.0

"""
try:
	import hiero
	import hiero.core as hc
	project = hc.newProject()
except:
	import qshot.programs.hiero._dummy_hiero as hc

CLIPS = hhiero.CLIPS
PRINT_CODE = False

def build_reel(cutlist, project=None, sequence=None, proxy=True, comp_only=False, steps=None):
	ERRORS = []
	tm = time.time()
	result = {'trackItems':[],'clips':[],'mediaSources':[]}#, 'qshot_rows': []}
	#project, sequence, subBin = hiero.selectedItems

	project = hc.newProject()
	bin1 = hc.Bin("Bin 1")
	clipsBin = project.clipsBin()
	clipsBin.addItem(bin1)

	sequence = hc.Sequence(sequence)
	clipsBin.addItem(hc.BinItem(sequence))
	tracks = {}
	for step in steps:
		tracks[step] = hc.VideoTrack(step)
		sequence.addTrack(tracks[step])

	for i, cut in enumerate(cutlist):
		version = cut['version_latest']
		if version:
			ftypes = version['_filetypes']

			if proxy:
				if 'jpeg' not in ftypes and 'jpg' not in ftypes:
					footage = version['path_fullres']
				else:
					footage = version['path_proxy']
			else:
				footage = version['path_fullres']
				if 'dpx' in ftypes and 'exr' in ftypes:
					footage = footage.replace('dpx', 'exr')
				elif 'dpx' not in ftypes and 'exr' not in ftypes:
					#footage = version['path_proxy']
					#print version['shotname']
					pass


			prent = '%s\n%s' % ('#' + ('-' * 80),
			                    '# %i/%i - %s' %  (i+1, len(cutlist), cut['code']))

			mediaSource, clip, trackItem = createClip(cut, footage, bin1, tracks, prent, ERRORS)

	if ERRORS:
		print '-'*100
		print '\n'.join(ERRORS)
		print '-'*100

	print '# Added %i cuts in %s seconds' % (len(result['clips']), round(time.time()-tm, 3))
	return project, sequence



def createClip(cut, footage, subBin, tracks, prent, ERRORS=None):
	#print cut['code'], footage#if 'anim' in footage:
	track = tracks.get(cut['step'])
	if not track:
		return None, None, None
	if prent:
		print prent

	if footage in CLIPS:
		mediaSource = CLIPS[footage]
	else:
		try:
			mediaSource = hc.MediaSource(footage)
			CLIPS[footage] = mediaSource
		except Exception as err:
			ERRORS.append('Error creating MediaSource of "%s"'%footage)
			return None, None, None


	if PRINT_CODE:
		print "mediaSource = hc.MediaSource(r'%s')" % footage

	try:
		clip = hc.Clip(mediaSource)
	except Exception as err:
		ERRORS.append('Error creating Clip of "%s"'%footage)
		return None, None, None

	if PRINT_CODE:
		print "clip = hc.Clip(mediaSource)"

	subBin.addItem(hc.BinItem(clip))
	if PRINT_CODE:
		print "bin1.addItem(hc.BinItem(clip))"
##	if cut['step']=='comp':
##		track = compTrack
##	elif cut['step'] in ('render','cleanup'):
##		track =  cleanupTrack
##	else:
##		track = denoiseTrack

	trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['id']))
	if PRINT_CODE:
		print "trackItem = track.createTrackItem('%s-%i')" % (cut['shotname'],cut['id'])

	trackItem.setSource(clip)
	if PRINT_CODE:
		print "trackItem.setSource(clip)"

	trackItem.setTimelineOut(cut['edit_out'])
	trackItem.setTimelineIn(cut['edit_in'])
	if PRINT_CODE:
		print "trackItem.setTimelineIn(%s)" % cut['edit_in']
		print "trackItem.setTimelineOut(%s)" % cut['edit_out']
		print "trackItem.setSourceIn(%s)" % cut['edit_source_in']
		print "trackItem.setSourceOut(%s)" % cut['edit_source_out']


##	if 'anim' in footage:
##		trackItem.setSourceIn(cut['qshot_in'])
##		trackItem.setSourceOut(cut['qshot_out'])
##		if PRINT_CODE:
##			print "trackItem.setSourceIn(%s)" % cut['qshot_in']
##			print "trackItem.setSourceOut(%s" % cut['qshot_out']
##	else:
	trackItem.setSourceIn(cut['edit_source_in'])
	trackItem.setSourceOut(cut['edit_source_out'])
	if PRINT_CODE:
		print "trackItem.setSourceIn(%s)" % cut['edit_source_in']
		print "trackItem.setSourceOut(%s)" % cut['edit_source_out']

	track.addTrackItem(trackItem)
	if PRINT_CODE:
		print "track.addTrackItem(trackItem)\n"
	cut['edit_length'] = cut['edit_out'] - cut['edit_in']
	cut['edit_source_length'] = cut['edit_source_out'] - cut['edit_source_in']

	print """
{code}
edit in/out:   {edit_in:>6} - {edit_out:>6}  - length: {edit_length}
source in/out: {edit_source_in:>6} - {edit_source_out:>6}  - length: {edit_source_length}""".format(**cut)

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