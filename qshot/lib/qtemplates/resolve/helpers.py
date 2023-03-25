from __future__ import print_function
import os
import warnings

try:
	from qtemplates import util
	from qtemplates.exceptions import ResolvePathError
except:
	from qshot.lib.qtemplates import util
	from qshot.lib.qtemplates.exceptions import ResolvePathError

# FIXME: Get rid of these dependencies
# Aliasing
normpath = util.normpath
_normpath = util.normpath # backw compatibility


def simplify_path(path):
	path = normpath(path)
	# Remove any slashes from beginning of path. Since Linux uses one slash
	# while Windows unc paths have two, they just make life difficult
	while path.startswith('/') or path.startswith('\\'):
		path = path[1:]
	return path.lower().replace('.qvisten.no', '')


def _handle_error(message, error_level='strict'):
	if error_level.startswith('warn'):
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise ResolvePathError(message)
