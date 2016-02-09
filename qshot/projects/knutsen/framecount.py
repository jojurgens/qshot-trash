##from qshot import sdict
##import qshot.lib.edl.EDL as edl
##cuts = edl.EditList(r"N:\telle_merge.edl")
##lengths = {}
##for cut in cuts:
##	lengths.setdefault(cut.duration, [])
##	lengths[cut.duration].append(cut)

if __name__=='__main__':
	from qshot.sql.model import Shot
	SHOTLIST = Shot.find(Shot.projectname=='knutsen')
	lengths = {}
	for shot in SHOTLIST:
		length = round(shot.cut_duration, -1)
		lengths.setdefault(length, [])
		lengths[length].append(shot)

	FRAMES = 0
	SHOTS = 0
	SECONDS = 0
	OVER_160_duration = 0
	OVER_160_count = 0
	print 'Rounded off to 10:'
	for duration in sorted(lengths.keys()):
		shots = lengths[duration]
		total_duration = sum([s.cut_duration for s in shots])
		if duration < 4:
			continue
		count = str(len(shots)).rjust(2)
		FRAMES += total_duration
		SHOTS += len(shots)
		SECONDS += (total_duration/24)
		#if duration < 160:
		#	OVER_160 += duration
		#else:
		print '{0:>5} frames: {1:>3} shots - total: {2:>4} frames /{3:>2} sec'\
			  .format(duration, len(shots), total_duration, total_duration/24)
	print 'Total: %i shots / %i frames / %i seconds' % (SHOTS, FRAMES, SECONDS)


	print '-'*80
	lengths = {}
	for shot in SHOTLIST:
		length = shot.cut_duration
		lengths.setdefault(length, [])
		lengths[length].append(shot)

	FRAMES = 0
	SHOTS = 0
	SECONDS = 0
	OVER_160_duration = 0
	OVER_160_count = 0

	print 'Exact numbers:'
	for duration in sorted(lengths.keys()):
		shots = lengths[duration]
		total_duration = sum([s.cut_duration for s in shots])
		if duration < 4:
			continue
		count = str(len(shots)).rjust(2)
		FRAMES += total_duration
		SHOTS += len(shots)
		SECONDS += (total_duration/24)
		#if duration < 160:
		#	OVER_160 += duration
		#else:
		print '{0:>4} frames: {1:>3} shots - total: {2:>4} frames /{3:>2} sec'\
			  .format(duration, len(shots), total_duration, total_duration/24)
	print 'Total: %i shots / %i frames / %i seconds' % (SHOTS, FRAMES, SECONDS)
	SECONDS
	##print 'FRAMES', FRAMES, ',',(FRAMES/24)/60
	##print 'SECONDS', SECONDS, ',',SECONDS/60

