from __future__ import print_function
from shotpath import *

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

	print ('SeqPath.shotdir:   ', seqpath.shotdir('q005.0_s001.0'))

	print('\nshotpath.outdir()')
	args = {'layer': 'beauty', 'version': 1}
	for step in ('block', 'cache_anim', 'assetsim', 'render', 'comp'):
		print(print_string.format(step = step,
		                          tpl = shotpath.outdir_template(step),
		                          empty = ' '*len(step),
		                          pth = shotpath.outdir(step),
		                          pth_args = shotpath.outdir(step, **args)))

	# -------------------------------------------------------------------------

	print('\nshotpath.imgfile(imseq=True) # cache, playable, preview, fullres, proxy - what else?')
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}
	for step in ('block', 'cache_anim', 'assetsim', 'render', 'comp'):
		print(print_string.format(step = step,
		                          tpl = shotpath.imgfile_template(step),
		                          empty = ' '*len(step),
		                          pth = shotpath.imgfile(step),
		                          pth_args = shotpath.imgfile(step, **args)))

	# -------------------------------------------------------------------------

	print('\nshotpath.imgpath()')
	args = {'layer': 'beauty', 'version': 1, 'ext': 'jpg', 'padding': 8}
	for step in ('block', 'cache_anim', 'assetsim', 'render', 'comp'):
		print(('    {step:>13}: {pth_args}'
		            ).format(step = step,
		                     pth_args = shotpath.imgpath(step, **args)))

	# -------------------------------------------------------------------------

	print('\nRelative paths')
	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', relative=True)
	for step in ('block', 'cache_anim', 'assetsim', 'render', 'comp'):
		pth = shotpath.imgpath(step, **args)
		print(('    {step:>13}: {pth_args} '
		            ).format(step=step, pth_args=shotpath.imgpath(step, **args)))

	# -------------------------------------------------------------------------

	shotpath = ShotPath('sabeltann', 'q005.0_s001.0', unc=True)
	print('\nUNC: (shotdir: %s)' % shotpath)
	for step in ('block', 'cache_anim', 'assetsim', 'render', 'comp'):
		pth = shotpath.imgpath(step, **args)
		print(('    {step:>13}: {pth_args} '
		            ).format(step=step, pth_args=pth))


def _test():
	sp = ShotPath('sabeltann', 'q030.0_s001.0')

	expect = (r'N:/sabeltann/footage/q030.0/shots/q030.0_s001.0/output_anim/v001/q030.0_s001.0_anim_v001.00999.jpg')
	imgpath = sp.imgpath('anim', version=1, padding=5, framenum=999, ext='jpg')
	assert imgpath == expect
	#assert imgpath.exists()

	expect = ('N:/sabeltann/output/cache_anim/q030.0/shots/q030.0_s001.0/v001/preview/q030.0_s001.0_cache_anim_v001.00976.jpg')
	imgpath = sp.imgpath('cache_anim', version=1, padding=5, framenum=976, ext='jpg')
	assert imgpath == expect
	#assert imgpath.exists()

	expect = 'N:/sabeltann/output/assetsim/q030.0/shots/q030.0_s001.0/main-v001/preview/q030.0_s001.0-assetsim-main-v001.0971.jpg'
	imgpath = sp.imgpath('assetsim', layer='main', renderpass='beauty',
	                     version=1, padding=4, framenum=971, ext='jpg')
	assert imgpath == expect
	#assert imgpath.exists()


	expect = 'N:/sabeltann/output/render/q030.0/shots/q030.0_s001.0/main-v009/q030.0_s001.0-main-v009-beauty.1001.png'
	imgpath = sp.imgpath('render', layer='main', renderpass='beauty',
	                     version=9, padding=4, framenum=1001, ext='png')
	assert imgpath == expect
	#assert imgpath.exists()

	sp.all()


if __name__=='__main__':
	_demo()
	_test()