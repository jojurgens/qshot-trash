#!/usr/bin/python
# -*- coding: utf-8-*-
import os
from qshot.lib.dicts import sdict
from qshot.lib.qpath import Path


paths = sdict(
    root = root,
    here = here,
    errorIcon = root / u'gui/resources/icons/error.gif',

    #PATHS.imseq_liveAction = 'N:/knerten_03/python_test/'
    #imseq_liveAction = Path('/media/SAMSUNG/sync_projects/knerten_03/liveaction'),

    imseq_liveAction =  os.name=='nt'\
                            and Path(r'N:\knerten_03\edit\reels\KIK_image_seq_070211')\
                            or  Path(r'N:\knerten_03\edit\reels\KIK_image_seq_070211'),
    imseq_plates =  os.name=='nt'\
                            and Path('pisse')\
                            or  Path('guri'),

    edl_files = here / 'edl_files',
    cache = here / '.db',

    thumbnails = Path('/media/SAMSUNG/sync_projects/knerten_03/.db/thumbnails'),

    html = os.name=='nt' and Path('N:/knerten_03/edit') \
                         or  Path('/media/SLS/EXPORT/'),

    thumbs_plate = os.name=='nt' and Path('N:/knerten_03/edit/.thumbnails') \
                                 or  Path('/media/SLS/EXPORT/_thumbnails'),



)
del(root, here)

live_prev_next = False
CACHE = True

LIVE_ACTION = paths.edl_files / 'K2_q9_liveaction.edl'
VFX = paths.edl_files / 'K2_q9_vfx.edl'

LIVE_ACTION = paths.edl_files / 'k3_01_liveaction.edl'
VFX = paths.edl_files / 'k3_01_vfx.edl'
