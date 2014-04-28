from qpath import Path
root = r'S:/pipeline/qScripts/qScripts_jj/qscripts'
dependencies = root + '/packages/qshot/qcut_1_1/qshot/_dependencies'

scripts = [
    ( root + r'/packages/projectpaths/jinpath.py', dependencies + '/jinpath.py'),

    ( root + r'/packages/qbrain/qbrain2/sg2.py',            dependencies + '/sg2.py'),
    ( root + r'/packages/qbrain/qbrain2/sg.py',             dependencies + '/sg.py'),
    ( root + r'/packages/qbrain/qbrain2/sg_base.py',        dependencies + '/sg_base.py'),
    ( root + r'/packages/qbrain/qbrain2/sg_data.py',        dependencies + '/sg_data.py'),
    ( root + r'/packages/qbrain/qbrain2/schema/schema.pcl', dependencies + '/schema/schema.pcl'),

    ( root + r'/apps/rv/rv.py', dependencies + '/rv.py'),

    ( root + r'/packages/qtlib/window.py',      dependencies + r'/window.py'),
    ( root + r'/packages/qtlib/core.py',        dependencies + '/qtcore.py'),
    ( root + r'/packages/qtlib/darkPalette.py', dependencies + '/darkPalette.py'),

    ( root + r'/packages/qlib/helpers.py', dependencies + '/helpers.py'),
    ( root + r'/packages/qlib/process.py', dependencies + '/process.py'),
    ( root + r'/packages/qlib/dicts.py',   dependencies + '/dicts.py'),

    ( root + r'/packages/qrender/qrender_2_1/qrender/config.py', dependencies + '/qrender_config.py'),
    ( root + r'/packages/qrender/qrender_2_1/qrender/util.py',   dependencies + '/qrender_util.py'),
]

for f in ('__init__.py', 'path.py', '_dependecies/__init__.py',
          '_dependecies/__init__.py','_dependecies/dict.py',
          '_dependecies/helpers.py'):
	scripts.append((root+'/packages/qpath/qpath/'+f, dependencies+'/qpath/'+f))

scripts = [map(Path, x) for x in scripts]
##x,y = scripts[0]
##print 'same older newer', x.same(y), x.older(y), x.newer(y), x.modified().str, x.replace(root,'')
###print 'same older newer', y.same(x), y.older(x), y.newer(x), y.created().str, y.replace(root,'')
##
##x.same(y)
##x.newer(y)
##x.older(y)

def sync(do_it=True):
	for x, y in scripts:
		if x.exists() and (x.newer(y) or not y.exists()):
			print '\n', x.replace(root,''), '->', y.replace(root,'')
			if do_it:
				x.copy(y, overwrite_older=True)
		elif y.exists() and (y.newer(x) or not x.exists()):
			print '\n', y.replace(root,''), '->', x.replace(root,'')
			if do_it:
				y.copy(x, overwrite_older=True)
		else:
			print 'Skipping', x.name

if __name__=='__main__':
	sync()


