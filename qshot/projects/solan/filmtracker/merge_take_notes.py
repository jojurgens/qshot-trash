from qshot.sql.helpers import execute
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True


raw_takes= execute('SELECT * FROM solan_take')
takes = {}
for t in raw_takes:
	takes.setdefault(t['shot'], [])
	takes[t['shot']].append(t)



import qshot.api.task as api_task
import qshot.sql.model as m
shots = m.Shot.find(m.Shot.projectname=='solan', joinedload=['tasks'])
PROJECT = shots[0].project
#users = m.User.find()
shots = dict((s.code, s) for s in shots)
#users = dict((usr.shortname.lower(), usr) for usr in users)

##more_than_one = []
##
##for s,tak in takes.items():
##	camera = [t['lightingCameraman']
##	          for t in tak if t['lightingCameraman'] not in ('','Unknown',None)]
##	camera = sorted(set(camera))
##	if len(camera)!=1:
##		SHOT = shots.get(s)
##		more_than_one.append((s, camera))
##		if SHOT:
##			task = m.Task(code = s+'_light',
##				            project = PROJECT,
##				            step = 'light',
##				            status = 'fin',
##			                shot = SHOT,
##				            #link_type = 'Shot',
##				            usernames = ', '.join(camera)
##				            )
##		task.add_to_session()
##		print task
##
##	else:
##
##		#api_task.create_or_update('light', [SHOT], status = 'fin')
##		#print s, camera
##		user = camera[0].lower()
##		if user=='morten':
##			user = 'morten.s'
##
##		SHOT = shots.get(s)
##		if SHOT:
##			task = m.Task(code = s+'_light',
##				          project = PROJECT,
##				          step = 'light',
##			              status = 'fin',
##			              shot = SHOT,
##				          #link_type = 'Shot')
##			              )
##			if user in users:
##				task.users = [users[user]]
##				task.usernames = users[user].shortname
##			else:
##				task.usernames = camera[0]
##			task.add_to_session()
##			print task, task.users
##
####			api_task.create_or_update('light', ('Shot', SHOT.id), status = 'fin',
####				                      artist = users[user])
####		else:
####			api_task.create_or_update('light', [SHOT], status = 'fin')
##
##m.Task.commit()
###shots = m.Shot.find(m.Shot.projectname=='solan', joinedload=['tasks'])


notes = {}
for s, takk in takes.items():
	notes.setdefault(s, {'text':[], 'data': [], 'all':[]})
	for t in takk:
		if t['notes'] and t['notes'].strip() and t['notes'] not in notes[s]['text']:
			notes[s]['text'].append(t['notes'])
			notes[s]['data'].append((t['layer'],t['take'],t['notes']))
		if t['notes'] and t['notes'].strip():
			notes[s]['all'].append((t['layer'],t['notes']))

for s, n in notes.items():
	#if len(n['text'])>1:
	if n['data']:
		text = []
		for kuk in sorted(n['data']):
			text.append('%s t%s:\n%s' % (kuk[0],kuk[1],kuk[2]))
		print s
		try:
			print '\n\n'.join(text)
		except:
			print 'uc'
		print
		n['content'] = '\n\n'.join(text)

from qshot.sql.model import Shot
import qshot.api.note as api_note

new_notes = []
for s, n in notes.items():
	SHOT = shots.get(s)
	if SHOT and n.get('content'):
		if SHOT.tasks:
			tasks = [t for t in SHOT.tasks if t.step=='light']
		else:
			tasks = []
		note = api_note.create(
		              subject = 'Take Notes',
		              content = n['content'],
		              type = 'sticky',
		              step = 'take',
		              project=PROJECT,
		              shots = [SHOT],
		              tasks=tasks,
		              commit = False)
		new_notes.append(note)

note.commit()