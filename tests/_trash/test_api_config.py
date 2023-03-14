# -*- coding: utf-8-*-

import os
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

import unittest
from qshot.api.config2 import DbConfigs
from qshot.sql.model import Config2, Project
from qshot.lib.qdebug import assert_raises

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

"""
class test_Api_Config(object):#unittest.TestCase):

	def test_basic_config(self):
		cnf = Config2('hey', 123)
		assert cnf.datatype  ==  'int'
		cnf.add_to_session(True)

		configs = DbConfigs()
		a = configs.get('hey')
		assert a == 123

		b = configs.get('hey', value_only=False)
		assert b['code'] == 'hey'
		assert b['value'] == 123
		assert b['datatype'] == 'int'
		assert b['id'] == cnf.id

	# todo: test_duplicate_config(self)


	def test_project_config(self):
		project1 = Project('Movie1')
		project2 = Project('Movie2')
		project3 = Project('Movie3')
		[pr.add_to_session() for pr in (project1, project2, project3)]

		cnf1 = Config2('my_config', 123, project=project1)
		cnf2 = Config2('my_config', 456, project=project3)
		cnf2.commit()

		configs = DbConfigs()
		assert_raises(KeyError, configs.get, 'my_config')

		assert configs.get('Movie1', 'my_config') == 123
		assert configs.get('Movie3', 'my_config') == 456

		# We have no specific 'my_config' entry for Movie3, so attempting
		# to get # it without passing a default value will fail
		assert_raises(KeyError, configs.get, 'Movie2', 'my_config')

		assert configs.get('Movie2', 'my_config', default=666) == 666

		# Now define a default value for my_config
		# Haven't quite decide yet how to handle project speciic configs vs general configs
		cnf2_default = Config2('my_config', 123456789)
		cnf2_default.add_to_session(True)

		assert_raises(KeyError, configs.get, 'Movie2', 'my_config')

		# Need to get a new COnfig instance, since data was changed. Fix later
		configs = DbConfigs()
		assert configs.get('Movie2', 'my_config') == 123456789
		assert configs.get('Movie3', 'my_config') == 456

if __name__ == '__main__':
	unittest.main()
"""