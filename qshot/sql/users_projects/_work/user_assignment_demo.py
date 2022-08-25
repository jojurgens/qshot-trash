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

# import order us very important here:
from qshot.sql.users_projects._work.user_project_assignment import UserProjectLink
from qshot.sql.users_projects._work.user_assoc_keywords import Keyword, UserKeyword
from qshot.sql.users_projects import _demo

# Demo1 sets up session with a few project and user records
# We'll use those in this demo
pr1, pr2, billy, bobby, benny = _demo.make_stuff()

billy_pr1 = UserProjectLink(project=pr1, user=billy)
billy_pr2 = UserProjectLink(project=pr2, user=billy)
bobby_pr1 = UserProjectLink(project=pr1, user=billy)
billy_pr2 = UserProjectLink(project=pr2, user=billy)
##layout_supe_role   = Role(code='layout_supe')
##layout_role        = Role(code='layout_artist')
##anim_supe_role     = Role(code='anim_supe')
##anim_role          = Role(code='anim_artist')
##
##layout_dpt = Department('Layout')
##anim_dpt   = Department('Animation')
##billy.commit()
##
##benny_layout_supe     = DepartmentUser(department=layout_dpt, title='Layout Lead',     user=benny,  role=layout_supe_role)
##billy_layout_artist   = DepartmentUser(department=layout_dpt, title='Layout artist 1', user=billy,  role=layout_role)
##bobby_layout_artist   = DepartmentUser(department=anim_dpt,   title='Layout artist 2', user=bobby,  role=layout_role)
##billy_anim_artist     = DepartmentUser(department=anim_dpt,   title='Anim Supervisor', user=billy,  role=anim_role)
##bobby_anim_artist     = DepartmentUser(department=anim_dpt,   title='Extra ANimator',  user=bobby,  role=anim_role)
##print(billy.department_role)
##billy.commit()


##UserKeywordimport qshot.gui.main
##qshot.gui.main.launch(projectname='MyMovie', page='Project')

##from qshot.qt.QtGui import QApplication
##qapp = QApplication([])
##import qshot.gui.main as mng
##mng._showSplashScreen()
##qshot_app, window = mng.launch(page=projectname='MyMovie')
##qapp.exec_()