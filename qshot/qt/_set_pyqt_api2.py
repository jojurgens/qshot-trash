import sys
if not any([x in sys.executable.lower() \
            for x in ('maya', 'hiero', 'nuke')]):
	import sip
	try:
		sip.setapi(u'QDate', 2)
		sip.setapi(u'QDateTime', 2)
		sip.setapi(u'QString', 2)
		sip.setapi(u'QTextStream', 2)
		sip.setapi(u'QTime', 2)
		sip.setapi(u'QUrl', 2)
		sip.setapi(u'QVariant', 2)
	except ValueError:
		pass