# ------------------------------------------------------------------------------
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
""" Sync animatic 2 and 3 on Solan2 to animatic 35"""

from qshot.sql.model import Project, Shot, Sequence, Version
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True


def duplicate_shot(source_shot, project, sequence, code='',
                   copy_versions=False, copy_tasks='NOT IMPLEMENTED',
                   add_to_session=True, commit=True):
	code = code or source_shot.code
	new_shot = Shot(project=project, code=code)
	for k, v in source_shot.__dict__.items():
		if k in ['id','_sa_instance_state','project','projectname','sequence',
		         'seqname','versions']:
			continue
		setattr(new_shot, k, v)
		#print k.ljust(20,'.'),v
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
	new_version = Version(code=source_version.code)
	for k, v in source_version.__dict__.items():
		if k in ['id','_sa_instance_state','project','projectname','sequence',
		         'seqname','versions']:
			continue
		setattr(new_version, k, v)
		#print k.ljust(20,'.'),v
	new_version.project = shot.project
	new_version.shot = shot

	# temp rv playback hack for project_35
	if ':' not in new_version.path_base:
		if source_version.path_root:
			new_version.path_base = os.path.normpath(os.path.join(
				source_version.path_root, source_version.path_base)).replace('\\','/')
		else:
			new_version.path_base = os.path.normpath(os.path.join(
				shot.project.path_root, source_version.path_base)).replace('\\','/')

	if add_to_session or commit:
		new_version.add_to_session()
		if commit:
			new_version.commit()
	return new_version


project_35 = Project.find_one(Project.code=='solan2_animatic35')

##s3_seqs = Sequence.find(Sequence.projectname=='solan2_animatic3')
##s3_seqs = dict((q.code,q) for q in s3_seqs)

s35_seqs = Sequence.find(Sequence.projectname=='solan2_animatic35')
s35_seqs = dict((q.code,q) for q in s35_seqs)

s2_shots_list = Shot.find(Shot.projectname=='solan2',
                     joinedload=['versions'])
s3_shots_list = Shot.find(Shot.projectname=='solan2_animatic3',
                     joinedload=['versions'])

a2_shots, a2_by_code, a3_shots = {},{},{}
for s in s2_shots_list:
	a2_shots.setdefault(s.seqname, [])
	a2_shots[s.seqname].append(s)
	a2_by_code[s.code] = s
for s in s3_shots_list:
	a3_shots.setdefault(s.seqname, [])
	a3_shots[s.seqname].append(s)
del(s2_shots_list, s3_shots_list)

def sync_seq(seqname, a3_shots, project_35, a2_by_code, a2_shots):
	seq35 = s35_seqs[seqname]
	if seqname in a3_shots:
		shots = a3_shots[seqname]
		for s in shots:
			new_shot = duplicate_shot(s, project_35, seq35,
			                          copy_versions=True, commit=False)
			new_shot.description = 'a3 %i' % s.id
			if '(' not in  new_shot.sequence.code:
				new_shot.sequence.code = new_shot.sequence.code + ' (3)'

			# use version from anm2 if none exists on corresponding shot in anm3
			if not s.versions and not s._thumbnail:
				shot_anm2 = a2_by_code.get(s.code)
				if shot_anm2:
					s._thumbnail = shot_anm2._thumbnail
					for v in shot_anm2.versions:
						new_version = duplicate_version(v, new_shot, commit=False)
						new_version.name = 'a2-'+new_version.name
						new_version.code = 'a2-'+new_version.code
						#new_shot.versions.append(new_version)
						new_shot.description = new_shot.description + 'v2'
			else:
				for v in new_shot.versions:
					v.name = 'a3-'+v.name
					v.code = 'a3-'+v.code
					new_shot.description = new_shot.description + 'v3'

	else:
		shots = a2_shots[seqname]
		#print seqname in s35_seqs,'-2', seqname, len(shots)
		for s in shots:
			new_shot = duplicate_shot(s, project_35, seq35,
			                          copy_versions=True, commit=False)
			new_shot.description = 'a2 %i v2' % s.id
			if '(' not in  new_shot.sequence.code:
				new_shot.sequence.code = new_shot.sequence.code + ' (2)'

for seqname in sorted(a2_shots.keys()):
	sync_seq(seqname, a3_shots, project_35, a2_by_code, a2_shots)

for seqname in sorted(a3_shots.keys()):
	if seqname not in a2_shots:
		seq35 = s35_seqs[seqname]
		shots = a3_shots[seqname]
		#print seqname in s35_seqs, '#3', seqname, len(shots)
		for s in shots:
			new_shot = duplicate_shot(s, project_35, seq35,
				                      copy_versions=True, commit=False)
			new_shot.description = 'a3 %i v3' % s.id
			if '(' not in  new_shot.sequence.code:
					new_shot.sequence.code = new_shot.sequence.code + ' (3)'


Project.commit()
seq35 = s35_seqs[s.seqname]
new_shot = duplicate_shot(s, project_35, seq35,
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



##SHOTS2 = {}
##SHOTS3 = {}
##for s in anm2:
##	SHOTS2[s.code] = s
##for s in anm3:
##	SHOTS3[s.code] = s
##	if s.code in SHOTS2:
##		s.sequence.code = s.sequence.code.replace('*','') + '*'
##		#print s.sequence.code
##		#continue
##
##		s_anm2 = SHOTS2[s.code]
##		match_cuts_length = [0,0]
##		if s.edit_in == s_anm2.edit_in\
##		   and s.edit_out == s_anm2.edit_out:
##			match_cuts_length[0] = 1
##		if s.cut_duration == s_anm2.cut_duration:
##			match_cuts_length[1] = 1
##		s.sm_match = '%s/%s' % (match_cuts_length[0],match_cuts_length[1])
##		s_anm2.sm_match = '%s/%s' % (match_cuts_length[0],match_cuts_length[1])
####	else:
####		s.sm_match = 'NEW'
##
##Shot.commit()