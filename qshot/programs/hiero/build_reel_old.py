"""
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
import qshot.programs.hiero._hiero_scripteditor_run
import qshot.programs.hiero.build_reel
"""

# 2015-04-05
import qshot.apps.conform.load_edl as load_edl
cutlist = load_edl.load()

import wing

import hiero.core as hc

project = None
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

cutlist
"""
cut = cutlist[0]
version = cut['version_latest']
version['path_base']

print '\n'.join(sorted(version.keys()))

for cut in cutlist:
	cutlist[0]
	print cut['code']

mediaSource = hc.MediaSource(r"C:\QVISTEN\solan2\footage\q002.0\shots\q002.0_s001.0\output_comp\v001\q002.0_s001.0_comp_v001.%04d.jpeg")

clip = hc.Clip(mediaSource)
subBin.addItem(hc.BinItem(clip))

trackItem = track.createTrackItem('s001')
trackItem.setSource(clip)
trackItem.setTimelineIn(1000)
trackItem.setTimelineOut(1080)
trackItem.setTimelineIn(1)
trackItem.setTimelineOut(30)
trackItem.setSourceIn(30)
trackItem.setSourceOut(50)
track.addTrackItem(trackItem)
"""




'''
import sys
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2')
sys.path.append(r'S:\pipeline\external\python\site-packages')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
import qshot.api.shot as api_shot
shots = api_shot.find(project='rulletrappen', master_versions='render')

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

sys.version
'''

# example 2
"""
import hiero.core as hc

project = None
name = 'q001'

project = project or hc.newProject()
clipsBin = project.clipsBin() # help(project.clipsBin)

subBin = hc.Bin('footage')
clipsBin.addItem(subBin)

# create the sequence
sequence = hc.Sequence(name)
clipsBin.addItem(hc.BinItem(sequence))

track = hc.VideoTrack('track')
sequence.addTrack(track)

mediaSource = hc.MediaSource(r"C:\QVISTEN\solan2\footage\q002.0\shots\q002.0_s001.0\output_comp\v001\q002.0_s001.0_comp_v001.%04d.jpeg")

clip = hc.Clip(mediaSource)
subBin.addItem(hc.BinItem(clip))

trackItem = track.createTrackItem('s001')
trackItem.setSource(clip)
trackItem.setTimelineIn(1000)
trackItem.setTimelineOut(1080)
trackItem.setTimelineIn(1)
trackItem.setTimelineOut(30)
trackItem.setSourceIn(30)
trackItem.setSourceOut(50)
track.addTrackItem(trackItem)


print '\n'.join(sys.path)

sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
sys.path.append(r'C:\qvisten_pipeline\programfiles\rv\qvisten')


"""

if 'hiero' in sys.executable.lower():
	import hiero.core as hc
else:
	import qshot.programs.hiero._dummy_hiero as hc

SKIP_MISSING = False
STEP_TRACKS = False

def build(edl_path=None, seqnames=None, fullres=False, project=None,
          final_only=None, cut_range=None, placeholders=False):
	tm = time.time()
	name = os.path.splitext(os.path.basename(edl_path))[0]
	editlist = conform.get_edl(edl_path)
	editdata = conform.extract(editlist)
	if cut_range:
		editdata = editdata[cut_range[0]:cut_range[1]]

	project = project or hc.newProject()
	clipsBin = project.clipsBin()

	# create the sequence
	sequence = hc.Sequence(name)
	clipsBin.addItem(hc.BinItem(sequence))

	# create the tracks. These can be:
	# * tracks by status
	# * tracks by footage status
	# * single track
	# * one track for happy shots, one for unhappy
	tracks = {}
	if STEP_TRACKS:
		for step in ('unfin', 'apr', 'cmpt', 'dlvr', 'fin', 'm2', 'slate'):
			tracks[step] = hc.VideoTrack(step)
			sequence.addTrack(tracks[step])
	else:
		tracks['track1'] = hc.VideoTrack('track1')
		sequence.addTrack(tracks['track1'])

	excluded = 0
	shotcount = []
	seqs_override = seqnames is not None
	seqnames = seqnames or sorted(set([c.get('seqname') for c in editdata]))

	# create some bins for it
	reelbin = hc.Bin(name+' bin')
	clipsBin.addItem(reelbin)
	bins = {}

	for seqname in sorted(seqnames):
		bins[seqname] = hc.Bin(seqname)
		reelbin.addItem(bins[seqname])
		#clipsBin.addItem(bins[seqname])

	mediasources = {}
	for cut in editdata:
		##		if exclude(cut, seqnames, seqs_override, reallyfinal_only, final_only):
		##			continue
		##		if not cut['versions']:
		##			if SKIP_MISSING:
		##				continue
		##			else:
		##				error = True
		##				cut['media'] = cut['clip_name'].split(' - ')[-1]
		##
		cut['media'] = _set_cut_media(cut, mediasources, fullres, placeholders)
		mediasources[cut['media']] = hc.MediaSource(cut['media'])


	clips = []
	for i, cut in enumerate(editdata):
		error = False
		if exclude(cut, seqnames, seqs_override, final_only):
			excluded += 1
			continue
		shotcount.append(cut['clip_name'])

