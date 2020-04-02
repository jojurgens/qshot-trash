#!C:/Python27/python.exe
#
# Copyright 2016 Pixar
#
# Licensed under the Apache License, Version 2.0 (the "Apache License")
# with the following modification; you may not use this file except in
# compliance with the Apache License and the following modification to it:
# Section 6. Trademarks. is deleted and replaced with:
#
# 6. Trademarks. This License does not grant permission to use the trade
#    names, trademarks, service marks, or product names of the Licensor
#    and its affiliates, except as required to comply with Section 4(c) of
#    the License and to reproduce the content of the NOTICE file.
#
# You may obtain a copy of the Apache License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the Apache License with the above modification is
# distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied. See the Apache License for the specific
# language governing permissions and limitations under the Apache License.
#

from __future__ import print_function

import os, sys
import argparse
MAYA = 'maya' in sys.executable
if not MAYA:
	sys.path.append(r'C:\qvisten_pipeline\usd')
	os.environ['PXR_PLUGINPATH_NAME'] = (r'S:\pipeline\usd\win64\arnold-usd\arnold-usd_0.1.1\plugin\hdArnold\resources;'
                                         r'C:\Program Files\Pixar\RenderManProServer-22.6\lib\usd\hd\resources')
	os.environ['PATH'] = os.environ['PATH'] + (r';S:\pipeline\usd\win64\usd-core\usd_19.11\lib;'
                                               r'S:\pipeline\usd\win64\usd-core\usd_19.11\bin;'
                                               r'C:\qvisten_pipeline\arnold\2019_64\mtoa_4.0.2_q002\bin')

	##if r'C:\qvisten_pipeline\U2SD\plugins' not in sys.path:
	##	sys.path.append(r'C:\qvisten_pipeline\USD\plugins')
	##	sys.path.append(r'C:\qvisten_pipeline\USD\usd_19.11\lib\python')

import pxr.Usdviewq as Usdviewq
import qshot
from qshot.qt import QtGui, mayaWindow
from qshot.qt import QtGui as QtWidgets

from pxr.Usdviewq.common import Timer
from pxr.Usdviewq.appController import AppController

APP = None

class Launcher(Usdviewq.Launcher):
	def LaunchPreamble(self, arg_parse_result):
		"""
		Override the original method, in order to avoid applying UsdView's
		stylesheet, which clashes with QShot's
		"""
		# Initialize concurrency limit as early as possible so that it is
		# respected by subsequent imports.
		from pxr import Work
		Work.SetConcurrencyLimitArgument(arg_parse_result.numThreads)

		if arg_parse_result.clearSettings:
			AppController.clearSettings()

		# Find the resource directory
		resourceDir = os.path.dirname(os.path.realpath(Usdviewq.__file__)) + "/"

		# Create the Qt application
		app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv) # qshot

		# Apply the style sheet to it - NO, DON'T!
		##sheet = open(os.path.join(resourceDir, 'usdviewstyle.qss'), 'r')
	##
		### Qt style sheet accepts only forward slashes as path separators
		##sheetString = sheet.read().replace('RESOURCE_DIR',
		##                                   resourceDir.replace("\\", "/"))
		##app.setStyleSheet(sheetString)

		contextCreator = lambda usdFile: self.GetResolverContext(usdFile)
		appController = AppController(arg_parse_result, contextCreator)

		return (app, appController)

def init(filepath=r"N:\kutoppen2\asset\char\bernt\look\__default\v002\bernt_look.usd",
         minimal=False):
	global APP
	if APP is None:
		_orig_sys_argv = sys.argv
		sys.argv = ['', filepath]

		launcher = Launcher()
		parser = argparse.ArgumentParser(prog=sys.argv[0],
                                         description=launcher.GetHelpDescription())

		launcher.RegisterPositionals(parser)
		launcher.RegisterOptions(parser)
		arg_parse_result = launcher.ParseOptions(parser)
		launcher.ValidateOptions(arg_parse_result)
		#launcher.__LaunchProcess(arg_parse_result)
		(qapp, appController) = launcher.LaunchPreamble(arg_parse_result)
		APP = appController
		sys.argv = _orig_sys_argv
	if minimal:
		APP._toggleViewerMode()
		for w in ('frameField frameLabel playButton'
                  ' redrawOnScrub stepSize stepSizeLabel frameSlider rangeBegin'
                  ' rangeEnd stageBegin stageEnd').split(' '):
			getattr(APP._ui, w).hide()
	return APP

if __name__ == '__main__':
	if MAYA:
		parent = mayaWindow()
	else:
		qapp = QtGui.QApplication([])
		parent = None

	widget = QtGui.QWidget(mayaWindow())
	lay = QtGui.QHBoxLayout(widget)
	widget.setLayout(lay)
	lay.addWidget(QtGui.QPushButton('button'))

	usdapp = init(minimal=True)
	isinstance(usdapp, AppController)

	lay.addWidget(usdapp._mainWindow)

	widget.show()
	if not MAYA:
		import qshot.qt.style
		qshot.qt.style.applyQshotStyle(widget)
		qapp.exec_()