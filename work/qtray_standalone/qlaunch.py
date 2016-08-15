import sys
sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')

import __main__
__main__.CX_FREEZE = True

import qshot.apps.qtray.launcher as launcher
launcher.main(cx_freeze=True)