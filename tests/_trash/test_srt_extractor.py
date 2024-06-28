from __future__ import print_function
import os, sys

TEST_SUBTITLES_FILENAME= os.path.join(os.path.split(os.path.abspath(__file__))[0] or ".", "srt_extractor_data", "q027.0_animatic00_v001_h264.srt")

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'
sys.path.insert(1, os.path.abspath(__file__).split('tests')[0])

import unittest
from random import randint
import qshot
import qshot.sql.model as m

sys.path.insert(0, '..') # py3 go to hell
from tests import _setup_testdata
_setup_testdata.create_current_user()
sys.path.pop(0)

def launch_gui(prj):
	prj.add_to_session()
	prj.commit()
	import signal
	signal.signal(signal.SIGINT, signal.SIG_DFL) # Make CTRL-C work from commandline

	import qshot.config
	qshot.config.projects.default_projects[prj.code] = prj.extract()
	qshot.config.projects.default_projects['default'] = prj.extract()

	import _init_qt
	qapp, splashscreen = _init_qt.show_qshot_splashscreen()
	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None, splashscreen=splashscreen)
	sys.exit(qapp.exec_())

def create_shots(commit=False):
	project = m.Project('srt_extractions',
	                    status='Active', technique='Stop Motion')
	seq = m.Sequence('q001.0', status='Active', project=project)
	shotdata = [
	    ('q027.0_s001.0', 0, 123),
	    ('q027.0_s002.0', 124, 221),
	    ('q027.0_s003.0', 222, 378)]

	shots = []
	for code, start, end in shotdata:
		shots.append(m.Shot(code, sequence=seq, project=project,
		                    cut_in=start, cut_out=end, edit_in=start, edit_out=end))

	return project, seq, shots

from qshot.editorial.subtitling import srt_parse, subtitle_prettify

def set_dialogue_on_shot(shot, text):
	shot.dialogue = text
	shot.dialogue_english = text
	shot.commit()


class Test_SrtExtractor(unittest.TestCase):
	def setUp(self):
		# Make a new database for every test. QShot 3.5 alpha only
		##self._session = qshot.sql.session.setup_sqlite_session()
		self.project, self.seq, self.shots = create_shots()

	def test_a(self):
		shot = self.shots[0]
		set_dialogue_on_shot(shot, "hi")
		#print(self.project)

	def test_b(self):
		pass
		"""
		subtitles = srt_parse.srt_parse_file(TEST_SUBTITLES_FILENAME)
		prettified = subtitle_prettify.prettify_subtitles(subtitles)
		shot = self.shots[0]
		set_dialogue_on_shot(shot, prettified[0])
		"""


if __name__=='__main__':
	if len(sys.argv)==2 and sys.argv[1]=='gui':
		show_gui = True
	else:
		show_gui = False
	print("Showing GUI: {}".format(["No", "Yes"][show_gui]))

	suite = unittest.TestLoader().loadTestsFromTestCase(Test_SrtExtractor)
	unittest.TextTestRunner(verbosity=1).run(suite)

	if show_gui:
		prj, seq, shots = create_shots(commit=True)
		set_dialogue_on_shot(shots[0], "hi")
		launch_gui(prj)
