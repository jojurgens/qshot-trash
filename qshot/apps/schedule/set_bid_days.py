"""
ANIM
sequence_seconds / 5


LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
 eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13


COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
 eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6

"""


from qshot.sql.model import Task


task = Task.find(Task.projectname=='knutsen',
                 Task.code.like('q002.0_%'),
                 Task.link_type=='Shot')

tasks = m.Task
def bid_days_light_comp():
	for s in shots:
		shots_by_seq.setdefault(s.seqname, [])
		shots_by_seq[s.seqname].append(s)
	for seqname, shots in shots_by_seq.items():
		light_tasks = []
		comp_tasks = []
		for s in shots:
			for t in s.tasks:
				if t.step == 'light':
					s._BID_DAYS_LIGHT = (len(shots) * 1.6) / 7
				elif t.step=='comp':
					s._BID_DAYS_COMP = (len(shots) * 1.2) / 7