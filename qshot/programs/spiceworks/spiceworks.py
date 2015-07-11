# -*- coding: utf-8-*-

import urllib
#import httplib2
import json
import re
import time
import datetime
from qshot import Path
from qshot import sdict
import qshot.lib.helpers as h

import time
import urllib, urllib2, cookielib

HOST = 'http://helpdesk:9675'
USERNAME = 'jo@qvisten.no'
PASSWORD = 'penis'
HERE = Path(__file__).parent

def login(host=HOST, username=USERNAME, password=PASSWORD):
	tm = time.time()
	cj = cookielib.CookieJar()
	opener = urllib2.build_opener(urllib2.HTTPCookieProcessor(cj))
	login_data = urllib.urlencode({'pro_user[email]' : username,
		                           'pro_user[password]' : password})
	opener.open(host+'/pro_users/login', login_data)
	#print 'login',round(time.time()-tm, 3)
	return opener


def fetch_users(opener=None):
	opener = opener or login()
	str_users = opener.open(HOST+'/api/users.json').read()
	list_users = json.loads(str_users)
	return list_users

def fetch_devices(opener=None):
	opener = opener or login()
	# x = opener.open('http://helpdesk:9675/items/workstations/name').read()
	str_devices = opener.open(HOST+'/api/devices.json?class=Computer').read()
	list_devices = json.loads(str_devices)

	for device in list_devices:
		for k in ('custom_columns_json','disc_usage_hash','memory_slots','port_scan_results'):
			device.pop(k, None)
	return list_devices

if __name__=='__main__':
	opener = login()
	users = fetch_users(opener)
	Path(HERE, 'users.pcw').write(users, pickle=True)

	devices = fetch_devices(opener)
	Path(HERE, 'devices.pcw').write(devices, pickle=True)



# old duplicate entries for users whose email address has changed
IGNORE_EMAILS =  ('david.r@qvisten.no', 'angela.p@qvisten.no', 'lisw@qvisten.no',
                  'lucaspettersson89@gmail.com', 'jens.g@qvisten.no', 'janne.h@qvisten.no',
                  'irene.s@qvisten.no')


class Users(object):
	def __init__(self, users=None):
		users = users or Path(HERE, 'users.pcw').read(pickle=True)
		for u in users:
			u.pop('avatar_path',None)
		self._data = map(User, users)
		self._ids = dict((x['id'],x) for x in users)
		self._emails = dict((str(x['email']),x) for x in users)
		self._names = sdict()
		self._safenames = sdict()
		self._usernames =  dict((x['email'].split('@')[0],x) for x in users if x['email'])
		self._duplicates = {}

		for usr in self._data:
			if not usr['first_name'] and not usr['last_name']:
				continue
			if usr['email'] in IGNORE_EMAILS:
				continue

			name = u'{first_name} {last_name}'.format(**usr)
			if name in users:
				dupe = users[name]
				self._duplicates[(dupe['first_name'], dupe['last_name'], dupe['id'])] = dupe
				self._duplicates[(usr['first_name'], usr['last_name'], usr['id'])] = usr
				continue
			self._names[name] = usr
			safename = h.str_safe(name, allow='_').lower()
			self._safenames[safename] = usr
			self.__dict__[safename] = usr
			usr.name = name
			usr.safename = safename

	def __getitem__(self, key):
		if key in self._ids:
			return self._ids[key]
		elif key in self._safenames:
			return self._safenames
		elif key in self._names:
			return self._names
		elif key in self._emails:
			return self._emails[key]
		elif key in self._usernames:
			return self._usernames[key]
		raise AttributeError(key)

	def __iter__(self):
		return iter(self._safenames.values())

	def safenames(self):
		for name, x in self._names.items():
			safename = lib.str_safe(name, allow='_').lower()

	def active(self):
		users = [u for u in users if not u['disabled']]
		return Users(users)

	def active(self):
		users = [u for u in self._data if not u['disabled']]
		return Users(users)

	def inactive(self):
		users = [u for u in self._data if u['disabled']]
		return Users(users)

	def table(self, keys=None):
		if not keys:
			keys = ['name','email','disabled','id','MACHINE']
		table(self, keys)

class User(sdict):
	def __repr__(self):
		return '<User %s>' % h.strip_silly(self.name)
	__str__ = __repr__


