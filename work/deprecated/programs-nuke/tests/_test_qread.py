from __future__ import print_function
import os


# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.programs.nuke.qread as qr
nuke = qr.nuke
from qshot.programs.nuke._test_data import VERSION

TEST_FILES_ON_DISK = os.getenv('USERDOMAIN', '')=='QVISTEN'

class Test_Qread(object):

	knob_values_q60 = {
	'name': 'qRead_master',
	'file': 'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.exr',
	'proxy': 'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.png',
	'first': 1201,
	'last': 1289,
	'origfirst': 1201,
	'origlast': 1289,
	'q_renderpass': 'beauty',
	'q_version': '2012-07-06_14.35',
	'label': '[value q_version] [value q_renderpass]',
	'postage_stamp': True # what what what TEST_FILES_ON_DISK # ha!
	}

	knob_reset = knob_values_q60.copy()

	knob_reset.update({
	'file': '',
	'proxy': '',
	'first': 1,
	'last': 1,
	'origfirst': 1,
	'origlast': 1,
	'q_version': '',
	'label': '',
	'postage_stamp': False
	})


	def _assert_values(self, read, expect_values):
		for knob_name, expect_value in expect_values.items():
			current_value = read.readnodes['beauty'][knob_name].value()
			if expect_value != current_value:
				print("ERROR: knob '%(knob_name)s': Expected '%(expect_value)s'; got '%(current_value)s'" % locals())
				1
			else:
				print("YEAH!: knob '%(knob_name)s' = '%(expect_value)s'" % locals())

			##			if TEST_FILES_ON_DISK:
			##				assert current_value == expect_value, \
			##				       "knob '%(knob_name)s': Expected '%(expect_value)s'; got '%(current_value)s'" % locals()

	def test_default_values(self):
		read = qr.Qread()
		assert sorted(read.readnodes['beauty'].allKnobs().keys()) == ['name', 'q_renderpass'] # standalone only
		read.apply()

		knobs = list(read.readnodes['beauty'].allKnobs().keys())

		##		for k in knobs:
		##			if k not in self.knob_defaults:
		##				raise KeyError('Unknown key: '+k)
		##
		##		for k in self.knob_defaults.keys():
		##			if k not in knobs:
		##				raise KeyError('Missing key: '+k)
		##
		##		assert sorted(read.readnodes['beauty'].allKnobs().keys()) == \
		##		       sorted(self.knob_defaults.keys())


		self._assert_values(read, self.knob_values_q60)

		# same, except not live
		read2 = qr.Qread(version=VERSION)
		read2.apply()
		self._assert_values(read, self.knob_values_q60)



	def test_passing_arguments(self):
		read = qr.Qread(projectname='pelle2', seqname='q060.0',
		                shotname='q060.0_s002.0', version=VERSION)
		read.apply()

		self._assert_values(read, self.knob_values_q60)
		1

	#def pricnt_knobs(readnode):
	#knobs = ['file', 'first', 'last', 'label', 'origfirst', 'origlast', 'postage_stamp', 'proxy', 'q_renderpass', 'q_version']
	#for knob in readnode.allKnobs():
	#pridnt "%s > %s%s" % (readnode.name(), knob.ljust(15, '.'), readnode[knob].value())

	#for knob, value in self.knob_values_q60:
	#	assert read.readnodes['beauty'][knob].value() == value


	def test_none_existent_shot(self):
		read = qr.Qread(projectname='happyMonkeyMovie', seqname='seq123',
		                shotname='shot123')
		assert read.seqname == 'seq123'
		read.shotname == 'shot123'
		read.projectname == 'happyMonkeyMovie'


	def test_reset(self):
		read = qr.Qread(projectname='pelle2',
		                seqname='q060.0',
		                shotname='q060.0_s002.0',
		                version=VERSION)
		read.apply()
		read.reset()

		self._assert_values(read, self.knob_reset)


	def test_default_values(self):
		read = qr.Qread(version=VERSION)
		assert read.seqname == nuke.DUMMY_SEQ
		assert read.shotname == nuke.DUMMY_SHOT
		assert read.shotname == nuke.DUMMY_SHOT
		assert read.highres_format == qr.HIGHRES_FORMAT
		assert read.lowres_format == qr.LOWRES_FORMAT
		assert read.jpeg_quality == qr.JPEG_QUALITY


	def test_passed_envs_defaults(self):
		# passed args override env vars
		# env vars override defaults
		assert qr.Qread().highres_format == qr.HIGHRES_FORMAT
		assert qr.Qread(highres_format='xyz').highres_format == 'xyz'

		os.environ.__dict__['data']['NUKE_HIGHRES_FORMAT'] = 'abc'
		assert qr.Qread().highres_format == 'abc'
		assert qr.Qread(highres_format='xyz').highres_format == 'xyz'

		del(os.environ.__dict__['data']['NUKE_HIGHRES_FORMAT'])
		assert qr.Qread().highres_format == qr.HIGHRES_FORMAT

	def test_env(self):
		envs = {
		'NUKE_SKIP_QREAD': False,

		'NUKE_PROJECTNAME': 'pelle2',
		'NUKE_SEQNAME': 'seq1',
		'NUKE_SHOTNAME': 'shot1',

		'NUKE_HIGHRES_FORMAT': 'iff',
		'NUKE_LOWRES_FORMAT': 'gif',
		'NUKE_JPEG_QUALITY': 0.1,

		'NUKE_VERSION_NAME': 'balle'

		}
		os.environ.__dict__['data'].update(envs)
		read = qr.Qread() # not passing version with this test

		assert read.projectname == 'pelle2'
		assert read.seqname == 'seq1'
		assert read.shotname == 'shot1'
		assert read.highres_format == 'iff'
		assert read.lowres_format == 'gif'
		assert read.jpeg_quality == 0.1
		assert read.version_name == 'balle'

		for k in envs.keys():
			del(os.environ.__dict__['data'][k])

		read.apply()
		1

	##		for knob_name, expect_value in {
	##		    'name': 'qRead_master',
	##		    'file': 'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.exr',
	##		    'proxy': 'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.png',
	##		    'first': 1201,
	##		    'last': 1289,
	##		    'origfirst': 1201,
	##		    'origlast': 1289,
	##		    'q_renderpass': 'beauty',
	##		    'q_version': '2012-07-06_14.35',
	##		    'label': '[value q_version] [value q_renderpass]',
	##		    'postage_stamp': True # what what what TEST_FILES_ON_DISK # ha!
	##		    }.items():
	##			current_value = read.readnodes['beauty'][knob_name].value()
	##			if expect_value != current_value:
	##				prinxt "ERROR: knob '%(knob_name)s': Expected '%(expect_value)s'; got '%(current_value)s'" % locals()
	##				1
	##			else:
	##				prinxt "YEAH!: knob '%(knob_name)s' = '%(expect_value)s'" % locals()
	##
	##			1
	####		if TEST_FILES_ON_DISK:
	####			assert read.readnodes['beauty']['file'].value() == \
	####				   'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.exr'
	####			#'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.exr
	####			assert read.readnodes['beauty']['proxy'].value() == \
	####				   'N:/pelle2/footage/q060.0/shots/q060.0_s002.0/output_render/2012-07-06_14.35/q060.0_s002.0-beauty.#.png'
	####
	####			assert read.readnodes['beauty']['first'].value() == 1201
	####			assert read.readnodes['beauty']['last'].value() == 1289
	##
	##		self._assert_values(read, self.knob_values_q60)
	##
	##		read2 = qr.Qread(version=VERSION)
	##		read.apply()
	##		self._assert_values(read2, self.knob_values_q60)
	##		1

	def test_version_name(self):
		read = qr.Qread(version_name='boing', version=VERSION)
		read.apply()


