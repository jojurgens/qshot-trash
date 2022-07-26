from qshot.qsix import map2

def test_recipients():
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
			map2(d, [all_unread, all_read, u1_unread, u1_read, u2_unread, u2_read])

	assert all_unread == [n3_u1_unread, n5_u1_unread__u2_read]
	assert all_read == [n1_u1_read, n2_u1_read, n4_u2_read, n5_u1_unread__u2_read, n6_u1_u2_read]
	assert u1_read == [n1_u1_read, n2_u1_read, n6_u1_u2_read]
	assert u1_unread == [n3_u1_unread, n5_u1_unread__u2_read]
	assert u2_unread == []
	assert u2_read == [n4_u2_read, n5_u1_unread__u2_read, n6_u1_u2_read]
	users = m.User.find()