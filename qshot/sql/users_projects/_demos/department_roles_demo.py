import os, sys

if __name__ == '__main__':
	import imp # py2 only
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)

	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

sys.path.append('.')
import demo
# Demo1 sets up session with a few project and user records
# We'll use those in this demo
pr1, pr2, billy, bobby, benny = demo.make_stuff()

sys.path.pop(-1)
# import order us very important here:
##from qshot.sql.users_projects._work.department3.department3 import ProjectUserRole, Role, DEPARTMENTS
##if DEPARTMENTS:
##	from qshot.sql.users_projects._work.department3.department3 import Department
##from qshot.sql.users_projects._work.department3.department3 import ProjectUserRole, Department

##from qshot.sql.users_projects._work.user_assoc_keywords import Keyword, UserKeyword, Depa
##from qshot.sql.users_projects import _demo

from qshot.sql.model import Project, User, Department, ProjectUserRole


##layout_role   = Role(code='layout')
##layout_role        = Role(code='layout')
##anim_role     = Role(code='anim')
##anim_role          = Role(code='anim')

layout_dpt = Department('Layout')
anim_dpt   = Department('Animation')

##layout_role = Role('layout')
##anim_role = Role('layout')

benny_layout   = ProjectUserRole(department=layout_dpt, user=benny, project=pr1)#, role=layout_role)
billy_layout   = ProjectUserRole(department=layout_dpt, user=billy, project=pr1)#, role=layout_role)

bobby_layout   = ProjectUserRole(department=anim_dpt,   user=bobby, project=pr1)#, role=anim_role)
billy_anim     = ProjectUserRole(department=anim_dpt,   user=billy, project=pr1)#, role=anim_role)
billy_anim2     = ProjectUserRole(department=anim_dpt,  user=billy, project=pr1)#, role=anim_role)


##assert billy.departments == [layout_dpt, anim_dpt]
assert billy.project_roles[0] == billy_layout
assert billy.project_roles[0].project == pr1
assert pr1.user_roles[0] == benny_layout
assert pr1.departments[0] == layout_dpt
list(set([dep.user for dep in pr1.user_roles]))

assert len(pr1.department_assignments) == 5
assert len(pr1.user_assignments) == 5
assert len(pr1.departments) == 2
assert len(pr1.users) == 3
pr1