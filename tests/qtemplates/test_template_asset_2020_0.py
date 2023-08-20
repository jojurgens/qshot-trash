from __future__ import absolute_import
import unittest


import bootstrap
bootstrap.syspath_hacks()

import qtemplates.template as tp


if 'unittest.util' in __import__('sys').modules:
	# Show full diff in self.assertEqual.
	__import__('sys').modules['unittest.util']._MAX_LENGTH = 999999999


class TestTemplate(unittest.TestCase):

	def test_assetdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>',
			tp.get(
				key='assetdir',
				template=2020.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'whateverDir/asset/char/theCharacter',
			tp.get(
				key='assetdir',
				template=2020.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				path_only=True
			).str # type: ignore
		)

	def test_asset_stepdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>',
			tp.get(
				key='asset_stepdir',
				template=2020.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'whateverDir/asset/char/theCharacter/model',
			tp.get(
				key='asset_stepdir',
				template=2020.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>',
			tp.get(
				key='asset_pubdir',
				template=2020.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/dev',
			tp.get(
				key='asset_workdir',
				template=2020.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'C:/whateverDir/asset/char/theCharacter/model/dev',
			tp.get(
				key='asset_workdir',
				template=2020.0,
				projectdir='C:/whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				variant='default',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workfile(self):
		self.assertEqual(
			'asset/char/<asset>/<step>/dev/<asset>_<step>.<ext>',
			tp.get(
				key='asset_workfile',
				template=2020.0,
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				ext='<ext>',
				type='char',
				path_only=True
			).str # type: ignore
		)


if __name__=='__main__':
	unittest.main()