from qshot import odict, sdict
_ = sdict
_ASSET_STEPS = [
    _(code='design'    , weight=1000, default=True , parent=[]        , icon='qshot.design'),
	_(code='sculpt'    , weight=1010, default=False, parent=['design'], icon='qshot.sculpt'),
	_(code='proxy'     , weight=1020, default=False, parent=['design'], icon='qshot.proxy'),
	_(code='model'     , weight=1030, default=True , parent=['design'], icon='qshot.model'),
	_(code='uv'        , weight=1040, default=False, parent=['model'] , icon=''),
	_(code='texture'   , weight=1050, default=True , parent=['model'] , icon='qshot.texture'),
	_(code='shading'   , weight=1060, default=False, parent=['model'] , icon='qshot.shading'),
	_(code='look'      , weight=1070, default=True , parent=['model'] , icon='qshot.shading'),
	_(code='hair'      , weight=1080, default=False, parent=['model'] , icon='qshot.fur'),
	_(code='fur'       , weight=1090, default=False, parent=['model'] , icon='qshot.fur'),
	_(code='groom'     , weight=1090, default=False, parent=['model'] , icon='qshot.fur'),
	_(code='cloth'     , weight=1100, default=False, parent=['model'] , icon='qshot.cloth'),
	_(code='drape'     , weight=1101, default=False, parent=['model'] , icon='qshot.cloth'),
	_(code='sim'       , weight=1110, default=False, parent=['model'] , icon='qshot.cloth'),
	_(code='shapes'    , weight=1120, default=True , parent=['model'] , icon='qshot.shapes'),
	_(code='facerig'   , weight=1130, default=False, parent=['model'] , icon='qshot.shapes'),
	_(code='rig'       , weight=1140, default=True , parent=['model'] , icon='qshot.rig'),
	_(code='customrig' , weight=1150, default=False, parent=['model'] , icon='qshot.rig'),
	_(code='skin'      , weight=1160, default=False, parent=['rig']   , icon='qshot.rig'),
	_(code='setdress'  , weight=1170, default=False, parent=['model'] , icon=''),
	_(code='mattepaint', weight=1180, default=False, parent=['design'], icon='qshot.texture'),
	_(code='assembly'  , weight=1190, default=False, parent=[]        , icon=''),
	_(code='assfx'     , weight=1200, default=False, parent=[], icon='' ),
]
STEP2017 = odict()
for _step in _ASSET_STEPS:
	_step.entity_type = 'Asset'
	STEP2017[_step.code] = _step


# ------------------------------------------------------------------------------
# Not finished yet:
_SHOT_STEPS = [
    _(code='editorial'  , weight=1000, default=True , parent=[], icon=''),
    _(code='edit'       , weight=1001, default=False, parent=[], icon=''),

	_(code='animatic'   , weight=2010, default=True , parent=[], icon=''),
	_(code='animatic1'  , weight=2011, default=False, parent=[], icon=''),
	_(code='animatic2'  , weight=2012, default=False, parent=[], icon=''),
    _(code='animatic3'  , weight=2013, default=False, parent=[], icon=''),

	_(code='setup'      , weight=2020, default=False, parent=[], icon=''),
	_(code='track'      , weight=2030, default=False, parent=[], icon='', help='Tracking of live action footage'),


	_(code='layout'     , weight=2050, default=True , parent=[], icon=''),
	_(code='block'      , weight=2060, default=True , parent=[], icon=''),
	_(code='anim'       , weight=2070, default=True , parent=[], icon=''),

    # Stop motion steps
    _(code='xsheet'     , weight=2075, default=False, parent=[], icon='', sm=True),
    _(code='shoot_rig'  , weight=2080, default=False, parent=[], icon='', sm=True),
	_(code='shoot_light', weight=2085, default=False, parent=[], icon='', sm=True),
	_(code='shoot'      , weight=2090, default=False, parent=['shoot_rig', 'shoot_light'],
                                                                 icon='', sm=True),
	_(code='denoise'    , weight=2222, default=True , parent=[], icon='', sm=True),
	_(code='cleanup'    , weight=2222, default=True , parent=[], icon='', sm=True),

    # Various 2d steps from Odd:
	_(code='block2d'    , weight=2100, default=False, parent=[], icon='' ),
	_(code='anim2d'     , weight=2110, default=False, parent=[], icon='' ),
	_(code='clean2d'    , weight=2120, default=False, parent=[], icon='' ),
	_(code='color2d'    , weight=2130, default=False, parent=[], icon='' ),
	_(code='bglayout'   , weight=2140, default=False, parent=[], icon='' ),
	_(code='bgcolor'    , weight=2150, default=False, parent=[], icon='' ),

    # Prep, cache, etc
	_(code='prep'       , weight=2200, default=False, parent=[], icon='' ),
	_(code='focus'      , weight=2220, default=False, parent=[], icon='' ),
	_(code='cache_anim' , weight=2230, default=True,  parent=[], icon='' ),
	_(code='water'      , weight=2250, default=False, parent=[], icon='' ),
	_(code='sim'        , weight=2300, default=False, parent=[], icon='' ),

	_(code='vfx'        , weight=2350, default=False, parent=[], icon='' ),
	_(code='vfx_3d'     , weight=2360, default=False, parent=[], icon='' ),
	_(code='geotrack'   , weight=2370, default=False, parent=[], icon='' ),

    # Light & render
	_(code='light'      , weight=2400, default=True , parent=[], icon='' ),
	_(code='render'     , weight=2450, default=True , parent=[], icon='' ),
	_(code='comp'       , weight=2500, default=True , parent=[], icon='' ),
	_(code='offline'    , weight=2550, default=False, parent=[], icon='' ),
]

for _step in _SHOT_STEPS:
	_step.entity_type = 'Shot'
	STEP2017[_step.code] = _step


del(_ASSET_STEPS, _step)

