from __future__ import print_function
from qshot.api import resolve

from qshot.sql.model import Project,Shot,Sequence,Version
##seq = Sequence.find_one(Sequence.projectname=='solan2_animatic35',
##                        Sequence.code=='q161.0')
##seq.project = s2
##for s in seq.shots:
##	s.project = s2
##	for v in s.versions:
##		v.project = s2
##
##Project.commit()

def move_shot(shot, project, sequence):
	from qshot.api._base import resolve
	#shot = resolve(shot)
	#shot = resolve(project)
	#sequence = resolve(sequence, project)
	print('Move %s to %s' % (shot, project))
	shot.project = project
	print('    Add to %s' % sequence)
	shot.sequence = sequence

	if shot.versions:
		print('    Move versions %s' % shot.versions)
		for x in shot.versions:
			x.project = project
			x.sequence = sequence
	if shot.tasks:
		print('    Move tasks %s' % shot.tasks)
		for x in shot.tasks:
			x.project = project
	if shot.notes:
		print('    Move notes %s' % shot.notes)
		for x in shot.notes:
			x.project = project
	if shot.assets:
		print('    Disconnect assets %s' % shot.assets)
		shot.assets = []

##for shot in s2a4.shots:
##	project =s2a4
##	sequence = shot.sequence
##	for x in shot.versions:
##		x.project = project
##		x.sequence = sequence
##	for x in shot.tasks:
##		x.project = project
##	for x in shot.notes:
##		x.project = project
##	shot.assets = []
##Shot.commit()

def copy_data(source, dest, columns=None):
	"""Copies values of given ``columns`` from ``source`` to ``dest``."""
	source

def move_sequence(sequence_id):
	s2a4 = Project.find_one(Project.code=='solan2_animatic4')
	sequence = Sequence.find_one(Sequence.id==sequence_id, joinedload=['shots'])
	sequence.project = s2a4
	for s in sequence.shots:
		move_shot(s, s2a4, sequence)
	Shot.commit()


def move_deleted_shots():
	s2a4 = Project.find_one(Project.code=='solan2_animatic4')
	purged_seqs = Sequence.find(Sequence.projectname=='solan2_animatic4')
	purged_seqs = dict((q.code, q) for q in purged_seqs)
	shots = Shot.find(Shot.projectname=='solan2', Shot.code.like('%DELETED%'))

	for s in shots:
		seqname = s.sequence.code
		if seqname not in purged_seqs:
			print('Added purged sequence %s' % seqname)
			purged_seqs[seqname] = Sequence(code=seqname, project=s2a4)
		move_shot(s, s2a4, purged_seqs[seqname])
		s.code = s.code.replace(' DELETED','')
		Shot.commit()

if __name__=='__main__':
	#move_sequence(2397)
	move_deleted_shots()
##SEQ = Sequence.find_one(Sequence.id==2411)
##seq_BACKUP = Sequence.find_one(Sequence.code=='q026.0', Sequence.project==s2a4)
##
##for shot in SEQ.shots:

##SEQ.commit()

##shots = Shot.find(Shot.projectname=='solan2', joinedload=['sequence'])
##for s in shots:
##	if s.seqname != s.sequence.code:
##		print s, s.seqname, s.sequence.code
##		s.seqname = s.sequence.code
##Shot.commit()
