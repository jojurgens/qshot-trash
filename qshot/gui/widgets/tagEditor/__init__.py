from __future__ import absolute_import

"""
TagEditor1 is the old version that\s been used almost everywhere up til now.
Completely disabled since September 5, 2023

TagEditor4 is a refactor, but we got some bad Qt crashes with, so it's partially disabled

Please see shotform_assetboxes.py for some leftover code
"""
OLD = False

if OLD:
	# Evil old tagEditor. Disabled since September 5, 2023
	import os
	import qshot
	RESTORE_THIS_CRAP = True #'dev' in __file__.lower() or qshot._MAC or qshot._FAKE_MAC
	KENNETHCRASH = not RESTORE_THIS_CRAP
	BETA1 = not RESTORE_THIS_CRAP

	from qshot.constants import TAG_SEPARATOR as SEPARATOR # type: ignore
	from .tagEditor import TagEditor1, Completer, TagColumn1, AssetColumn, TagCompleter, application_refreshTagWidgets # type: ignore
	from .tagdialog import showTagDialog, TagDialog # type: ignore

	if RESTORE_THIS_CRAP:
		from .tagEditor import TagEditor1 as TagEditor4, TagColumn1 as TagColumn4, TagCompleter as TagCompleter4 # type: ignore
	else:
		from .tagEditor4 import TagEditor4, TagColumn4, TagCompleter4 # type: ignore


	if KENNETHCRASH or RESTORE_THIS_CRAP:
		class CrashyAssetEditor(TagEditor1):
			pass

		class ShotformTagEditor(TagEditor1):
			pass
	else:
		class CrashyAssetEditor(TagEditor4):
			pass

		class ShotformTagEditor(TagEditor4):
			pass

	if BETA1:
		TagEditor1 = TagEditor4
		TagColumn1 = TagColumn4

else:
	RESTORE_THIS_CRAP = False
	KENNETHCRASH = False #'dev' not in __file__.lower()
	BETA1 = True
	from .tagEditor import application_refreshTagWidgets

	from qshot.constants import TAG_SEPARATOR as SEPARATOR
	from .tagEditor4 import TagEditor4, TagColumn4, TagCompleter4, AssetColumn
	from .tagdialog import showTagDialog, TagDialog

	class CrashyAssetEditor(TagEditor4):
		pass

	class ShotformTagEditor(TagEditor4):
		pass

	##if BETA1:
	TagEditor1 = TagEditor4
	TagColumn1 = TagColumn4
