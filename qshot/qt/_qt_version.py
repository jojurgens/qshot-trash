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

QT_VERSION = 'PySide'
##if _maya_version > 2013 or is_maya_nuke_hiero:
##	QT_VERSION = 'PySide'
##else:
##	QT_VERSION = getattr(__main__,'QT_VERSION', DEFAULT)
##	import sip
##	sip.setapi(u'QDate', 2)
##	sip.setapi(u'QDateTime', 2)
##	sip.setapi(u'QString', 2)
##	sip.setapi(u'QTextStream', 2)
##	sip.setapi(u'QTime', 2)
##	sip.setapi(u'QUrl', 2)
##	sip.setapi(u'QVariant', 2)
