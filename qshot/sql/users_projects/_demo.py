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

# Inject the version of Qshot that this script resides in into sys.path
# so that we can run it from anywhere

# Set up an SqLite test environment. This must be done BEFORE importing Qshot!
import _qshot_bootstrap
from qshot.sql.model import Project, User

def make_stuff():
	deault_user = _qshot_bootstrap.setup_test_environment(default_username='billy.boing')
	# Create a couple of users
	billy, bobby, benny = [
		User(code='billy', name='Billy Boing', login='billy.b', email='billy@disney.com'),
		User(code='bobby', name='Bobby Bang', login='bobby.b', email='bobby@pixar.com'),
		User(code='benny', name='Benny Bazooka', login='benny.b', email='benny@dreamworks.com')
	]

	# And make two projects
	# the 'show_first_in_projectmenu' is just to make it show in Qshot's project menu
	pr1 = Project('MyMovie', properties='show_first_in_projectmenu')
	pr2 = Project('MegaCommercial', properties='show_first_in_projectmenu')

	# assign users to the project
	#pr1.users = [billy, bobby]
	#pr2.users = [bobby, benny]

	# add to session -
	[x.add_to_session() for x in [pr1, pr2]]

	# Commit - this commits ALL records that have been added to session
	Project.commit()
	return pr1, pr2, billy, bobby, benny


if __name__=='__main__':
	make_stuff()
	# Run Qshot with the test database we ust created
	import qshot.gui.main
	qshot.gui.main.launch(projectname='MyMovie', page='Project')