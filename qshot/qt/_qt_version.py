import sys, os
import __main__

DEFAULT = 'PyQt4'

is_maya_nuke_hiero = any([x in sys.executable.lower() \
                          for x in ('maya', 'hiero', 'rv', 'nuke')])
_maya_version = 0
if 'Maya2012' in sys.executable:
	_maya_version = 2012
if 'Maya2013' in sys.executable:
	_maya_version = 2013
if 'Maya2014' in sys.executable:
	_maya_version = 2014

#QT_VERSION = getattr(__main__,'QT_VERSION', DEFAULT)
QT_VERSION = 'PyQt4'
if 'nuke' in sys.executable.lower():
	QT_VERSION = 'PySide'
##if 'ython27' in sys.executable:
##	QT_VERSION = 'PyQt5'
setattr(__main__, 'QT_VERSION', QT_VERSION)

if 'hiero' in sys.executable:
	#sys.path.append(r'C:\qvisten_pipeline\python\py26-x64\PyQt-maya2013')
	QT_VERSION = 'PySide'
if is_maya_nuke_hiero:
	sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014')

if QT_VERSION == 'PyQt5':
	sys.path.insert(0, r'C:\qvisten_pipeline\pyblish-suite\python-qt5')
else:
	import sip
	sip.setapi(u'QDate', 2)
	sip.setapi(u'QDateTime', 2)
	sip.setapi(u'QString', 2)
	sip.setapi(u'QTextStream', 2)
	sip.setapi(u'QTime', 2)
	sip.setapi(u'QUrl', 2)
	sip.setapi(u'QVariant', 2)
