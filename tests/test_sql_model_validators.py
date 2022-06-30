import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
import qshot.sql.model_sqlite as m
from qshot.lib.qdebug.helpers import assert_raises, run_test

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

class test_Naming_Validators(unittest.TestCase):

	# broken? @393839
	def test_set_project_code(self):
		project = m.Project(code='bobby')
		project.commit()
		assert project.name=='bobby'

	def test_change_projectname_on_children(self):
		prj = m.Project('bunny')
		prj.add_to_session()

		shot = m.Shot('s001', project=prj)
		asset = m.Asset('thing', project=prj)

		assert shot.projectname  == 'bunny'
		assert asset.projectname  == 'bunny'

		prj.code  = 'big_buck'
		assert shot.projectname  == 'big_buck'
		assert asset.projectname  == 'big_buck'


def run():
	run_test(test_Naming_Validators)

if __name__=='__main__':
	project = m.Project('bobby')
	project.commit()
	assert project.name=='bobby'
	run()