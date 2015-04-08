"""
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
import qshot.programs.hiero._hiero_scripteditor_run
import qshot.programs.hiero.build_reel2

import qshot.programs.hiero.PimpMySpreadsheet
reload(qshot.programs.hiero.PimpMySpreadsheet)
"""
import time
import copy
# 2015-04-05
#import qshot.apps.conform.load_edl as load_edl
#cutlist = load_edl.load('x')

#import wing

try:
	import hiero.core as hc
except:
	import qshot.programs.hiero._dummy_hiero as hc


def build_reel(cutlist):
	tm = time.time()
	project = None
	result = {'trackItems':[],'clips':[],'mediaSources':[], 'qshot_rows': []}
	name = 'knutsen_reel_01'

	project = project or hc.newProject()
	clipsBin = project.clipsBin() # help(project.clipsBin)

	subBin = hc.Bin('footage')
	clipsBin.addItem(subBin)

	# create the sequence
	sequence = hc.Sequence(name)
	clipsBin.addItem(hc.BinItem(sequence))

	track = hc.VideoTrack('track')
	sequence.addTrack(track)
	#import wing

	for i, cut in enumerate(cutlist[:20]):
		version = cut['version_latest']
		if version:
			footage = version['path_root'] + '/' + version['path_base']
			footage = footage.replace('%s','jpeg')
			print '%i/%i - %s' %  (i+1, len(cutlist), footage)
			mediaSource = hc.MediaSource(footage)

			clip = hc.Clip(mediaSource)
			subBin.addItem(hc.BinItem(clip))

			trackItem = track.createTrackItem('%s-%i' % (cut['shotname'],cut['id']))
			trackItem.setSource(clip)
			trackItem.setTimelineIn(cut['edit_in'])
			trackItem.setTimelineOut(cut['edit_out'])
			trackItem.setSourceIn(cut['edit_source_in'])
			trackItem.setSourceOut(cut['edit_source_out'])
			track.addTrackItem(trackItem)

			result['trackItems'].append(trackItem)
			result['clips'].append(clip)
			result['mediaSources'].append(mediaSource)

			result['qshot_rows'].append({
			    'data': copy.deepcopy(cut),
			    'trackItem': trackItem,
			    'clip': clip,
			    'mediaSource': mediaSource})

	sequence.QSHOT = result['qshot_rows']

	for k in ('project','clipsBin','sequence','track'):
		result[k] = locals()[k]
	print 'Added %i cuts in %s seconds' % (len(result['clips']), round(time.time()-tm, 3))
	return result