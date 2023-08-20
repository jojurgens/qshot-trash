from __future__ import absolute_import
import unittest

import bootstrap
bootstrap.syspath_hacks()

from qtemplates.resolve import resolve_version, get_versiondata
from qtemplates.exceptions import ResolvePathError
##import qtemplates.util as util
##from qtemplates.exceptions import ResolveShotError, ResolveAssetError, ResolvePathError
##from qtemplates.resolve.shot import FootageResolveResult, ProductResolveResult, ResolveType, resolve_footage, resolve_product


if 'unittest.util' in __import__('sys').modules:
	# Show full diff in self.assertEqual.
	__import__('sys').modules['unittest.util']._MAX_LENGTH = 999999999


class TestResolveVersion(unittest.TestCase):
	def _do_test(self, path, **expect):
		data = get_versiondata(path)
		for k, v in expect.items():
			if k=='projectname':
				assert data['project'].code == v
			else:
				if data[k] != v:
					raise AssertionError(
						r"%s: Expected '%s, got '%s' (%s)" % (k, v, data[k], path)
					)

	def test_resolve_version(self):
		# ToDo: Some proper unit tests with SqLite. These tests use the actual
		# database as of August 2022, and will eventually start failing when we
		# archive projects to different servers

		vrs_api = resolve_version(
			r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003'
		)

		vrs_sqa = resolve_version(
			r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			sqlalchemy=True
		)
		assert str(vrs_api).startswith('<VersionEntity')
		assert str(vrs_sqa).startswith('Version(')

		resolve_version(
			r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='main', version_number='v001'
		)

		assert resolve_version(
			r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview'
			) is None

		assert resolve_version(
			r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview'
			) is None

		resolve_version(
			r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
			layer='bg', version_number='v003'
		)
		resolve_version(
			r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
			layer='crackedHammer', version_number='v003'
		)
		resolve_version(
			r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
			layer='main', version_number='v666'
		)

		resolve_version(
			r"N:\heltsuper\feature\output\anim\q005.3\shots\q005.3_s001.0\v001\preview\q005.3_s001.0_anim_v001.01003.jpg",
			step='anim', shot='q005.3_s001.0', version_number='v001'
		)

		# inconsistent cache_anim paths on HeltSuper!
		resolve_version(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001'
		 )
		resolve_version(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001'
		)

		resolve_version(
			r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png",
			step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
			tail='preview/q007.0_s003.0_cache_anim_v001.03021.png'
		)
		resolve_version(
			r'\\storage\film\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
			step='cache_anim', shot='q027.0_s002.0',
			layer='main', version_number='v001', tail='preview'
		)

		multipaths = resolve_version([
			r"N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001",
			r'N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview'
		])
		print([x.code for x in multipaths] )
		assert [x.code for x in multipaths] == [
			'q005.3_s002.0_cache_anim_v001',
			'q007.0_s003.0_cache_anim_v001'
		]

	def test_versiondata(self):
		self._do_test(
			r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			projectname='kutoppen3', step='preview', seq='q002.0', shot='q002.0_s002.0',
			layer='main', version_number='v003'
		)

		self._do_test(
			r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='main', version_number='v001'
		)

		self._do_test(
			r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview',
			step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='bolle', version_number='v001'
		)

		self._do_test(
			r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview',
			step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='balle', version_number='v123'
		)

		try:
			get_versiondata(r'\\storage.qvisten.no/film/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
		except ResolvePathError as err:
			assert str(err).startswith('Incomplete version path')

		try:
			get_versiondata(r'\\storage.qvisten.no/film/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
		except ResolvePathError as err:
			assert str(err).startswith('Incomplete version path')

		self._do_test(
			r'\\storage.qvisten.no/film/kutoppen3\\\feature\output\preview\q901\shots\q901_s003\bikkjeburger-v123',
			projectname='kutoppen3', step='preview', seq='q901', shot='q901_s003',
			layer='bikkjeburger', version_number='v123'
		)

		self._do_test(
			r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
				 layer='bg', version_number='v003'
		)

		self._do_test(
			r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
			layer='crackedHammer', version_number='v003'
		)

		self._do_test(
			r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
				 layer='main', version_number='v666'
		)

		self._do_test(
			r"N:\heltsuper\feature\output\anim\q005.3\shots\q005.3_s001.0\v001\preview\q005.3_s001.0_anim_v001.01003.jpg",
				 step='anim', shot='q005.3_s001.0', version_number='v001'
		)

		# inconsistent cache_anim paths on HeltSuper!
		self._do_test(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
				 step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001'
		)

		self._do_test(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
				 step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001'
		)

		self._do_test(
			r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png",
				 step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
				 tail='preview/q007.0_s003.0_cache_anim_v001.03021.png'
		)

		self._do_test(
			r'\\storage\film\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
				 step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
				 tail='preview'
		)

		multipaths = get_versiondata([
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			 r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001"
		])
		assert [x['shot'] for x in multipaths] == ['q005.3_s002.0', 'q007.0_s003.0']

if __name__=='__main__':
	unittest.main()