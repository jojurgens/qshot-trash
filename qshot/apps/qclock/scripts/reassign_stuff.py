from qshot.sql.model import TaskGroup, TaskWork, Task, Project
from qshot.sql.helpers import print_query, execute_query
from qshot.api import retire
##taskgroup = TaskGroup.find_by(step='assfx', project_id=1692, asset_type='char')[0]
##task = Task('fullgass/lisa_assfx/Kristian.k/wtg', id=339647)
##
##assert task.project.id==1692
##
##for task in task.asset.tasks:
##	print(task.taskgroup)
##
##
##task

def find_tasks_with_wrong_project_on_taskgroup(project_id, *filters): # gass: 1692
	PISS = []
	query = Task.query(
		joined_load=['taskgroup']
		).filter(
			#Task.project_id==project_id,
			#Task.asset_id!=None,
			Task.taskgroup_id!=None
		)
	if project_id:
		query = query.filter(Task.project_id==project_id)
	if filters:
		query = query.filter(Task.project_id==project_id)

	for t in query.all():
		if t.taskgroup.project_id != t.project_id:
			PISS.append(t)
	return PISS

def find_tasks_with_taskgroup_mismatch(project_id=None, *filters): # gass: 1692
	taskwork = execute_query(
		'SELECT id, projectname, `name`, hours, task_id, step, taskgroup_id'
		' FROM taskwork WHERE retired=0'# and date>"2024-01-01"'
	)
	tasks = execute_query('SELECT id, `code`, step, taskgroup_id, status FROM task')
	tasks_by_id = {t['id']: t for t in tasks}

	# find taskwork entries whre taskgroup_id is different from task.taskgroup_id OR step is different
	tg_id_mismatch = []
	step_mismatch = []
	no_task = []
	no_taskgrouup = []
	for tw in taskwork:
		if tw['projectname'] in ('ferie_fravaer', 'spermageddon', 'pipe', 'rottefangeren', 'arctic_aqua_screen'):
			continue
		if not tasks_by_id.get(tw['task_id']):
			no_task.append(tw)
		if not tw['taskgroup_id']:
			no_taskgrouup.append(tw)
		if not tw['task_id'] and not tw['taskgroup_id']:
			continue

		task = tasks_by_id[tw['task_id']]
		if task['status']=='fin':
			continue

		if tw['taskgroup_id'] and tw['taskgroup_id'] != task['taskgroup_id']:
			tg_id_mismatch.append((tw, task))
		if tw['step'] != task['step']:
			step_mismatch.append((tw, task))
	tg_id_mismatch_old = [x for x in tg_id_mismatch if '2024' not in x[0]['name']]
	tg_id_mismatch_new     = [x for x in tg_id_mismatch if '2024'        in x[0]['name']]
	for tw, tsk in sorted(tg_id_mismatch, key=lambda x: x[0]['name']):
		print(f"{tw['projectname']} / {tw['name']} - {tw['taskgroup_id']} vs {tsk['taskgroup_id']}")

# DUPE TASKS
#for t in (362377, 362378, 362379)L:
tasks = Task.find(Task.id.in_(['312814', '312856', '312857', '312859', '312863', '312864', '312935', '312937']))
tasks = sorted(tasks, key=lambda t: t.code)
t = tasks[5]

for t in sorted(tasks, key=lambda t: t.code):
	print(t.code, len(t.taskwork), sum([tw.hours or 0 for tw in t.taskwork]))
	if not t.taskwork:
		retire.retire_task(t)
tasks
"""
for tw in [
	22178, 22179, 120403, 120404, 120405, 120406, 120425, 120431, 120433, 120945, 120946,
	120947, 120948, 120953, 146935, 150873, 152293, 152709, 153276, 153734, 153833, 153854,
	155874, 156722, 157979, 159986, 160277, 170795, 170984, 170985, 170986
]:
	retire.retire_taskwork(tw, commit=False)
TaskWork.commit()
TaskWork
"""
##	PISS = []
##	query = Task.query(
##		joined_load=['project', 'taskwork']
##		).filter(
##			#Task.project_id==project_id,
##			#Task.asset_id!=None,
##			Task.taskgroup_id!=None,
##			Project.status=='Active',
##			TaskWork.taskgroup_id != Task.taskgroup_id
##
##		)
##	if project_id:
##		query = query.filter(Task.project_id==project_id)
##	if filters:
##		query = query.filter(*filters)
##	tasks = query.all()
##	tasks
##	for t in query.all():
##		if t.taskgroup.project_id != t.project_id:
##			PISS.append(t)
##	return PISS

