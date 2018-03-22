import os
os_path = os.path

def splitnum(path, numstring='', join=False):
	'''
	Splits a path by path, file number, extension.

	This assumes that the frame number comes last before the file extension, and
	is preceeded by a non-digit character.

	The number may be replaced by a string. Pass the replacement string through
	``numstring``. By default, each digit is replaced by the numstring, but you
	can also specify the number of replacements by passing a digit *after* the
	replacement string. For example, ``splitnum(p, '#1')`` to return a path with
	a single # replacing the frame number.

	When passing ``'%'``, a numerical place holder - ``%04d``, for example -  is used.::

	  >>> p = Path('P:/1881/plate/borre_hand/hand001_0000199.png')
	  >>> p.splitnum()
	  [Path(u'P:/1881/plate/borre_hand/hand001_'), u'0000199', u'.png']
	  >>> p.splitnum('#')
	  [Path(u'P:/1881/plate/borre_hand/hand001_'), u'#######', u'.png']
	  >>> p.splitnum('#', join=True)
	  Path(u'P:/1881/plate/borre_hand/hand001_#######.png')
	  >>> p.splitnum('#1', join=True)
	  Path(u'P:/1881/plate/borre_hand/hand001_#.png')
	  >>> p.splitnum('#2', join=True)
	  Path(u'P:/1881/plate/borre_hand/hand001_##.png')
	  >>> p.splitnum('%', join=True)
	  Path(u'P:/1881/plate/borre_hand/hand001_%07d.png')

	Note that when passing ``'%'``, a numerical format string is used.

	Whenever numstring is passed, the result is a *new* ``Path`` object, unless
	``join`` is False.

	If ``numstring`` is None, result is a list of three elements, [path, number,
	extension], where the path chunk is a ``Path`` object.

	* TODO: Refactor '#'
	* TODO: Replace number with same padding (like in cutList)
	'''
	# todo 2015-05-20: Deal with tar.gz, ass.gz
	# Split out the frame number by reading the file name backwards,
	# up to the first non digit character
	path, ext = os.path.splitext(path)
	reverse = path[::-1]
	num = ''
	for i, t in enumerate(reverse):
		if t.isdigit():
			num += t
		else:
			break
	path = path[0:(i*-1)] #i? not defined
	num = num[::-1]

	# Figure out what to return
	if numstring:
		padding = len(num)
		if numstring=='%':
			num = '%0'+'%sd'%padding
		elif len(numstring)==2 and numstring[1].isdigit():
			# Specific number of hashes
			num = numstring[0] * int(numstring[1])
		elif numstring=='##':
			# Same number of hashes as number of digits
			num = '#' * padding
		else:
			num = str(numstring)

	if join:
		return path + num + ext

	return [path, num, ext]

def size(path, kb=True, mb=False, gb=False):
	size = os_path.getsize(path)
	if kb:
		return (size / float(2**20 / 2**10))
	elif mb:
		return (size / float(2**30 / 2**10))
	elif gb:
		return (size / float(2**40 / 2**10))
	else:
		return size

def size_pretty(path, size=None):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	if not size:
		return 0
	size = size and size or os_path.getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			return round(size/float(lim/2**10),2).__str__()+' '+suf

if __name__=='__main__':
	nonum    = splitnum('/sgs/sh/ls')
	numlast = splitnum('/sgs/sh/asds123')
	numfirst  = splitnum('123/sgs/sh/sd')
