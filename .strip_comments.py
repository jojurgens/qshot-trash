# find .py files with no matching pyc
IGNORE_FOLDERS = [r'*deprecate*',
                  '*\ui\*',
                  '*trash*']
from fnmatch import fnmatch
import os
from qshot.lib.qpath.fastwalk import fastwalk

for root, dirs, files in fastwalk('qshot'):
    for f, st in files:
        f = root+'\\'+f
        if not any([fnmatch(f, x) for x in IGNORE_FOLDERS]):
            if f.endswith('.py'):
                if not os.path.exists(f+'c'):
                    print f


##import sys
##sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
##from qshot import Path
##root = Path(__file__).parent / 'qshot/qgrid2'
##
##def striplines(f):
##	lines = []
##	try:
##		for line in f.lines():
##			if line.strip().startswith('#') and 'utf-8' not in line:
##				if '"""' not in line and "'''" not in line:
##					lines.append('#')
##				else:
##					lines.append(line)
##			elif not line.startswith('#') and len(line)>3 \
##			     and ((line.startswith('"""') and line.endswith('"""'))\
##			          or (line.startswith("'''") and line.endswith("'''"))):
##				lines.append('""" """')
##			else:
##				lines.append(line)
##	except:
##		print 'FAIL', f
##	f.write('\n'.join(lines))
##
##if __name__=='__main__':
##	for f in root.walk():
##		if f.ext=='.py':
##			striplines(f)