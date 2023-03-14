from __future__ import print_function
import unittest
import doctest

import datetime as dt
import qshot.entities.version.scan_folders as scan
from qshot.qsix import range2

# ------------------------------------------------------------------------------
EPOCH = 1366972117.4811699 # 2013-04-26 12:28:37.000004
projectname, seqname, shotname = 'solan','q002.0','q002.0_s001.0'
renderdir = 'N:/solan/footage/q002.0/shots/q002.0_s001.0/output_comp/v001/'
size = 984908928




class Test_Scan_Solan(unittest.TestCase):
	def files(self):
		files = []
		y = 0
		for i in range2 (1,100):
			files.append([renderdir+'q002.0_s001.0_comp_v001.%04d.dpx'%i,  EPOCH+y, size])
			files.append([renderdir+'q002.0_s001.0_comp_v001.%04d.jpeg'%i, EPOCH+y, size])
			y += 10
		return files

	def FIND(self, files):
		return scan.find_versions_on_disk(projectname, seqname, shotname, 'comp',
		                                  cache={renderdir: files})[0]


	def test_version_date(self):
		files = self.files()
		V1 = self.FIND(files)
		assert V1.dates['age_difference'] == dt.timedelta(0, 980)
		assert V1.dates['days'] == {'2013-04-26': 99}
		assert V1.dates['oldest'] == dt.datetime(2013, 4, 26, 12, 28, 37, 4)
		assert V1.dates['newest'] == dt.datetime(2013, 4, 26, 12, 44, 57, 4)

		# Version's dates entry is same as FIRST fullres
		assert V1.dates is V1._fullres[0].dates

		# set date on jpg, won't show up in Version?
		from qshot.lib.timedate import epoch_to_datetime
		files[5][1] = EPOCH - 100000 # 2013-04-25 08:41:57.000003
		V2 = self.FIND(files)

		assert V1.dates == V2.dates
		assert V2.dates['age_difference'] == dt.timedelta(0, 980)
		assert V2._proxy[0].dates['age_difference'] == dt.timedelta(1, 14580, 1)

		# set date on dpx
		files[6][1] = EPOCH - 100000 # 2013-04-25 08:41:57.000003
		V3 = self.FIND(files)

		assert V3.dates['age_difference'] == dt.timedelta(1, 14580, 1)
		assert V3.dates['days'] == {'2013-04-25': 1, '2013-04-26': 98}
		assert V3.dates['oldest'] == dt.datetime(2013, 4, 25, 8, 41, 57, 3)
		assert V3.dates['newest'] == dt.datetime(2013, 4, 26, 12, 44, 57, 4)
		V3



	def test_version_errors__is_solan_take(self):
		files = self.files()
		for f in files:
			f[0] = f[0].replace('q002.0_s001.0_comp_v001', 'q001.0_s001.0_t002_animation_X1')
		V = self.FIND(files)
		assert V.errors[0] == '#1:Footage is take'
		assert '#3:Wrong version name' not in V.errors



	def test_version_errors__versionname(self):
		files = self.files()
		for f in files:
			f[0] = f[0].replace('q002.0_s001.0_comp_v001', 'q002.0_s001.0')

		V = self.FIND(files)
		assert '#3:Wrong version name' in V.errors


	def test_version_errors__shotname(self):
		files = self.files()
		for i, f in enumerate(files):
			f[0] = f[0].replace('q002.0_s001.0', 'q002.0_s002.0')

		V = self.FIND(files)
		assert V.errors == ['#2:Wrong shot name']


	def test_version_errors__missing_frames(self):
		files = self.files()
		del(files[10], files[8], files[6])
		V = self.FIND(files)
		print(len(V._fullres[0].files), len(V._proxy[0].files))

		# confusing perhaps: imseq.length is length from start to end, not len(imq.files)
		# perhaps use another name
		assert (V.length, V._fullres[0].length, V._proxy[0].length) == (99, 99, 99)
		assert (len(V._fullres[0].files), len(V._proxy[0].files)) == (96, 99)
		assert V.missing_frameranges == '4-6'
		assert V.missing_frames == [4, 5, 6]
		assert V.errors == ['#0:Missing frames',
	                        '#1:Fullres/proxy different lengths (96/99)']

	def test_version_errors__multi_imseqs(self):
		files = self.files()
		for i, f in enumerate(files[:]):
				files.append([renderdir+'q002.0_s001.0_t002_animation_X1.%04d.jpeg' % i,
						      f[1],  f[2]])

		V = self.FIND(files)

		assert V.errors == ['#1:More than one proxy image sequence',
				            '#1:Footage is take']



def run():
	def _run_test(cls):
		suite = unittest.TestLoader().loadTestsFromTestCase(cls)
		unittest.TextTestRunner(verbosity=3).run(suite)
	_run_test(Test_Scan_Solan)



if __name__=='__main__':
	run()