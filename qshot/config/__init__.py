import qshot
from qshot._config import *
from qshot._config import _set_color, _set_frame, _set_tooltip
import debug2 as debugging
from qshot._config.status import NEW_STYLE_STATUSES
#import qshot._config.step as step
#import qshot._config.tasks as tasks
from projects import default_projects
#NEW_STYLE_STATUSES = status.NEW_STYLE_STATUSES
use_view_under_mouse = False

import qshot.configg.gui as gui
from qshot.configg.gui import look
import qshot.configg.colors.dark as style


ASSTOOL_TEST = True
MULTI_GROUPING = True

DONT_PAINT_WHILE_MOUSE_DOWN = []


DEBUG_SETTINGS = {
    'rollbar': True,
    'sentry': False,
    'print_caught_exceptions': True,
    'raise_caught_exceptions': qshot.DEV,
    'raise_swallowed_exceptions': qshot.DEV
}

THUMBNAIL_SIZES = [
    ( 64,  36),
    #( 96,  54),
    (128,  72),
    (320, 180),
    #(512, 288),
    (720, 405)]