##		if cut['media'] not in mediasources:
##			# error placeholder here
##			continue
		clip = hc.Clip(mediasources[cut['media']])
		clips.append(clip)
		bin = bins[cut['seqname']]
		bin.addItem(hc.BinItem(clip))

		if STEP_TRACKS:
			# MOVE THIS TO CONFORM.PY
			if cut['tasks']:
				tasks_by_step = dict((t.step,t)for t in cut['tasks'])
				comp_status = tasks_by_step['comp'].status

				if comp_status in ('apr', 'cmpt', 'fin','dlvr'):
					if cut['m2'] is not None:
						track_name = 'm2'
					else:
						track_name = comp_status
				else:
					track_name = 'unfin'

			elif cut['type']=='slate':
				track_name = 'slate'
			else:
				track_name = 'error'
		else:
			track_name = 'track1'

		trackItem = tracks[track_name].createTrackItem('%04d'%cut['id'])
		trackItem.setSource(clip)

		SLATE = 1
		print '\n',cut['shotname'], cut['snip_head'], cut['snip_tail'], '---'
		print ('{edit_source_in_tc}-{edit_source_out_tc} ({edit_source_in}/{edit_source_out}) - '
		       '{edit_in_tc}-{edit_out_tc} ({edit_out_tc}/{edit_out})').format(**cut)


		trackItem.setSourceIn(   int(cut['edit_source_in']) - SLATE)
		trackItem.setSourceOut(  int(cut['edit_source_out']-1 - SLATE))
		trackItem.setTimelineIn( int(cut['edit_in']))
		trackItem.setTimelineOut(int(cut['edit_out'])-1)

		tracks[track_name].addTrackItem(trackItem)

	_print_result(tm, editdata, shotcount, clips, mediasources, excluded)

	return {'project': project,
	        'sequence':sequence,
	        'tracks':   tracks,
	        'clips':   clips,
	        'clipsBin':clipsBin,
	        'bins':    bins,
	        'mediasources': mediasources
	    }


def _set_cut_media(cut, mediasources, fullres, placeholders=False):

	if placeholders:
		cut['media'] = cut['clip_name']
		return cut['media']

	# crap hack 1: remove file extension
	if cut['media'] not in mediasources and cut['type']!='slate':
		# aww yeah, that %s ext thing wasnt too smarrt
		if cut['media'].endswith('.%s'):
			cut['media'] = cut['media'][:-3]
		# todo: FILETYPE
		# media: Version.media/Version.filetype, NOOOOO
		# Version_proxy, Version.fullres
		def hacky_schmacky(media):
			for fuck in ('dpx','jpg','jpeg','exr'):
				media = media.replace('.'+fuck,'')
			return media
		cut['media'] = hacky_schmacky(cut['media'])


##			if 'version' not in cut:
##				# error placeholder here!
##				continue
##
	# crap hack 2: set whatever file extension
	# TODO: Shouldnt use both media and versions
	# todo: version_latest, version_current, or by pipeline step
	# todo: version_latest - pipeline step option
	version = cut['version_latest']
	if cut['type']=='slate':
		cut['media'] = cut['media']
	elif cut['version_latest']:
		if fullres:
			if 'dpx' in cut['version_latest'].filetypes:
				# solan hacky schmacky
				cut['media'] += '.dpx'
			elif 'exr' in cut['version_latest'].filetypes:
				cut['media'] += '.exr'
		else:
			if 'jpeg' in cut['version_latest']['filetypes']:
				cut['media'] += '.jpeg'
			elif 'jpg' in cut['version_latest']['filetypes']:
				cut['media'] += '.jpg'
			elif 'png' in cut['version_latest']['filetypes']:
				cut['media'] += '.png'
	else:
		cut['media'] = 'MISSING: '+cut['clip_name']
	if 'jpeg.jpeg' in cut['media']:
		cut['media'] = cut['media'].replace('jpeg.jpeg', 'jpeg')
	return cut['media']

def exclude(cut, seqnames, seqs_override, final_only):
	if seqs_override and cut['seqname'] not in seqnames:
		return True

##	comp_status = cut['tasks'].get('comp', {}).get('status')
##	if final_only:
##		if comp_status in ('fin', 'apr'):
##			return True
	return False