class Computers(object):
	def __init__(self, devices=None, group=False):
		devices = devices or Path(HERE, 'devices.pcw').read(pickle=True)
		self._data = map(Computer, devices)
		self._ids = dict((x['id'],x) for x in devices)
		self._names = sdict()

		for dev in self._data:
			if dev.name.startswith('10.')\
			   or dev.device_type in ('RenderFarm KVM','Switch','HttpDevice','NetworkPrinter','SnmpDevice'):
				continue
			self._names[dev.name] = dev
			self.__dict__[dev.name] = dev

		if not group:
			groups = sdict()
			for m in self._data:
				for gr in m.groups:
					groups.setdefault(gr, {})
					groups[gr][m.name] = m
			for k, dct in groups.items():
				groups[k] = Computers(dct.values(), group=True)
			self.groups = groups
		else:
			self.groups =  None

	def __getitem__(self, key):
		if key in self._ids:
			return self._ids[key]
		elif key in self._safenames:
			return self._safenames
		elif key in self._names:
			return self._names
		elif key in self._emails:
			return self._emails[key]
		elif key in self._usernames:
			return self._usernames[key]
		raise AttributeError(key)

	def __iter__(self):
		return iter(self._names.values())

	def __len__(self):
		return len(self._names)

	def workstations(self):
		things = {}
		not_things = {}
		for x in self:
			if x.name.startswith('stasjon')\
			   or (x.name.startswith('sm')
			       and x.name not in ('smdc','smhyper', 'smfile01'))\
			   or x in ('hallofframe','qblast','qlap01','qlap01'):
				things[x.name] = x
			else:
				not_things[x.name] = x
		return Computers(things.values())

	def table(self, keys=None):
		if not keys:
			keys = ('name','device_type','owner',
			        'ip_address','last_boot_up_time','location','manufacturer',
			        'number_of_processors','processor_type','raw_model',
			        'human_readable_memory',)
		table(self, keys)


class Computer(sdict):
	def __init__(self, data):
		super(Computer, self).__init__(data)
		self.ID = (self.name, self.primary_owner_name)
		self.owner = self.primary_owner_name

	def __repr__(self):
		return '<Computer %s>' % h.strip_silly(self.name)
	__str__ = __repr__


def _map_users_to_qshot(users):
	result = {
	    'qshot_orphans': {},
	    'matches': {},
	    'spiceworks_orphans': {}}

	from qshot.api.find import find
	dbusers = find('User')
	dbusers = dict((u.email, u) for u in dbusers)
	for usr in users:
		if usr.email in dbusers:
			result['matches'][usr.email] = (usr, dbusers[usr.email])
			usr.qshot = dbusers[usr.email]
			dbusers[usr.email].spiceworks = usr
		else:
			result['spiceworks_orphans'][usr.email] = usr
	return result

def match_users_devices(users, machines):
	matchboing = {'ORPHANS': {}}
	for x in users:
		x.MACHINE = ''
	for x in machines:
		x.USER = ''
	for m in machines:
		user = users._names.get(m.primary_owner_name)
		if user:
			m.USER = user
			user.MACHINE = m
			matchboing[(m.name,user.name)] = (m,user)
		else:
			matchboing['ORPHANS'][m.name] = m
	return matchboing


def table(data, keys, sortby='name', print_=True):
	from qshot.lib.prettytable import PrettyTable
	table = PrettyTable(keys)
	table.sortby = sortby
	#x.reversesort = True
	#x.int_format["Area"] = "04d"
	#x.float_format = "6.1f"
	for k in keys:
		if all([(isinstance(row[k], (int,float)) or row[k] is None) for row in data]):
			table.align[k] = 'r'
		else:
			table.align[k] = 'l'
	for row in data:
		table.add_row([unicode(row[k]) for k in keys])
	print(table)

def main(refresh=False):
	users = Users()
	machines = Computers()
	match_users_devices(users, machines)
	return users, machines


if __name__=='__main__':
	tm = time.time()
	machines = Computers()
	print 'Computers:',round(time.time()-tm, 3)
	ws = machines.workstations()
	tm = time.time()
	users = Users()
	print 'Users:',round(time.time()-tm, 3)

	tm = time.time()
	match_users_devices(users, machines)
	print 'Match', round(time.time()-tm, 3)

	users.table()

##	st70 = machines.stasjon70
##	#group_str
##	main_keys = ('name','device_type','USER', 'primary_owner_name',
##	             'ip_address','last_boot_up_time','location','manufacturer',
##	             'number_of_processors','processor_type','raw_model', 'human_readable_memory',)
##	table(machines, main_keys)#.workstations()
####	table(users.active(), ('name','email','id','MACHINE'))
####	print '-'*80
##	table(machines.workstations(), ('name','primary_owner_name','USER'))


