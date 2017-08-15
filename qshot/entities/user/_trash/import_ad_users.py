### -*- coding: utf-8-*-


##from qshot import Path
##
##def save_pickle():
##	from qshot.api import execute
##	from qshot import Path
##	QS_USERS = execute('SELECT * FROM USER WHERE retired=0 AND login="" ORDER BY code')
##	Path(r'c:\qvisten_pipeline\qshot-dev\qshot\entities\user\users_qs.pickle').write(QS_USERS, pickle=True)
##
##	import active_directory # http://timgolden.me.uk/python/active_directory.html
##	AD_USERS = {}
##
##	for user in active_directory.search ("objectCategory='Person'", "objectClass='User'"):
##		if user.displayName:
##			AD_USERS[user.sAMAccountName] = (user.displayName, user.mail)
##
##	from qshot import Path
##	Path(r'c:\qvisten_pipeline\qshot-dev\qshot\entities\user\users_ad.pickle').write(AD_USERS, pickle=True)
##save_pickle()
##
##def read_pickle():
##	return [
##	    Path(r'c:\qvisten_pipeline\qshot-dev\qshot\entities\user\users_ad.pickle').read(pickle=True),
##	    Path(r'c:\qvisten_pipeline\qshot-dev\qshot\entities\user\users_qs.pickle').read(pickle=True)]
##
##ad, qs = read_pickle()
##qs_by_mail = {}
##qs_by_name = {}
##qs_by_firstname = {}
##for usr in qs:
##	if usr['email']:
##		if usr['email'] in qs_by_mail:
##			usr
##		else:
##			qs_by_mail[usr['email']] = usr
##
##	name = u'%s.%s' % (usr['firstname'], usr['lastname'])
##	if name in qs_by_name:
##		name
##	else:
##		qs_by_name[name] = usr
##
##	if usr['firstname'] not in ('Alexander','Christian', 'David', 'Kristian', 'Eirik',
##	                            'Henrik', 'Morten', 'Jonas', 'Kjetil', 'Marius', 'Martin',
##	                            'Michael', 'Nina', 'Ole Kristian', 'Roger', 'Stig', 'Thomas',
##	                            'William'):
##		if usr['firstname'] in qs_by_firstname:
##			print 'DUPE NAME', usr['firstname']
##		else:
##			qs_by_firstname[usr['firstname']]=  usr
##
##RESOLVED = []
##def resolve(name, login, mail):
##	if mail and mail in qs_by_mail:
##		#RESOLVED.append(['mail', mail, qs_by_mail[mail], (login, name, mail)])
##		#return qs_by_mail[mail]
##		#print ('mail', 'qs:', qs_by_mail[mail]['name'], 'ad:', (login, name, mail))
##		#print u"UPDATE user SET name_os='%s', login='%s' WHERE id=%s; /*%s*/*/" % (name, login, qs_by_mail[mail]['id'], qs_by_mail[mail]['name'])
##		pass
##	elif login.capitalize() in qs_by_name:
##		x = "/*login 1 '%s' '%s'*/" % (login, qs_by_name[login.capitalize()]['name'])
##		print u"UPDATE user SET name_os='%s', login='%s' WHERE id=%s; %s" % (name, login, qs_by_name[login]['id'], x)
##	elif login.capitalize() in qs_by_firstname:
##		x =  "/*login 2 '%s' '%s'*/" % (login, qs_by_firstname[login.capitalize()]['name'])
##		print u"UPDATE user SET name_os='%s', login='%s' WHERE id=%s; %s" % (name, login, qs_by_firstname[login.capitalize()]['id'], x)
##	elif name in qs_by_name:
##		print "/*name 1 '%s' '%s'*/" % (name, qs_by_name[name]['name'])
##	elif name in qs_by_name:
##		print "/*name 2 '%s' '%s'*/" % (name, qs_by_name[name]['name'])
##
##for login, (name, mail) in ad.items():
##	resolve(name, login, mail)
##
##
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
####
####from qshot.sql.model import User
####ed = User.find_one(User.id==920)
####
####ed
####

