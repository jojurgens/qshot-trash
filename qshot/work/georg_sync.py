import qshot.sql.helpers as sqh
from qshot.sql.model import Task as T
from qshot.sql.model import User
users = User.find()
users = dict((u.shortname.lower(), u) for u in users)
import qshot.sql._find.find_shots as find

taskquery = find.find_tasks({'operator': 'and',
                             'conditions': [
                                 ['projectname', 'is', [u'rulletrappen','knutsen']]
                             ]},
                            joinedload=['shot','asset'],
                            order_by = [T.projectname, T.link_type, T.code]
                            )

tasks = taskquery.all()
data = []
print '\t'.join('project id type entity task step status user start end'.split())
for t in tasks:
	if not t.status and not t.usernames and not t.start_date and not t.due_date:
		continue
	#all([x not in ('',None) \
	#            for x in (t.status, t.usernames, t.start_date, t.due_date)]):

	entry = [t.projectname, t.id]
	if t.link_type=='Shot':
		entry.extend(['Shot', t.shot.code])
	else:
		entry.extend(['Asset', t.asset.code])
	status = t.status or ''
	start_date = ['', t.start_date][t.start_date not in ('', None)]
	due_date   = ['', t.due_date][t.due_date not in ('', None)]

	if t.usernames:
		username = users.get(t.usernames.lower())
		if username:
			username = username.name
		else:
			username = t.usernames

	else:
		username = ''

	entry.extend([t.code, t.step, status, username, start_date, due_date])
	#prinxt '\t'.join(t.id, t.
	data.append(entry)
	text = '\t'.join(map(unicode, entry)).strip()
	print text


data