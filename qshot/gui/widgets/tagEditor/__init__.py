from __future__ import print_function, absolute_import

"""
TagEditor1 is the old version that\s been used almost everywhere up til now
TagEditor3 is a newer refactor that is used by EntityForms
TagEditor4 is based on TagEditor3 and is the funky new one that merges
both of the above's fucntionality
We\re keeping all 3 for a while until we're certain the new one is stable

Please see shotform_assetboxes.py for some leftover code
"""


from .tagEditor import TagEditor1, Completer, TagColumn1, AssetColumn, TagCompleter, application_refreshTagWidgets
from .tagEditor3 import TagEditor3
from .tagdialog import showTagDialog, TagDialog
