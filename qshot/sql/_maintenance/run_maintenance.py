import sys, time
import qshot
import qshot.sql._maintenance.maintenance as maint

qshot.LoggedInUser.set_user('qshot_maintenance')

if __name__=='__main__':
	what = sys.argv[1:]
	tm = time.time()
	if 'task_set_thumbnail_asset' in what:
		maint.task_set_thumbnail_asset(events=True)

	if 'task_set_thumbnail_shot' in what:
		maint.task_set_thumbnail_shot(events=True)#['rulletrappen', 'solan2', 'hakkebakke_pilot']

	if 'note_set_thumbnail' in what:
		maint.note_set_thumbnail(events=True)

	if 'cleanup_task_users' in what: # ok
		maint.cleanup_task_users(events=True)

	if 'cleanup_projectname' in what:
		maint.cleanup_projectname(events=True)

	if 'task_set_note_count' in what:
		maint.task_set_note_count(events=True)

	if 'update_sequence_summaries' in what:
		for prj in ('solan2', 'knutsen',
		            'solan2_animatic35', 'solan2_animatic4'): #, 'solan2_animatic3',   'pelle2', 'solan', 'big_buck_bunny', 'knerten2', 'knerten3'
			maint.update_sequence_summaries(prj, events=True)

	if 'note_set_links' in what:
		maint.note_set_links(events=True)

	if 'cleanup_files' in what:
		maint.cleanup_files('knutsen', events=True)

	print 'Ran %s in %s seconds' % (what[0], round(time.time()-tm, 3))

##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80