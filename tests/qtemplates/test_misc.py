from __future__ import absolute_import
import unittest
from unittest.mock import patch

import bootstrap
bootstrap.syspath_hacks()

import qtemplates.util as util

class TestUtil(unittest.TestCase):
	def test_os(self):
		self.assertTrue(util.is_win())

	def test_normpath(self):
		self.assertEqual(util.normpath('S:\\hello'), 'S:/hello')
		self.assertEqual(util.normpath('/home\\foo//bar'), '/home/foo/bar')
		self.assertEqual(util.normpath('/foo//\/bar///'), '/foo/bar')
		self.assertEqual(util.normpath('S:\hello'), 'S:/hello')

		if util.is_win():
			expected_output = '//server/foo/bar'
		else:
			expected_output = '/server/foo/bar'
		self.assertEqual(util.normpath('//server\\foo//bar'), expected_output)

	def test_relative_path(self):
		assert 'asset/foo/bar.mb' == util.relative_path('X:/project', 'asset/foo/bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path('X:/project', 'x:/project/asset/foo/bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path('X:\\project', 'x:/project/asset/foo/bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path('X:\\project', 'X:/project/asset/foo/bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path('X:\\project\\', 'X:/project\\asset/foo\\bar.mb')

		# test with multiple options for projectdir
		multiple_projectdirs = ['X:/project', '//server/project', '/server/project']

		assert 'asset/foo/bar.mb' == util.relative_path(multiple_projectdirs,
														'X:/project/asset/foo/bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path(multiple_projectdirs,
														r'\\server\project\asset\foo\bar.mb')
		assert 'asset/foo/bar.mb' == util.relative_path(multiple_projectdirs,
												   '/server/project/asset/foo/bar.mb')

	def test_expand(self):
		# NOTE: This doesn't assert anything
		util.expand('N:/movie', 'asset/foo')
		util.expand('N:/movie', 'X:/myMovie/asset/foo')
		util.expand('N:\\movie\\', 'N:/movie/asset/foo')


@patch('os.name', 'posix')
class TestUtilLinux(TestUtil):
	def test_os(self):
		self.assertFalse(util.is_win())


if __name__=='__main__':
	unittest.main()