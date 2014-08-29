from qshot.sql.model import Project, Shot, Sequence, Task

if __name__=='__main__':
	SOLAN_animatic = Project.find_one(Project.code=='solan2_animatic')
	SOLAN = Project.find_one(Project.code=='solan2')
	SEQ = SOLAN_animatic.sequences[0]

	SHOTS = Shot.find(Shot.projectname=='solan2', joinedload=['tasks'])

	for s in SHOTS:
		s.project = SOLAN_animatic
		s.sequence = SEQ
		for t in s.tasks:
			t.project = SOLAN_animatic

	Shot.commit()


"""
id	code	usernames	worked
21623	bergenser_rig	Frode	2
21628	felle_rig	Frode	3
21639	rasputin_rig	Frode	5
21678	spokelse_model	Armando	-1
22035	sugarCube_shading	Jo	2
22036	tomato_shading	Jo	2
22175	shark_model	Armando	0
22182	torture_device_texture	Heidi	1
22183	torture_device_shading	Heidi	0
22197	draisine_shading	Lucas	2
22207	train_ext_rig	Frode	4
22230	tunnel_home_texture	Heidi	0
22264	castle_lab_texture	Lucas	1
22265	castle_lab_shading	Lucas	2
22270	castle_lab_props_texture	Lucas	0
22271	castle_lab_props_shading	Lucas	2
22287	sewage_rat_colony_texture	Lucas	3
22288	sewage_rat_colony_shading	Lucas	3
22292	sewage_rat_colony_props_texture	Lucas	2
22293	sewage_rat_colony_props_shading	Lucas	2
22313	spaceship_int_model	Heidi	0
22315	spaceship_int_texture	Heidi	3
22316	spaceship_int_shading	Heidi	1
25180	tunnel_end_shading	Heidi	1
26314	freight_train_model	Frode	1
"""
##worked = Task.find(Task.worked!=None)
##for t in worked:
##	print t.worked, t.worked/7.5