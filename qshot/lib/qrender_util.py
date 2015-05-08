'''Various utility functions for submitting renders. Note that more such
functions are available in :mod:`~qrender.renderargs`'''

import os, sys
try:
	import qrender.config as config
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	import qrender.config as config

def get_reservations(project='', reservations=None, **args):
	'''Project specific overrides for Knerten and Jotun. **DEPRECATEd**.'''
	res = reservations and reservations.copy() or {}
	if project=='jotun':
		res['ass'] = 'host.processors=1,global.shave=1'
	if project=='jotun':
		res['ass'] = 'host.processors=1,global.snerk=1'
	return res

def notes(source, dest, cmd='', notes=''):
	'''Append source and output paths to the notes. Just to make the Qube properties
	panel easier to use. **DEPRECATEd**.'''
	if os.name=='nt':
		source = source.replace('/', '\\')
		dest = dest.replace('/', '\\')
	sep = ('-'*30)
	notes = notes and (notes + '\n') or ''
	if cmd:
		notes += ('%(sep)s\nSOURCE:\n%(source)s\nDEST:\n%(dest)s\n'+
	              'COMMAND:\n%(cmd)s\n%(sep)s') % locals()
	else:
		notes += ('%(sep)s\nSOURCE:\n%(source)s\nDEST:\n%(dest)s\n%(sep)s') % locals()
	return str(notes)


def to_unc(pth, drivemap=None):
	'''Replaces drive letters in given path with corresponding unc path on Windows.

	Uses ``config.drivemap` if no mapping passed.

	  >>> print to_unc('P:/myProject', {'p:': r'\\server/projects'})
	  \\server\projects\myProject
	  >>> print to_unc('P:/myProject', {'P': r'\\server\projects'})
	  \\server\projects\myProject
	  '''
	if not drivemap:
		# avoid circular imports, for now
##		try:
##			import qrender_config as config
##		except:
		import qrender.config as config

		drivemap = config.drivemap
	pth = unicode(pth).replace('/', '\\')
	for drive, mapping in drivemap.iteritems():
		if len(drive)==1:
			drive+=':'
		if drive == pth[:-2] or drive.lower() in pth[:2].lower():
			if not mapping.endswith('\\'):
				mapping += '\\'
			pth = mapping + pth[3:]
			break
	return os.path.normpath(pth)


def pad(num, pad=4):
	'''Pads given number (int, float or str). Returns ``str``. Uses first
	digit when given a range string.::

	  >>> pad('1-22')
	  '0001'
	  >>> pad(1)
	  '0001'
	'''
	# Todo: test length of framenumbers. If shot goes switching from, say,
	# 998 to 1019, padding has to be 5
	if isinstance(num, basestring):
		testRange = num.strip().replace('-', '').replace(',', '').replace(' ', '')
		#testRange
		for x in testRange:
			if not x.isdigit():
				raise ValueError('Illegal character in range string: '+x)
		if '#' in num:
			return num
		elif '-' in num:
			num = num.split('-')[0]

	if isinstance(num, (list, tuple)):
		raise TypeError("'num' is a list/tuple. Expected a string or number")

	if isinstance(num, (int, float)):
		num = str(num)
	return num.zfill(pad)


def splitrange(value):
	'''Split a frame range string into separate numbers.::

	  >>> splitrange('8-2')
	  [8, 2]
	  >>> splitrange('8-12, 18-19, 20')
	  [8, 12, 18, 19, 20]
	'''
	values = []
	for val in value.split('-'):
		values.extend([v.strip() for v in val.split(',')])
	values = map(int, values)
	return values


def refresh(*modules):
	'''Reloads ``modules`` and calls the ``refresh`` function on each one.'''
	for md in modules:
		# prinxt if set in global config
		import __main__
		if __main__.__dict__.get('STARTUP', {}).get('print_reloads'):
			print 'reload', md

		reload(md)

		try:
			md.refresh()
		except:
			pass
			#prinxt 'No refresh function in', str(md).split("'")[1].split("'")[0]


def extract_sys_argv(lst, dct):
	'''Dirt ugly hack to extract keyword arguments from commandline call. ::

	  >> $ hello.py -arg1 val1 -arg2 val2
	  {'arg1': 'val1', 'arg2': 'val2'}
	'''
	if len(lst)>1:
		y = 0
		for i in lst:
			if y>len(lst)-1:
				break
			key, value = lst[y], lst[y+1].strip()
			if key.startswith('-'):
				key = key[1:]
			if value.startswith('"'):
				value = value[1:-1]
			if value[0] in ('{', '[', '('):
				value = eval(value)
			dct[key] = value
			y = y+2
	return dct

if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=False)
	print 'doctests passed'