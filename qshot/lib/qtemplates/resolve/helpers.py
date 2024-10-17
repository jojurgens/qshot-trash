from __future__ import print_function
import warnings

from .. import util
from ..exceptions import ResolvePathError, ResolveAssetError

if 0:
	# only needed for type hinting
	from qshot.api.entitylist import ProjectEntity

# FIXME: Get rid of these dependencies
# Aliasing
normpath = util.normpath
_normpath = util.normpath # backw compatibility


def simplify_path(path):
	path = util.normpath(path)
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


def resolve_project_entity(path): # type: (str) -> ProjectEntity|dict
	from . import project

	proj = project.resolve_project(path=path, entity=True) # type: ignore

	# if not isinstance(proj, ProjectEntity):
	# 	raise ResolvePathError('Unable to resolve QShot project from path: {}'.format(path))
	if not proj:
		raise ResolveAssetError('QShot project resolve for {} came back empty'.format(path))

	return proj # type: ignore


def remove_projectdir(path, proj=None, sanitize=True):
	# type: (str, ProjectEntity|dict|None, bool) -> str
	'''Remove project dir/unc portion of the incoming path

    Eg: N:/whateverproject/feature/asset/char/billy/model/dev/billy_model.ma -> asset/char/billy/model/dev/billy_model.ma

    Args:
        path (str): The full asset path. Both PROJECTDIR or PROJECTUNC style paths are supported
             The extraction method is case-insensitive, while retaining the original `path` case output.
        proj (ProjectEntity, optional): Supplied resolveable project to use for path lookups,
             if you already have it. Defaults to None. This may be a dict, a ProjectEntity or SqlAlchemy Project instance.
             If not provided, we\ll search the database for stuff.
        sanitize (bool, optional): Do we need to normalize the incoming path? Defaults to True

    Raises:
        ResolveAssetError: Path could not be resolved, for a variety of reasons

    Returns:
        str: sliced path as per description above
	'''
	# FixMe: This overlaps with `qtemplates.resolve.project.split_projectdir`
	# because of course Daniel had to write his own. This one only cares
	# about project root as set on the Qshot entity, while the other one
	# handles temp storage, rendertemp, etc as well

	proj = proj or resolve_project_entity(path)

	# Sanitize and create a lookup-ready lower case version of path
	path_sanitized = util.normpath(path) if sanitize else path
	path_lower = path_sanitized.lower()

	# Project root candidates
	proj_roots = (proj['path_root'], proj['path_unc'])

	# Remove matching project root from path, store in `delta`
	path_delta = None
	for p in proj_roots:
		_p = util.normpath(p).lower()
		if not _p in path_lower:
			continue

		# Since we're comparing a lower-case version of `path`,
		# we need to calculate the slice and extract it from the originally cased version
		idx = path_lower.index(_p)
		slice = len(_p) + idx
		path_delta = path_sanitized[slice:].strip('/')

		break

	if not path_delta:
		raise ResolveAssetError('Unable to fit project root inside given path `{}` with candidates: {}'.format(path_sanitized, proj_roots))

	return path_delta

# qshot only:
def expand_basepath(project_root, base, entity_root=''):
	# todo: Fix on Linux, and with UNC paths
	project_root = util._normpath(project_root)
	base         = util._normpath(base)
	entity_root  = util._normpath(entity_root)

	if base and ':/' in base:
		return base
	if entity_root and ':/' in entity_root:
		return entity_root + '/' + base
	if project_root and base:
		return project_root + '/' + base
	return base