from __future__ import print_function
import sys, time
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from sqlalchemy.orm import joinedload
from qshot.sql.model import Project, Asset, Sequence, Shot, Version

PROJECTCODE = 'momme'
def get_stuff():
	project = create_project()
	assets = do_assets(project)
	seq_query = Sequence.query()\
						.filter(Sequence.projectname=='kardemommeby')\
						.options(joinedload(Sequence.shots).joinedload(Shot.assets))\
						.options(joinedload(Sequence.shots).joinedload(Shot.versions))

	# api.find('Sequence', columns=('*', 'Sequence.shots.assets', 'Sequence.shots.versions'))
	#sqh.print_query(seq_query)
	tm=time.time()
	seqs = seq_query.all()
	print('GIGA QUERY %s' % (time.time()-tm))
	return project, assets, seqs


def create_project():
	momme = Project.find_one(Project.code=='kardemommeby')
	project = Project(code=PROJECTCODE, name='KMB Snapshot Nov 3')
	project_columns = sorted([x for x in project.columns(relationships=False)
							  if not x.endswith('_id') and x not in ('id','code','name')])

	for col in project_columns:
		project[col] = momme[col]
	return project

def do_assets(project):
	assets = {}
	columns = sorted([x for x in Asset.columns(relationships=False)
					  if not x.endswith('_id') and x not in ('id','projectname') ])
	for orig_ass in Asset.find(Asset.projectname=='kardemommeby'):
		ass = Asset(orig_ass.code, project, projectname=project.code)
		for col in columns:
			ass[col] = orig_ass[col]
		assets[ass.code] = ass
		ass.add_to_session()
	return assets

def do_shot(project, sequence, orig_shot, assets):
	s = Shot(orig_shot.code, project, sequence=sequence,
			 projectname=project.code, seqname=sequence.code)
	print('     %s' % s)

	columns = sorted([x for x in s.columns(relationships=False)
					  if not x.endswith('_id') and x not in ('id','projectname') ])
	for col in columns:
		s[col] = orig_shot[col]

	for ass in orig_shot.assets:
		s.assets.append(assets[ass.code])

	do_versions(project, orig_shot, s)
	s.add_to_session()
	return s

def do_versions(project, orig_shot, new_shot):
	columns = sorted([x for x in Version.columns(relationships=False)
					  if not x.endswith('_id') and x not in ('id','projectname') ])

	for orig_version in orig_shot.versions:
		v = Version(orig_version.code,
					project=project,
					sequence=new_shot.sequence,
					seqname=new_shot.sequence.code,
					shotname=new_shot.code,
					projectname=project.code,
					shot=new_shot)
		for col in columns:
			v[col] = orig_version[col]
		v.add_to_session()


def main():
	project, assets, seqs = get_stuff()
	for i, orig_seq in enumerate(seqs):
		print('seq %i of %i: ' % (i+1, len(seqs)))
		seq2 = Sequence(orig_seq.code, project=project,
						projectname=project.code)
		seq_columns = sorted([x for x in seq2.columns(relationships=False)
							  if not x.endswith('_id') and x not in ('id','projectname') ])
		for col in seq_columns:
			seq2[col] = orig_seq[col]

		for s in orig_seq.shots:
			do_shot(project, seq2, s, assets)
	project.add_to_session(True)


if __name__=='__main__':
	main()
