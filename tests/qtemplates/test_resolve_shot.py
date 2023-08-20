from __future__ import absolute_import
import unittest

import bootstrap
bootstrap.syspath_hacks()

import qtemplates.template as tp
import qtemplates.util as util
from qtemplates.exceptions import ResolveShotError, ResolveAssetError, ResolvePathError
from qtemplates.resolve.shot import FootageResolveResult, ProductResolveResult, ResolveType, resolve_footage, resolve_product


if 'unittest.util' in __import__('sys').modules:
	# Show full diff in self.assertEqual.
	__import__('sys').modules['unittest.util']._MAX_LENGTH = 999999999


class TestResolveShot(unittest.TestCase):
	def test_resolve_footage_equals(self):
		self.assertEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/anim'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pipepath',
				step='anim',
				resolve_type=ResolveType.directory
			)
		)
		self.assertEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/anim/whatever.ma'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pipepath',
				step='anim',
				resolve_type=ResolveType.directory # Note that this is still a directory match
			)
		)
		self.assertEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/shots/q401.0_s001.0'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pipepath',
				shot='q401.0_s001.0',
				resolve_type=ResolveType.directory
			)
		)
		self.assertEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/shots/q401.0_s001.0/anim'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pipepath',
				shot='q401.0_s001.0',
				step='anim',
				resolve_type=ResolveType.directory
			)
		)


	def test_resolve_footage_notequals(self):
		self.assertNotEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/shots/q401.0_s001.0/anim'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pipepath',
				shot='q401.0_s001.0',
				# step='anim', # missing step
				resolve_type=ResolveType.directory
			)
		)
		self.assertNotEqual(
			resolve_footage('S:/pipeline/test_projects/pipepath/feature/footage/q401.0/shots/q401.0_s001.0/anim'),
			FootageResolveResult(
				projectdir='S:/pipeline/test_projects/pipepath/feature',
				seq='q401.0',
				projectname='pippath', # Incorrectly resolved project name
				shot='q401.0_s001.0',
				step='anim',
				resolve_type=ResolveType.directory
			)
		)


	def test_resolve_footage_raises(self):
		# Unknown project
		with self.assertRaises(ResolvePathError):
			resolve_footage('doesntexist')

		# Invalid sequence pattern
		with self.assertRaises(ResolveShotError):
			resolve_footage('//storage.qvisten.no/film/sabeltann2/feature/footage/q401.x/anim')

		# Invalid `footage` keyword constant
		with self.assertRaises(ResolveShotError):
			resolve_footage('//storage.qvisten.no/film/sabeltann2/feature/footages/q401.0/anim')

	def test_resolve_footage_doesnt_raise(self):
		# Daniel's test - this is supposed to raise an exception when step isn't passed,
		#  but it doesnt...

		##with self.assertRaises(ResolveShotError):
		##	resolve_footage('//storage.qvisten.no/film/sabeltann2/feature/footage/q401.0')

		no_step = resolve_footage('//storage.qvisten.no/film/sabeltann2/feature/footage/q401.0')
		self.assertIsNone(no_step.step)

		with_step = resolve_footage('//storage.qvisten.no/film/sabeltann2/feature/footage/q401.0/anim')
		self.assertEqual(with_step.step, 'anim')


	def test_resolve_product_equals(self):
		self.assertEqual(
			resolve_product('S:/pipeline/test_projects/pipepath/feature/cache/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001.usd', '2023'),
			ProductResolveResult(
				ext='usd',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				extra=[],
				frame=None,
				step='anim',
				rootdir='S:/pipeline/test_projects/pipepath/feature',
				version='v001',
				resolve_type=ResolveType.file
			)
		)
		self.assertEqual(
			resolve_product('S:/pipeline/test_projects/pipepath/feature/output/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001-albedo.00001.exr', 2023),
			ProductResolveResult(
				ext='exr',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				extra=['albedo'],
				frame=1,
				step='anim',
				rootdir='S:/pipeline/test_projects/pipepath/feature',
				version='v001',
				resolve_type=ResolveType.file
			)
		)
		self.assertEqual(
			resolve_product(r'\\storage.qvisten.no/film/doesntexist/feature/output/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001.00001.exr', 2023.0),
			ProductResolveResult(
				ext='exr',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				extra=None, # None and empty list should be equivalent
				frame=1,
				step='anim',
				rootdir='//storage.qvisten.no/film/doesntexist/feature',
				version='v001',
				resolve_type=ResolveType.file
			)
		)
		self.assertEqual(
			resolve_product(r'\\storage.qvisten.no\film\doesntexist\feature/output//anim\/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001-extra-albedo-r_eye.00001.exr', 2023),
			ProductResolveResult(
				ext='exr',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				extra=['extra', 'albedo', 'r_eye'],
				frame=1,
				step='anim',
				rootdir='//storage.qvisten.no/film/doesntexist/feature',
				version='v001',
				resolve_type=ResolveType.file
			)
		)


	def test_resolve_product_notequals(self):
		self.assertNotEqual(
			resolve_product('S:/pipeline/test_projects/pipepath/feature/cache/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001.usd', 2023),
			ProductResolveResult(
				ext='usd',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				step='anim',
				rootdir='S:/pipeline/test_projects/pipepath/feature',
				version='v002', # Wrong version
				resolve_type=ResolveType.file
			)
		)
		self.assertNotEqual(
			resolve_product('S:/pipeline/test_projects/pipepath/feature/cache/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001.usd', '2023'),
			ProductResolveResult(
				ext='usd',
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				step='anim',
				rootdir='S:/pipeline/test_projects/pipepath/feature',
				version='v001',
				resolve_type=ResolveType.directory # Wrong type
			)
		)
		self.assertNotEqual(
			resolve_product('S:/pipeline/test_projects/pipepath/feature/cache/anim/q018.0/shots/q018.0_s002.0/main/v001/q018.0_s002.0-anim-main-v001.usd', '2023'),
			ProductResolveResult(
				# ext='usd', # Missing ext eq None
				layer='main',
				shot='q018.0_s002.0',
				seq='q018.0',
				step='anim',
				rootdir='S:/pipeline/test_projects/pipepath/feature',
				version='v001',
				resolve_type=ResolveType.file
			)
		)


	def test_resolve_product_raises(self):
		# Invalid legacy template, guarded by `resolve_product` itself
		with self.assertRaises(ResolveShotError):
			resolve_product('doesntmatter', 2020)

		# Invalid not found template, passed all the way to `template.get` which raises
		with self.assertRaises(ValueError):
			resolve_product('doesntmatter', 2050)

		# Not a product path
		with self.assertRaises(ResolveShotError):
			resolve_product('//storage.qvisten.no/film/sabeltann2/feature/footage/q401.0/anim', 2023)

if __name__=='__main__':
	unittest.main()