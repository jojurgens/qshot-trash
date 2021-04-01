# 2018
"""
try:
    import init
    import qshot
except ImportError:
    sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot-3')
    import qshot

import qshot.projects.kutoppen.kutoppen_build_hiero as kutopp
import qshot.programs.hiero.build_reel as hbuild
#reload(kutopp), reload(hbuild)

edl = (r"N:\kutoppen\offline\feature\EDL\kutoppen_reel2_fromPremiere_v283.edl")
cutlist = kutopp.CutList(edl)
hbuild.build_reel(cutlist, proxy=True)
"""
from __future__ import print_function
import time
import copy
try:
	import hiero
	import hiero.core as hc
	#project = hc.newProject()
	SEQUENCE = hc.Sequence()
except:
	import qshot.programs.hiero._dummy_hiero as hc
import qshot.programs.hiero as hhiero

import qshot.loggers2 as _loggers
LOG = _loggers.getLogger('qshot.HIERO')
_loggers.setLevel(_loggers.NAG2)
if not LOG.handlers:
	_loggers.addSocketHandler(LOG)
_loggers.addStdoutHandler(LOG)

CLIPS = hhiero.CLIPS
PRINT_CODE = False

def build_reel(cutlist, project=None, sequence=None, proxy=False, comp_only=False, steps=None):
	LOG.notice('build_reel (%i cuts)' % len(cutlist.cuts))
	ERRORS = []
	tm = time.time()
	result = {'trackItems':[],'clips':[],'mediaSources':[]}#, 'qshot_rows': []}
	#project, sequence, subBin = hiero.selectedItems

	project = hc.newProject()
	LOG.info('Create project %s' % project)

	bin1 = hc.Bin("Bin 1")
	LOG.info('Add bin %s' % bin1)

	clipsBin = project.clipsBin()
	clipsBin.addItem(bin1)
	LOG.info('Add clipsBin %s' % clipsBin)

	sequence = hc.Sequence('fucketi') #sequence
	binItem = hc.BinItem(sequence)
	clipsBin.addItem(hc.BinItem(sequence))
	LOG.info('Add sequence')# %s' % sequence)

	tracks = {}
	steps = steps or ['comp']
	for step in steps:
		LOG.debug('Add track for step %s' % step)
		tracks[step] = hc.VideoTrack(step)
		sequence.addTrack(tracks[step])
		LOG.info(tracks[step])

	#for i, cut, shot in enumerate(cutlist.matches):
	cuts_shots = cutlist.matches
	for i, framenum in enumerate(sorted(cuts_shots.keys())):
		shot, cut = cuts_shots[framenum]['shot'], cuts_shots[framenum]['cut']
		version = shot['version_latest']
		if not version:
			LOG.warn('No footage found for cut <%s>' % cut)
			continue

		#ftypes = version['_filetypes']
		footage_path = version['path_proxy'] if proxy else version['path_fullres']
		LOG.debug('Use %s: %s' % ('proxy' if proxy else 'fullres', footage_path))
		##if proxy:
		##	if 'jpeg' not in ftypes and 'jpg' not in ftypes:
		##		footage = version['path_fullres']
		##	else:
		##		footage = version['path_proxy']
		##else:
		##	footage = version['path_fullres']
		##	if 'dpx' in ftypes and 'exr' in ftypes:
		##		footage = footage.replace('dpx', 'exr')
		##	elif 'dpx' not in ftypes and 'exr' not in ftypes:
		##		#footage = version['path_proxy']
		##		#print version['shotname']
		##		pass


		prent = '%s\n%s' % ('#' + ('-' * 80),
	                        '# %i/%i - %s' %  (i+1, len(cuts_shots), cut['code']))

		mediaSource, clip, trackItem = createClip(cut, footage_path, bin1, tracks, prent, ERRORS)

	if ERRORS:
		print('-'*100)
		print('\n'.join(ERRORS))
		print('-'*100)

	LOG.notice('# Added %i cuts in %s seconds' % (len(result['clips']), round(time.time()-tm, 3)))
	print('# Added %i cuts in %s seconds' % (len(result['clips']), round(time.time()-tm, 3)))
	return project, sequence