##	qshotmatch = map_to_qshot(users.active())
##	for u in users:
##		#print u.name.ljust(30,'.') + str(u.email)
##		print u
##	active = users.active()
##	inactive = users.inactive()
##
##	devices = {}
##	dupes = {}
##
##	cached_users = Path(HERE, 'users.pcw').read(pickle=True)
##	cached_users = map(sdict, cached_users)
##	users_id = dict((x['id'],x) for x in cached_users)
##
##	cached_devices = Path(HERE, 'devices.pcw').read(pickle=True)
##	cached_devices = map(sdict, cached_devices)
##	devices_id = dict((x['id'],x) for x in cached_devices)
##	devices = sdict()
##
##	dupe_users = sdict()
##	users = sdict()
##	for usr in cached_users:
##		if not usr['first_name'] and not usr['last_name']:
##			continue
##		if usr['email'] in IGNORE_EMAILS:
##			continue
##
##		name = u'{first_name} {last_name}'.format(**usr)
##		if name in users:
##			dupe = users[name]
##			dupe_users[(dupe['first_name'],dupe['last_name'],dupe['id'])] = dupe
##			dupe_users[(usr['first_name'],usr['last_name'],usr['id'])] = usr
##			print '%s: %s/%s' % (name, dupe['email'], usr['email'])
##			#print name, usr['email']
##			#print
##			#print 'Warning: Duplicate user: ' + name
##			continue
##		users[name] = usr
##
##	for dev in cached_devices:
##		if dev['name'] in devices:
##			print 'Warning: Duplicate device: ' + dev['name']
##		devices[dev['name']] = dev


"""
petter 236

Angela Poschet:          angela@qvisten.no/angela.p@qvisten.no
David Rodriguez:         david.r@qvisten.no/david@qvisten.no
Liliana Swirska:         lisw@qvisten.no/liliana@qvisten.no
Lucas Pettersson:        lucas@qvisten.no/lucaspettersson89@gmail.com
Jens Jonathan Gulliksen: jens.g@qvisten.no/jens@qvisten.no
Janne Hansen:            janne.h@qvisten.no/janne@qvisten.no
Irene Sødal Dietrichson: irene.s@qvisten.no/irene@qvisten.no
"""


# todo: Spice may have duplicate emntries. We'll just assume they're the same
##    for dev in cached_devices:
##        devices.setdefault(dev['name'], [])
##        devices[dev['name']].append(dev)
##    for name, dev in devices.items():
##        if len(dev)>1:
##            for x in dev:
##                print name, x['ip_address'], x['last_boot']


##    import time
##    import urllib, urllib2, cookielib

##    username = 'jo@qvisten.no'
##    password = 'penis'
##    host = 'http://helpdesk:9675'
##
##
##
##
##    str_users = opener.open(host+'/api/users.json').read()
##    print 'users',round(time.time()-tm, 3)
##
##    str_devices = opener.open(host+'/api/devices.json?class=Computer').read()
##    print 'devices',round(time.time()-tm, 3)
##
##    USERS = json.loads(str_users)
##    DEVICES = json.loads(opener.open(host+'/api/devices.json?class=Computer').read())
##    import pprint
##
##    for device in DEVICES:
##        for k in ('custom_columns_json','disc_usage_hash','memory_slots','port_scan_results'):
##            device.pop(k, None)
##    from qshot import Path
##    Path(HERE, 'users.json').write(str_users)
##    Path(HERE, 'devices.json').write(str_devices)
##    Path(HERE, 'users.pcw').write(USERS, pickle=True)
##    Path(HERE, 'devices.pcw').write(DEVICES, pickle=True)
##    Path(HERE, 'users_pretty.json').write(pprint.pformat(USERS))
##    Path(HERE, 'devices_pretty.json').write(pprint.pformat(DEVICES))
##    import pprint
##    print pprint.pformat(DEVICES)




