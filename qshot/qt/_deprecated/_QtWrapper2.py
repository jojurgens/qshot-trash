import sys, os
import qshot
os.environ['QT_PREFERRED_BINDING'] = qshot.QT_VERSION
try:
	import Qt as qtpy
except:
	sys.path.append(qshot.ROOT_EXTERNAL+'/Qt.py')
	import Qt as qtpy
from Qt import *