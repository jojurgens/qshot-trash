import time
tm = time.time()

import init
init.add_to_syspath()

import qshot
from qshot import Path
from qshot.lib.qpath.fastwalk import fastwalk

### find .py files with no matching pyc
##IGNORE_FOLDERS = [r'*deprecate*',
##                  '*\ui\*',
##                  '*trash*']
##from fnmatch import fnmatch
##import os
##
##
##for root, dirs, files in fastwalk(qshot.ROOT):
##    for f, st in files:
##        f = root+'\\'+f
##        if not any([fnmatch(f, x) for x in IGNORE_FOLDERS]):
##            if f.endswith('.py'):
##                if not os.path.exists(f+'c'):
##                    print f


root = Path(__file__).parent / 'qshot/qgrid2'

def striplines(f, write_to=''):
	lines = []
	f = Path(f)
	if 1:
		for line in f.lines():
			if line.strip().startswith('#') and 'utf-8' not in line:
				if '"""' not in line and "'''" not in line:
					lines.append('#')
				else:
					lines.append(line)
			elif not line.startswith('#') and len(line)>3 \
			     and ((line.startswith('"""') and line.endswith('"""'))\
			          or (line.startswith("'''") and line.endswith("'''"))):
				lines.append('""" """')
			else:
				lines.append(line)
	#except Exception as f:
	#	print 'FAIL', f
	target = f.replace('qshot-dev', 'qshot-stripped')
	Path(target).write('\n'.join(lines))

if __name__=='__main__':
	for root, dirs, files in fastwalk(qshot.ROOT):
		for f, st in files:
			f = Path(root, f)
	tm = time.time()
	for root, dirs, files in fastwalk(qshot.ROOT):
		for f, st in files:
			if f.endswith('.py'):
				striplines(root + '/' + f)