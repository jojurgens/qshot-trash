from .projectpaths import ProjectPaths
from .fix_paths import join_projectdir
from . import version_path
from . import projectpaths_template_keys

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:', 'x:')