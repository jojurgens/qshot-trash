import os, sys
import unittest

import bootstrap  # type: ignore
bootstrap.syspath_hacks()

from qtemplates.resolve.project import split_projectdir, resolve_project as _resolve_project  # type: ignore
import qtemplates.resolve.version as vrs  # type: ignore
from qtemplates.exceptions import ResolvePathError  # type: ignore

if sys.version_info.major==3:
	basestring = str # oh yes
	unicode = str # indeed

os.environ['MYSQL_UNITTEST'] = '1'

class TestResolveProject(unittest.TestCase):
	def test_resolve_project(self):
		assert _resolve_project('/storage01.qvisten.no/feature/2021_heltsuper/feature/output'
								'/cache_anim/q901.0/shots/q901.0_s004.0/main/v001/cache') \
			   .code == 'heltsuper'
		assert _resolve_project('/storage01/feature/2021_heltsuper/feature/output'
								'/cache_anim/q901.0/shots/q901.0_s002.0/main/v001/preview') \
			   .code == 'heltsuper'
		assert _resolve_project('N:/heltsuper/feature/asset')                   .code == 'heltsuper'
		assert _resolve_project(r'\\storage01.qvisten.no\feature\2021_heltsuper\feature') .code == 'heltsuper'
		assert _resolve_project(r'\\storage01\feature/2021_heltsuper\feature')            .code == 'heltsuper'
		assert _resolve_project(r'N:\2020_knutsen2\asset')                      .code == 'knutsen2'
		assert _resolve_project(r'Q:\hunderfossen\2021_dragonride')             .code == 'dragonride'
		assert _resolve_project(r'K:\aukrust\2020_accellerator')                .code == 'accellerator'
		assert _resolve_project('P:/wiseguy/2020_partnertrailer')               .code == '2020_partnertrailer'
		assert _resolve_project('K:/aukrust/2021_tidende')                      .code == '2021_tidende'

		assert _resolve_project('//STORAGE01/feature/2020_kutoppen2')           .code == 'kutoppen2'
		assert _resolve_project('//STORAGE01.QVISTEN.no/feature/2020_kutoppen2').code == 'kutoppen2'

		multipaths = _resolve_project(['K:/aukrust/2021_tidende',
									   '//STORAGE01.QVISTEN.no/feature/2020_kutoppen2'])
		assert [pr.code for pr in multipaths] == ['2021_tidende', 'kutoppen2']

		prj_api = _resolve_project('N:/heltsuper/feature/', entity=True)
		prj_sqa = _resolve_project('N:/heltsuper/feature/', sqlalchemy=True)

		assert str(prj_api).startswith('<ProjectEntity')
		assert str(prj_sqa).startswith('Project(')

		# hm, passing ONLY projectdir as unc WITH domain,  and getting
		# correct unc root back WITHOUT domain cause thats whats set on project...
		# Need SqLite unittests for this
		assert split_projectdir(
			r'\\stOrage01.qviSten.NO/feature/kutoppen3\\feature///\\\/'
		) == ('//storage01/feature/kutoppen3/feature', '')

	def test_split_projectdir(self):
		split_projectdir(
			r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001'"
			r"r'\preview\q007.0_s003.0_cache_anim_v001.03021.png"
		) == (
			'N:/kardemommeby/feature',
			'output/cache_anim/q007.0/shots/q007.0_s003.0/v001/preview/q007.0_s003.0_cache_anim_v001.03021.png',
		)

		assert split_projectdir(r'\\storage01\feature/2021_heltsuper\feature/foo') \
			   == ('//storage01.qvisten.no/feature/2021_heltsuper/feature', 'foo')
		assert split_projectdir(r'\\storage01.qvisten.no\feature/2021_heltsuper\feature/fOo') \
			   == ('//storage01.qvisten.no/feature/2021_heltsuper/feature', 'fOo')

		assert split_projectdir(r'N:\2020_knutsen2\\Assets/fooBar') \
			   == ('N:/2020_knutsen2', 'Assets/fooBar')
		assert split_projectdir(r'Q:\hunderfossen\2021_dragonride/foo') \
			   == ('Q:/hunderfossen/2021_dragonride', 'foo')
		assert split_projectdir(r'K:\aukrust\2020_accellerator/output/foo') \
			   == ('K:/aukrust/2020_accellerator', 'output/foo')
		assert split_projectdir('P:/creative_outpost/2020_for_our_air') \
			   == ('P:/creative_outpost/2020_for_our_air', '')
		assert split_projectdir('P:/wiseguy/2020_partnertrailer/asset') \
			   == ('P:/wiseguy/2020_partnertrailer', 'asset')
		assert split_projectdir(r'k:\aukrust\2021_TIDENDE/asset') \
			   == ('K:/aukrust/2021_tidende', 'asset')
		assert split_projectdir(r'K:\aukrust\2021_tidende/') \
			   == ('K:/aukrust/2021_tidende', '')
		assert split_projectdir(r'\\stOrage01.qviSten.NO/feature/kutoppen3\\feature///\\\/') \
			   == ('//storage01/feature/kutoppen3/feature', '')

		# and NOW the tricky part
		assert split_projectdir(r'k:\aukrUst\/2021_TIDENDE/asset/caseSensitivitySucks.ma') \
			   == ('K:/aukrust/2021_tidende', 'asset/caseSensitivitySucks.ma')
		assert split_projectdir(r'\\storage01.qvisten.no/feature/kutoppen3\\feature\output\layout'
								r'\q001.5\shots\q001.5_s001.0\Bolle-v001\preview') \
			   == ('//storage01/feature/kutoppen3/feature',
				   'output/layout/q001.5/shots/q001.5_s001.0/Bolle-v001/preview')


