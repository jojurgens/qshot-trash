# rom tripletex importer

def update_bid_days(projectname, commit=True):
	"""Sets bid days on sequences. This is then copied to shots by copy_seq_to_shot(). Not sure about layout"""
	LOG.info("update_bid_days on %s" % projectname)
	tm = tm_total = time.time()

	seqs = m.Sequence.find(m.Sequence.projectname==projectname,
						   #m.Sequence.code=='q065.7',
	                       m.Sequence.status!='omt',
						   m.Sequence.sequence_type.notin_(['extra','test']),
	                       joinedload=['shots'])
	shot_ids = []
	for i, seq in enumerate(seqs):
		shot_ids.extend([s.id for s in seq.shots])

	LOG.debug('SQL: Found %i sequences with %i shots in %s sec' \
	      % (len(seqs), len(shot_ids), round(time.time()-tm, 3)))
	api.sequence.set_length(projectname, seqs, CYAN=CYAN, RESET=RESET)

	changes = []
	layout_sec_per_day = projectconfig.sec_per_day(projectname, 'layout')
	for i, seq in enumerate(seqs):
		ttm = time.time()
		seqshots = [s for s in seq.shots
		            if s.cut_duration > 0 and  s.sec_per_day>0 and s.status!='omt']
		seq_animtask = m.Task.find(m.Task.sequence_id==seq.id, m.Task.step=='anim')
		#LOG.nag('Find tasks on seq %i of %i: %s - %s sec' % (i+1, len(seqs), seq.code, round(time.time()-ttm, 3)))

		if seq_animtask:
			task = seq_animtask[0]
			fps = s.project.fps or qshot.constants.FPS_DEFAULT
			shot_bid_days = [(s.cut_duration / fps) / s.sec_per_day
		                     for s in seqshots]
			bid_days = sum(shot_bid_days)

			if task.bid_days is not None and round(bid_days, 4) != round(task.bid_days, 4):
				changes.append('Change bid days on sequence/%s from %.02f to %0.2f'
				               % (task.code, task.bid_days, bid_days))
				print(CYAN + 'Change bid days on sequence/%s from %.02f to %0.2f'
					  % (task.code, task.bid_days, bid_days))
				LOG.nag(changes[-1])
				if commit:
					task.bid_days = bid_days

			elif task.bid_days is None:
				changes.append('Set bid_days to 0 on sequence/%s' % task)
				LOG.nag(changes[-1])
				task.bid_days = 0
		else:
			if seq.status!='omt':
				LOG.warn('No anim task on %s' % seq)
	if changes:
		qshot._BREAKPOINT

	# Just auto-set layout bid days - unless default is -1, which means we won't
	# use bid days on a project (Knerten5, for example)
	for i, seq in enumerate(seqs):
		if layout_sec_per_day != -1:
			seq_layouttask = m.Task.find(m.Task.sequence_id==seq.id,
				                          m.Task.step=='layout', precommit=False)
			if seq_layouttask:
				task = seq_layouttask[0]
				fps = task.project.fps or qshot.constants.FPS_DEFAULT
				bid_days = seq.cut_duration / fps / layout_sec_per_day
				if (not task.bid_days \
					or round(task.bid_days, 4) != round(bid_days, 4))\
					and not (task.bid_days==0 and bid_days==0):
					changes.append('Auto change bid_days on sequence/%s from %0.2fs to %0.2fs - %s/%s/%s (length/fps/sec_per_day)'
						           % (task.code, task.bid_days, bid_days, seq.cut_duration, 24, layout_sec_per_day))
					LOG.info(changes[-1])
					if commit:
						task.bid_days = bid_days
				##else: LOG.debug('Dont change bid days (%s) on %s (%s)' % (bid_days, task.code, task.bid_days))
			elif projectname!='kardemommeby':
				LOG.nag('No layout task on %s' % seq)

	if changes:
		LOG.info('set_layout_anim_bid...\n\t%s' % '\n\t'.join(sorted(changes)))
		if commit:
			msg='Updating %i sequence tasks' % len(changes); PRINT('\n'+msg); LOG.info(msg)
			PRINT('Now updating shots')
			m.commit()
		else:
			PRINT('\nFound changes on %i sequence tasks' % len(changes))
			PRINT('COMMIT is False, so no changes saved')
	else:
		LOG.debug('Found no changes on sequence tasks, but checking shots in any case')
		print('\nFound no changes on sequence tasks, but checking shots in any case')

	_timing('update_bid_days', tm_total)
	copy_seq_to_shot(projectname, commit=commit)

	LOG.debug('Finished update_bid_days in %s sec' % round(time.time()-tm, 3))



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
