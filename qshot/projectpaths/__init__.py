import qshot

if qshot._PPATHS_REFACTOR:
	import os
	from .new.projectpaths_new import ProjectPaths
	os.environ['MY_HAPPY_HACK'] = '1'
else:
	from .old.projectpaths_new import ProjectPaths

from . import projectpaths_template_keys
from .fix_paths import join_projectdir
from . import version_path

def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:', 'x:')