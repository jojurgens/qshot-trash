from __future__ import absolute_import

from qshot.constants import TAG_SEPARATOR as SEPARATOR
from .tagEditor import TagEditor, TagEditor, TagCompleter, TagColumn, AssetColumn
from .tagEditor import application_refreshTagWidgets
from .tagdialog import showTagDialog, TagDialog

class CrashyAssetEditor(TagEditor):
	pass

class ShotformTagEditor(TagEditor):
	pass