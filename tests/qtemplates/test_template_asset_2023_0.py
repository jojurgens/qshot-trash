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
				template=2023.0,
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
				template=2023.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				path_only=True
			).str # type: ignore
		)

	def test_asset_configdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/.config',
			tp.get(
				key='asset_configdir',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'whateverDir/asset/char/theCharacter/.config',
			tp.get(
				key='asset_configdir',
				template=2023.0,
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
				template=2023.0,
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
				template=2023.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/<version>',
			tp.get(
				key='asset_pubdir',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/v001',
			tp.get(
				key='asset_pubdir',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='v001',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/v001',
			tp.get(
				key='asset_pubdir',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version=1,
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'whateverDir/asset/char/theCharacter/model/default/pub/v001',
			tp.get(
				key='asset_pubdir',
				template=2023.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				variant='default',
				version=1,
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubdir_source(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/<version>/source',
			tp.get(
				key='asset_pubdir_src',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'whateverDir/asset/char/theCharacter/model/default/pub/v001/source',
			tp.get(
				key='asset_pubdir_src',
				template=2023.0,
				projectdir='whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				variant='default',
				version=1,
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubfile_bare(self):
		self.assertEqual(
			'<asset>-<step>-<variant>-<version>.<ext>',
			tp.get(
				key='asset_pubfile_bare',
				template=2023.0,
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'<asset>-<step>-<variant>-<version>-<extra>.<ext>',
			tp.get(
				key='asset_pubfile_bare',
				template=2023.0,
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				extra='<extra>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'theCharacter-model-default-v001.usd',
			tp.get(
				key='asset_pubfile_bare',
				template=2023.0,
				asset='theCharacter',
				step='model',
				variant='default',
				version=1,
				ext='....usd',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'theCharacter-model-default-v001-specialKeyword.usd',
			tp.get(
				key='asset_pubfile_bare',
				template=2023.0,
				asset='theCharacter',
				step='model',
				variant='default',
				version=1,
				extra='specialKeyword',
				ext='usd',
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubfile_relative(self):
		# NOTE: Effectively inherits all the tests from `test_asset_pubfile_bare`
		self.assertEqual(
			'<relativedir>/<asset>-<step>-<variant>-<version>.<ext>',
			tp.get(
				key='asset_pubfile_relative',
				template=2023.0,
				dir='<relativedir>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)

	def test_asset_pubfile_full(self):
		# NOTE: Effectively inherits all the tests from `test_asset_pubfile_bare` and `test_asset_pubdir`
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/<version>/<asset>-<step>-<variant>-<version>.<ext>',
			tp.get(
				key='asset_pubfile_full',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/pub/<version>/<asset>-<step>-<variant>-<version>-<extra>.<ext>',
			tp.get(
				key='asset_pubfile_full',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				version='<version>',
				extra='<extra>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workdir(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/dev',
			tp.get(
				key='asset_workdir',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'C:/whateverDir/asset/char/theCharacter/model/default/dev',
			tp.get(
				key='asset_workdir',
				template=2023.0,
				projectdir='C:/whateverDir',
				type='char',
				asset='theCharacter',
				step='model',
				variant='default',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workdir_snapshots(self):
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/dev/_snapshots',
			tp.get(
				key='asset_workdir_snapshots',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workfile_bare(self):
		self.assertEqual(
			'<asset>-<step>-<variant>.<ext>',
			tp.get(
				key='asset_workfile_bare',
				template=2023.0,
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)
		self.assertEqual(
			'theCharacter-model-default.ma',
			tp.get(
				key='asset_workfile_bare',
				template=2023.0,
				asset='theCharacter',
				step='model',
				variant='default',
				ext='ma',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workfile_relative(self):
		# NOTE: Effectively inherits tests from `test_asset_workfile_bare`
		self.assertEqual(
			'<relativedir>/<asset>-<step>-<variant>.<ext>',
			tp.get(
				key='asset_workfile_relative',
				template=2023.0,
				dir='<relativedir>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)

	def test_asset_workfile_full(self):
		# NOTE: Effectively inherits tests from `test_asset_workfile_bare` and `test_asset_workdir`
		self.assertEqual(
			'<projectdir>/asset/<type>/<asset>/<step>/<variant>/dev/<asset>-<step>-<variant>.<ext>',
			tp.get(
				key='asset_workfile_full',
				template=2023.0,
				projectdir='<projectdir>',
				type='<type>',
				asset='<asset>',
				step='<step>',
				variant='<variant>',
				ext='<ext>',
				path_only=True
			).str # type: ignore
		)


if __name__=='__main__':
	unittest.main()