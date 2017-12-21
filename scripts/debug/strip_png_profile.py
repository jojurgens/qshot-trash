"""
Seardy for Python files where no corresponding pyc file exists - indicating
that perhaps it's no longer in use
"""
import time
tm = time.time()
if __name__=='__main__':
	from  init import add_to_syspath
	add_to_syspath()

import os
import qshot
from qshot import Path

def main():
	tm = time.time()
	files = Path(qshot.ROOT_PACKAGE).walk(pattern='*.png', dirs=False)
	for f in files:
		tokens = f.splitall()
		if any([x in tokens for x in ('docs','docs_api','splashscreens','flexmonster','solan_flask') ]):
			continue
		print f
		os.system(r'"C:\qvisten_pipeline\programfiles\graphics\ImageMagick-6.7.6-OpenEXR-1.6.1\mogrify.exe" %s' % f)
if __name__ == '__main__':
	main()

