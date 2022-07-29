# -*- coding: utf-8-*-

from __future__ import print_function
import time
import datetime
from qshot import Path
from qshot import sdict
import qshot.lib.helpers as h
from qshot.qsix import unicode
from qshot.qsix import map2
CACHE = Path(__file__).parent / 'cache'


# old duplicate entries for users whose email address has changed
IGNORE_EMAILS =  ('david.r@qvisten.no', 'angela.p@qvisten.no', 'lisw@qvisten.no',
                  'lucaspettersson89@gmail.com', 'jens.g@qvisten.no', 'janne.h@qvisten.no',
                  'irene.s@qvisten.no')


class Users(object):
	def __init__(self, users=None):
		users = users or Path(CACHE, 'users.pcw').read(pickle=True)
		for u in users:
			u.pop('avatar_path',None)
		self._data = map2(User, users)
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
	"""Reads a list of Spiceworks that has been fetched by spiceworks_read
	and maps it to ``Computer`` instances"""
	def __init__(self, devices=None, group=False):
		devices = devices or Path(CACHE, 'devices.pcw').read(pickle=True)
		self._data = map2(Computer, devices)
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
				groups[k] = Computers(list(dct.values()), group=True)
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
		return Computers(list(things.values()))

	def table(self, keys=None):
		if not keys:
			keys = ('name','device_type','owner',
			        'ip_address','last_boot_up_time','location','manufacturer',
			        'number_of_processors','processor_type','raw_model',
			        'human_readable_memory',)
		table(self, keys)


class Computer(sdict):
	"""Represents a SpiceWorks computer entry"""
	def __init__(self, data):
		super(Computer, self).__init__(data)
		self.code = self.name.lower()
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

	from qshot.api import find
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

def _match_users_devices(users, machines):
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

def main(refresh=False):#, print_=None):
	tm = time.time()
	users = Users()
	print('Users:',round(time.time()-tm, 3))

	tm = time.time()
	machines = Computers()
	print('Computers:',round(time.time()-tm, 3))
	ws = machines.workstations()

	_match_users_devices(users, machines)
	return users, machines


if __name__=='__main__':
	users, machines = main()
	users.table()