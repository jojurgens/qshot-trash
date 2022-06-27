from .projectpaths import ProjectPaths, Editorial, Output
from .fix_paths import join_projectdir
from . import version_path

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:', 'x:')