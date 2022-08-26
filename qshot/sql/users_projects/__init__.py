from .. import config
from .project import Project
from .user import User
if config._DEPARTMENT_ROLES:
    from .department import Department
    from .project_user_role import ProjectUserRole