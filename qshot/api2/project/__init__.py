# pyright: reportUnusedImport=false
import sys as _sys

if 'api2' in __file__  or '-api2' in _sys.argv:
	from ...api2.project.create import create_project, create_default_project
	from ...api2.project.validate import ValidateProject, check_similar_names
	from ...api2.project.icons import guess_project_icon, get_project_icon, get_project_logo
	from ...api2.project.stuff import ProjectProperties, ProjectConfig
else:
	from .create import create_project, create_default_project
	from .validate import ValidateProject, check_similar_names
	from .icons import guess_project_icon, get_project_icon, get_project_logo
	from .stuff import ProjectProperties, ProjectConfig