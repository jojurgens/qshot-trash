from __future__ import print_function

import os, sys, time
from sphinx import main
import six
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import qshot

from qshot.lib.qpath import Path
docroot = os.path.dirname(__file__)

SOURCE = docroot
TARGET = qshot.PACKAGE_ROOT + '/docs/docs_api'


def build(**kwargs):
	"""::

	  Usage: %s [options] sourcedir outdir [filenames...]
	  Options: -b <builder> -- builder to use; default is html
			   -a        -- write all files; default is to only write new and changed files
			   -E        -- don't use a saved environment, always read all files
			   -t <tag>  -- include "only" blocks with <tag>
			   -d <path> -- path for the cached environment and doctree files
							(default: outdir/.doctrees)
			   -c <path> -- path where configuration file (conf.py) is located
							(default: same as sourcedir)
			   -C        -- use no config file at all, only -D options
			   -D <setting=value> -- override a setting in configuration
			   -A <name=value>    -- pass a value into the templates, for HTML builder
			   -n        -- nit-picky mode, warn about all missing references
			   -N        -- do not do colored output
			   -q        -- no output on stdout, just warnings on stderr
			   -Q        -- no output at all, not even warnings
			   -w <file> -- write warnings (and errors) to given file
			   -W        -- turn warnings into errors
			   -P        -- run Pdb on exception
	  Modi:
	  * without -a and without filenames, write new and changed files.
	  * with -a, write all files.
	  * with filenames, write these."""
	tm = time.time()
	os.chdir(docroot)
	opts = ['']

	for key, value in kwargs.items():
		if not key.startswith('-'):
			key = '-'+key
		opts.append('-D')
		opts.append( key.strip() + '=' + value.strip() )
	opts.append(SOURCE)
	opts.append(TARGET)
	main(opts)
	print('Finished in %s seconds' % round(time.time()-tm, 3))

if __name__=='__main__':
	# Stop build from dying because of QPixmap being created in the
	# global namespace in a few places
	from  qshot.qt import QtGui
	app = QtGui.QApplication([])
	while 1:
		try:
			build()
		except:
			pass
		break
	#raw_input('Done. Press any key to refresh.')