class TestResolveVersion(unittest.TestCase):

	def _do_test(self, path, **expect):
		data = vrs.get_versiondata(path)
		for k, v in expect.items():
			if k=='projectname':
				assert data['project'].code == v
			else:
				if data[k] != v:
					raise AssertionError(r"%s: Expected '%s, got '%s' (%s)"
										 % (k, v, data[k], path))

	def test_versiondata(self):


		self._do_test(
			r'\\storage01\feature\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			projectname='kutoppen3', step='preview', seq='q002.0', shot='q002.0_s002.0',
			layer='main', version_number='v003')

		self._do_test(
			r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='main', version_number='v001')

		self._do_test(
			r'\\storage01\feature\kutoppen3\\feature\output'
			r'\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview',
			step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='bolle', version_number='v001')

		self._do_test(
			r'\\storage01\feature\kutoppen3\\feature\output'
			r'\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview',
			step='layout', seq='q001.5', shot='q001.5_s001.0',
			layer='balle', version_number='v123')

		try:
			vrs.get_versiondata(
				r'\\storage01.qvisten.no/feature/kutoppen3\\feature\output'
				r'\layout\q001.5\shots\q001.5_s001.0')
		except ResolvePathError as err:
			assert str(err).startswith('Incomplete version path')

		try:
			vrs.get_versiondata(
				r'\\storage01.qvisten.no/feature/kutoppen3\\feature\output'
				'\layout\q001.5\shots\q001.5_s001.0')
		except ResolvePathError as err:
			assert str(err).startswith('Incomplete version path')

		self._do_test(
			r'\\storage01.qvisten.no/feature/kutoppen3\\\feature\output'
			r'\preview\q901\shots\q901_s003\bikkjeburger-v123',
			projectname='kutoppen3', step='preview', seq='q901', shot='q901_s003',
			layer='bikkjeburger', version_number='v123')

		self._do_test(
			r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
			layer='bg', version_number='v003')
		self._do_test(
			r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
			layer='crackedHammer', version_number='v003')
		self._do_test(
			r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
			layer='main', version_number='v666')

		self._do_test(
			r'N:\heltsuper\feature\output\anim\q005.3\shots\q005.3_s001.0\v001'
			r'\preview\q005.3_s001.0_anim_v001.01003.jpg',
			step='anim', shot='q005.3_s001.0', version_number='v001')

		# inconsistent cache_anim paths on HeltSuper!
		self._do_test(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')
		self._do_test(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')

		self._do_test(
			r'N:\kardemommeby\feature\output\cache_anim\q007.0\shots'
			r'\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png',
			step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
			tail='preview/q007.0_s003.0_cache_anim_v001.03021.png')

		self._do_test(
			r'\\storage01\feature\kutoppen3\feature\output\cache_anim\q027.0'
			r'\shots\q027.0_s002.0\main\v001\preview',
			step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
			tail='preview')

		multipaths = vrs.get_versiondata(
			[r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			 r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001"])
		assert [x['shot'] for x in multipaths] == ['q005.3_s002.0', 'q007.0_s003.0']

	def test_resolve_version(self):
		# ToDo: Some proper unit tests with SqLite. These tests use the actual
		# database as of August 2022, and will eventually start failing when we
		# archive projects to different servers

		vrs_api = vrs.resolve_version(r'\\storage01\feature\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003')

		vrs_sqa = vrs.resolve_version(r'\\storage01\feature\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
									  sqlalchemy=True)
		assert str(vrs_api).startswith('<VersionEntity')
		assert str(vrs_sqa).startswith('Version(')

		vrs.resolve_version(r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
							projectname='kutoppen3', step='layout', seq='q001.5',
							shot='q001.5_s001.0', layer='main', version_number='v001')

		assert vrs.resolve_version(r'\\storage01\feature\kutoppen3\\feature\output\layout'
								   r'\q001.5\shots\q001.5_s001.0\bolle-v001\preview') is None
		assert vrs.resolve_version(r'\\storage01\feature\kutoppen3\\feature\output\layout'
								   r'\q001.5\shots\q001.5_s001.0\balle/v123\preview') is None


		vrs.resolve_version(r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
							layer='bg', version_number='v003')
		vrs.resolve_version(r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
							layer='crackedHammer', version_number='v003')
		vrs.resolve_version(r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
							layer='main', version_number='v666')

		vrs.resolve_version(r"N:\heltsuper\feature\output\anim\q005.3\shots"
							r"\q005.3_s001.0\v001\preview\q005.3_s001.0_anim_v001.01003.jpg",
							step='anim', shot='q005.3_s001.0', version_number='v001')

		# inconsistent cache_anim paths on HeltSuper!
		vrs.resolve_version(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')
		vrs.resolve_version(
			r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
			step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')

		vrs.resolve_version(
			r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png",
			step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
			tail='preview/q007.0_s003.0_cache_anim_v001.03021.png')

		vrs.resolve_version(
			r'\\storage01\feature\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
			step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
			tail='preview')

		multipaths = vrs.resolve_version(
			[r"N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001",
			 r'N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview'
			 ])
		print([x.code for x in multipaths] )
		assert [x.code for x in multipaths] == ['q005.3_s002.0_cache_anim_v001',
												'q007.0_s003.0_cache_anim_v001']

	'''
	FIXME: Unable to fix these `heltsuper` path tests. Rewrite with another project, or whatever

	def test_ugly_assetsim_hack(self):
		#/storage01.qvisten.no/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s002.0/v001/cache
		v = vrs.resolve_version('//qfile01.qvisten.no/temp-storage/heltsuper/output/'
							'assetsim/q901.0/shots/q901.0_s003.0/main/v001/cache/assetsim.usda')

		v = vrs.resolve_version('/qfile01.qvisten.no/temp-storage/heltsuper/output/'
							'assetsim/q901.0/shots/q901.0_s004.0/main/v001/cache')
		assert v.code == 'q901.0_s004.0_cache_anim_v001'

		v = vrs.resolve_version('/storage01.qvisten.no/rendertemp/heltsuper/output/'
							'groomdata/q901.0/shots/q901.0_s002.0/v001/cache')
		assert v.code == 'q901.0_s002.0_cache_anim_v001'

		v = vrs.resolve_version('storage01/rendertemp/heltsuper/output/groomdata'
							'/q901.0/shots/q901.0_s004.0/v001/cache')
		assert v.code == 'q901.0_s004.0_cache_anim_v001'

		v = vrs.resolve_version('//storage.qvisten.no/heltsuper/feature/output/'
							'cache_anim/q901.0/shots/q901.0_s002.0/main/v001/cache')
		assert v.code == 'q901.0_s002.0_cache_anim_v001'
	'''

if __name__=='__main__':
	unittest.main()