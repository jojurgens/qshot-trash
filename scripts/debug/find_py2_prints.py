import os, sys
root = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot'

if __name__=='__main__':
	from  init import add_to_syspath
	add_to_syspath()

import qshot
from qshot import Path

if __name__=='__main__':
	files = Path(qshot.ROOT).walk(pattern=['*.py'], dirs=False)
	for f in files:
		if f.endswith('.py'):
			tokens = f.splitall()
			if any([x in tokens for x in ('splashscreens','work','trash', '_deprecated',
										  'trash','docs','external','ui','nuke','qube',
										  'spiceworks','projects','simpleGrid','demos',
										  'docs_api','tank','sm','style', 'ms_project_sync',
										  '_maintenance', 'maya', 'dragon', '_fake_pymel') ]):
				continue
			text = f.read()
			if 'from __future__ import print_function' not in text and 'print(' in text:
				print(f.bslash)