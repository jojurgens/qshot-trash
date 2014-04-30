def fuckYeah(shots): # q20 gap 50 WHATHE FUCK

	gap_before = 0
	for i, s in enumerate(shots):
		if i < len(shots)-1:
			next_shot = shots[i+1]
		else:
			next_shot = {'cut_in_orig': None}

		in_ = s['cut_in_orig'] #= s['cut_in']# source_in
		out = s['cut_out_orig']#= s['cut_out']# source_out

		if gap_before:
			s['audio_in'] = s['cut_in_orig'] - gap_before - 1

		if next_shot['cut_in_orig'] and (next_shot['cut_in'] - s['cut_out']) > 1:
			gap = float(next_shot['cut_in'] - s['cut_out'])
			gap = int(gap / 2) - 1
		else:
			gap = 0
		s['audio_out'] = s['cut_out_orig'] + gap - 1

		s['audio_offset'] = '%s, %s' % (gap_before, gap)
		#'orig: %s-%s; new: %s-%s; pre/post: %s/%s -- %s==%s'\
##	      % (s['cut_in_orig'], s['cut_out_orig'], s['audio_in'], s['audio_out'], gap_before, gap,
##	        s['cut_out_orig']+gap+gap_before,
##		    s['cut_out_orig']+gap+gap_before==next_shot['cut_in_orig'])

		if i < len(shots)-1 and next_shot['cut_in']-s['cut_out']>1: # if there's a gap
			# push gap onto next shot
			gap_before = shots[i+1]['cut_in'] - s['cut_out'] - 1

			gap_before = gap_before - gap - 2

	#for s in shots:
	#	print s['duration_summary']
	return shots