#######
######
####
##### get user names, logins and email from AD
####
##
####
####
######logons = []
######
######import active_directory
######for user in active_directory.search ("objectCategory='Person'", "objectClass='User'"):
######	ligoncount = user.logonCount
######	if ligoncount:
######		logons.append((int(user.logonCount),user.displayName))
######logons.sort()
######logons.reverse()
######for lg in logons:
######	print lg[0], lg[1]
######	if user.mail:#=='alexander@qvisten.no':
######		print user.displayName, user.logonCount
######		for k in user.properties:
######			value = getattr(user, k)
######			if value is not None:
######				try:
######					print k.ljust(20,'.') + str(value)
######				except UnicodeDecodeError:
######					print '-utf8',k
######
######		user
######
######"""
######cn.............Alexander Rydberg
######instanceType...4
######nTSecurityDescriptor<COMObject <unknown>>
######objectCategory.CN=Person,CN=Schema,CN=Configuration,DC=qvisten,DC=no
######objectClass....(u'top', u'person', u'organizationalPerson', u'user')
######-utf8 objectSid
######sAMAccountName.alexander
######accountExpires.<COMObject <unknown>>
######adminCount.....1
######badPasswordTime<COMObject <unknown>>
######badPwdCount....0
######codePage.......0
######countryCode....0
######department.....IT
######description....www
######displayName....Alexander Rydberg
######distinguishedNameCN=Alexander Rydberg,OU=HQ,OU=Qvisten Users,DC=qvisten,DC=no
######dSCorePropagationData(<PyTime:2016.10.07 11:56:40>, <PyTime:2016.10.07 11:56:39>, <PyTime:2014.06.02 12:14:19>, <PyTime:2013.08.21 08:26:18>, <PyTime:1601.01.01 00:00:00>)
######givenName......Alexander
######homeDirectory..\\qlib\Home\alexander
######homeDrive......U:
######lastLogonTimestamp<COMObject <unknown>>
######logonCount.....2038
######mail...........alexander@qvisten.no
######mDBUseDefaults.True
######memberOf.......(u'CN=Pipeline,OU=Manage Grp,OU=Qvisten Users,DC=qvisten,DC=no', u'CN=3D,OU=Manage Grp,OU=Qvisten Users,DC=qvisten,DC=no', u'CN=iT,OU=Manage Grp,OU=Qvisten Users,DC=qvisten,DC=no', u'CN=QvistenOslo,OU=Qvisten Users,DC=qvisten,DC=no', u'CN=Domain Users,OU=Admin users and groups,OU=Qvisten Users,DC=qvisten,DC=no')
######msExchHomeServerName/o=First Organization/ou=Exchange Administrative Group (FYDIBOHF23SPDLT)/cn=Configuration/cn=Servers/cn=MAIL
######msExchUserAccountControl0
######name...........CN=Alexander Rydberg
######-utf8 objectGUID
######primaryGroupID.1114
######pwdLastSet.....<COMObject <unknown>>
######sAMAccountType.805306368
######showInAddressBook(u'CN=All Users,CN=All Address Lists,CN=Address Lists Container,CN=First Organization,CN=Microsoft Exchange,CN=Services,CN=Configuration,DC=qvisten,DC=no', u'CN=Default Global Address List,CN=All Global Address Lists,CN=Address Lists Container,CN=First Organization,CN=Microsoft Exchange,CN=Services,CN=Configuration,DC=qvisten,DC=no')
######sn.............Rydberg
######userAccountControl66048
######userPrincipalNamealexander@qvisten.no
######uSNChanged.....<COMObject <unknown>>
######uSNCreated.....<COMObject <unknown>>
######whenChanged....08/10/17 11:04:57
######whenCreated....06/10/13 09:52:21
######"""