import os, sys
root = r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev'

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
			if 'from __future__ import print_function' in text:
				for line in f.lines():
					if not line.strip().startswith('#') and 'print ' in line:
						print(f.bslash)
						break

"""
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\retire.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\config\layers.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\editorial\export_audio.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\editorial\import_edit\app.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\editorial\import_edit\preview.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\editorial\subtitling\subtitle_util.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\assetfile\page\assetfile_sidebar.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\dicts.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\error_reporting.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\helpers.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\qpath\imseq_fast.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\timedate.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\lib\timedate.py.LOCAL.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\loggers2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\projectpaths\resolve_path2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\process_dialog.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\projexui\projexui\projexui\widgets\xtreewidget\xtreewidget.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\sql\helpers.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\sql\model.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\thumbnail\paths.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\_timing.py

"""