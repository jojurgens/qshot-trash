import qshot
qshot.LoggedInUser.set_user('qshot sm_set_animator'+qshot.__version__)
import qshot.sql.events
#qshot.sql.events.NO_EVENTS = True
if __name__=='__main__':
	import qshot.api.find as api_find
	LINKED = {'Task': {'conditions': [{'conditions': [
		                                     ['status', 'is', ['apr', 'ip', 'fin', 'rdy']],
		                                     ['step', 'is', 'shoot'],
		                                     ['projectname', 'is', u'solan2'],
		                                     ['link_type', 'is', 'Shot']],
		                      'operator': 'and'}],
		      'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api_find.find('Shot', linked=LINKED, joinedload=['takes','tasks'])

	changes = []
	for shot in shots['records']:
		if not shot.lighting_camera:
			#if not shot.sched_anim:
			take_dates = []
			takes = api_find.find('Take', ['shots>Shot.id', 'is', [shot.id]],
				                  joinedload=['versions'])
			#for take in takes['records']:
			animtakes = [t for t in takes['records'] if t.layer=='anim1']
			if animtakes:
				shoot_task = [t for t in shot.tasks if t.step=='shoot']
				shot.sched_anim = animtakes[0].animator
				shot.sched_dop  = animtakes[0].lig
				if shoot_task:
					shoot_task[0].usernames = '%s, %s' % (animtakes[0].animator,animtakes[0].lighting_camera)
				print shoot_task[0], shoot_task[0].usernames
	shots['records'][0].commit()