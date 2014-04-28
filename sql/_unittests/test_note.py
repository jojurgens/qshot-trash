from random import randint
import qshot.sql.api as api
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events as events
events.NO_EVENTS = True
import qshot.sql.config as config
m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)
"""
def test1():
	user1 = m.User(shortname='billy', name='billy boingboing')
	user2 = m.User(shortname='bobby', name='bobby banana')

	n1_u1_read = m.Note(code='n1_u1_read',
		                recipients2 = [m.Recipient(user=user1, read=True)])
	n2_u1_read = m.Note(code='n2_u1_read',
		                recipients2 = [m.Recipient(user=user1, read=True)])
	n3_u1_unread = m.Note(code='n3_u1_unread',
		                recipients2 = [m.Recipient(user=user1, read=False)])
	n4_u2_read = m.Note(code='n4_u2_read',
		                recipients2 = [m.Recipient(user=user2, read=True)])
	n5_u1_unread__u2_read = m.Note(code='n5_u1_unread__u2_read',
		                           recipients2 = [m.Recipient(user=user1, read=False),
		                                          m.Recipient(user=user2, read=True)])
	n6_u1_u2_read = m.Note(code='n6_u1_u2_read',
		                   recipients2 = [m.Recipient(user=user1, read=True),
		                                  m.Recipient(user=user1, read=True)])
	if 1:
		for v in locals().values():
			if isinstance(v, (m.Note, m.User, m.Recipient)):
				m.Note.session.add(v)
		#m.Note.session.add(user)
		m.Note.commit()

		query = m.Note.query(joinedload=['recipients','recipients2']).order_by(m.Note.code)
		all_unread = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.read==False).all()
		all_read   = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.read==True).all()
		u1_unread = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.user==user1, m.Recipient.read==False).all()
		u1_read   = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.user==user1, m.Recipient.read==True).all()
		u2_unread = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.user==user2, m.Recipient.read==False).all()
		u2_read   = query.join(m.Recipient, m.Note.recipients2).filter(m.Recipient.user==user2, m.Recipient.read==True).all()

		def d(notes):
			return dict((n.code, n) for n in notes)
		d_all_unread, d_all_read, d_u1_unread, d_u1_read, d_u2_unread, d_u2_read = \
			map(d, [all_unread, all_read, u1_unread, u1_read, u2_unread, u2_read])

	assert all_unread == [n3_u1_unread, n5_u1_unread__u2_read]
	assert all_read == [n1_u1_read, n2_u1_read, n4_u2_read, n5_u1_unread__u2_read, n6_u1_u2_read]
	assert u1_read == [n1_u1_read, n2_u1_read, n6_u1_u2_read]
	assert u1_unread == [n3_u1_unread, n5_u1_unread__u2_read]
	assert u2_unread == []
	assert u2_read == [n4_u2_read, n5_u1_unread__u2_read, n6_u1_u2_read]
	users = m.User.find()


def task_notes():
	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = m.Project('MyProject')
	shot = m.Shot('shot', project=project)
##	shot2 = m.Shot('shot2', project=project)
##	shot3 = m.Shot('shot3', project=project)
##	shot4 = m.Shot('shot3', project=project)

	user1 = m.User(shortname='animator1', name='animator 1')
	user2 = m.User(shortname='animator2', name='animator 2')

	task = m.Task(shot=shot, step='anim', users=[user1, user2])
##	shot2_anim = m.Task(shot=shot2, step='anim', users=[user2])
##	shot3_anim = m.Task(shot=shot3, step='anim', users=[user1, user2])
##	shot4_anim = m.Task(shot=shot4, step='anim', users=[user1, user2])

	rcp_u1_1_unread = m.Recipient(user=user1, task=task, auto_linked=True, read=False)
	rcp_u1_b_read   = m.Recipient(user=user1, task=task, auto_linked=True, read=True)
	rcp_u1_c_read   = m.Recipient(user=user1, task=task, auto_linked=True, read=True)
	rcp_u2_a_unread = m.Recipient(user=user2, task=task, auto_linked=True, read=False)
	rcp_u2_b_unread = m.Recipient(user=user2, task=task, auto_linked=True, read=False)
	rcp_u2_c_read   = m.Recipient(user=user2, task=task, auto_linked=True, read=True)

	# when adding notes through api:
	# if task given, auto set recipient user with auto_linked=True
	note1 = m.Note(code='note1', recipients=[rcp_u1_1_unread], tasks=[task])
	note2 = m.Note(code='note2', recipients=[rcp_u1_b_read, rcp_u2_a_unread], tasks=[task])
	note3 = m.Note(code='note3', recipients=[rcp_u2_b_unread], tasks=[task])
	note4 = m.Note(code='note4', recipients=[rcp_u1_c_read, rcp_u2_c_read], tasks=[task])

	rcp_u1_1_unread.note = note1
	rcp_u1_b_read, rcp_u2_a_unread = note2, note2
	rcp_u2_b_unread.note = note3

	for v in locals().values():
		if isinstance(v, (m.Project, m.Shot, m.User, m.Task, m.Note, m.Recipient)):
			m.Note.session.add(v)

	#project.session.add_all(project)
	project.session.commit()
	project.session.flush()

	db_shot = m.Shot.find_one(joinedload=['tasks','notes'])


	'Note/recipients==user1, Note/recipients.read==False'
	notes_unread = m.Note.query().join(m.Recipient, m.Note.recipients).filter(m.Recipient.read==False).all()
	print [n.code for n in notes_unread]
	notes_u1_unread = m.Note.query().join(m.Recipient, m.Note.recipients).filter(m.Recipient.user==user1, m.Recipient.read==False).all()
	notes_u2_unread = m.Note.query().join(m.Recipient, m.Note.recipients).filter(m.Recipient.user==user2, m.Recipient.read==False).all()
	print [n.code for n in notes_u1_unread]
	print [n.code for n in notes_u2_unread]
	#sqh.print_query(notes)
	#notes = notes.all()
	shots

"""

def test_note__link_tasks_to_note():
	#p = m.Project.find_one(m.Project.code=='test_project')
	ass = m.Asset('ass')
	#ass.add_to_session()
	task1,task2,task3 = map(lambda i: m.Task(code=str(i), step='anim', asset=ass), range(3))
	task4 = m.Task('4', step='comp')

	note1 = m.Note()
	note1.link_tasks_to_note([task1,task2])
	note1.link_tasks_to_note([task3], append=True)

	assert note1.step == 'anim'
	assert note1.linked_entity_type == 'Asset'

	assert note1.tasks == [task1,task2,task3]

	note1.link_tasks_to_note([task1,task2])
	assert note1.tasks == [task1,task2]

	try:
		note1.link_tasks_to_note([task4])
		raise Exception('Should have raised')
	except:
		pass

def test_api_create_note():
	project = m.Project('prj')
	ass = m.Asset('ass')
	usr = m.User('fisken', shortname='fsk')
	tasks = m.Task('anim', asset=ass)

	note = api.create_note('My Banana', 'Make it so',
	                       author = usr,
	                       tasks = tasks)
	note




if __name__=='__main__':
	test_api_create_note()
	test_note__link_tasks_to_note()