"""
Quick and dirty hack to create *all* non-existent tasks on given project/entity type
"""
import sys
sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
from qshot.api.find import find
from qshot.api.task import create
from qshot.config_tasks import get_steps3

ENTITY_TYPE = 'Asset'
PROJECTNAME = 'sabeltann'
ENTITY_IDS = [8388, 8374, 8376, 8448, 8431, 8432, 8392, 8420, 8421, 8422, 8428, 8429, 8391, 8423, 8424, 8434, 8426,
              8427, 8433, 8442, 8443, 8444, 8456, 8435, 8381, 8389, 8378, 8379, 8383, 8425, 8447, 8385, 8380, 8382,
              8384, 8430, 8395, 8419, 8396, 8397, 8398, 8399, 8400, 8401, 8402, 8403, 8404, 8405, 8406, 8407, 8408,
              8409, 8410, 8411, 8412, 8413, 8414, 8415, 8416, 8417, 8204, 8436, 8208, 8207, 8206, 8209, 8210, 8211,
              8440, 8212, 8213, 8437, 8438, 8439, 8216, 8205, 8214, 8174, 8215, 8156, 8418
              ]

if __name__=='__main__':
	entities = find(ENTITY_TYPE, [['id','is',ENTITY_IDS]])
	tasks = entities.fetch_tasks()
	steps = get_steps3(ENTITY_TYPE, PROJECTNAME)

	# Should probably do this with Pandas:
	tasks_exist = {}
	for t in tasks:
		tasks_exist.setdefault(t.entity.id, {})
		tasks_exist[t.entity.id][t.step] = t

	tasks_create = {}

	for ent in entities:
		tasks_by_step = tasks_exist.get(ent.id ,{})
		for step in steps:
			if step not in tasks_by_step.keys():
				tasks_create[(ent.code, step.weight)] = (ent, step.code)

	for k in sorted(tasks_create.keys()):
		(entity, step) = tasks_create[k]
		print 'CREATE %s_%s' % (entity.code, step)

	print '-'*100
	print ('Found %i %ss with %i tasks for %i steps'
		   % (len(entities), ENTITY_TYPE.lower(), len(tasks), len(steps)))
	raw_input('Press Enter to create %i new tasks\n' % len(tasks_create))


	for i, (entity, step) in enumerate(sorted(tasks_create.values())):
		result = create(entity, step, status='urg')
		print '%i of %i: %s' % (i+1, len(tasks_create), result)

	raw_input('Done')
