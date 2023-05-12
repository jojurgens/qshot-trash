from qshot.sql.model import User, Software, Software, SoftwareAssignment
from qshot.apps.qproject.qore_sync.software_data import DATA

USERS       = {usr.fm_nickname: usr for usr in User.find()}
SOFTWARE    = {sw.code: sw for sw in Software.find()}
ASSIGNMENTS = {(swass.user_id, swass.software_id): swass for swass in SoftwareAssignment.find()}


def parse_stupidity(text):
	users = []
	current_user = {}

	for line in text.split('\n'):
		line = line.strip()
		if not line:
			continue

		if line == 'Active' or line == 'Deactivated':
			current_user['status'] = line
		else:
			current_user['name'] = line
			users.append(current_user)
			current_user = {}
	return users

def resolve_shit(software_code, data):
	for d in data:
		d['user'] = USERS.get(d['name'])
		d['software'] = SOFTWARE.get(software_code)

for software_code, data in DATA.items():
	data = parse_stupidity(data)
	resolve_shit(software_code, data)
	data

	for entry in data:
		user = entry['user']
		software = entry['software']
		if user and software:
			key = (user.id, software.id)
			if key not in ASSIGNMENTS:
				ass = SoftwareAssignment(
						code = 'dkskjdsdkjd',
						user = user,
						software = software,
						status = entry.get('status'),
						_username = user['name'],
						_softwarename = software_code,
						add_to_session = True
				)
			else:
				ass = software[key]
			ass.code = '%s/%s' % (software.code, user.shortname)
			ass._username = '%s/%s' % user['name']
	SoftwareAssignment.commit()
