import os, time
import datetime as dt

##
##
##import unittest

SQLITE = False
if SQLITE:
	SESSION = {} # why SESSION?
	os.environ['QSHOT_SQLITE'] = 'True'
	os.environ['RUNNING_UNITTEST'] = 'True'
	import qshot.sql.model_sqlite as m
	import _setup_testdata
	_setup_testdata.create_current_user()
else:
	import qshot.sql.model as m


import qshot
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test

# SHOTS = Shot.find(Shot.sequence_id==3201) # qshot_test_project q046
# DATA = []
# for s in SHOTS:
#	DATA.append(dict((k,s[k]) for k in ('code', 'cut_in', 'cut_out', 'edit_in', 'edit_out')))

SHOTS = [{'code': 'q046.0_s001.0', 'edit_in':   0, 'edit_out':  53, 'cut_in': 1001, 'cut_out': 1055},
         {'code': 'q046.0_s002.0', 'edit_in':  54, 'edit_out':  95, 'cut_in': 1820, 'cut_out': 1861},
         {'code': 'q046.0_s002.5', 'edit_in':  54, 'edit_out':  95, 'cut_in': 1820, 'cut_out': 1861},
         {'code': 'q046.0_s003.0', 'edit_in':  96, 'edit_out': 123, 'cut_in': 1001, 'cut_out': 1028},
         {'code': 'q046.0_s004.0', 'edit_in': 124, 'edit_out': 195, 'cut_in': 1601, 'cut_out': 1672},
         {'code': 'q046.0_s005.0', 'edit_in': 196, 'edit_out': 531, 'cut_in': 1801, 'cut_out': 2136}]

class _Test_base(object):

	def __init__(self):#, x):
		#super(_Test_base, self).__init__(x)
		self.startSession()


	def startSession(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		#tm = time.time()
		if SQLITE:
			# SESSION['session'] = qshot.sql.session.init(create=True)
			SESSION['session'] = m.set_sqlite_session()  # why SESSION?
        #
		#_setup_testdata.create_current_user()
		#SESSION['data'] = _setup_testdata.project_seq_shots(commit=False)
		##_setup_testdata.shots_with_tasks(SESSION['data'], commit=False)
		##_setup_testdata.assets_with_tasks(SESSION['data'], commit=False)
		##_setup_testdata.takes_with_versions(SESSION['data'], commit=True)
		#qshot.sql.session.init(create=True)
		if SQLITE:
			self.project = m.Project('basjebanan-'+dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'))
		else:
			self.project = m.Project.find_one(m.Project.code=='sabeltann')
		self.sequence = m.Sequence('q001.0', self.project)
		self.shots, self.versions = {}, {}

		for shotdata in SHOTS:
			shot = m.Shot(project=self.project, sequence=self.sequence, **shotdata)
			for step in ('animatic', 'anim', 'render', 'comp'):
				version = m.Version(code = shot.code+'_'+step,
				                    step = step,
				                    source_in = shot.edit_in,
				                    source_out = shot.edit_out,
				                    master = True,
				                    project = self.project,
				                    shot = shot)
				self.versions[version.code] = version
			self.shots[shot.code] =  shot

		self.project.add_to_session(True)
		print self.project.code


		items = {}
		for i, shotname in enumerate(sorted(self.shots.keys())):
			shot = self.shots[shotname]
			version = self.versions[shot.code+'_animatic']
			item = m.PlayItem(code       = version.code,
				              project    = self.project,
				              shot       = shot,
				              sequence   = shot.sequence,
				              version    = version,
				              link_type  = 'Version',
				              _thumbnail = version._thumbnail,
				              cut_order  = (i+1)*100,
				              cut_in     = shot.cut_in,
				              cut_out    = shot.cut_out,
				              edit_in    = shot.edit_in,
				              edit_out   = shot.edit_out,
				              source_in  = version.source_in,
				              source_out = version.source_out,
				              audio      = shot.audio,
				              audio_offset = shot.audio_offset,
				              cut_duration = shot.cut_duration,
				              )
			items[item.code] = item
			print item, item.shot.code, '/', item.version.code

		items2 = sorted(set(items.values()), key=lambda x: x.code.lower())
		Playlist = m.Playlist(code='dobbel_vagina',
		                      name = 'Dobbel vagina, hoho!',
		                      project = self.project,
		                      shots = sorted(set([x.shot for x in items2])),
		                      sequences = sorted(set([x.sequence for x in items2])),
		                      playitems = items2,
		                      _thumbnail = items2[0]._thumbnail)
		Playlist.add_to_session(True)
		Playlist

def run():
	_Test_base()

if __name__=='__main__':
	run()