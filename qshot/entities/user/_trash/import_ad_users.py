# -*- coding: utf-8-*-
from __future__ import print_function
import datetime as dt
import active_directory # http://timgolden.me.uk/python/active_directory.html

from qshot import Path, sdict, ArgumentError
from qshot.programs.msproject.lib import pytime_to_datetime
from qshot.qsix import unicode
from qshot.qsix import map2

DOMAIN = "LDAP://qvisten.no/OU=HQ,OU=Qvisten Users,DC=qvisten,DC=no"
IGNORE_DUPLICATE_USERS = ['qadmin2']
CACHE = Path(__file__).parent / '.cache/ad_users.pickle'

_BUILTINS = dir(__builtins__)
_UNPICKLEABLE = []
_IGNORE = ('nTSecurityDescriptor',
           'msExchVersion',
           'mS-DS-ConsistencyGuid',
           'msExchMailboxSecurityDescriptor',
           'msExchRecipientTypeDetails')

def _make_pickleabel(value):
	if isinstance(value, (list, tuple)):
		value = map2(_make_pickleabel, value)
	elif 'PyTime' in repr(value):
		value = dt.datetime.fromtimestamp(int(value))
	elif type(value).__name__ in _BUILTINS or isinstance(value, dt.datetime):
		value = value
	elif k in ('objectSid',):
		value = unicode(value)
	else:
		_UNPICKLEABLE.append([k,value])
		value = unicode(value)
	return value


def get_ad_users(save_pickle=False, pickle_path=CACHE, domain=DOMAIN, return_type='list'):
	# FIXME: Getting EOFerror when reading pickle
	ad_users = {}
	errors, duplicates = [], []

	domain = active_directory.AD_object(domain)
	for person in domain.search ("objectCategory='Person'"):
		name = person.sAMAccountName
		if name in ad_users:
			duplicates.append(name)

		data = sdict()
		for k in person.properties:
			try:
				value = getattr(person, k)
				if value is not None:# and (not save_pickle or k not in _IGNORE):
					if save_pickle:
						data[k] = _make_pickleabel(value)
					else:
						data[k] = value
			except Exception as err:
				errors.append(err)

			else:
				ad_users[name] = data

	errors = sorted(set(errors))
	duplicates = sorted(set(duplicates))

	if save_pickle:
		CACHE.write(ad_users, pickle=True)

	if return_type=='list':
		return sorted(ad_users.values(), key=lambda x: x.sAMAccountName.lower())
	elif return_type=='dict':
		return ad_users
	else:
		return {
			'cache': CACHE,
		    'user_list': sorted(ad_users, key=lambda x: x.sAMAccountName.lower()),
		    'user_dict': ad_users,
			'errors': errors,
		    'duplicates': duplicates
		}

def __cached_ad_users(pickle_path=CACHE):
	# FIXME: Getting EOFerror when reading pickle
	pickle_path = Path(pickle_path)
	if not Path(pickle_path).exists():
		raise OSError('No file, yo - %s' % pickle_path)
	return pickle_path.read(pickle=True)

if __name__=='__main__':
	ad_users = get_ad_users(return_type='list')

	from qshot.api import find
	qs_by_mail = {}
	for usr in find('User'):
		if usr['email']:
			if usr['email'] in qs_by_mail:
				print('DUPE MAIL', usr['name'])
			else:
				qs_by_mail[usr['email'].lower()] = usr

	MATCHES = {}
	IGNORE = ['anne.vollstad@qvisten.no', 'fredrik@qvisten.no', 'heidi@qvisten.no',
	          'office@qvisten.no', 'ingvild.evjemo@qvisten.no', 'anne-grethe@qvisten.no',
	          'blankuser@qvisten.no']
	for ad in ad_users:
		login = ad.sAMAccountName.lower()
		mail = ad.userPrincipalName.lower()
		if mail in  IGNORE:
			continue
		elif mail not in qs_by_mail:
			print('Found no monkey', login, mail)
		else:
			MATCHES[login.lower()] = ad, qs_by_mail[mail]

	for login in sorted(MATCHES):
		ad, qs = MATCHES[login]
		if not qs.login:
			print('NO LOGIN', qs, qs.email, ad.sAMAccountName)
			qs.setattr('login', ad.sAMAccountName)
		elif qs.login != ad.sAMAccountName:
			print('FUCKBOY: qs:%s - ad:%s' % (qs.login, ad.sAMAccountName))
			qs.setattr('login', ad.sAMAccountName)

	for login in sorted(MATCHES):
		ad, qs = MATCHES[login]
		if not qs.name_os:
			print('Missing AD displayName', ad.displayName)
			qs.setattr('name_os', ad.displayName)
		elif qs.name_os != ad.displayName:
			print('Wrong AD displayName: qs:%s - ad:%s' % (qs.name_os, ad.displayName))
			qs.setattr('name_os', ad.sAMAccountName)
	qs.commit()

# joke
"""
def add_value_to_dict_if_not_already_there(dikt, key, value):
	keys = dikt.k eys()
	already_exists = []
	for key in keys:
		if dikt.has_key(key):
			already_exists.append(key)
	if key not in already_exists:
		dikt[key] = value
	return dikt

# or...
dikt.setdefault(key, value)
"""
# deleted a lot of old code here. Look in git 459f5d28e1568370db7a09473e098cf35de41efb