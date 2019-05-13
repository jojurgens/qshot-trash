import qshot.icons2 as qicons
from qshot.qt.color import Color2

RENDERTYPE_ICONS = {
    #'cache':   qicons.filetypes.abc.QPixmap,
    'cache':   qicons.fileicons.maya_2018_ma.QPixmap,
    'ass':     qicons.filetypes.document_12.QPixmap,
    'command': qicons.filetypes.py.QPixmap,
    'qshot':   qicons.film.clapper_blue.QPixmap,
    'comp':    qicons.apps.nuke14.QPixmap,
    'slap':    qicons.apps.nuke14.QPixmap,
    'rvio':    qicons.fileicons.quicktime12.QPixmap,
    'preview':  qicons.apps.arnold_brown.QPixmap,
    'render':  qicons.apps.arnold_green.QPixmap,
    'hair':    qicons.qshot.fur.QPixmap,
    'houdini': qicons.apps.blender.QPixmap,
    'still':   qicons.fileicons.image.QPixmap,
    'turnaround': qicons.qshot.Rotate270AntiClockwise3Green.QPixmap,
}

def _getRenderTypeIcon(renderType):
	previewTypes = ['preview', 'still', 'test']
	if (any([x in renderType.lower() for x in previewTypes])
	    or any([x in renderType.lower() for x in previewTypes])):
		return RENDERTYPE_ICONS['preview']
	else:
		for prefix, icon in RENDERTYPE_ICONS.items():
			if renderType.lower().startswith(prefix) or renderType.startswith(prefix) :
				return icon

QUBE_ICONS = {
    'running':   qicons.balls.green.QPixmap,
    'blocked':   qicons.balls.yellow.QPixmap,
    'complete':  qicons.balls.darkblue.QPixmap,
    'pending':   qicons.balls.white.QPixmap,
    'suspended': qicons.balls.yellow.QPixmap,
    'failed':    qicons.balls.red.QPixmap,
    'killed':    qicons.balls.brown.QPixmap,
    'waiting':   qicons.balls.white.QPixmap,
    'unknown':   qicons.balls.greyDark.QPixmap,
    'warning':   qicons.balls.greyDark.QPixmap,
    'badlogin':  qicons.balls.greyDark.QPixmap,
    'ignored':   qicons.balls.greyDark.QPixmap,
    'deleted':   qicons.balls.greyDark.QPixmap
}


STATUS_ROWCOLORS = {
    'bg': {
        'complete': Color2([206, 219, 244]),
        'failed':   Color2([255, 216, 216]),
        'killed':   Color2([230, 220, 200]),
        'dying':    Color2([245, 235, 215]),
        'badlogin': Color2([255, 220, 220]),
        'running':  Color2([200, 251,  180]), # qshot color
        'failing':  Color2([225, 160, 122]),
        'blocked':  Color2([255, 255, 200]),
        'pending':  Color2([220, 220, 220]),
        'deleted': Color2([135, 135, 135])
        },
    'fg': {
        'complete':  Color2([  0,   0, 255]),
        'failed':    Color2([255,   0,   0]),
        'killed':    Color2([  0,   0,   0]),
        'dying':     Color2([ 25,  25,  25]),
        'badlogin':  Color2([  0,   0,   0]),
        'running':   Color2([  0, 178,   0]),
        'pending':   Color2([128, 128, 128]),
        'blocked':   Color2([255, 255,   0]),
        'suspended': Color2([255, 255,   0]),
        'failing':   Color2([225, 140, 105]),
    }
}
# Original Qube 6 colors
"""
jobStatusColors = {
    'bg': {
        'complete': wx.Color(216,229,254),
        'failed': wx.Color(255,216,216),
        'killed': wx.Color(230,220,200),
        'dying': wx.Color(245,235,215),
        'badlogin': wx.Color(255,220,220),
        'running': wx.Color(216,255,216),
        'failing': wx.Color(225,160,122),
        'blocked': wx.Color(255,255,200),
        'pending': wx.Color(255,255,255),
    },
    'fg': {
        'complete': wx.Color(0,0,255),
        'failed': wx.Color(255,0,0),
        'killed': wx.Color(0,0,0),
        'dying': wx.Color(25,25,25),
        'badlogin': wx.Color(0,0,0),
        'running': wx.Color(0,178,0),
        'pending': wx.Color(128,128,128),
        'blocked': wx.Color(255,255,0),
        'suspended': wx.Color(255,255,0),
        'failing': wx.Color(225,140,105),
    }
}
"""