from __future__ import print_function
from qshot.filesys.projectpaths.shotpath import *
STEPS = ('block', 'cache_anim', 'assetsim', 'render', 'comp')

def _shotpath_caller(steps, func, func_tpl, args, relative=False, unc=False):
	FOO = []
	for step in steps:
		FOO.append({
		    'step': step,
		    'shotpath_no_args': str(func(step)),
		    'shotpath_w_args': str(func(step, **args))})
		if callable(func_tpl):
			FOO[-1]['tpl'] = func_tpl(step)
	return FOO

PROJECT_ROOT = 'N:/2019_sabeltann'
def test_seqpath():
	seqpath = SeqPath('sabeltann', 'q005.0')
	assert seqpath               == PROJECT_ROOT + '/footage/q005.0'
	assert seqpath.animdir()     == PROJECT_ROOT + '/footage/q005.0/anim'
	assert seqpath.anim()        == PROJECT_ROOT + '/footage/q005.0/anim/q005.0_anim.ma'
	# for f in seqpath.animfiles(): f.write('')
	# Jurgens, you lazy bastard- these files need to exist on disk or test fails!
	assert seqpath.animfiles()   == [MayaScene(PROJECT_ROOT + '/footage/q005.0/anim/q005.0_s001_s021_anim.ma'),
	                                 MayaScene(PROJECT_ROOT + '/footage/q005.0/anim/q005.0_s022_s028_anim.ma'),
	                                 MayaScene(PROJECT_ROOT + '/footage/q005.0/anim/q005.0_s029_s041_anim.ma'),
	                                 MayaScene(PROJECT_ROOT + '/footage/q005.0/anim/q005.0_s032_and_s038_anim.ma')]


	assert seqpath.lightdir()    == PROJECT_ROOT + '/footage/q005.0/light'
	assert seqpath.light()       == PROJECT_ROOT + '/footage/q005.0/light/q005.0_light.ma'
	assert seqpath.lightfiles()  ==[MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_PROD_s003_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_production_s001_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_production_s029_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s005.0_fix_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s005_6.5_7.5_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s016_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s017_s019_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s017_s019_production_testLightSamples_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s022.0_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s025.5_production_light.ma'),
	                                MayaScene(PROJECT_ROOT + '/footage/q005.0/light/q005.0_s041.0_production_light.ma')]

def test_shotpath_outdir():
	seqpath = SeqPath('sabeltann', 'q005.0')
	shotpath = seqpath.shotdir('q005.0_s001.0')
	args = {'layer': 'beauty', 'version': 1}

	EXPECT = [
	    {'step': 'block',
	     'tpl': '{shotdir}/output_{step}',
	     'shotpath_w_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_block',
	     'shotpath_no_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_block'},
	    {'step': 'cache_anim',
	     'tpl': '{output}/{step}/{seq}/shots/{shot}',
	     'shotpath_w_args': PROJECT_ROOT + '/output/cache_anim/q005.0/shots/q005.0_s001.0',
	     'shotpath_no_args': PROJECT_ROOT + '/output/cache_anim/q005.0/shots/q005.0_s001.0'},
	    {'step': 'assetsim', 'tpl': '{output}/{step}/{seq}/shots/{shot}',
	     'shotpath_w_args': PROJECT_ROOT + '/output/assetsim/q005.0/shots/q005.0_s001.0',
	     'shotpath_no_args': PROJECT_ROOT + '/output/assetsim/q005.0/shots/q005.0_s001.0'},
	    {'step': 'render',
	     'tpl': '{output}/{step}/{seq}/shots/{shot}',
	     'shotpath_w_args': PROJECT_ROOT + '/output/render/q005.0/shots/q005.0_s001.0',
	     'shotpath_no_args': PROJECT_ROOT + '/output/render/q005.0/shots/q005.0_s001.0'},
	    {'step': 'comp',
	     'tpl': '{shotdir}/output_{step}',
	     'shotpath_w_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_comp',
	     'shotpath_no_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_comp'}]

	assert EXPECT == _shotpath_caller(STEPS, shotpath.outdir,
	                                  shotpath.outdir_template, args) == EXPECT



