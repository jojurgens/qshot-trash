"""scandir, a better directory iterator and faster os.walk(), now in the Python 3.5 stdlib

scandir() is a generator version of os.listdir() that returns an
iterator over files in a directory, and also exposes the extra
information most OSes provide while iterating files in a directory
(such as type and stat information).

This module also includes a version of os.walk() that uses scandir()
to speed it up significantly.

See README.md or https://github.com/benhoyt/scandir for rationale and
docs, or read PEP 471 (https://www.python.org/dev/peps/pep-0471/) for
more details on its inclusion into Python 3.5

scandir is released under the new BSD 3-clause license. See
LICENSE.txt for the full license text.
"""

from _scandir_orig import scandir, join, islink


def walk(top, topdown=True, onerror=None, followlinks=False):
	"""Like Python 3.5's implementation of os.walk() -- faster than
	the pre-Python 3.5 version as it uses scandir() internally.
	"""
	dirs = []
	nondirs = []

	# We may not have read permission for top, in which case we can't
	# get a list of the files the directory contains.  os.walk
	# always suppressed the exception then, rather than blow up for a
	# minor reason when (say) a thousand readable directories are still
	# left to visit.  That logic is copied here.
	try:
		scandir_it = scandir(top)
	except OSError as error:
		if onerror is not None:
			onerror(error)
		return

	while True:
		try:
			try:
				entry = next(scandir_it)
			except StopIteration:
				break
		except OSError as error:
			if onerror is not None:
				onerror(error)
			return

		try:
			is_dir = entry.is_dir()
		except OSError:
			# If is_dir() raises an OSError, consider that the entry is not
			# a directory, same behaviour than os.path.isdir().
			is_dir = False

		if is_dir:
			if entry.name in ('.git','.svn', '.mayaSwatches'): # jj
				continue
			dirs.append(entry.name)
		else:
			nondirs.append(entry.name)

		if not topdown and is_dir:
			# Bottom-up: recurse into sub-directory, but exclude symlinks to
			# directories if followlinks is False
			if followlinks:
				walk_into = True
			else:
				try:
					is_symlink = entry.is_symlink()
				except OSError:
					# If is_symlink() raises an OSError, consider that the
					# entry is not a symbolic link, same behaviour than
					# os.path.islink().
					is_symlink = False
				walk_into = not is_symlink

			if walk_into:
				for entry in walk(entry.path, topdown, onerror, followlinks):
					yield entry

	# Yield before recursion if going top down
	if topdown:
		yield top, dirs, nondirs

		# Recurse into sub-directories
		for name in dirs:
			new_path = join(top, name)
			# Issue #23605: os.path.islink() is used instead of caching
			# entry.is_symlink() result during the loop on os.scandir() because
			# the caller can replace the directory entry during the "yield"
			# above.
			if followlinks or not islink(new_path):
				for entry in walk(new_path, topdown, onerror, followlinks):
					yield entry
	else:
		# Yield after recursion if going bottom up
		yield top, dirs, nondirs

# ------------------------------------------------------------------------------

def flatten(walked):#, to_path=True, dirs=True, files=True):
	flattened = []
	for root, dirs, files in walked:
		for f in files:
			flattened.append('%s\\%s' % (root, f))
	return flattened

def test():
	#for entry in scandir(r'C:\qvisten_pipeline\qshot-dev'):
	#    print entry
	import os
	import time
##    tm = time.time()
##    wlak1 = []
##    def walkcall(*x):
##        print x
##    for wentry in os.walk(r'C:\QVISTEN\solan2\footage', walkcall, None):
##        #print wentry
##        wlak1.append(wentry)
##    print 'OLD WALK', round(time.time()-tm, 3)

	tm = time.time()
	wlak2 = []
	IMSEQS, VERSIONS = [],[]
	import qshot.entities.version.scan_folders5 as scan
	import qshot.lib.qpath.imseq as qpath_imseq
	for wentry in walk(r'C:\QVISTEN\solan2\footage'):
		#print wentry
		wlak2.append(wentry)
		imseqs = qpath_imseq.extract_sequences(wentry,
				                               minimum_length=6,
				                               get_size=False,
				                               get_date=False,
				                               exclude_filetypes=None)
##        if imseqs:
##            version = scan.extract_filesystem_version(imseqs)
##            if version:
##                VERSIONS.append(version)

	print 'NEW WALK', round(time.time()-tm, 3)
	files = flatten(wlak2)
##    print len(wlak1), len(files)
##    wentry
##    files

if __name__=='__main__':
	test()