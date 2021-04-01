from __future__ import print_function
MSPROJECT_NAMES = """Bobby Banana
Billy Bazooka
""".split('\n')
from qshot.sql.model import User
users = User.find()
users = dict((usr.name, usr) for usr in users)
for line in MSPROJECT_NAMES:
	if line not in users:
		print(line)
	else:
		users[line].ms_project_name = line
User.commit()
### -*- coding: utf-8-*-
### disgusting Excel export from Tripletex:
##CSV = u"""003 Politimester Bastian ;E-post;
##;purken@kardemomme.no;
##;Adresse;
##;Motzfeldts gate 7, 0187 Oslo, Norge;
##;Mobil;
##;98099595;
##;;
##;;

##entry = []
##entries = []
##for i, line in enumerate(CSV.split('\n')):
##	if line==';;' or not line:
##		continue
##	if all([x.isdigit() for x in line[:3]]) and line[3]==' ' \
##	   and line[4] and not line[4].isdigit():
##		entries.append(entry)
##		entry = [line]
##	else:
##		entry.append(line)
##
##users = []
##for i, entry in enumerate(entries): # entry = entries[1]
##	if not entry:
##		continue
##	splat = entry[0].strip().split(';')[0].split(' ')
##	user = {
##	    #'id': '%i-%i' % (i, int(splat[0])),
##	    'id': int(splat[0]),
##	    'name': (' '.join(splat[1:])).strip(),
##	    'email':'', 'address':'', 'phone':''}
##	if entry[0].endswith(';Adresse;'):
##		user['address'] = entry[1].replace(';', '').strip()
##	elif len(entry)>1:
##		user['email'] = entry[1].replace(';', '').strip()
##
##	if len(entry)>2:
##		user['address'] = entry[3].replace(';', '').strip()
##
##	if user['email'] and '@' not in user['email']:
##		'@'
##	elif '@' in user['address']:
##		'@'
##	if '@qvisten' in user['email']:
##		user['email'] = ''
##
##	# acytually, just splitting by keys is probably better:
##	entrytext = ''.join(entry).replace(';;',';')
##	if 'Mobil' in entrytext:
##		user['phone'] = entrytext.split('Mobil;')[-1].split(';')[0].strip()
##	#print i, user
##	users.append(user)
##
##headers = ["id", "name", "email", "phone", "address"]
##tabledata = [[row[k] for k in headers]
##             for row in users]
##from qshot.lib.prettytable import PrettyTable
##table = PrettyTable(headers)
##for h in headers:
##	table.align[h] = 'l'
##for row in users:
##	table.add_row([row[k] for k in headers])
##print table
##
####from qshot.sql.model import User
####dbusers = User.find()
####dbusers = dict((x.name.split(' ')[0], x) for x in dbusers)
####csvusers = dict((x['name'].split(' ')[0], x) for x in users)
####
####for piss, punk in csvusers.items():
####	dbusr = dbusers.get(piss)
####	if dbusr and not dbusr.employee_id:
####		try:
####			print punk['id'], punk['name'], '-', dbusr.code
####		except:
####			print punk['id']
####		if raw_input('') == 'x':
####			print 'SKIP'
####		else:
####			dbusr.employee_id = punk['id']
####User.commit()
####csvusers
##
##