def test_shotpath_imgfile():
	seqpath = SeqPath('sabeltann', 'q005.0')
	shotpath = seqpath.shotdir('q005.0_s001.0')
	args = {'layer': 'beauty', 'version': 1}

	EXPECT = [
	    {'shotpath_no_args': 'q005.0_s001.0_block_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'q005.0_s001.0_block_v001.%05d.%s',
	     'step': 'block',
	     'tpl': '{shot}_{step}_{version}.%05d.{ext}'},
	    {'shotpath_no_args': 'q005.0_s001.0_cache_anim_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'q005.0_s001.0_cache_anim_v001.%05d.%s',
	     'step': 'cache_anim',
	     'tpl': '{shot}_{step}_{version}.%05d.{ext}'},
	    {'shotpath_no_args': 'q005.0_s001.0-assetsim-{layer}-v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'q005.0_s001.0-assetsim-beauty-v001.%05d.%s',
	     'step': 'assetsim',
	     'tpl': '{shot}-{step}-{layer}-{version}.%05d.{ext}'},
	    {'shotpath_no_args': 'q005.0_s001.0-{layer}-v{version:03d}-{renderpass}.%05d.%s',
	     'shotpath_w_args': 'q005.0_s001.0-beauty-v001-{renderpass}.%05d.%s',
	     'step': 'render',
	     'tpl': '{shot}-{layer}-{version}-{renderpass}.%05d.{ext}'},
	    {'shotpath_no_args': 'q005.0_s001.0_comp_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'q005.0_s001.0_comp_v001.%05d.%s',
	     'step': 'comp',
	     'tpl': '{shot}_{step}_{version}.%05d.{ext}'}]

	assert EXPECT == _shotpath_caller(STEPS, shotpath.imgfile,
	                                  shotpath.imgfile_template, args)

def test_shotpath_imgpath():
	seqpath = SeqPath('sabeltann', 'q005.0')
	shotpath = seqpath.shotdir('q005.0_s001.0')
	args = {'layer': 'beauty', 'version': 1}

	EXPECT = [
	    {'shotpath_no_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_block/v{version:03d}/q005.0_s001.0_block_v{version:03d}.%05d.%s',
	     'shotpath_w_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_block/v001/q005.0_s001.0_block_v001.%05d.%s',
	     'step': 'block'},
	    {'shotpath_no_args': PROJECT_ROOT + '/output/cache_anim/q005.0/shots/q005.0_s001.0/v{version:03d}/preview/q005.0_s001.0_cache_anim_v{version:03d}.%05d.%s',
	     'shotpath_w_args': PROJECT_ROOT + '/output/cache_anim/q005.0/shots/q005.0_s001.0/v001/preview/q005.0_s001.0_cache_anim_v001.%05d.%s',
	     'step': 'cache_anim'},
	    {'shotpath_no_args': PROJECT_ROOT + '/output/assetsim/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/preview/q005.0_s001.0-assetsim-{layer}-v{version:03d}.%05d.%s',
	     'shotpath_w_args': PROJECT_ROOT + '/output/assetsim/q005.0/shots/q005.0_s001.0/beauty-v001/preview/q005.0_s001.0-assetsim-beauty-v001.%05d.%s',
	     'step': 'assetsim'},
	    {'shotpath_no_args': PROJECT_ROOT + '/output/render/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/q005.0_s001.0-{layer}-v{version:03d}-{renderpass}.%05d.%s',
	     'shotpath_w_args': PROJECT_ROOT + '/output/render/q005.0/shots/q005.0_s001.0/beauty-v001/q005.0_s001.0-beauty-v001-{renderpass}.%05d.%s',
	     'step': 'render'},
	    {'shotpath_no_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_comp/v{version:03d}/q005.0_s001.0_comp_v{version:03d}.%05d.%s',
	     'shotpath_w_args': PROJECT_ROOT + '/footage/q005.0/shots/q005.0_s001.0/output_comp/v001/q005.0_s001.0_comp_v001.%05d.%s',
	     'step': 'comp'}]

	assert EXPECT == _shotpath_caller(STEPS, shotpath.imgpath, None, args)


def test_relative_path():
	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', relative=True)
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}

	EXPECT = [
	    {'shotpath_no_args': 'footage/q005.0/shots/q005.0_s001.0/output_block/v{version:03d}/q005.0_s001.0_block_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'footage/q005.0/shots/q005.0_s001.0/output_block/v001/q005.0_s001.0_block_v001.%08d.jpg',
	     'step': 'block'},
	    {'shotpath_no_args': 'output/cache_anim/q005.0/shots/q005.0_s001.0/v{version:03d}/preview/q005.0_s001.0_cache_anim_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'output/cache_anim/q005.0/shots/q005.0_s001.0/v001/preview/q005.0_s001.0_cache_anim_v001.%08d.jpg',
	     'step': 'cache_anim'},
	    {'shotpath_no_args': 'output/assetsim/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/preview/q005.0_s001.0-assetsim-{layer}-v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'output/assetsim/q005.0/shots/q005.0_s001.0/beauty-v001/preview/q005.0_s001.0-assetsim-beauty-v001.%08d.jpg',
	     'step': 'assetsim'},
	    {'shotpath_no_args': 'output/render/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/q005.0_s001.0-{layer}-v{version:03d}-{renderpass}.%05d.%s',
	     'shotpath_w_args': 'output/render/q005.0/shots/q005.0_s001.0/beauty-v001/q005.0_s001.0-beauty-v001-{renderpass}.%08d.jpg',
	     'step': 'render'},
	    {'shotpath_no_args': 'footage/q005.0/shots/q005.0_s001.0/output_comp/v{version:03d}/q005.0_s001.0_comp_v{version:03d}.%05d.%s',
	     'shotpath_w_args': 'footage/q005.0/shots/q005.0_s001.0/output_comp/v001/q005.0_s001.0_comp_v001.%08d.jpg',
	     'step': 'comp'}]

	assert EXPECT == _shotpath_caller(STEPS, shotpath.imgpath, None, args)

