import qshot.icons2 as _qicons
from qshot.qt.color import Color2 as _Color2
from qshot import api as _api

RENDER_CATEGORIES =  ['Render (all)',
                      'Render (main)',
                      'Render (misc layers)',
                      'Render (stills)',
                      'Render (preview)',
                      'Houdini',
                      'Others']
FUNKY_RENDERTYPE_FILTERS = False


RENDERTYPE_ICONS  = {
    'cache':      _qicons.fileicons.maya_2018_ma,
    'ass':        _qicons.filetypes.document_12,
    'command':    _qicons.filetypes.py,
    'qshot':      _qicons.film.clapper_blue,
    'comp':       _qicons.apps.nuke14,
    'slap':       _qicons.apps.nuke14,
    'rvio':       _qicons.fileicons.quicktime12,
    'preview':    _qicons.apps.arnold_brown,
    'render':     _qicons.apps.arnold_green,
    'hair':       _qicons.qshot.fur,
    'houdini':    _qicons.apps.blender,
    'still':      _qicons.fileicons.image,
    'turnaround': _qicons.qshot.Rotate270AntiClockwise3Green,
    'light':      _qicons.tasks.light_12,
    'prep':       _qicons.qshot.techCheck
}

BASIC_RENDERTYPE_FILTERS = [{'code': 'All',     'icon': '', 'checkable': False},
                            {'code': 'Arnold',  'icon': RENDERTYPE_ICONS['render']},
                            {'code': 'Full Render',  'icon': RENDERTYPE_ICONS['render']},
                            {'code': 'Preview Render', 'icon': RENDERTYPE_ICONS['preview']},
                            {'code': 'Stills',  'icon': RENDERTYPE_ICONS['still']},
                            {'code': 'Prep/Light', 'icon': RENDERTYPE_ICONS['light']},
                            {'code': 'Ass',     'icon': RENDERTYPE_ICONS['ass']},
                            {'code': 'Houdini', 'icon': RENDERTYPE_ICONS['houdini']},
                            {'code': 'Nuke',    'icon': RENDERTYPE_ICONS['comp']}]


def _getRenderTypes(project_id):
	querystr = 'SELECT rendertype FROM Renderjob'
	if project_id:
		querystr += ' WHERE project_id=%i' % project_id
	types = _api.execute_query(querystr)
	types = set([x['rendertype'] for x in types if x['rendertype']])
	types = sorted([x for x in types if x.strip()])
    #                    if x['rendertype'] not in ('', 'qshot', 'movie','rvio')]))
	data = []
	for typ in types:
		data.append({'code': typ,
		             'name': typ.replace('render_','').capitalize(),
		             'icon': _getRenderTypeIcon(typ)})
		if typ=='houdini_cloth':
			data[-1]['name'] = 'Cloth'
		if typ=='hair_sim':
			data[-1]['name'] = 'Hair'
		if typ=='comp_slap':
			data[-1]['name'] = 'Slap Comp'
	return data

def _getRenderTypeIcon(renderType):
	if renderType.lower()=='render_light':
		return RENDERTYPE_ICONS['light']
	if renderType.lower()=='render_prep':
		return RENDERTYPE_ICONS['prep']
	previewTypes = ['preview', 'still', 'test']
	if (any([x in renderType.lower() for x in previewTypes])
	    or any([x in renderType.lower() for x in previewTypes])):
		return RENDERTYPE_ICONS['preview']
	else:
		for prefix, icon in RENDERTYPE_ICONS.items():
			if renderType.lower().startswith(prefix) or renderType.startswith(prefix) :
				return icon
	if renderType.startswith('render_'):
		return RENDERTYPE_ICONS['render']
	return None

QUBE_ICONS = {
    'running':   _qicons.balls.green.QPixmap,
    'blocked':   _qicons.balls.yellow.QPixmap,
    'complete':  _qicons.balls.darkblue.QPixmap,
    'pending':   _qicons.balls.white.QPixmap,
    'suspended': _qicons.balls.yellow.QPixmap,
    'failed':    _qicons.balls.red.QPixmap,
    'killed':    _qicons.balls.brown.QPixmap,
    'waiting':   _qicons.balls.white.QPixmap,
    'unknown':   _qicons.balls.greyDark.QPixmap,
    'warning':   _qicons.balls.greyDark.QPixmap,
    'badlogin':  _qicons.balls.greyDark.QPixmap,
    'ignored':   _qicons.balls.greyDark.QPixmap,
    'deleted':   _qicons.balls.greyDark.QPixmap
}


STATUS_ROWCOLORS = {
    'bg': {
        'complete': _Color2([206, 219, 244]),
        'failed':   _Color2([255, 216, 216]),
        'killed':   _Color2([230, 220, 200]),
        'dying':    _Color2([245, 235, 215]),
        'badlogin': _Color2([255, 220, 220]),
        'running':  _Color2([200, 251,  180]), # qshot color
        'failing':  _Color2([225, 160, 122]),
        'blocked':  _Color2([255, 255, 200]),
        'pending':  _Color2([220, 220, 220]),
        'deleted': _Color2([135, 135, 135])
        },
    'fg': {
        'complete':  _Color2([  0,   0, 255]),
        'failed':    _Color2([255,   0,   0]),
        'killed':    _Color2([  0,   0,   0]),
        'dying':     _Color2([ 25,  25,  25]),
        'badlogin':  _Color2([  0,   0,   0]),
        'running':   _Color2([  0, 178,   0]),
        'pending':   _Color2([128, 128, 128]),
        'blocked':   _Color2([255, 255,   0]),
        'suspended': _Color2([255, 255,   0]),
        'failing':   _Color2([225, 140, 105]),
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