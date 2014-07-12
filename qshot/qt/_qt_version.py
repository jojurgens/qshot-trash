import sys, os
import __main__

QT_VERSION = getattr(__main__,'QT_VERSION', None)
#QT_VERSION = 'PySide'
is_maya_nuke_hiero = any([x in sys.executable.lower() \
                           for x in ('maya', 'hiero', 'rv', 'nuke')])

if not QT_VERSION:
	_maya_version = 6666
	if 'Maya2012' in sys.executable:
		_maya_version = 2012
	if 'Maya2013' in sys.executable:
		_maya_version = 2013
	if 'Maya2014' in sys.executable:
		_maya_version = 2014

	if _maya_version > 2013 \
	   and (os.getenv('QT_VERSION').lower()=='pyside' or is_maya_nuke_hiero):
		QT_VERSION = 'PySide'
	else:
		QT_VERSION = 'PyQt4'
		import sip
		try:
			sip.setapi(u'QDate', 2)
			sip.setapi(u'QDateTime', 2)
			sip.setapi(u'QString', 2)
			sip.setapi(u'QTextStream', 2)
			sip.setapi(u'QTime', 2)
			sip.setapi(u'QUrl', 2)
			sip.setapi(u'QVariant', 2)
		except:
			pass
