import sys
if 'Maya2014' in sys.executable:
	# temp hack: foce using Maya's PySide
	sys.path.insert(0, r'C:\Program Files\Autodesk\Maya2014\Python\Lib\site-packages')
		
		
import QtGui
import QtCore
Qt = QtCore.Qt