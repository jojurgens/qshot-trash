from __future__ import absolute_import
import unittest

import bootstrap
bootstrap.syspath_hacks()

import qtemplates.template as tp
import qtemplates.util as util
from qtemplates.exceptions import ResolvePathError
from qtemplates.resolve.asset import AssetResolveResult, resolve_asset_pubfile, resolve_asset_workfile
from qtemplates.resolve.helpers import remove_projectdir


if 'unittest.util' in __import__('sys').modules:
	# Show full diff in self.assertEqual.
	__import__('sys').modules['unittest.util']._MAX_LENGTH = 999999999


class TestResolveAsset(unittest.TestCase):
	def test_remove_projectdir(self):

		tests = [
			(
				'S:/pipeline/test_projects/pipepath/feature/ASSET/Char/newGuy/model/default/dev/newGuy-model-default.ma',
				'ASSET/Char/newGuy/model/default/dev/newGuy-model-default.ma'
			),
			(
				'N:\\kutoppen3\\feature\\asset\\char\\agatha\\model\\dev\\agatha_model.ma',
				'asset/char/agatha/model/dev/agatha_model.ma'
			)
		]

		for full_path, relative_path in tests:
			self.assertEqual(
				remove_projectdir(full_path),
				relative_path
			)

		with self.assertRaises(ResolvePathError):
			remove_projectdir('X:/doesntexist/somefile')


	def test_resolve_asset_workfile_equals(self):
		# Full paths
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline/test_projects/pipepath/feature/ASSET/Char/billy/model/dev/billy_model.ma', '2020'),
			AssetResolveResult(
				projectname='pipepath',
				asset='billy',
				typ='char', # NOTE: Note the lower case here
				step='model',
				ext='ma'
			)
		)
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline/test_projects/pipepath/feature/ASSET/Char/billy/model/dev/work_someone/insane_name_with_no_tokens.xs', '2020', strict=False),
			AssetResolveResult(
				projectname='pipepath',
				asset='billy',
				typ='char', # NOTE: Note the lower case here
				step='model',
				ext='xs'
			)
		)
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', '2023'),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				ext='ma'
			)
		)
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', '2023'),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				ext='ma'
			)
		)

		self.assertEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', None),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				ext='ma'
			)
		)
		self.assertEqual(
			resolve_asset_workfile(r'\\storage01.qvisten.no\feature\2021_heltsuper\feature/ASSET/Char/billy/model/dev/billy_model.ma', None),
			AssetResolveResult(
				projectname='heltsuper',
				asset='billy',
				typ='char',
				step='model',
				ext='ma'
			)
		)

		# Folder path only
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline/test_projects/pipepath/feature/ASSET/Char/billy/model/dev/', 2020),
			AssetResolveResult(
				projectname='pipepath',
				asset='billy',
				typ='char', # NOTE: Note the lower case here
				step='model'
			)
		)
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default'
			)
		)
		self.assertEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/', None),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default'
			)
		)


	def test_resolve_asset_workfile_notequals(self):
		self.assertNotEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy1', # Incorrect asset name
				typ='char',
				step='model',
				variant='default',
				ext='ma'
			)
		)
		self.assertNotEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				extra='a', # Template doesn't define `extra` for this file
				ext='ma'
			)
		)
		self.assertNotEqual(
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-model-default.ma', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				ext='mb' # Wrong extension
			)
		)


	def test_resolve_asset_workfile_raises(self):
		# Invalid constant `dev-x`
		with self.assertRaises(ResolvePathError):
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev-x/newGuy-model-default.ma', 2023)

		# Inconsistent type step `model` vs. `models`
		with self.assertRaises(ResolvePathError):
			resolve_asset_workfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/newGuy-models-default.ma', 2023)


	def test_resolve_asset_pubfile_equals(self):
		# Full paths
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline/test_projects/pipepath/feature/ASSET/Char/billy/model/billy_model.mb', '2020'),
			AssetResolveResult(
				projectname='pipepath',
				asset='billy',
				typ='char', # NOTE: Note the lower case here
				step='model',
				ext='mb'
			)
		)
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v001/newGuy-model-default-v001.mb', 2023.0),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='v001',
				ext='mb'
			)
		)
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/latest/newGuy-model-default-latest.mb', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='latest',
				ext='mb'
			)
		)
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v101/newGuy-model-default-v101-whatever.usd', None),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='v101',
				extra='whatever',
				ext='usd'
			)
		)

		# Folder path only
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline/test_projects/pipepath/feature/ASSET/Char/billy/model', '2020'),
			AssetResolveResult(
				projectname='pipepath',
				asset='billy',
				typ='char', # NOTE: Note the lower case here
				step='model'
			)
		)
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v101\\', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='v101'
			)
		)
		self.assertEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v101\\', None),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='v101'
			)
		)


	def test_resolve_asset_pubfile_notequals(self):
		self.assertNotEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v001/newGuy-model-default-v001.mb', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				# Unspecified version
				ext='mb'
			)
		)
		self.assertNotEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipePATH/feature/asset/char/newGuy/MODEL/default/pub/v001/newGuy-model-default-v001.mb', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='latest', # Wrong version
				ext='mb'
			)
		)
		self.assertNotEqual(
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipePATH/feature/asset/char/newGuy/MODEL/default/pub/v001/newGuy-model-default-v001.mb', 2023),
			AssetResolveResult(
				projectname='pipepath',
				asset='newGuy',
				typ='char',
				step='model',
				variant='default',
				version='v001',
				ext='ma' # Wrong extension
			)
		)


	def test_resolve_asset_pubfile_raises(self):
		# Invalid constant `dev` --> should be `pub`
		with self.assertRaises(ResolvePathError):
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/dev/latest/newGuy-model-default-latest.usd', '2023')

		# Inconsistent type step `model` vs. `models`
		with self.assertRaises(ResolvePathError):
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v001/newGuy-models-default-v001.mb', '2023')

		# Inconsistent version `v001` vs. `latest`
		with self.assertRaises(ResolvePathError):
			resolve_asset_pubfile('S:/pipeline\\test_projects//pipepath/feature/asset/char/newGuy/model/default/pub/v001/newGuy-model-default-latest.mb', '2023')



if __name__=='__main__':
	unittest.main()