import sys
sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
sys.path.insert(1, r'C:\Python27\Lib')
sys.path.insert(1, r'C:\Python27\Lib\site-packages')

import __main__
__main__.CX_FREEZE = True

import qshot
qshot.qshot()