##class SpiceworksResponseCodes:
##    """ Enum listing all possible response codes from Spiceworks API."""
##    # TODO: Need to determine the response codes
##    NoData = 100
##    DataRetrievalSuccess = 200
##    DataInsertSuccess = 201
##    DataUpdateSuccess = 202
##    DataDeleteSuccess = 203
##    SystemException = 500
##    MinorException = 501
##    UserException = 502
##    FatalException = 503
##
##    SUCCESS_CODES = [
##        DataRetrievalSuccess,
##        DataInsertSuccess,
##        DataUpdateSuccess,
##        DataDeleteSuccess,
##        ]
##
##class SpiceworksConnector(object):
##    """Authenticates and enables communication with the Spiceworks"""
##    def __init__(self, host, get_credentials, throttle=1):
##        hosturl = 'http://' + host
##        username, password = get_credentials()
##        self.base_url = hosturl + '/'
##        self.login_url = hosturl + '/account/login'
##        self.headers = {'Accept': 'text/javascript'}
##        self.auth_token = None
##        self.http, self.headers['cookie'] = self._login(self.login_url,
##                self.headers, username, password)
##        self.last_request_time = time.time() - throttle
##        self.throttle = throttle
##
##    def _login(self, login_url, headers, username, password):
##        """Login using form to get cookie and token."""
##        http = httplib2.Http()
##
##        # Get the authenticity_token from the login page
##        response, content = http.request(login_url, 'GET', headers=headers,
##                body=None)
##        match = re.search(r'<input\s+name=[\'\"]authenticity_token[\'\"]\s+type=[\'\"]hidden[\'\"]\s+value=[\'\"]([^\'\"]+)[\'\"]',
##                content)
##        assert match is not None
##        self.auth_token = match.group(1)
##
##        # Login with the username and password, and return the cookie
##        body = {'user[email]': username, 'user[password]': password,
##                'authenticity_token': self.auth_token}
##        headers = {'content-type': 'application/x-www-form-urlencoded'}
##        headers['cookie'] = response['set-cookie']
##        response, content = http.request(login_url, 'POST', headers=headers,
##                body=urllib.urlencode(body))
##        return http, response['set-cookie']
##
##    def post(self, url, data, handle_errors=True):
##        """Send a http post request with the supplied json data"""
##        assert self.http is not None, "HTTP connection should not be None"
##        headers = {'content-type': 'application/x-www-form-urlencoded'}
##        headers['cookie'] = self.headers['cookie']
##        data['authenticity_token'] = self.auth_token
##        # Throttle requests to spiceworks to be no more than once per THROTTLE
##        # seconds.
##        now = time.time()
##        delay = (self.last_request_time + self.throttle) - now
##        if delay > 0:
##            time.sleep(delay)
##        self.last_request_time = time.time()
##        try:
##            response, content = self.http.request(self.base_url + url, 'POST', headers=headers,
##                body=urllib.urlencode(data))
##            self.headers['cookie'] = response['set-cookie']
##        except AttributeError as e:
##            # Weirdly, httplib2 has a habit of throwing an AttributeError
##            # when it can't connect, so we handle that nicely.
##            raise IOError("Unable to connect to Spiceworks server.")
##        except Exception as e:
##            raise IOError("Unable to make HTTP request: %s" % e.message)
##        return response, content
##
##    def get(self, url, handle_errors=True, is_json=True):
##        """Send a http get request"""
##        assert self.http is not None, "HTTP connection should not be None"
##
##        # Throttle requests to spiceworks to be no more than once per THROTTLE
##        # seconds.
##        now = time.time()
##        delay = (self.last_request_time + self.throttle) - now
##        if delay > 0:
##            time.sleep(delay)
##        self.last_request_time = time.time()
##        try:
##            print self.base_url + url
##            #piss = self.http.request('http://helpdesk:9675/api/tickets.json?filter=open&page_size=100&page=1')
##            resp, content = self.http.request(
##                self.base_url + url, "GET", None, self.headers)
##            self.headers['cookie'] = resp['set-cookie']
##        except AttributeError as e:
##            # Weirdly, httplib2 has a habit of throwing an AttributeError
##            # when it can't connect, so we handle that nicely.
##            raise IOError("Unable to connect to Spiceworks server.")
##        except Exception as e:
##            raise IOError("Unable to make HTTP request: %s" % e.message)
##        if is_json:
##            return json.loads(content)
##        else:
##            return resp, content
##
##
##class SpiceworksAdapter(object):
##    """Convert JSON returned by Spiceworks to Python classes.
##
##    Any required attributes are defined in attribute 'attributes',
##    and optional ones in 'optional_attributes'.
##    Optional values will be set to None if they are not defined.
##    """
##    attributes = []
##    optional_attributes = []
##
##    def direct_setattr(self, attr, value):
##        super(SpiceworksAdapter, self).__setattr__(attr, value)
##
##    def __init__(self, raw_data):
##        self.direct_setattr('_raw_data', raw_data)
##
##        for attr in self.attributes:
##            self.direct_setattr(attr, raw_data[attr])
##
##        for attr in self.optional_attributes:
##            self.direct_setattr(attr, raw_data.get(attr, None))
##
##    def __setattr__(self, attr, value):
##        self.direct_setattr(attr, value)
##
##
##class SpiceworksUser(SpiceworksAdapter):
##    """Data transfer object that represents the person who created the card.
##    """
##    attributes = ['id', 'email', 'first_name', 'last_name']
##
##
##class SpiceworksTicket(SpiceworksAdapter):
##    """Data transfer object that represents a ticket in the Spiceworks system.
##    """
##    attributes = ['id', 'summary', 'description', 'created_at', 'created_by',
##            'status', 'updated_at', 'priority']
##    optional_attributes = ['assigned_to', 'closed_at', 'updated_at', 'ticket_url']
##
##    def __init__(self, ticket_dict):
##        super(SpiceworksTicket, self).__init__(ticket_dict)
##        self.creator = self._getCreator(ticket_dict['creator'])
##
##    def _getCreator(self, creator_data):
##        return SpiceworksUser(creator_data)
##
##
##class SpiceworksTickets(object):
##    """The main class to manage the connection, queries, and commands with
##       tickets in the Spiceworks system.
##    """
##    def __init__(self, host, get_credentials):
##        self.connector = SpiceworksConnector(host, get_credentials)
##        self.users = {}
##        self.users_by_email = {}
##
##    def getOpenTickets(self):
##        """Retrieve all the open tickets in Spiceworks.
##        """
##        tickets = []
##        page = 0
##        while True:
##            page += 1
##            tickets_data = self.connector.get(
##                    'api/tickets.json?filter=open&page_size=100&page=' +
##                    str(page))
##            for ticket_dict in tickets_data:
##                ticket = SpiceworksTicket(ticket_dict)
##                tickets.append(ticket)
##            if not tickets_data:
##                break
##        return tickets
##
##    def getClosedTickets(self):
##        """Retrieve all the closed tickets in Spiceworks.
##        """
##        tickets = []
##        page = 0
##
##        while True:
##            page += 1
##            tickets_data = self.connector.get(
##                    'api/tickets.json?filter=closed&page_size=100&page=' +
##                    str(page))
##            for ticket_dict in tickets_data:
##                ticket = SpiceworksTicket(ticket_dict)
##                tickets.append(ticket)
##            if not tickets_data:
##                break
##        return tickets
##
##    def getTicket(self, ticket_id):
##        """Retrieve an individual ticket.
##        """
##        url = 'api/tickets/%s.json' % ticket_id
##        ticket_dict = self.connector.get(url)
##        return SpiceworksTicket(ticket_dict)
##
##    def getUsers(self):
##        """Get the list of users
##        """
##        users_data = self.connector.get('api/users.json')
##        for user_dict in users_data:
##            user = SpiceworksUser(user_dict)
##            self.users[user.id] = user
##            self.users_by_email[user.email] = user
##        return self.users
##
##    def getUser(self, user_id=None, email=None):
##        user = self._findUser(user_id, email)
##        return user
##
##    def saveComment(self, ticket_id, comment):
##        """Save a comment in an existing ticket.
##        """
##        card_data = {
##            'comment[is_public]': 1,
##            'comment[body]': comment
##        }
##        url = 'tickets/add_comment/' + str(ticket_id)
##        response, content = self.connector.post(url, data=card_data)
##        if response.status in SpiceworksResponseCodes.SUCCESS_CODES:
##            return content
##        else:
##            raise Exception(
##                "Saving comment %s to ticket %s failed. " % (
##                    comment, ticket_id) +
##                "Error %s: %s" % (response.status, content))
##
##    def closeTicket(self, ticket_id):
##        """Close the ticket.
##        """
##        ticket = self.getTicket(ticket_id)
##        if ticket.closed_at is None:
##            return self._toggleStatus(ticket_id)
##        else:
##            return None
##
##    def reopenTicket(self, ticket_id):
##        """Reopen the ticket.
##        """
##        ticket = self.getTicket(ticket_id)
##        if ticket.closed_at is not None:
##            return self._toggleStatus(ticket_id)
##        else:
##            return None
##
##    def deleteTicket(self, ticket_id):
##        """Delete the ticket.
##        """
##        response, content = self.connector.get('tickets/delete/' + str(ticket_id), is_json=False)
##        if response.status in SpiceworksResponseCodes.SUCCESS_CODES:
##            return content
##        else:
##            raise Exception(
##                "Closing ticket %s failed. " % (ticket_id) +
##                "Error %s: %s" % (response.status, content))
##
##    def mergeTicket(self, ticket_id, merge_to):
##        """Merge two tickets.
##        """
##        card_data = {
##            'master': merge_to
##        }
##        url = 'tickets/merge/' + str(ticket_id)
##        response, content = self.connector.post(url, data=card_data)
##        if response.status in SpiceworksResponseCodes.SUCCESS_CODES:
##            return content
##        else:
##            raise Exception(
##                "Merge ticket %s to ticket %s failed. " % (
##                    ticket_id, merge_to) +
##                "Error %s: %s" % (response.status, content))
##
##    def assignTicket(self, ticket_id, user_id):
##        """Assign a user to a ticket
##        """
##        url = 'tickets/assign_to?id=%s&user_id=%s' % (ticket_id, user_id)
##        response, content = self.connector.get(url, is_json=False)
##        if response.status in SpiceworksResponseCodes.SUCCESS_CODES:
##            return content
##        else:
##            raise Exception(
##                "Closing ticket %s failed. " % (ticket_id) +
##                "Error %s: %s" % (response.status, content))
##
##    def _toggleStatus(self, ticket_id):
##        """Toggle the status of a ticket
##        """
##        response, content = self.connector.get('tickets/toggle_status/' + str(ticket_id), is_json=False)
##        if response.status in SpiceworksResponseCodes.SUCCESS_CODES:
##            return content
##        else:
##            raise Exception(
##                "Closing ticket %s failed. " % (ticket_id) +
##                "Error %s: %s" % (response.status, content))
##
##    def _findUserInCache(self, user_id=None, email=None):
##        assert user_id is not None or email is not None, (
##            "Either a user id or email are required.")
##        if user_id is not None and user_id in self.users:
##            return self.users[user_id]
##        elif email in self.users_by_email:
##            return self.users_by_email[email]
##        else:
##            return None
##
##    def _findUser(self, user_id=None, email=None):
##        user = self._findUserInCache(user_id, email)
##        if user is None:
##            # Not found, try once more after refreshing the cache.
##            self.getUsers()
##            user = self._findUserInCache(user_id, email)
##        return user
##
##
##if __name__ == '__main__':
##    def get_credentials():
##        return 'jo@qvisten.no', 'penis'
##    spiceworks = SpiceworksTickets(host='helpdesk:9675',
##            get_credentials=get_credentials)
##    print "Open Tickets:"
##    tickets = spiceworks.getOpenTickets()
##    timestamp = datetime.datetime(2012, 05, 01)
##    for ticket in tickets:
##        if ticket.assigned_to is not None:
##            print "%d: %s (%s) %s - assigned to %d" % (ticket.id, ticket.summary,
##                    ticket.creator.email, ticket.created_at, ticket.assigned_to)
##        else:
##            print "Ticket id: %d has null for assigned_to value" % (ticket.id)
##        created_date = datetime.datetime.strptime(
##                ticket.created_at[:ticket.created_at.rindex(" ")],
##                "%Y/%m/%d %H:%M:%S")
##        updated_date = datetime.datetime.strptime(
##                ticket.updated_at[:ticket.updated_at.rindex(" ")],
##                "%Y/%m/%d %H:%M:%S")
##        if (timestamp < created_date):
##            print "(New Ticket)"
##        if (timestamp < updated_date):
##            print "(Updated Ticket)"
##    users = spiceworks.getUsers()
##    for user_id, user in users.iteritems():
##        print "%d: %s" % (user.id, user.email)
##    user = spiceworks.getUser(user_id=6)
##    print user.email
##    user = spiceworks.getUser(email="ken.haigh@peoplematter.com")
##    print user.id
##    ticket = spiceworks.getTicket(1712)
##    print "%d: %s (%s) %s" % (ticket.id, ticket.summary,
##          ticket.creator.email, ticket.created_at)
##    print "Ticket status: %s" % (ticket.status)
##    print "Ticket description: %s" % (ticket.description)
##
##    #spiceworks.saveComment(ticket.id, "test me")
##    #spiceworks.closeTicket(ticket.id)
##    #spiceworks.reopenTicket(ticket.id)
##    #spiceworks.assignTicket(ticket.id, 6)
##    #spiceworks.mergeTicket(1439, 646)
##    #spiceworks.deleteTicket(1439)