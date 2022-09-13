import unittest
import sys

if __name__=='__main__':
	sys.path.insert(0, '..')
	from resolve import project, version
else:
	from . import project, version


class TestPathResolve(unittest.TestCase):

	def test_resolve_project(self):
		project._test_resolve_project()

	def test_split_projectdir(self):
		project._test_split_projectdir()

	def test_versiondata(self):
		version._test_versiondata()

	def test_resolve_version(self):
		version._test_resolve_version()

if __name__=='__main__':
	unittest.main()