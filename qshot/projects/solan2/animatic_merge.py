# ------------------------------------------------------------------------------
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


from qshot.sql.model import Project, Shot, Sequence, Version


def duplicate_shot(source_shot, project, sequence, code='',
                   copy_versions=False, copy_tasks='NOT IMEPLEMENTED',
                   add_to_session=True, commit=True):
	new_shot = Shot(project=project)
	for k, v in source_shot.__dict__.items():
		if k in ['id','_sa_instance_state','project','projectname','sequence',
		         'seqname','versions']:
			continue
		setattr(new_shot, k, v)
		print k.ljust(20,'.'),v
	new_shot.project  = project  or source_shot.project
	new_shot.sequence = sequence or source_shot.sequence
	if code:
		new_shot

	if copy_versions:
		for v in source_shot.versions:
			duplicate_version(v, new_shot, commit=False)

	if add_to_session or commit:
		new_shot.add_to_session()
		if commit:
			new_shot.commit()

	return new_shot

def duplicate_version(source_version, shot,
                      add_to_session=True, commit=True):
	new_version = Version()
	for k, v in source_version.__dict__.items():
		if k in ['id','_sa_instance_state','project','projectname','sequence',
		         'seqname','versions']:
			continue
		setattr(new_version, k, v)
		print k.ljust(20,'.'),v
	new_version.project = shot.project
	new_version.shot = shot

	# temp rv playback hack for solan35
	if ':' not in new_version.path_base:
		new_version.path_base = os.path.normpath(os.path.join(
		    source_version.path_root, source_version.path_base)).replace('\\','/')

	if add_to_session or commit:
		new_version.add_to_session()
		if commit:
			new_shot.commit()


solan35 = Project.find_one(Project.code=='solan2_animatic35')

##s3_seqs = Sequence.find(Sequence.projectname=='solan2_animatic3')
##s3_seqs = dict((q.code,q) for q in s3_seqs)

s35_seqs = Sequence.find(Sequence.projectname=='solan2_animatic3')
s35_seqs = dict((q.code,q) for q in s35_seqs)

s2_shots = Shot.find(Shot.projectname=='solan2',
                     joinedload=['versions'])
s3_shots = Shot.find(Shot.projectname=='solan2_animatic3',
                     joinedload=['versions'])
s2 = {}
s3 = {}
for s in s2_shots:
	s2.setdefault(s.seqname, [])
	s2[s.seqname].append(s)
for s in s3_shots:
	s3.setdefault(s.seqname, [])
	s3[s.seqname].append(s)
del(s2_shots, s3_shots)


SHOTS = []
for seqname in sorted(s2.keys()):
	if seqname in s3:
		shots = s3[seqname]
		print '#3', seqname, len(shots)
	else:
		shots = s2[seqname]
		print '-2', seqname, len(shots)

seq35 = s35_seqs[s.seqname]
new_shot = duplicate_shot(s, solan35, seq35,
                              copy_versions=True, commit=False)
new_shot

##anm2 = Shot.find(Shot.projectname=='solan2', joinedload=['sequence'])
##anm3 = Shot.find(Shot.projectname=='solan2_animatic3')

#seqs_a2 = dict((s.sequence.code, s.sequence) for s in anm2)
##anm3_seqs = dict((s.sequence.code, s.sequence) for s in anm3)
##
##for code,seq in anm2_seqs.items():
##	if code in anm3_seqs:
##		seq.code = code+'*'
##		print seq.code



SHOTS2 = {}
SHOTS3 = {}
for s in anm2:
	SHOTS2[s.code] = s
for s in anm3:
	SHOTS3[s.code] = s
	if s.code in SHOTS2:
		s.sequence.code = s.sequence.code.replace('*','') + '*'
		print s.sequence.code
		continue

		s_anm2 = SHOTS2[s.code]
		match_cuts_length = [0,0]
		if s.edit_in == s_anm2.edit_in\
		   and s.edit_out == s_anm2.edit_out:
			match_cuts_length[0] = 1
		if s.cut_duration == s_anm2.cut_duration:
			match_cuts_length[1] = 1
		s.sm_match = '%s/%s' % (match_cuts_length[0],match_cuts_length[1])
		s_anm2.sm_match = '%s/%s' % (match_cuts_length[0],match_cuts_length[1])
##	else:
##		s.sm_match = 'NEW'

Shot.commit()