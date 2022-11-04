CLIPS = {}
#PROJECT = None

# dirty hack
# widgetType, code, label, value
from qshot import odict
BUILD_REEL_SETTINGS = odict()
BUILD_REEL_SETTINGS['project']   = ['list',  'Project', None]
BUILD_REEL_SETTINGS['sequence']  = ['list',  'Sequence', None]
BUILD_REEL_SETTINGS['proxy']     = ['bool', 'Use Proxy (jpg/png)', True]
BUILD_REEL_SETTINGS['comp_only'] = ['bool', 'Comp Only', True]