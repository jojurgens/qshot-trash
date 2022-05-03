USE_APP              = True    # run with QshotApp
PASS_APP_TO_PAGES    = True    # pass QshotApp to pages
STANDALONE_APP       = True    # don't inherit from core.application2
CREATE_PAGE_DIRECTLY = True    #

import qshot
if USE_APP:
    qshot._RUNNING_QCLOCK2 = True