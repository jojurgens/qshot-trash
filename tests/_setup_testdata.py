import qshot.sql.model_sqlite as m

def two_projects_with_assets(commit=True):
	projectA, projectB = m.Project('projectA'),m.Project('projectB')
	def ass(project, code, subtype=None, description=None):
		a = m.Asset(code,
			            project=project,
			            subtype=subtype,
			            description=description)
		a.add_to_session()
		return a
	projectA.assets = [ass(projectA, 'a1','x'),
	                   ass(projectA, 'a2','y'),
	                   ass(projectA, 'a3','z')]
	projectB.assets = [ass(projectB, 'b1',None,'x'),
	                   ass(projectB, 'b2',None,'y'),
	                   ass(projectB, 'b3',None,'z')]
	projectA.assets[0].technique = 'pinscreen'
	projectA.assets[1].technique = 'pinscreen'
	projectB.assets[1].technique = 'knitting'
	if commit:
		projectA.commit()

	return projectA, projectB

def project_seq_shots(commit=True):
	project = m.Project('project')
	seq1 = m.Sequence('seq1', project=project)
	seq2 = m.Sequence('seq1', project=project)

	shots1 = [m.Shot('seq1_shot%i' % i,
	                 project=project, sequence=seq1) for i in range(5)]
	shots2 = [m.Shot('seq2_shot%i' % i,
	                 project=project, sequence=seq2) for i in range(5)]
	project.add_to_session()
	if commit:
		project.commit()
	return {
	    'project': project,
	    'seq1': seq1, 'seq2': seq2,
	    'shots1': shots1, 'shots2': shots2}




if __name__=='__main__':
	project_seq_shots()