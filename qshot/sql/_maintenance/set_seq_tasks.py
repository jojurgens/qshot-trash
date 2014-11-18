import qshot.api.shot as api_shot
from qshot.config_tasks import STATUSES
from qshot.sql.model import Sequence, Shot


def find_tasks(projectname='knutsen'):
	query_seq = Sequence.query(joinedload=['shots', 'tasks'], precommit=False)\
	    .filter(Sequence.projectname==projectname)

	query_shot = Shot.query(joinedload=['sequence', 'tasks'], precommit=False)\
	    .filter(Shot.projectname==projectname)

	seqs = query_seq.all()
	shots = query_shot.all()

	TASKS = {}
	for q in seqs:
		TASKS[q.code] = {}
		for s in q.shots:
			for t in s.tasks:
				TASKS[q.code].setdefault(t.step, {'status':[],
					                              'users':[],
					                              'due':[],
					                              'start':[],
					                              '_seq': q,
					                              '_bid_days': t.bid_days,
					                              '_duration': t.duration
					                              })
				#status = t.status and STATUSES[t.status] or 'xxx'
				status = STATUSES.get(t.status, STATUSES['wtg'])
				length = s.cut_duration or 0
				TASKS[q.code][t.step]['status'].append((status, length))
				TASKS[q.code][t.step]['users'].append(t.usernames)
				TASKS[q.code][t.step]['due'].append(t.due_date)
				TASKS[q.code][t.step]['start'].append(t.start_date)
	return TASKS


def do_the_shit(TASKS, commit=False):
	FITTER = []
	for seq in TASKS.values():
		for step_code, step in seq.items():
			#	count the number of statuses for given step on sequence
			# {STEP: [ocurrence_count, frame_count]}
			# {{'entity_type': 'Status', 'code'='wtg', 'id': 0}: [6, 201L]}
			status_count = {}
			for status, frames in step['status']:
				status_count.setdefault(status, [0,0])
				status_count[status][0] += 1 # count
				status_count[status][1] += frames # total framecount per status

			# sort statuses within step entry by status weight
			status_sorted = []
			for st in sorted(status_count.keys()):
				status_sorted.append((st, status_count[st][0], status_count[st][1]))
			status_sorted.reverse()
			status_sorted = [[st.code, x,y] for st,x,y in status_sorted]

			# calculate percentage of frames for each status
			for st in status_sorted:
				if step['_seq'].cut_duration:
					frames = float(st[2])
					st.append((frames / step['_seq'].cut_duration) * 100)
				else:
					st.append('?')

	##		lowest_step = status_sorted[0][0]
	##		if lowest_step=='wtg' and len(status_sorted)>1:
	##			if status_sorted[1][0] == 'rdy' and len(status_sorted)>2:
	##				lowest_step = status_sorted[2][0]
	##			else:
	##				lowest_step = status_sorted[1][0]
	##		elif lowest_step=='rdy' and len(status_sorted)>1:
	##			lowest_step = status_sorted[2][0]


			# Now that we have the statuses sorted for current step, the LOWEST status
			# decides what the seq/step status is
			lowest_step = ''
			statuses = [st[0] for st in status_sorted if st[0]!='omt']
			if all([st[0] == 'omt' for st in status_sorted]):
				lowest_step = 'omt'
			elif len(statuses)==1:
				lowest_step = statuses[0]
			elif 'rev' in statuses:
				# whenever any shot in sequence is awaiting approval,
				#  the entire seq/step counts as waiting for approval
				lowest_step = 'rev'
			elif sorted(statuses)==['rdy','wtg']:
				lowest_step = 'rdy'
			else:
				lowest_step = 'ip'

##			for stat in status_sorted:
##				if not lowest_step and st[0] not in ('wtg','rdy','omt'):
##					lowest_step = st[0]
##			if not lowest_step:
##				lowest_step = status_sorted[0][0]


			# deadline is the FIRST deadline on any shot/step in seq
			due = sorted([x for x in step['due'] if x])
			if not due:
				due = None, None
			elif len(due)==1:
				due = (due[0],due[0])
			else:
				if due[0] != due[-1]:
					due # debug
				due = (due[0],due[-1])


			# start is the FIRST start date on any shot/step in seq
			start = sorted([x for x in step['start'] if x])
			if not start:
				start = None, None
			elif len(start)==1:
				start = (start[0],start[0])
			else:
				if start[0] != start[-1]:
					start # debug
				start = (start[0],start[-1])

			entry = {
				'status_count': status_sorted,
				'lowest_step':  lowest_step,
			    'start':        start,
			    'due':          due,
				'users':        sorted(set([x for x in step['users'] if x]))
			}

			# Get corresponding task on sequence. This assumes that all seqs have tasks
			seqtask = [t for t in step['_seq'].tasks if t.step==step_code]
			if seqtask:
				seqtask = seqtask[0]
			else:
				continue

			seqtask.usernames  = ', '.join(sorted(set([x for x in step['users'] if x])))
			seqtask.start_date = start[0]
			seqtask.due_date   = due[0]
			seqtask.status     = lowest_step
			seqtask._metadata  = str(status_sorted)
			seqtask.bid_days   = step['_bid_days']
			seqtask.duration   = step['_duration']

			FITTER.append(entry)

	if commit:
		Sequence.commit()


if __name__=='__main__':
	TASKS = find_tasks('knutsen')
	do_the_shit(TASKS)
	Sequence.commit()
	print 'Done'




