from __future__ import absolute_import
import unittest


import bootstrap
bootstrap.syspath_hacks()

from qtemplates import config
import qtemplates.template as tp
import qtemplates.exceptions as exc


if 'unittest.util' in __import__('sys').modules:
	# Show full diff in self.assertEqual.
	__import__('sys').modules['unittest.util']._MAX_LENGTH = 999999999


class TestTemplate(unittest.TestCase):
	template = config.Templates.template_2023_0

	def test_sequencedir(self):
		key = 'sequencedir'

		self.assertEqual(
			'<projectdir>/footage/<seq>',
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>'
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/footage/q001.0',
			tp.get(
				key=key,
				template=self.template,
				projectdir='//storage.qvisten.no/film/whatever/feature',
				seq='q001.0'
			).str # type: ignore
		)

	def test_sequence_workdir(self):
		key = 'sequence_workdir'

		self.assertEqual(
			'<projectdir>/footage/<seq>/<step>',
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>',
				step='<step>'
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/footage/q001.0/anim',
			tp.get(
				key=key,
				template=self.template,
				projectdir='//storage.qvisten.no/film/whatever/feature',
				seq='q001.0',
				step='anim'
			).str # type: ignore
		)
		with self.assertRaises(exc.MissingTemplateValue):
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>'
				# Missing `step`
			)

	def test_shotdir(self):
		key = 'shotdir'

		self.assertEqual(
			'<projectdir>/footage/<seq>/anim/<shot>',
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>',
				shot='<shot>',
				step='anim'
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/footage/q001.0/FOO/q001.0_s001.0',
			tp.get(
				key=key,
				template=self.template,
				projectdir='//storage.qvisten.no/film/whatever/feature',
				seq='q001.0',
				shot='q001.0_s001.0',
				step='FOO'
			).str # type: ignore
		)
		with self.assertRaises(exc.MissingTemplateValue):
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>'
				# Missing `shot`
			)
		with self.assertRaises(exc.MissingTemplateValue):
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>',
				shot='q001.0_s001.0'
				# Missing `step`
			)
	# shot_workdir is identical to shotdir now, so this test is rendundant
	"""
	def test_shot_workdir(self):
		key = 'shot_workdir'

		self.assertEqual(
			'<projectdir>/footage/<seq>/shots/<shot>/<step>',
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>',
				step='<step>',
				shot='<shot>'
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/footage/q001.0/shots/q001.0_s001.0/anim',
			tp.get(
				key=key,
				template=self.template,
				projectdir='//storage.qvisten.no/film/whatever/feature',
				seq='q001.0',
				step='anim',
				shot='q001.0_s001.0'
			).str # type: ignore
		)

		with self.assertRaises(exc.MissingTemplateValue):
			tp.get(
				key=key,
				template=self.template,
				projectdir='<projectdir>',
				seq='<seq>',
				shot='<shot>'
				# Missing `step`
			)
	"""

	def test_productdir(self):
		key = 'productdir'

		self.assertEqual(
			'<rootdir>/<type>/<step>/<seq>/<shot>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				type='<type>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/cache/anim/q001.0/q001.0_s001.0',
			tp.get(
				key=key,
				template=self.template,
				rootdir='//storage.qvisten.no/film/whatever/feature',
				type='cache',
				step='anim',
				seq='q001.0',
				shot='q001.0_s001.0'
			).str # type: ignore
		)

	def test_outputdir(self):
		key = 'outputdir'

		# `productdir` med `type` override
		self.assertEqual(
			'<rootdir>/output/<step>/<seq>/<shot>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
			).str # type: ignore
		)

	def test_cachedir(self):
		key = 'cachedir'

		# `productdir` med `type` override
		self.assertEqual(
			'<rootdir>/cache/<step>/<seq>/<shot>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
			).str # type: ignore
		)

	def test_versiondir(self):
		key = 'versiondir'

		self.assertEqual(
			'<rootdir>/<type>/<step>/<seq>/<shot>/<layer>/<version>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				type='<type>',
				step='<step>',
				seq='<seq>',
				shot='<shot>',
				layer='<layer>',
				version='<version>' # confirms str passthrough
			).str # type: ignore
		)
		self.assertEqual(
			'<rootdir>/<type>/<step>/<seq>/<shot>/main/v001',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				type='<type>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
				# Using default `layer` and `version`
			).str # type: ignore
		)
		self.assertEqual(
			'//storage.qvisten.no/film/whatever/feature/cache/anim/q001.0/q001.0_s001.0/thelayer/v123',
			tp.get(
				key=key,
				template=self.template,
				rootdir='//storage.qvisten.no/film/whatever/feature',
				type='cache',
				step='anim',
				seq='q001.0',
				shot='q001.0_s001.0',
				layer='thelayer',
				version=123
			).str # type: ignore
		)

	def test_output_versiondir(self):
		key = 'output_versiondir'

		self.assertEqual(
			'<rootdir>/output/<step>/<seq>/<shot>/<layer>/<version>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>',
				layer='<layer>',
				version='<version>' # confirms str passthrough
			).str # type: ignore
		)
		self.assertEqual(
			'<rootdir>/output/<step>/<seq>/<shot>/main/v001',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
				# Using default `layer` and `version`
			).str # type: ignore
		)

	def test_cache_versiondir(self):
		key = 'cache_versiondir'

		self.assertEqual(
			'<rootdir>/cache/<step>/<seq>/<shot>/<layer>/<version>',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>',
				layer='<layer>',
				version='<version>' # confirms str passthrough
			).str # type: ignore
		)
		self.assertEqual(
			'<rootdir>/cache/<step>/<seq>/<shot>/main/v001',
			tp.get(
				key=key,
				template=self.template,
				rootdir='<rootdir>',
				step='<step>',
				seq='<seq>',
				shot='<shot>'
				# Using default `layer` and `version`
			).str # type: ignore
		)

	def test_outputfile_bare(self):
		key = 'outputfile_bare'

		self.assertEqual(
			'<shot>-<step>-<layer>-<version>-<extra>-<aov>-<eye>.<frame>.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				layer='<layer>',
				version='<version>', # confirms str passthrough
				extra='<extra>',
				aov='<aov>',
				eye='<eye>',
				frame='<frame>',
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'<shot>-<step>-<layer>-<version>.<frame>.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				layer='<layer>',
				version='<version>',
				# Omits extra/aov/eye
				frame='<frame>',
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'<shot>-<step>-<layer>-<version>-<aov>.<frame>.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				layer='<layer>',
				version='<version>',
				aov='<aov>',
				# Omits extra/eye
				frame='<frame>',
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'theshot-thestep-main-v001.00001.exr',
			tp.get(
				key=key,
				template=self.template,
				shot='theshot',
				step='thestep',
				# Omits extra/eye/aov
				# Using default layer/version
				frame=1, # confirms padding
				ext='exr'
			).str # type: ignore
		)
		self.assertEqual(
			'theshot-thestep-main-v057-moar_info-beauty.00101.exr',
			tp.get(
				key=key,
				template=self.template,
				shot='theshot',
				step='thestep',
				layer='main',
				version=57,
				aov='beauty',
				extra='moar_info',
				# Omits eye
				framenum=101, # confirms framenum compat
				ext='.exr' # confirms removal of extra dots
			).str # type: ignore
		)

	def test_cachefile_bare(self):
		key = 'cachefile_bare'

		self.assertEqual(
			'<shot>-<step>-<layer>-<version>-<extra>.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				layer='<layer>',
				version='<version>', # confirms str passthrough
				extra='<extra>',
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'<shot>-<step>-<layer>-<version>.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				layer='<layer>',
				version='<version>',
				# Omitting optional `extra`
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'<shot>-<step>-main-v001.<ext>',
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>',
				# Using default `layer` and `version`
				ext='<ext>'
			).str # type: ignore
		)
		self.assertEqual(
			'q001.0_s001.0-anim-main-v005.usd',
			tp.get(
				key=key,
				template=self.template,
				shot='q001.0_s001.0',
				step='anim',
				version=5,
				ext='.usd' # confirms removal of extra dots in extension
			).str # type: ignore
		)
		with self.assertRaises(exc.MissingTemplateValue):
			tp.get(
				key=key,
				template=self.template,
				shot='<shot>',
				step='<step>'
				# Missing `ext`
			)

	def test_outputfile_full(self):
		keys = ['outputfile_full', 'outputfile'] # aliases

		for key in keys:
			self.assertEqual(
				'<rootdir>/output/<step>/<seq>/<shot>/<layer>/<version>/<shot>-<step>-<layer>-<version>-<extra>-<aov>-<eye>.<frame>.<ext>',
				tp.get(
					key=key,
					template=self.template,
					rootdir='<rootdir>',
					seq='<seq>',
					shot='<shot>',
					step='<step>',
					layer='<layer>',
					version='<version>', # confirms str passthrough
					extra='<extra>',
					aov='<aov>',
					eye='<eye>',
					frame='<frame>',
					ext='<ext>'
				).str # type: ignore
			)
			self.assertEqual(
				'//storage.qvisten.no/film/whatever/feature/output/anim/q001.0/q001.0_s001.0/main/v002/q001.0_s001.0-anim-main-v002.01234.jpg',
				tp.get(
					key=key,
					template=self.template,
					rootdir='//storage.qvisten.no/film/whatever/feature',
					seq='q001.0',
					shot='q001.0_s001.0',
					step='anim',
					layer='main',
					version=2,
					frame=1234,
					ext='jpg'
				).str # type: ignore
			)

	def test_cachefile_full(self):
		keys = ['cachefile_full', 'cachefile'] # aliases

		for key in keys:
			self.assertEqual(
				'<rootdir>/cache/<step>/<seq>/<shot>/<layer>/<version>/<shot>-<step>-<layer>-<version>-<extra>.<ext>',
				tp.get(
					key=key,
					template=self.template,
					rootdir='<rootdir>',
					seq='<seq>',
					shot='<shot>',
					step='<step>',
					layer='<layer>',
					version='<version>', # confirms str passthrough
					extra='<extra>',
					ext='<ext>'
				).str # type: ignore
			)
			self.assertEqual(
				'//storage.qvisten.no/film/whatever/feature/cache/anim/q001.0/q001.0_s001.0/main/v002/q001.0_s001.0-anim-main-v002.usd',
				tp.get(
					key=key,
					template=self.template,
					rootdir='//storage.qvisten.no/film/whatever/feature',
					seq='q001.0',
					shot='q001.0_s001.0',
					step='anim',
					layer='main',
					version=2,
					ext='usd'
				).str # type: ignore
			)



	# TODO: Write the remaining tests



if __name__=='__main__':
	unittest.main()