def test_unc_path():
	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', unc=True)
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}

	expect = [
	    {'shotpath_no_args': '//qfile02.qvisten.no/sabeltann/footage/q005.0/shots/q005.0_s001.0/output_block/v{version:03d}/q005.0_s001.0_block_v{version:03d}.%05d.%s',
	     'shotpath_w_args':  '//qfile02.qvisten.no/sabeltann/footage/q005.0/shots/q005.0_s001.0/output_block/v001/q005.0_s001.0_block_v001.%08d.jpg',
	     'step': 'block'},
	    {'shotpath_no_args': '//qfile02.qvisten.no/sabeltann/output/cache_anim/q005.0/shots/q005.0_s001.0/v{version:03d}/preview/q005.0_s001.0_cache_anim_v{version:03d}.%05d.%s',
	     'shotpath_w_args':  '//qfile02.qvisten.no/sabeltann/output/cache_anim/q005.0/shots/q005.0_s001.0/v001/preview/q005.0_s001.0_cache_anim_v001.%08d.jpg',
	     'step': 'cache_anim'},
	    {'shotpath_no_args': '//qfile02.qvisten.no/sabeltann/output/assetsim/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/preview/q005.0_s001.0-assetsim-{layer}-v{version:03d}.%05d.%s',
	     'shotpath_w_args':  '//qfile02.qvisten.no/sabeltann/output/assetsim/q005.0/shots/q005.0_s001.0/beauty-v001/preview/q005.0_s001.0-assetsim-beauty-v001.%08d.jpg',
	     'step': 'assetsim'},
	    {'shotpath_no_args': '//qfile02.qvisten.no/sabeltann/output/render/q005.0/shots/q005.0_s001.0/{layer}-v{version:03d}/q005.0_s001.0-{layer}-v{version:03d}-{renderpass}.%05d.%s',
	     'shotpath_w_args':  '//qfile02.qvisten.no/sabeltann/output/render/q005.0/shots/q005.0_s001.0/beauty-v001/q005.0_s001.0-beauty-v001-{renderpass}.%08d.jpg',
	     'step': 'render'},
	    {'shotpath_no_args': '//qfile02.qvisten.no/sabeltann/footage/q005.0/shots/q005.0_s001.0/output_comp/v{version:03d}/q005.0_s001.0_comp_v{version:03d}.%05d.%s',
	     'shotpath_w_args':  '//qfile02.qvisten.no/sabeltann/footage/q005.0/shots/q005.0_s001.0/output_comp/v001/q005.0_s001.0_comp_v001.%08d.jpg',
	     'step': 'comp'}]

	result = _shotpath_caller(STEPS, shotpath.imgpath, None, args)
	_check_result(expect, result)

def _check_result(expect, result):
	wrongness  = []
	for i, expect_entry in enumerate(expect):
		result_entry = result[i]
		for k in ('shotpath_no_args', 'shotpath_w_args', 'step'):
			want, got = (expect_entry[k].replace('qfile02.qvisten.no', 'qfile02'),
			             result_entry[k].replace('qfile02.qvisten.no', 'qfile02'))
			if want != got:
				wrongness.append('%i - %s:\n\tExpected: %s\n\tGot:      %s'
				                 % (i, k, want, got))
	if wrongness:
		print('\n\n'.join(wrongness))
		raise Exception('Well, of COURSE test_unc_path failed')