if __name__=='__main__':
	test = Test_Qread()
	test.test_passing_arguments()
	test.test_none_existent_shot()
	test.test_reset()
	test.test_default_values()
	test.test_passed_envs_defaults()
	test.test_env()
	test.test_version_name()


import unittest
from qlib.unittests import raises, run_test

class UnitTest_Qread(Test_Qread, unittest.TestCase):
	pass


if __name__=='__main__':
	1
	#run_test(UnitTest_Qread)



	##	# Using defaults when passing no argumenst
	##	read = qr.Qread(version=VERSION)
	##	assert read.seqname == nuke.DUMMY_SEQ
	##	assert read.shotname == nuke.DUMMY_SHOT
	##	assert read.shotname == nuke.DUMMY_SHOT
	##	assert read.highres_format == HIGHRES_FORMAT
	##	assert read.lowres_format == LOWRES_FORMAT
	##	assert read.jpeg_quality == JPEG_QUALITY
	##
	##	# asking for none existant shot
	##	read = qr.Qread(projectname='happyMonkeyMovie', seqname='seq123', shotname='shot123', version=VERSION)
	##	assert read.seqname == 'seq123'
	##	read.shotname == 'shot123'
	##	read.projectname == 'happyMonkeyMovie'
	##
	##	assert read.highres_format == 'exr'
	##
	##	os.environ.__dict__['data']['NUKE_HIGHRES_FORMAT'] = 'xyz'
	##	assert qr.Qread(version=VERSION).highres_format == 'xyz'
	##	assert qr.Qread(highres_format='abc', version=VERSION).highres_format == 'abc'
	##
	##	prinxt_knobs(read.readnodes['beauty'])
	1

# test everything




