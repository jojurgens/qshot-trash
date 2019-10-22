"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create_task
from qshot.config.tasks import get_steps
import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'Qshot'
from qshot import LoggedInUser
LoggedInUser.set_user('qshot')

#ENTITY_TYPE = 'Asset'
#PROJECT_ID = 1202 # sab 1202, knut 1005
#ENTITY_IDS = []
#EXCLUDE = [38225, 38766, 38767, 38768, 38769, 38770, 38771, 38772, 38964, 38965, 35049, 35050, 35051, 35052, 35065, 35069, 35070, 35071, 39208, 36646, 37216, 36673, 36729, 36771, 36947, 36953, 36961, 36957, 36956, 36954, 36955, 36958, 36959, 36960, 36962, 37072, 38987, 38988, 37089, 37217, 37242, 37243, 37244, 37245, 37246, 37247, 37248, 37249, 37250, 37251, 37252, 37253, 37260, 37261, 37263,
#           37262, 37491, 37506, 37508, 37510, 37507, 37509, 37511, 37519, 37525, 37612, 37620, 37621, 37619, 37622, 37623, 37624, 37625, 37631, 37632, 37871, 37927, 37965, 37972, 38014, 38013, 37994, 38012, 38567, 38015, 38127, 38126, 38129, 38130, 38132, 38140, 38207, 38213, 38214, 38215, 38216, 38217, 38218, 38220, 38221, 38226, 38227, 38297, 38302, 38420, 38433, 38434, 38435, 38436, 38438, 38981, 38982, 38442, 38445, 38444, 38898, 38899, 38900, 38989, 38990, 38993, 38996, 39133, 39134, 39135, 39166, 39167, 39179, 39200, 39204, 40414, 40415, 38446, 38447, 39205,
#           39206, 39207, 38578, 38575, 38581, 38589, 38590, 38600, 38613, 38702, 38703, 38724, 38712, 38728, 38733, 38738, 38903, 38980, 39018, 39017, 39243, 38966, 38967, 38968, 38969, 38970, 38582, 38748, 38586, 38884, 38986, 38991, 38992, 38994, 38995, 38715, 38971, 39096, 39244, 39113, 39114, 39115, 39116, 39117, 38887, 38888, 38889, 38890, 38891, 38892, 38893, 39127, 38895,
#           38946, 38949, 38950, 38983, 39028, 38984, 38985, 39022, 39023, 39024, 39128, 39029, 39030, 39037, 39034, 39129, 39130, 39031, 39042, 39048, 39045, 39033, 39032, 39036, 39035, 39053, 39131, 39132, 39064, 39069, 37953, 37954, 37955, 37956, 37957, 37958, 37959, 37960, 37961, 38616, 38617, 38618, 39015, 38620, 38883, 38973, 40406, 40407, 40673, 40674, 37661, 40494, 40495, 40496, 40497, 40498, 40499, 39201, 39222, 39223, 39226, 42866, 42657, 42878, 42658, 39229, 42879, 39230, 42880, 39231, 39232, 39233, 39234, 39235, 39236, 39237, 39238, 39239, 39240, 39241, 39242, 40500, 40501, 40509, 40510, 40511, 40512, 40812, 40845, 40681, 40682, 40683, 40684, 40685, 40686, 40687, 40688, 40689, 40690, 40691, 40692, 40693, 40694, 40695, 41006, 41007, 41090, 40503, 40504, 40505, 40506, 40507, 40508, 40923, 40924, 40925, 40926, 40927, 40816, 40817, 40818, 40819, 40820, 40821, 40822, 40823, 38997, 38998, 38999, 39000, 39001]

"""
FAIL
SELECT `Asset`.id, `Asset`.code, `Asset`.status
FROM `Asset`
WHERE `Asset`.retired = FALSE
	AND `Asset`.project_id = 1202
	AND `Asset`.status != 'omt'

CORRECT
SELECT `Asset`.id, `Asset`.code, `Asset`.status
FROM `Asset`
WHERE `Asset`.retired = FALSE
	AND `Asset`.project_id = 1202
	AND `Asset`.status != 'omt' OR Asset.status IS NULL

id  text
1   ''
2   'foo'
3   NULL

SELECT id, text FROM table WHERE where text != 'omt'
SELECT id, text FROM table WHERE where text != 'omt'

"""

def _get_fuckers(entity_type, project_id, entity_ids=None):
	if entity_ids:
		entities = find(entity_type, id=entity_ids)
	else:
		entities =  find(entity_type, project_id=project_id)
	tasks = entities.fetch_tasks()
	steps = get_steps(entity_type, tasks[0].projectname)
	return entities, tasks, steps

def check_entity(ent, tasks_by_step, steps, tasks_create, count):
	if ent.status=='omt':
		return
	#tasks_by_step = tasks_by_entity.get(ent.id, {})
	for step in steps:
		##if (step in ('editorial', 'animatic')
		##    or (PROJECT_ID==1202 and step == 'colkey')):
		##	continue
		if (ent.project_id==1202
		    and ent.entity_type in ('Sequence', 'Shot')
		    and step not in ('layout', 'anim', 'block')):
			continue
		if step not in tasks_by_step.keys():
			tasks_create[(ent.code, step.weight)] = (ent, step.code)
			count['entities'].append(ent)
			count['steps'].append(step)

def run(entity_type, project_id, entity_ids=None):
	entities, tasks, steps = _get_fuckers(entity_type, project_id)

	# Should probably do this with Pandas:
	tasks_by_entity = {}
	for t in tasks:
		tasks_by_entity.setdefault(t.entity.id, {})
		tasks_by_entity[t.entity.id][t.step] = t

	tasks_create = {}
	count = {'entities': [], 'steps': []}

	for ent in entities:
		check_entity(ent, tasks_by_entity.get(ent.id, {}), steps, tasks_create, count)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print('Missing task: %s_%s' % (entity.code, step))

	print('-'*100)
	print ('Found %i %ss with %i missing tasks on %i different steps'
           % (len(set(count['entities'])), entity_type.lower(),
              len(tasks_create),
              len(set(count['steps']))))
	if not tasks_create:
		raw_input('Nothing to do here')
		sys.exit(0)

	raw_input('Press Enter to create_task %i new tasks\n' % len(tasks_create))

	for i, (entity, step) in enumerate(sorted(tasks_create.values())):
		result = create_task(entity, step, status='wtg')
		print '%i of %i: %s' % (i+1, len(tasks_create), result)

	raw_input('Done')


if __name__=='__main__':
	entity_type = sys.argv[1]
	project_id = sys.argv[2]
	run(entity_type, project_id)