def _demo():
	seqpath = SeqPath('sabeltann', 'q005.0')

	print('\seqpath')
	print('   SeqPath:   ', seqpath)
	print('   animdir:   ', seqpath.animdir())
	print('   anim:      ', seqpath.anim())
	print('   animfiles: ', seqpath.animfiles())
	print('   lightdir:  ', seqpath.lightdir())
	print('   light:     ', seqpath.light())
	print('   lightfiles:', seqpath.lightfiles())
	print('-'*80)
	# -------------------------------------------------------------------------
	shotpath = seqpath.shotdir('q005.0_s001.0')
	print_string = ('    {step:>13}: {tpl}  (template)\n'
	                '      {empty:<13}{pth}  (default args)\n'
	                '      {empty:<13}{pth_args}  (more args)')

	print('SeqPath.shotdir:   ', seqpath.shotdir('q005.0_s001.0'))

	print('\nshotpath.outdir()')
	args = {'layer': 'beauty', 'version': 1}
	for step in STEPS:
		print(print_string.format(step = step,
		                          tpl = shotpath.outdir_template(step),
		                          empty = ' '*len(step),
		                          pth = shotpath.outdir(step),
		                          pth_args = shotpath.outdir(step, **args)))

	# -------------------------------------------------------------------------

	print('\nshotpath.imgfile(imseq=True) # cache, playable, preview, fullres, proxy - what else?')
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}
	for step in STEPS:
		print(print_string.format(step = step,
		                          tpl = shotpath.imgfile_template(step),
		                          empty = ' '*len(step),
		                          pth = shotpath.imgfile(step),
		                          pth_args = shotpath.imgfile(step, **args)))

	# -------------------------------------------------------------------------

	print('\nshotpath.imgpath()')
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}
	for step in STEPS:
		print(('    {step:>13}: {pth_args}'
		            ).format(step = step,
		                     pth_args = shotpath.imgpath(step, **args)))

	# -------------------------------------------------------------------------

	print('\nRelative paths')
	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', relative=True)
	for step in STEPS:
		pth = shotpath.imgpath(step, **args)
		print(('    {step:>13}: {pth_args} '
		            ).format(step=step, pth_args=shotpath.imgpath(step, **args)))

	# -------------------------------------------------------------------------

	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', unc=True)
	print('\nUNC: (shotdir: %s)' % shotpath)
	for step in STEPS:
		pth = shotpath.imgpath(step, **args)
		print(('    {step:>13}: {pth_args} '
		            ).format(step=step, pth_args=pth))


def test_output_2020():
	sp = ShotPath('heltsuper', 'q006.0_s009.0')

	imgpath = sp.imgpath('anim', version=2, padding=5, framenum=999, ext='jpg')
	assert imgpath == (
		'N:/heltsuper/feature/output/anim/q006.0/shots/'
		'q006.0_s009.0/v002/preview/'
		'q006.0_s009.0_anim_v002.%05d.jpg'
	)
	assert imgpath.parent.exists()
	#N:/heltsuper/feature/output/anim/q006.0/shots/q006.0_s009.0/v001/preview/q006.0_s009.0_anim_v001.%05d.jpg
	#N:/heltsuper/feature/output/anim/q006.0/shots/q006.0_s009.0/v001/preview/q006.0_s009.0_anim_v001.%05d.jpg

	imgpath = sp.imgpath('cache_anim', version=1, padding=5, framenum=976, ext='jpg')
	assert imgpath == (
		'N:/heltsuper/feature/output/cache_anim/q006.0/shots/'
		'q006.0_s009.0/main/v001/preview/'
		'q006.0_s009.0_cache_anim_v001.%05d.png'
	)
	assert imgpath.parent.exists()

	imgpath = sp.imgpath('assetsim', layer='main', renderpass='beauty',
	                     version=1, padding=4, framenum=971, ext='jpg')
	assert imgpath == (
		'N:/heltsuper/feature/output/assetsim/q006.0/shots/'
		'q006.0_s009.0/main/v001/preview/'
		'q006.0_s009.0_assetsim_v001.%05d.png'
	)
	assert imgpath.parent.exists()


	imgpath = sp.imgpath('render', layer='bg')
	assert imgpath ==(
		'N:/heltsuper/feature/output/render/q006.0/shots/'
		'q006.0_s009.0/bg-v001/'
		'q006.0_s009.0-bg-v001.%05d.jpg'
	)
	assert imgpath.parent.exists()

	sp.all()


import unittest
class ShotPathTest(unittest.TestCase):
	def test_seqpath(self)          :  test_seqpath()
	def test_shotpath_outdir(self)  :  test_shotpath_outdir()
	def test_shotpath_imgfile(self) :  test_shotpath_imgfile()
	def test_shotpath_imgpath(self) :  test_shotpath_imgpath()
	def test_relative_path(self)    :  test_relative_path()
	def test_output_2020(self)             :  test_output_2020()

if __name__=='__main__':
	_demo()

	test_seqpath()
	test_shotpath_outdir()
	test_shotpath_imgfile()
	test_shotpath_imgpath()
	test_relative_path()
	test_unc_path()
	test_output_2020()