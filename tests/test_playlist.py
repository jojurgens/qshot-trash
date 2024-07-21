import os, sys
import datetime as dt
import unittest

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

sys.path.insert(0, os.path.dirname(__file__))
import _setup_testdata, _bootstrap # type: ignore
_bootstrap.unittesting_bootstrap()
sys.path.pop(0)

import qshot
import qshot.sql.model as m

SHOTS = [{'code': 'q046.0_s001.0', 'edit_in':   0, 'edit_out':  53, 'cut_in': 1001, 'cut_out': 1055},
         {'code': 'q046.0_s002.0', 'edit_in':  54, 'edit_out':  95, 'cut_in': 1820, 'cut_out': 1861},
         {'code': 'q046.0_s002.5', 'edit_in':  54, 'edit_out':  95, 'cut_in': 1820, 'cut_out': 1861},
         {'code': 'q046.0_s003.0', 'edit_in':  96, 'edit_out': 123, 'cut_in': 1001, 'cut_out': 1028},
         {'code': 'q046.0_s004.0', 'edit_in': 124, 'edit_out': 195, 'cut_in': 1601, 'cut_out': 1672},
         {'code': 'q046.0_s005.0', 'edit_in': 196, 'edit_out': 531, 'cut_in': 1801, 'cut_out': 2136}]

class _Test_base(unittest.TestCase):

	def testBooBoo(self):
		"""Set up a clean SqLite database and replace the one currently in use on
		all model tables - then add default test data.

		We don't need to run this with every test method; only after running
		methods that change the data"""
		self.project = m.Project('basjebanan-'+dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'))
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
				              order      = (i+1)*100,
				              cut_in     = shot.cut_in,
				              cut_out    = shot.cut_out,
				              edit_in    = shot.edit_in,
				              edit_out   = shot.edit_out,
				              source_in  = version.source_in,
				              source_out = version.source_out,
				              audio      = shot.audio,
				              audio_offset = shot.audio_offset,
				              duration   = shot.cut_duration,
				              )
			items[item.code] = item
##			print item, item.shot.code, '/', item.version.code

		items2 = sorted(set(items.values()), key=lambda x: x.code.lower())
		Playlist = m.Playlist(code       = 'friday_review',
		                      name       = 'Friday Review',
		                      project    = self.project,
		                      shots      = sorted(set([x.shot for x in items2]),
												  key=lambda x: x.code),
		                      sequences  = sorted(set([x.sequence for x in items2]),
												  key=lambda x: x.code),
		                      play_items = items2,
		                      _thumbnail = items2[0]._thumbnail)
		Playlist.add_to_session(True)

if __name__=='__main__':
	unittest.main()