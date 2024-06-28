"""
This script is very old and includes out of date we o longer need,.
But it does get used here and there. Should probably move this somewhere,
though ot quite sure where yet
"""

import os, sys
from qshot import Path
from qshot.qsix import basestring, range2

REGEX_SHOTNAME = r'^q\d{3}\.\d\_s\d{3,4}\.\d\w{0,1}$'

def _is_seq_shot_name(prefix, name):
	return len(name) == 6 \
       and name[0]==prefix\
       and all([x.isdigit() for x in name[1:4]])\
       and name[4]=='.' \
       and name[5].isdigit()
##	elif len(name) == 7 \
##       and name[0]==prefix\
##       and all([x.isdigit() for x in name[1:4]])\
##       and name[4]=='.' \
##       and name[5].isdigit()\
##	   and name[6] in list(string.ascii_lowercase):
##		return True

def is_seqname(name):
	return _is_seq_shot_name('q', name)

def is_shot_shortname(name):
	# Good programmers would have used regular expressions.
	# I'm not a good programmer.
	prefix = get('Shot', 'prefix')
	return _is_seq_shot_name(prefix, name)

def _is_shotname_old(name):
	# todo: fail if name contains MORE than shotname?
	if '_' not in name or not len(name.partition('_')) == 3:
		return False
	splat = name.split('_')
	return is_seqname(splat[0]) and is_shot_shortname(splat[1])

def is_shotname(name):
	if len(name.split('_')) != 2:
		return False
	import re
	return re.match(REGEX_SHOTNAME, name) is not None

def is_version_number(text):
	return text.startswith('v') and text[1:].isdigit()

def pad(num, errors='strict'):
	'''Pad a sequence or shot number.'''
	if isinstance(num, basestring):
		num = ''.join([x for x in num if x.isdigit() or x=='.'])
		if '.' in num:
			num = float(num)
		else:
			num = int(num)
	if isinstance(num, int): # 1 > 001.0
		numstring = '%03d.0' % num
	elif isinstance(num, float): # 1.5 > 001.5
		# This assumes that the float has only one decimal
		# Not totally sure if that always works, ho hum
		if num < 10:
			numstring = '00%s' % num
		elif num < 100:
			numstring = '0%s' % num
		else:
			numstring = '%s' % num
	else:
		raise ValueError(num)
	return numstring

def _seqshot_num(what, name, always_float):
	if 'qshot.sql.model.Shot' in str(type(name)):
		name = name.code
	elif isinstance(name, dict):
		name = name.get('code', name.get('name'))
	import re
	num = re.findall("\d+.\d+", name)
	if not num:
		num = re.findall("\d+", name)
	if what == 'Sequence':
		num = float(num[0])
	else:
		num = float(num[-1])
	if not always_float and int(num) == num:
		return int(num)
	return	num

##def seqnum(name, always_float=False):
##	"""Returns a sequence name as int or float. This assumes a more or less sensible
##	naming convention, such as... ::
##
##	  >>> seqnum('q002.0_s001.0')
##	  1
##	  >>> seqnum('q001.0_s001.1')
##	  1.1
##	  >>> seqnum('shot12')
##	  12
##	  >>> seqnum('s011_test')
##	  11
##	"""
##	return _seqshot_num('Sequence', name, always_float)


def shotnum(name, always_float=False):
	"""Returns a shot name as int or float. This assumes a more or less sensible
	naming convention, such as... ::

	  >>> shotnum('q002.0_s001.0')
	  1
	  >>> shotnum('q002.0_s001.5')
	  1.5
	  >>> shotnum('shot12')
	  12
	  >>> shotnum('s011_test')
	  11
	  >>> shotnum('08_a-team_001') # big buck bunny
	  1
	  >>> shotnum('09_tree_trunk_011') # big buck bunny
	  11
	"""
	return _seqshot_num('Shot', name, always_float)

def shotnum_groups(shotnames, range_str=True):
	""" ::

	   >> shotnum_groups(['q001_s001', 'q001_s004', 'q001_s005', 'q001_s006',
	   ...                 'q002_s001', 'q002_s002'])
	   {'q001': '1, 4-6', 'q002': '1-2'}
	""" # >> doctest avoid
	seq_shots = {}
	for q, s in [s.split('_') for s in shotnames]:
		seq_shots.setdefault(q, [])
		seq_shots[q].append(shotnum(s))

	if range_str:
		import qshot.lib.helpers as h
		for q,s in seq_shots.items():
			seq_shots[q] = h.range_str(s)

	return seq_shots


if __name__=='__main__':
	import doctest
	doctest.testmod()