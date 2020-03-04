import os, sys
os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
sys.path.insert(1, __file__.split('tests')[0])

import unittest
from random import randint
import qshot
import qshot.sql.model as m
import _setup_testdata
_setup_testdata.create_current_user()

def create_shots(commit=False):
	project = m.Project('project_%s' % randint(1,6666666),
	                    status='Active', technique='Stop Motion')
	seq = m.Sequence('q001.0', status='Active', project=project)
	shotdata = [
	    ('q001.0_s001.0', 0, 123),
	    ('q001.0_s002.0', 124, 221),
	    ('q001.0_s003.0', 222, 378)]

	shots = []
	for code, start, end in shotdata:
		shots.append(m.Shot(code, sequence=seq, project=project,
		                    cut_in=start, cut_out=end, edit_in=start, edit_out=end))

	if commit:
		project.add_to_session()
		project.commit() # Must commit to db so that we can see things in the gui if we wanna
	return project, seq, shots


class Test_SrtExtractor(unittest.TestCase):
	def setUp(self):
		# Make a new database for every test. QShot 3.5 alpha only
		##self._session = qshot.sql.session.setup_sqlite_session()
		self.project, self.seq, self.shots = create_shots()

	def test_a(self):
		print(self.project)

	def test_b(self):
		print(self.project)


if __name__=='__main__':
	if len(sys.argv)==2 and sys.argv[1]=='gui':
		show_gui = True
	else:
		show_gui = False

	suite = unittest.TestLoader().loadTestsFromTestCase(Test_SrtExtractor)
	unittest.TextTestRunner(verbosity=1).run(suite)

	if show_gui:
		prj, seq, shots = create_shots(commit=True)
		import qshot.config
		qshot.config.projects.default_projects[prj.code] = prj.extract()
		qshot.config.projects.default_projects['default'] = prj.extract()

		import _init_qt
		qapp, splashscreen = _init_qt.show_qshot_splashscreen()
		import qshot.gui.manage
		app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen)
		sys.exit(qapp.exec_())