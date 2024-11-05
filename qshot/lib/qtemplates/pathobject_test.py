import unittest
from qshot.lib.qtemplates.pathobject import PathTemplate
from qshot.lib.qdebug import text_diff
import qshot.lib.qdebug.helpers as qdbh


class PathTemplateTest(unittest.TestCase):
	#
	"""
	def test_outputfile_full(self):
		tpl1 = PathTemplate(projectdir='N:/sabeltann2/feature')#**args)
		pth1 = tpl1.outputfile_full(
			shot='q059.0_s001.0',
			step='render',
			frame=1001,
			layer='BG'
		)
		assert pth1.exists()
		assert pth1 == 'N:/sabeltann2/feature/render/q059.0_s001.0/BG/q059.0_s001.0-render-BG.1001.png'

		#  ----------------------------------------------

		tpl2 = PathTemplate(
			rootdir = 'N:/sabeltann2/feature',
			shot = 'q015.0_s001.0'
			)
		pth2 = tpl2.outputfile_full(
			step = 'animcache',
			layer = 'main',N:/sabeltann2/feature/cache/animcache/q015.0/q015.0_s001.0/main/latest/q015.0_s001.0-animcache-main-latest.1001.png
			version = 'latest',
			frame = 1001,
			ext = 'png'
		)
		assert pth2.exists()
		assert pth2 == 'N:/sabeltann2/feature/cache/animcache/q015.0/q015.0_s001.0/main/latest/q015.0_s001.0-animcache-main-latest.1001.png'
	"""
	def test_cache(self):
		PathTemplate()._test_cache()

	def test_output(self):
		tpl = PathTemplate(
		    projectdir='N:/sabeltann2/feature',
		    shot='q059.0_s001.0',
		    frame=1001,
		    layer='BG'
		)#
		VERSIONDIR = 'N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/main/v007/'
		assert not text_diff(
		    tpl.output(step='render',  proxy=True, version=7),
			VERSIONDIR + 'q059.0_s001.0-render-main-v007.01001.jpg'
		), AssertionError(qdbh._LAST_TEXT_DIFF)

		self.assertTrue(tpl.output(step='animcache', proxy=True).endswith('png'))
		self.assertTrue(tpl.output(step='render', proxy=True).endswith('jpg'))
		self.assertTrue(tpl.output(step='render', proxy=True).endswith('jpg'))

		assert not text_diff(
			tpl.output(step='render', aov='AMB', ext='exr'),
			VERSIONDIR + 'q059.0_s001.0-render-BG-v001-AMB.01001.exr'
		), AssertionError(qdbh._LAST_TEXT_DIFF)

		assert not text_diff(
			tpl.output(step='render', folder=True),
			'N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/BG/v001'
		), AssertionError(qdbh._LAST_TEXT_DIFF)

		assert not text_diff(
			tpl.output(step='render', layer='foo', version=3, folder=True),
			'N:/sabeltann2/feature/output/render/q059.0/q059.0_s001.0/foo/v003'
		), AssertionError(qdbh._LAST_TEXT_DIFF)

		assert not text_diff(
			tpl.output(step='render', filename=True),
			'q059.0_s001.0-render-BG-v001.01001.%s'
		), AssertionError(qdbh._LAST_TEXT_DIFF)

		assert not text_diff(
			tpl.output(step='render', aov='AMB', ext='dpx', filename=True),
			'q059.0_s001.0-render-BG-v001-AMB.01001.dpx'
		), AssertionError(qdbh._LAST_TEXT_DIFF)


if __name__=='__main__':
	#unittest.main()
	# .................................................................................

	#class PathTemplate(PathTemplate):
	#	def _cachedir(self, *args, **kwargs):
	#		pth = self.cache_versiondir(*args, **kwargs)
	#		return pth
    #
	#	def _cachefile(self, *args, **kwargs):
	#		return self.cache_versiondir(*args, **kwargs) / self.cachefile_bare(*args, **kwargs)

	tpl = PathTemplate(
		'N:/sabeltann2/feature',
		shot='q015.0_s001.0',
		layer='main',
		version='latest'
	)
	#pth = tpl.cachedir(step='animcache')
	#print(pth.exists(), pth)

	args = {
		'shot': 'q015.0_s001.0',
		'step': 'animcache',
		'layer': 'main',
		'version': 'latest',
	    'ext': 'usd'
	}
	cachedir = tpl.get('cachefile_full', **args)
	print(cachedir.exists(), cachedir)

	unittest.main()

##tpl = PathTemplate(
##	'N:/sabeltann2/feature',
##	shot='q015.0_s001.0',
##	layer='main',
##	version='latest'
##)
##cache = tpl.cache(step='animcache', ext='usda', extra='preview')
##
##
##cachedir = tpl.cachedir(step='animcache')
##cachedir.exists()
##cachedir.dirs()
##cachedir.files()
##cachedir.files()[0].modified().datetime
####cachedir.def _
##print(cache.exists(), cache)
##print(cache.exists(), cache)
##cachedir


"""
>>> tpl = PathTemplate(
... 	'N:/sabeltann2/feature',
... 	shot='q015.0_s001.0',
... 	layer='main',
... 	version='latest'
... )

>>> tpl.cache(step='animcache', ext='usda', extra='preview')
Qpath('N:/sabeltann2/feature/cache/animcache/q015.0/q015.0_s001.0/main/latest/q015.0_s001.0-animcache-main-latest-preview.usda')

>>> cachedir = tpl.cachedir(step='animcache')
>>> cachedir
Qpath('N:/sabeltann2/feature/cache/animcache/q015.0/q015.0_s001.0/main/latest')

>>> cachedir.exists()
True

>>> [x.name for x in cachedir.dirs()]
['blackLadyGunDeckInt',
 'blackLadyRavnQuarterInt',
 'cageMonkey',
 'monkeyScout',
 'ravn',
 '_CAMERAS',
 '_HELPER_OBJECT']

[x.name for x in cachedir.files()]
['camera.abc',
 'q015.0_s001.0-animcache-main-latest-preview.usda',
 'q015.0_s001.0-animcache-main-latest.qcache',
 'q015.0_s001.0-animcache-main-latest.usd',
 'q015.0_s001.0-animcache-main-latest.usda']


>>> cachedir.files()[0].modified().datetime
datetime.datetime(2024, 4, 17, 9, 40, 43, 2)
"""
