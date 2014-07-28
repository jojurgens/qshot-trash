HEAD = 10
TAIL = 10
DESKTOP_INI = True
FPS = 24
RAW_EXT = 'cr2'
CAMERA = 'Canon EOS 7D'

# dragon starts on frame 1, premiere/qshot on 0, what to do
OFFSET = 1

OVERWRITE = 'qshot-dev' in __file__


PROJECT_CONFIG = {
    'hakkebakke_pilot': {
        'take_padding':   1,
        'head':           0,
        'tail':           0,
        'format_fullres': 'cr2',
        'format_proxy':   'jpg',
        'camera':         'Canon EOS 7D',
        'fps':            24
    },
    'solan2': {
        'take_padding':    1,
        'head':           10,
        'tail':           10,
        'format_fullres': 'cr2',
        'format_proxy':   'jpg',
        'camera':         'Canon EOS 7D',
        'fps':            24
    }
}