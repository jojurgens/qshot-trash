from qshot.sql.model import Project, Shot, Sequence, Task

if __name__=='__main__':
	SOLAN_animatic = Project.find_one(Project.code=='solan2_animatic2')
	SOLAN = Project.find_one(Project.code=='solan2')
	SEQ = SOLAN_animatic.sequences[0]

	SHOTS = Shot.find(Shot.projectname=='solan2_animatic2')
	for s in SHOTS:
		seq = Sequence(code = s.code, project=SOLAN)
		for c in s.columns():
			if c in seq.columns() and c not in ('id','project','project_id','tasks','assets','versions','notes'):
				seq[c] = s[c]
		seq.project = SOLAN
		seq.title = seq.location
		seq.add_to_session()
		seq.commit()

Shot.commit()