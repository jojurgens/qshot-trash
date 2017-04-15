import _qshot_core as core
import sip
sip.setapi(u'QDate', 2)
sip.setapi(u'QDateTime', 2)
sip.setapi(u'QString', 2)
sip.setapi(u'QTextStream', 2)
sip.setapi(u'QTime', 2)
sip.setapi(u'QUrl', 2)
sip.setapi(u'QVariant', 2)
from PyQt4 import QtGui

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	splashscreen  = core.show_splashscreen('qwav.jpg')
	import qwav
	app = qwav.QWav([])
	app.exec_(splashscreen=splashscreen)