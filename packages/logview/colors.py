import qshot.loggers2 as logging
from qshot.qt import QtGui

if getattr(QtGui, 'DARKSCHEME', True):
	def clr(*rgb):
		from qshot.qt.color import Color2
		if len(rgb)==1:
			color = Color2(rgb)
		else:
			color = Color2(rgb)
		color = color.hsvChange(0, 0, -100)
		return color.QColor

	def clr2(*rgb):
		if len(rgb)==1:
			color = QtGui.QColor(rgb[0],rgb[0],rgb[0])
		else:
			color = QtGui.QColor(*rgb)
		return color

	TEXT = {
        logging.DEBUG: QtGui.QColor(220, 220, 220),
        logging.INFO: QtGui.QColor(198, 242, 255),
        #logging.WARNING: QtGui.QColor(255, 150, 109),
        logging.WARNING: QtGui.QColor('#ffb793'),
        logging.ERROR: QtGui.QColor(255, 71, 0),
        logging.CRITICAL: clr(255, 255, 255),
    }
	"""Row text colors"""

	BACKGROUND = {
        logging.CRITICAL: clr(255, 0, 0),
        'default': QtGui.QColor(55, 55, 55),
        #logging.ERROR: clr(255, 192, 192),
        #logging.WARNING: clr(255, 255, 192),
	    #logging.INFO: clr(199, 231, 249),
	    #logging.NOTICE: clr2(70, 81, 70),
	    ##logging.DEBUG: clr(199, 231, 249),
	    #logging.DEBUG: clr2(55),
	    #logging.NAG: clr2(50),
	    #logging.NAG2: clr2(45),
    }
	if hasattr(logging, 'NAG'):
		TEXT.update({
        logging.NAG: QtGui.QColor(180, 180, 180),
        logging.NAG2: QtGui.QColor(160, 160, 160),
        logging.DEBUG2: QtGui.QColor('yellow'),
        logging.NOTICE: QtGui.QColor(170, 255, 170)
	})
else:
	# Light color scheme - not fully supported
	TEXT = {
        logging.WARNING: QtGui.QColor(255, 0, 0),
        logging.ERROR: QtGui.QColor(255, 0, 0),
        logging.CRITICAL: QtGui.QColor(255, 255, 255),
    }
	"""Row text colors"""

	BACKGROUND = {
        logging.CRITICAL: QtGui.QColor(255, 0, 0),
        logging.ERROR: QtGui.QColor(255, 192, 192),
        logging.WARNING: QtGui.QColor(255, 255, 192),
        logging.INFO: QtGui.QColor(199, 231, 249),
        #logging.DEBUG: QtGui.QColor(199, 231, 249),
        logging.DEBUG: QtGui.QColor(250, 250, 250),
    }
	if hasattr(logging, 'NAG'):
		TEXT.update({
		    logging.NAG: QtGui.QColor(100, 100, 100),
		    logging.NAG2: QtGui.QColor(180, 180, 180),
		    #logging.NOTICE: QtGui.QColor(255, 255, 255),
		})
		BACKGROUND.update({
		    logging.NOTICE: QtGui.QColor('#aee4ae'),
		    logging.NAG: QtGui.QColor(240, 240, 240),
		    logging.NAG2: QtGui.QColor(220, 220, 220)
		})
"""pybranch
	BACKGROUND = {
	logging.NAG: QtGui.QColor(240, 240, 240),
	logging.NAG2: QtGui.QColor(220, 220, 220),
	logging.INFO: QtGui.QColor(255, 255, 192),
	logging.DEBUG: QtGui.QColor(199, 231, 249),
	logging.WARNING: QtGui.QColor(220,220,220),
	logging.ERROR: QtGui.QColor(255, 192, 192),
	logging.CRITICAL: QtGui.QColor(255, 0, 0),
}
"""