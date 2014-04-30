from qshot.sql.model import Shot, Sequence
SHOTS = Shot.find(Shot.projectname=='solan2')
##for s in SHOTS:
##	seq = Sequence(s.code,
##	               project = s.project)
##	Sequence.session.add(seq)

SHOTS = dict((s.code, s) for s in SHOTS)

SEQS = Sequence.find(Sequence.projectname=='solan2')
SEQS = dict((s.code, s) for s in SEQS)

for seq in SEQS.values():
	shot = SHOTS.get(seq.code)
	if not shot:
		continue
	for c in Shot.columns():
		if c in 'id sequence seqname project projectname'.split(' '):
			continue
		setattr(seq, c, shot[c])
	#seq.int_ext = shot.int_ext
	seq.location = shot.location
	seq.frame_count = shot.cut_duration
	seq.seconds = shot.seconds
Shot.commit()