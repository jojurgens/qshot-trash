

def __set_seqtask_biddays():
	from qshot.sql.model import Task
	import qshot.apps.schedule.tripletex_import2 as trip
	tasks = Task.find(Task.link_type=='Sequence',
		              Task.projectname=='elias',
		              Task.step.in_(['layout','anim']),
		              joinedload=['sequence'])

	def _update_shots(seqtask, bid_days):
		shottasks = Task.find(Task.shot_id.in_([x.id for x in seqtask.sequence.shots]),
		                      Task.step==t.step)
		for st in shottasks:
			if round(bid_days,3) != round(st.bid_days,3):
				PRINT('   %s %s > %s' % (st, st.bid_days, bid_days))
				st.bid_days = bid_days

	for t in tasks:
		bid_days = t.sequence.cut_duration / 24 / trip.SEC_PER_DAY[t.step]
		if t.bid_days:
			if round(bid_days,3) != round(t.bid_days,3):
				PRINT('%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)

		else:
			if t.bid_days != bid_days:
				PRINT('%s %s > %s' % (t.code, t.bid_days, bid_days))
				t.bid_days = bid_days
				_update_shots(t, bid_days)

	Task.commit()