def createClip(cut, footage, subBin, tracks, prent, ERRORS=None):
	#print cut['code'], footage#if 'anim' in footage:
	track = tracks.get(cut['step'], tracks['comp'])
	if not track:
		return None, None, None
	#if prent:
	LOG.info(prent)

	if footage in CLIPS:
		mediaSource = CLIPS[footage]
	else:
		try:
			mediaSource = hc.MediaSource(footage)
			CLIPS[footage] = mediaSource
		except Exception as err:
			ERRORS.append('Error creating MediaSource of "%s"'%footage)
			LOG.error('Error creating MediaSource of "%s"'%footage)
			return None, None, None
	LOG.debug("mediaSource = hc.MediaSource(r'%s')" % footage)

	try:
		clip = hc.Clip(mediaSource)
		LOG.debug("clip = hc.Clip(%s)" % mediaSource)
	except Exception as err:
		ERRORS.append('Error creating Clip of "%s"'%footage)
		return None, None, None


	subBin.addItem(hc.BinItem(clip))
	LOG.debug("bin1.addItem(hc.BinItem(clip))")
##	if cut['step']=='comp':
##		track = compTrack
##	elif cut['step'] in ('render','cleanup'):
##		track =  cleanupTrack
##	else:
##		track = denoiseTrack

	trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['number']))
	LOG.debug("trackItem = track.createTrackItem('%s-%i')" % (cut['shotname'],cut['number']))

	trackItem.setSource(clip)
	LOG.debug("%s.setSource(%s)" % (trackItem, clip))

	trackItem.setTimelineOut(cut['edit_out'])
	trackItem.setTimelineIn(cut['edit_in'])
	LOG.debug("%s.setTimelineIn(%s)" % (trackItem, cut['edit_in']))
	LOG.debug("%s.setTimelineOut(%s)" % (trackItem, cut['edit_out']))
	#print "%s.setSourceIn(%s)" % (trackItem, cut['source_in_fr'])
	#print "%s.setSourceOut(%s)" % (trackItem, cut['source_out_fr'])


##	if 'anim' in footage:
##		trackItem.setSourceIn(cut['qshot_in'])
##		trackItem.setSourceOut(cut['qshot_out'])
##		if PRINT_CODE:
##			print "trackItem.setSourceIn(%s)" % cut['qshot_in']
##			print "trackItem.setSourceOut(%s" % cut['qshot_out']
##	else:
	if cut['source_in_fr'] is not None and cut['source_out_fr'] is not None:
		trackItem.setSourceIn(cut['source_in_fr'])
		trackItem.setSourceOut(cut['source_out_fr'])
		LOG.debug("%s.setSourceIn(%s)" % (trackItem, cut['source_in_fr']))
		LOG.debug("%s.setSourceOut(%s)" % (trackItem, cut['source_out_fr']))
	else:
		LOG.warn('Missing source_in_fr on cut <%s>' % cut)

	track.addTrackItem(trackItem)
	LOG.debug("%s.addTrackItem(%s)\n" % (track, trackItem))

##	cut['edit_length'] = cut['edit_out'] - cut['edit_in']
##	if cut['source_in_fr'] and cut['source_out_fr']:
##		cut['edit_source_length'] = cut['source_out_fr'] - cut['source_in_fr']
##	else:
##		cut['source_in_fr'] = -1
##		cut['source_out_fr'] = -1
##		cut['edit_source_length'] = None
##
##	print """
##{shotname}
##edit in/out:   {edit_in:>6} - {edit_out:>6}  - length: {edit_length}
##source in/out: {source_in_fr:>6} - {source_out_fr:>6}  - length: {edit_source_length}""".format(**cut.__dict__)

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
##		trackItem.setSourceIn(cut['source_in_fr'])
##		trackItem.setSourceOut(cut['source_out_fr'])
##
##		CLIPS[footage] = [mediaSource, clip, trackItem]
##
##	print 6
##	track.addTrackItem(trackItem)
##	return mediaSource, clip, trackItem