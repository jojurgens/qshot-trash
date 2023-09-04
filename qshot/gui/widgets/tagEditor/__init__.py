from __future__ import print_function, absolute_import
NEW = True

if NEW:
	KENNETHCRASH = False #'dev' not in __file__.lower()
	BETA1 = True

	from qshot.constants import TAG_SEPARATOR as SEPARATOR
	##from .tagEditor import TagEditor1, Completer, TagColumn1, AssetColumn, TagCompleter, application_refreshTagWidgets
	from .tagEditor4 import TagEditor4, TagColumn4, TagCompleter4, AssetColumn
	from .tagdialog import showTagDialog, TagDialog

	##if KENNETHCRASH:
	##	class CrashyAssetEditor(TagEditor1):
	##		pass
	##else:
	class CrashyAssetEditor(TagEditor4):
		pass

	class ShotformTagEditor(TagEditor4):
		pass

	##if BETA1:
	TagEditor1 = TagEditor4
	TagColumn1 = TagColumn4
else:
	"""
	TagEditor1 is the old version that\s been used almost everywhere up til now

	TagEditor4 is a refactor, but we got some bad Qt crashes with, so it's partially disabled

	Please see shotform_assetboxes.py for some leftover code
	"""
	KENNETHCRASH = True #'dev' not in __file__.lower()
	BETA1 = True

	from qshot.constants import TAG_SEPARATOR as SEPARATOR
	from .tagEditor import TagEditor1, Completer, TagColumn1, AssetColumn, TagCompleter, application_refreshTagWidgets
	from .tagEditor4 import TagEditor4, TagColumn4, TagCompleter4
	from .tagdialog import showTagDialog, TagDialog

	if KENNETHCRASH:
		class CrashyAssetEditor(TagEditor1):
			pass
	else:
		class CrashyAssetEditor(TagEditor4):
			pass

	class ShotformTagEditor(TagEditor4):
		pass

	if BETA1:
		TagEditor1 = TagEditor4
		TagColumn1 = TagColumn4