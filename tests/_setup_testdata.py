
import qshot.sql.model as m

def two_projects_with_assets(commit=True):
	print 'setupData1', m.Project.session
	projectA, projectB = (m.Project('projectA', status='active'),
	                      m.Project('projectB', status='active'))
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

def project_seq_shots(commit=True, num_shots=5):
	print 'setupData2', m.Project.session
	project = m.Project('project')
	project.add_to_session()

	seq1 = m.Sequence('seq1', project=project)
	seq2 = m.Sequence('seq2', project=project)

	shots1 = [m.Shot('seq1_shot%i' % (i+1),
	                 cut_in=0, cut_out=10,
	                 project=project, sequence=seq1) for i in range(num_shots)]

	shots2 = [m.Shot('seq2_shot%i' % (i+1),
	                 cut_in=0, cut_out=10,
	                 project=project, sequence=seq2) for i in range(num_shots)]
	if commit:
		project.commit()

	return {
	    'project': project,
	    'seq1': seq1,
	    'seq2': seq2,
	    'shots1': shots1,
	    'shots2': shots2}

def shots_with_tasks(data, commit=True):
	data = data or project_seq_shots(commit=False)
	data['tasks'] = {}
	for shot, step, status in [(data['shots1'][0], 'anim', 'fin'),
	                           (data['shots1'][0], 'light','fin'),
	                           (data['shots1'][0], 'comp', 'ip'),

	                           (data['shots1'][1], 'layout', 'fin'),
	                           (data['shots1'][1], 'anim', 'fin'),
	                           (data['shots1'][1], 'light','rdy'),
	                           (data['shots1'][1], 'comp', 'wtg'),

	                           (data['shots1'][1], 'layout', 'fin'),
	                           (data['shots1'][2], 'anim', 'ip'),
	                           (data['shots1'][2], 'light','wtg'),
	                           (data['shots1'][2], 'comp', 'wtg')]:
		# data['shots1'][3/4] has no tasks!
		taskname = shot.code+'_'+step
		data['tasks'][taskname] = m.Task(taskname, step=step, status=status,
		                                     shot=shot, project=data['project'])
	if commit:
		m.Project.commit()
	return data

def assets_with_tasks(data, commit=True):
	data = data or project_seq_shots(commit=False)
	data['assets'] = {
	    'billy':   m.Asset('billy',type='char', project=data['project']),
	    'bobby':   m.Asset('bobby',type='char', project=data['project']),
	    'benny':   m.Asset('benny',type='char', project=data['project']),

	    'chair' :  m.Asset('chair' ,type='prop', project=data['project']),
	    'table' :  m.Asset('table' ,type='prop', project=data['project']),
	    'bottle':  m.Asset('bottle',type='prop', project=data['project']),

	    'house'  : m.Asset('house'  ,type='prop', project=data['project']),
	    'kitchen': m.Asset('kitchen',type='prop', project=data['project'])}

	for ass, step, status in [(data['assets']['billy'], 'design', 'fin'),
	                          (data['assets']['billy'], 'model',  'fin'),
	                          (data['assets']['billy'], 'rig',    'ip'),

	                          (data['assets']['bobby'], 'design', 'fin'),
	                          (data['assets']['bobby'], 'model',  'fin'),
	                          (data['assets']['billy'], 'rig',    'ip'),

	                          (data['assets']['house'], 'design', 'fin'),
	                          (data['assets']['house'], 'model',  'ip'),
	                          (data['assets']['house'], 'rig',    'omt')]:
		taskname = ass.code+'_'+step
		data['tasks'][taskname] = m.Task(taskname, step=step, status=status,
		                                 asset=ass, project=data['project'])

	if commit:
		m.Asset.commit()



def takes_with_versions(data, commit=False):
	data['takes'] = {}
	TITS = []
	def make_version(project, shot, layer, takenum, step, master=False, **kwargs):
		take_code = '%s_%s_t%i' % (shot.code, layer, takenum)
		if take_code not in data['takes']:
			data['takes'][take_code] = m.Take(take_code, shots=[shot], project=project,
			                                  layer=layer, takenum=takenum)
			TITS.append(data['takes'][take_code])
		take = data['takes'][take_code]
		return m.Version(shot.code+'_%s_t%i_%s' % (layer, takenum, step),
			             take = take,
			             shot = shot,
			             project = project,
			             **kwargs)

	data = data or project_seq_shots(commit=False)
	p,s1,s2 = data['project'],data['shots1'][0],data['shots1'][1]

##	t = data['takes'] = {
##	    s1.code + '_anim1_t1':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1, main=True),
##	    s1.-============n code + '_anim1_t2':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1, status='rej'),
##	    s1.code + '_anim2_t1':  m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1),
##	    s1.code + '_clean1_t1': m.Take(s1.code+'_anim1_t1', shots=[s1], project=p, layer='anim1', takenum=1)}

	data['versions'] = {
	    s1.code + '_anim1_t1_shoot':   make_version(p, s1, 'anim1', 1, 'shoot',   master=True),
	    s1.code + '_anim1_t1_denoise': make_version(p, s1, 'anim1', 1, 'denoise', master=True),
	    s1.code + '_anim2_t1_shoot':   make_version(p, s1, 'anim1', 2, 'shoot'),
	    s1.code + '_anim1_t2_shoot':   make_version(p, s1, 'anim2', 1, 'shoot'),
	    s1.code + '_anim1_t2_denoise': make_version(p, s1, 'anim2', 1, 'denoise'),
	    s1.code + '_anim1_t2_cleanup': make_version(p, s1, 'anim2', 1, 'cleanup'),
	    s1.code + '_clean1_t1_shoot':  make_version(p, s1, 'clean1',1, 'shoot'),

	    # seq 1, shot 2
	    s2.code + '_anim1_t1_shoot':   make_version(p, s2, 'anim1', 1, 'shoot',   master=True),
	    s2.code + '_clean1_t1_shoot':  make_version(p, s2, 'clean1',1, 'shoot'),
	}

	if commit:
		m.Take.commit()
	return data


def seq2_shot_with_versions(data, commit=False):
	data = data or project_seq_shots(commit=False)
	shot = data['shots2'][0]
	def make_version(layer, versionnum, step, **kwargs):
		return m.Version(shot.code+'_%s_v%03d' % (layer, versionnum),
		                 shot = shot, project = data['project'],
		                 step = step, **kwargs)
	data['versions'] = {
	    'main_v001':  make_version('anim1', 1, 'render', master=True),
	    'main_v002':  make_version('anim1', 1, 'render', master=True),
	    'main_v003':  make_version('anim1', 2, 'render'),
	    'main_v004':  make_version('anim2', 1, 'render', master=True),
	    'fix_v001':   make_version('fix',   1, 'render'),
	    'fix_v002':   make_version('fix',   2, 'render'),
	    'fix_v003':   make_version('fix',   2, 'render')}

	if commit:
		m.Take.commit()

if __name__=='__main__':
	shots_with_tasks(None)