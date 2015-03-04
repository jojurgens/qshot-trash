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


def run():
	run_test(test_Api_Asset)

if __name__=='__main__':
	run()