def _print_result(tm, editdata, shotcount, clips, mediasources, excluded):
	print '-'*80
	print 'Built reel in %s seconds' % round(time.time()-tm)

	if not isinstance(shotcount, int):
		print 'shotcount lalala'
		shotcount = len(set(shotcount))
	total_shotcount = len(set([c.get('shotname', c['clip_name']) for c in editdata]))
	if shotcount != total_shotcount:
		print '%i of %i shots (%i excluded)' \
		      % (shotcount,total_shotcount,(total_shotcount-shotcount))
	else:
		print shotcount, 'shots'

	if len(clips)==len(mediasources):
		print len(clips), 'clips/media sources'
	else:
		print len(clips), 'clips'
		print len(mediasources), 'media sources'
	if excluded:
		print '%i of %i cuts excluded' % (excluded, len(editdata))


if __name__=='__main__':
	shitfuckers = do_shit()
123


# make bin2 a sub bin of bin1
#bin1.addItem(bin2)

### attach the bins to the project
##clipsBin = myProject.clipsBin()
##clipsBin.addItem(bin1)
##clipsBin.addItem(bin2)
##clipsBin.addItem(bin3)

##def findResourcePath():
##  import PySide.QtCore
##
##  hieroExecutablePath = PySide.QtCore.QCoreApplication.applicationDirPath()
##  resourcesPath = str(os.path.abspath(os.path.join(hieroExecutablePath, "Documentation", "Python", "Resources")))
##
##  # OS X paths are a bit different...
##  if sys.platform.startswith("darwin")  :
##    hieroExecutablePath = os.path.join(hieroExecutablePath, "..")
##    resourcesPath = str(os.path.abspath(os.path.join(hieroExecutablePath, "Resources", "Python", "Resources")))
##
##  return resourcesPath
##
### find the path to the resources that ship with Hiero
##resourcesPath = findResourcePath()

### make some media sources
##root = 'C:/qvisten/N/pelle2/footage/q002.0/shots/'
##source1 = hc.MediaSource(root+'q002.0_s001.0/output_comp/v001/q002.0_s001.0_comp_v001.####.jpeg', startTime=1510)
##source2 = hc.MediaSource(root+'q002.0_s002.0/output_comp/v001/q002.0_s002.0_comp_v001.####.jpeg')
##source3 = hc.MediaSource(root+'q002.0_s003.0/output_comp/v001/q002.0_s003.0_comp_v001.####.jpeg')
##source4 = hc.MediaSource(root+'q002.0_s004.0/output_comp/v001/q002.0_s004.0_comp_v001.####.jpeg')
##source5 = hc.MediaSource(root+'q002.0_s005.0/output_comp/v001/q002.0_s005.0_comp_v001.####.jpeg')
##
### make some clips from the media sources
##clip1 = hc.Clip(source1)
##clip2 = hc.Clip(source2)
##clip3 = hc.Clip(source3)
##clip4 = hc.Clip(source4)
##clip5 = hc.Clip(source5)
##
### add the clips to the bins
##bin1.addItem(hc.BinItem(clip1))
##bin1.addItem(hc.BinItem(clip2))
##bin2.addItem(hc.BinItem(clip3))
##bin3.addItem(hc.BinItem(clip4))
##bin3.addItem(hc.BinItem(clip5))
##
### create a new sequence and attach it to the project
##sequence = Sequence("Reel_1")
##clipsBin.addItem(hc.BinItem(sequence))
##
### helper method for creating track items from clips
##def createTrackItem(track, trackItemName, sourceClip, lastTrackItem=None):
##	# create the track item
##	trackItem = track.createTrackItem(trackItemName)
##
##	# set it's source
##	trackItem.setSource(sourceClip)
##
##	# set it's timeline in and timeline out values, offseting by the track item before if need be
##	if lastTrackItem:
##		trackItem.setTimelineIn(lastTrackItem.timelineOut() + 1)
##		trackItem.setTimelineOut(lastTrackItem.timelineOut() + sourceClip.duration())
##	else:
##		trackItem.setTimelineIn(0)
##		trackItem.setTimelineOut(trackItem.sourceDuration()-1)
##
##	# add the item to the track
##	track.addItem(trackItem)
##	return trackItem
##
### create a track to add items/clips to
##track = hc.VideoTrack("hc.VideoTrack")
##
### create the track items, each one offset from the one before it
##trackItem1 = createTrackItem(track, '0001', clip1)
##trackItem2 = createTrackItem(track, '0002', clip3, lastTrackItem=trackItem1)
##trackItem3 = createTrackItem(track, '0003', clip1, lastTrackItem=trackItem2)
##trackItem4 = createTrackItem(track, '0004', clip1, lastTrackItem=trackItem3)
##trackItem5 = createTrackItem(track, '0005', clip2, lastTrackItem=trackItem4)
##
### add the track to the sequence now
##sequence.addTrack(track)