driten = find_tasks_with_taskgroup_mismatch()
##"""
##[Task('sabeltann2/q700.0_layout//', id=315592),
## Task('spermageddon/q093.0_s005.0_cache_anim//fin', id=346296),
## Task('pusling/q015.0_comp//tfix', id=293398),
## Task('2020/Prosjektutvikling - Regissør/Rasmus/fin', id=311602),
## Task('rottefangeren/glambek_model/Julian/ip', id=308291),
## Task('/Ferie, syk, etc - 8 Godkjent permisjon m/lønn/Katarina/ip', id=313555),
## Task('/Ferie, syk, etc - 11 Off Work (freelancer)/Ulrik k./ip', id=312929),
## Task('solan_tran/Animasjon - Animatør 1/Roy K./ip', id=310402),
## Task('solan_tran/Animasjon - Animatør 1/Roy K./ip', id=310403)]
## """
##tarmsaus = find_tasks_with_wrong_project_on_taskgroup(None)
##tarmsaus[0]
##
### NO PROJECT
#### [Task('/Ferie, syk, etc - 8 Godkjent permisjon m/lønn/Katarina/ip', id=313555),
####  Task('/Ferie, syk, etc - 11 Off Work (freelancer)/Ulrik k./ip', id=312929)]
##
##
####[Task('fullgass/raceGeneral_rig/Juliette B./ip', id=339945),
#### Task('fullgass/segelfohn_groom/Bjarmi/wtg', id=339903)]
##
##tt = tarmsaus[0]
##tt.taskwork
##tt.taskgroup = None, tt.taskgroup.project
##tt.commit()
##tt.project
##tt.taskgroup.taskwork
##print(f'tt: {tt.project.code},  tg: {tt.taskgroup.project.code}')
##
##ts = segelfohn_groom = Task('fullgass/segelfohn_groom/Bjarmi/wtg', id=339903)
##ts

OLDER POOP:

"""
from qshot.sql.model import TaskGroup, Task, Project, Asset, Sequence, Shot
##taskgroup = TaskGroup.find_by(step='assfx', project_id=1692, asset_type='char')[0]
##task = Task('fullgass/lisa_assfx/Kristian.k/wtg', id=339647)
##
##assert task.project.id==1692
##
##for task in task.asset.tasks:
##	print(task.taskgroup)
##
##
##task

def find_tasks_with_wrong_project_on_taskgroup(project_id, *filters): # gass: 1692
	PISS = []
	query = Task.query(
		joined_load=['taskgroup']
		).filter(
			#Task.project_id==project_id,
			#Task.asset_id!=None,
			Task.taskgroup_id!=None,
			Task.created_at > '2023-01-01'
		).join(
			Project
		).filter(Project.status=='Active')
	if project_id:
		query = query.filter(Task.project_id==project_id)
	if filters:
		query = query.filter(*filters)
	tasks = query.all()
	for t in tasks:
		if t.taskgroup.project_id != t.project_id:
			PISS.append(t)
	return PISS

tarmsaus = find_tasks_with_wrong_project_on_taskgroup(
	None
)
"""
[Task('fullgass/segelfohn_groom/Bjarmi/wtg', id=339903),
 Task('sabeltann2/sabeltann_groom/Bjarmi/fin', id=299678),
 Task('sabeltann2/q700.0_layout//', id=315592),
 Task('spermageddon/q093.0_s005.0_cache_anim//fin', id=346296),
 Task('musse_og_helium_characters/helium_groom/Bjarmi/ip', id=361302),
 Task('fullgass/bronskimlet_model/Julian/fin', id=339872)
 ]
"""
# 

"""
'fullgass/segelfohn_groom/Bjarmi
't.project: 'fullgass'
t.taskgroup: 'musse_og_helium_characters'

sabeltann2/sabeltann_groom/Bjarmi/fin
't.project: 'sabeltann2'
t.taskgroup fullgass/46: Animasjon / Char groom (462037))',
t.taskwork
# correct taskworks except last one ha s wrong taskgroup: TaskWork('sabeltann2 / sabeltann_groom - Bjarmi (2024-04-22)', hours=None, id=170040)

"""
# NO PROJECT
## [Task('/Ferie, syk, etc - 8 Godkjent permisjon m/lønn/Katarina/ip', id=313555),
##  Task('/Ferie, syk, etc - 11 Off Work (freelancer)/Ulrik k./ip', id=312929)]


##[Task('fullgass/raceGeneral_rig/Juliette B./ip', id=339945),
## Task('fullgass/segelfohn_groom/Bjarmi/wtg', id=339903)]

#t = raceGeneral_rig = Task('fullgass/raceGeneral_rig/Juliette B./ip', id=339945)
t = tarmsaus[0]
t.taskwork
for tw in t.taskwork:
	print(tw.taskgroup)
t.project
t.taskgroup
t.taskgroup.project
t.commit()
t.project
t.taskgroup.taskwork
print(f't: {t.project.code},  tg: {t.taskgroup.project.code}')

ts = segelfohn_groom = Task('fullgass/segelfohn_groom/Bjarmi/wtg', id=339903)
ts
"""
