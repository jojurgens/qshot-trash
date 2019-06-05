import os
DRIVEMAP = {
    'N:': r'\\qfile02',
    'P:': r'\\qfile02\commercial'
}

def to_unc(pth, drivemap=None):
	"""
	Replaces drive letters in given path with corresponding unc path on Windows.

    Uses ``config.drivemap` if no mapping passed.

      >>> print to_unc('P:/myProject', {'p:': r'\\server/projects'})
      \\server\projects\myProject
      >>> print to_unc('P:/myProject', {'P': r'\\server\projects'})
      \\server\projects\myProject
	"""
	if not drivemap:
		drivemap = DRIVEMAP
	pth = unicode(pth).replace('/', '\\')
	for drive, mapping in drivemap.iteritems():
		if len(drive)==1:
			drive+=':'
		if drive == pth[:-2] or drive.lower() in pth[:2].lower():
			if not mapping.endswith('\\'):
				mapping += '\\'
			pth = mapping + pth[3:]
			break

	# Temp hack buggery until we define UNC paths on a project by project basis
	# Knerten5 is on another server
	if r'\\qfile02\knerten5' in pth:
		pth = pth.replace(r'\\qfile02', '\\storage01')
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