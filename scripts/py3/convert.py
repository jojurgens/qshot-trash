# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys
import os

import init
init.add_to_syspath()

from qshot import Path

_CONVERT_PROTECTED = [__file__,
                      r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\_all.py']

# to access function to patch
import lib2to3.refactor
# actual main
import libmodernize.main
# convert str to list of args, not mandatory
import shlex
# patch problematic function, as suggested by @mfripp
def doober(x):
	return x
lib2to3.refactor._to_system_newlines = doober
#args = shlex.split("-w -n src")  # prepare args
#libmodernize.main.main(args)  # pass args to main, equivalent of running cmdline tool
import lib2to3.fixes
# repair
# c:\qvisten_pipeline\qshot-dev\qshot\sql\events.py
import libfuturize.fixes.fix_print_with_import

LF = '\n'
CRLF = '\r\n'
CR = '\r'





def convert_py23(files, fixers=''):
	import os
	for f in files:
		if f.lower() not in _CONVERT_PROTECTED:
			# C:\Python27\Lib\site-packages\libfuturize\main.py

			# "Each FIX specifies a transformation; default: all.\nEither use '-f
			# division -f metaclass' etc. or use the fully-qualified module name: '-f
			# lib2to3.fixes.fix_types -f libfuturize.fixes.fix_unicode_keep_u'
			#fixes = ''.join([ ' -f %s '%x for x in (#'libfuturize.fixes.fix_raise',
			#                                        #'lib2to3.fixes.fix_except',
			#                                        #'lib2to3.fixes.fix_raise',
			#                                        'libfuturize.fixes.fix_print_with_import',
			#                                        #'libfuturize.fixes.fix_basestring')]
			#                                        )])
			if isinstance(fixers, basestring):
				fixers = [fixers]
			fixers_str = ''.join([ ' -f %s '%x for x in fixers])
			command = (' --no-diffs'
					   ' --nobackups'
					   ' {fixers_str} -w "{f}"').format(**locals())
			args = shlex.split(command)
			print(command)
			print(args)

			with open(f, 'U') as fo:
				line = fo.read()
				FUCK1 = fo.newlines
				if line.endswith(CRLF):
					newlines1 = CRLF # fo.newlines
				elif line.endswith(CR):
					newlines1 = CR # fo.newlines
				elif line.endswith(LF):
					newlines1 = CRLF # fo.newlines

			libmodernize.main.main(args)

			fixlines = False
			with open(f, 'U') as fo:
				line = fo.read()
				FUCK2 = fo.newlines
				if line.endswith(CRLF):
					newlines2 = CRLF
				elif line.endswith(CR):
					newlines2 = CR # fo.newlines
				elif line.endswith(LF):
					newlines2 = CRLF # fo.newlines

		if FUCK1 != FUCK2:
			with open(f, 'r') as fo:
				text = fo.read()
			with open(f, 'wb') as fo:
				if FUCK1==('\n', '\r\n'):
					FUCK1 = '\r'
				if FUCK1 is None:
					FUCK1 = FUCK2
				fo.write(text.replace(FUCK2, FUCK1))


if __name__=='__main__':
	files = r"""C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\packages\qload\projectfile\projectfile_page.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\apps\moviedrop\_work\imseq_fast.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\config\configfuck.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\config\__init__.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\skattefunn\page\skattefunn_config.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\task\__init__.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\explorer\explorer_widget.py.REMOTE.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\gui\__main__.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\audio.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\commands.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\create_shot.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\gui.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\menus.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\playback.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\playlist.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\publish_shots\publish_shots_old.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\scene\sceneState.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\screengrab.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\sequencer.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\sequencer_setup.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\shotPlaylistPanel.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\programs\maya\_events.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid3\toolbar - buttonLabels test.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\projexui\projex\decorators.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\projexui\projex\sorting.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\projexui\projex\text.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\_ipython.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\resources\deprecated\render_page\qube\extract_jobinfo.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\coverage\coverage_main_gui.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\coverage\coverage_unittests.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\csv_bunny\import_csv.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_test_sql_schema.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_trash\speedtests--benchmark_query limit.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_trash\speedtests--connect.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_trash\speedtests.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_trash\_test_linked_task_grouping.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\tests\_trash\_tst_sql_model__events.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\copy_file_speedtest.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\editorial\qcut_deprecated.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\gui\page_deprecated.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\build_reel_gui.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\build_reel_old.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\kutoppen_build_hiero.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\startup\copyPathToClipBoard.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\startup\frameTools.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\startup\getPythonSelection.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\startup\init.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\startup\ThumbnailExportTask.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\_crapshit\_hiero_qshot.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\hiero\_scratch.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\jupyter\kutoppen_renderstats\pandas_helpers.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\jupyter\plot.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\jupyter\qube_statistics2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\maintenance\fix_version_link_errors.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\maintenance\maintenance_2_6_x.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\maintenance\maintenance_unsupported.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\export.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\gui.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\imseq.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\imseq_fast.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\moviedrop.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\outputlog_window.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\moviedrop\moviedrop2\rvio_qthread.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\msproject\lib.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\msproject\object_types\_task_properties.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\ms_project_sync\app.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\ms_project_sync\create.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\ms_project_sync\maintenance.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\msproject\ms_project_sync\test.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\page-cut\cut_page.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\page-smcuts\audioplay.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\programs-qube\qube_statistics2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\programs-qube\_qube_jobinfo2-orig-class.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\projects\elias_setup_maya_scene.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qcut\cutlist_refactor.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\delegates_filmstrip_deprecated.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\delegates_filmstrip_oldslow.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\deprecated_2017.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\deprecated_2018_delegates.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\model_docstrings.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qgrid\qgrid_demo.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qsnap\snapshot_widget.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qt\threads\threads_test.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\qt\window2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\schedule\export_qshot_asset_csv.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\schedule\export_qshot_shot_csv.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\schedule\set_bid_days.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\shitgun\sg_sync.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\shitgun\sg_sync2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\commands.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\cuts.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\db_maintenance.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\export_audio.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\export_audio2.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\footage\move_takes.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\footage\refresh_take_data.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\qtake-1.0\open_qtake_stuff.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\qtake-1.0\window_old.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\raw_to_exr\convert_frame.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\raw_to_exr\convert_frames.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\raw_to_exr\raw_to_exr__goretex.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\raw_to_exr\raw_to_exr__hakkepilot.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\set_main_take.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\version_check.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\xsheeet_extract_dialog.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\sm\xsheet.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail\deprecated-2018.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail\deprecated_2014-16.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\check_thumbnails_db.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\move_thumbnails_attachments.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\thumbnail_db_check.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\thumbnail_db_json.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\thumbnail_db_table.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\thumbnail_maintenance\_very_old_cleanup.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\timing_trash.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\deprecated\_check_import_timing.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\pillow_qt.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\widgets\frameplayer.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\widgets\qt_classes.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\widgets\resizableWidget.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\widgets\resizableWidget_allDirections.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\widgets\tearoffWidget.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\wordwrap.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\_patch\PyQt5_QWidgets.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\qt\_patch\PySide2_QWidgets.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\sqla\schema_helpers.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\sqla\sql_playground.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\swagger\app.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\web\django\mysite\settings.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\web\django\qshot1\apps.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\_trash1\deadbeat_getstatus.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\_trash1\fakemomme.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\_trash1\montage test.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\_trash1\sm clean columns.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\work\_trash1\subpriocess access denied test.py""".split('\n')
	convert_py23(files, 'libfuturize.fixes.fix_print_with_import')
