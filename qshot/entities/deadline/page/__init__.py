import qshot.icons2 as _qicons
from qshot.qt.color import Color2 as _Color2
from qshot import api as _api
"""
RENDER_CATEGORIES =  ['Render (all)',
                      'Render (main)',
                      'Render (misc layers)',
                      'Render (stills)',
                      'Render (preview)',
                      'Houdini',
                      'Others']
FUNKY_RENDERTYPE_FILTERS = False
"""

RENDERTYPE_ICONS  = {
    'cache':      _qicons.fileicons.maya_2018_ma,
    'ass':        _qicons.filetypes.document_12,
    'py':         _qicons.filetypes.py,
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
"""
BASIC_RENDERTYPE_FILTERS = [{'code': 'All',     'icon': '', 'checkable': False},
                            {'code': 'Arnold',  'icon': RENDERTYPE_ICONS['render']},
                            {'code': 'Full Render',  'icon': RENDERTYPE_ICONS['render']},
                            {'code': 'Preview Render', 'icon': RENDERTYPE_ICONS['preview']},
                            {'code': 'Stills',  'icon': RENDERTYPE_ICONS['still']},
                            {'code': 'Prep/Light', 'icon': RENDERTYPE_ICONS['light']},
                            {'code': 'Ass',     'icon': RENDERTYPE_ICONS['ass']},
                            {'code': 'Houdini', 'icon': RENDERTYPE_ICONS['houdini']},
                            {'code': 'Nuke',    'icon': RENDERTYPE_ICONS['comp']}]
"""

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


def getRenderTypeIcon(code, plugin):
	code = code.lower()
	if 'arnold' in code and 'preview' in code:
		return RENDERTYPE_ICONS['preview']
	if 'arnold' in code:
		return RENDERTYPE_ICONS['render']
	if 'ass' in code:
		return RENDERTYPE_ICONS['ass']
	if 'python' in code or plugin=='python':
		return RENDERTYPE_ICONS['py']
	if 'cache' in code:
		return RENDERTYPE_ICONS['cache']
	if 'qshot' in code or plugin=='Qshot':
		return RENDERTYPE_ICONS['qshot']
	if plugin=='Nuke':
		return RENDERTYPE_ICONS['comp']

	return None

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
    'complete':  _Color2('lightblue'),
    'failed':    _Color2('red'),
    #'killed':    _Color2([230, 220, 200]),
    #'dying':     _Color2([245, 235, 215]),
    #'badlogin':  _Color2([255, 220, 220]),
    'running':   _Color2([200, 251,  180]), # qshot color
    'failing':   _Color2([225, 160, 122]),
    'suspended': _Color2('grey'),
    'pending':   _Color2('orange'),
    'deleted':   _Color2([135, 135, 135])
}