from cutlist import *

def apply_sequences(seqlist, shotlist):
	'''Given a CutList with a list of shots belonging to different sequences,
	*and* one containing shots, applies the corresponding sequence to each shot
	object, by matching on edit in/out.

	For example, two sequences with the following in/out: ::

	   seq1: 1-1000
	   seq2: 1001-2000

	And a bunch of shots: ::

	  shot1: 1-300
	  shot2: 309-1000
	  shot3: 1001-1500
	  shot4: 1501-2000

	Will result in: ::

	  seq1: shot1, shot2
	  seq2: shot3, shot4

	The relevant sequence object is applied to each shot, and each shots is
	assigned to the corresponding sequence.shots: ::

	  seq1.shots > shot1, shot2
	  shot1.sequence > seq1

	Raises ``ValueError`` if any shot in list overlaps between two different sequences'''

	for seq in seqlist.shots:
		if seq['edit_in'] == 19791:#19791 # HACKETY HACK SHIT solan animatic 1
			1
		if int(seq['name'])>160:
			1

		seq['shots'] = []
		#seq_time_ranges[(seq['edit_in'], seq['edit_out'])] = seq
		seq['code'] = 'q%03d.0' % float(seq['name'])
		prev = seq

	seq_shots = {}
	for shot in shotlist.shots:
		start,end = shot['edit_in'],shot['edit_out']
		for seq in seqlist.shots:
			# 51     <=           52        71 <=   72
			if start==19791 and seq['edit_in'] == 19791:#19791
				# HACK FIX ME
				# transition between shots on seq break
				seq['edit_out'] = end
				1
			if seq['edit_in'] <= start and end <= seq['edit_out'] >= end:
				shot['sequence'] = seq
				#shot['code'] = seq['code'] + '_q%03d.0' % int(seq['name'])
				seq['shots'].append(shot)
				seq_shots[seq['code'], shot['name'], start] = shot
	del(seq, start, end, shot)

	shots_renamed = {}
	for seq in seqlist.shots:
		if seq['shots']:
			for i, shot in enumerate(seq['shots']):
				shot['code'] = seq['code'] + '_s%03d.0' % (i+1)
				shots_renamed[shot['code'], shot['edit_in']] = shot
	del(seq, i, shot)

	ERRORS = {}
	for shot in shotlist.shots:
		if not 'sequence' in shot:
			ERRORS[shot['edit_in']] = shot

	if len(shotlist.shots) != len(shots_renamed):
		raise ValueError('Failed to match all shots to sequences. Look out for overlaps and shit')
	return True