import os, sys
import rv.rvtypes as types
import rv.commands as commands

from rv.rvtypes import *
from rv.commands import *
from rv.extra_commands import *

class PyMyStuffMode(MinorMode):

	def wing(self, event):
		if 'Wing' not in sys.path[-1]:
			for version in ('5.0', '4.1.13.1', '4.1.9-1', '4.1'):
				if os.path.exists(r'C:\Program Files (x86)\Wing IDE '+version):
					sys.path.append(r'C:\Program Files (x86)\Wing IDE '+version)
					print (r'C:\Program Files (x86)\Wing IDE '+version)
					break
				else:
					raise OSError('could not find Wing install folder')

		import wingdbstub
		wingdbstub.Ensure()
		print 'wing' # , 19,42,70]

	def markAnnotatedFrames(self, event):
		for f in findAnnotatedFrames():
			markFrame(f, True)

	def exportAnnotatedFrames(self, event):
		annotatedFrames = findAnnotatedFrames()
		for f in annotatedFrames:
			setFrame(f);
			print f
			redraw()
			exportMarked('n:/kukballe.%i.jpg'%f)

		"""
mu = "require rvui; rvui.exportAnnotatedFrames(nil);"
runtime.eval(mu, [])

"C:/Program Files/Tweak/RV-4.0.10-64/bin/rvio_hw.exe"  "N:/pikk.rv" -in 19 -out 22 -v -vv -o "N:/22rulleAANNO.png"
"C:/Program Files/Tweak/RV-4.0.10-64/bin/rvio_hw.exe"  "N:/pikk.rv" -v -vv -o "N:/22rulleAANNO.png"
"C:/Program Files/Tweak/RV-4.0.10-64/bin/rvio_hw.exe"  "N:/pikk.rv" -v -vv -o "N:/22rulleAANNO.png"
		"""

		"""
		"C:/Program Files/Tweak/RV-4.0.10-64/bin/rvio_hw.exe" [ "N:/pikk.rv", "-t", "19,42,70" ]  -o "N:/rulletrappen/footage/sad###.jpg"
		"""
	def saveAnnotationShit(self, event):
		frames = findAnnotatedFrames()
		command = (r'C:/Program Files/Tweak/RV-4.0.10-64/bin/rvio_hw.exe '
		           '["-v", "-err-to-out", '
		            '"N:/rulletrappen/footage/temp_0_1.rv", '
		            '"-o", "N:/rulletrappen/footage/skrap.#####.png", '
		            '"-t", "%s"] 1 ' % '.'.join(map(str, frames)))
		import subprocess
		process = subprocess.Popen(command, shell=True)
		print process.communicate()



	def slower(self, event):
		setFPS(fps() * 1.0/1.5)
		displayFeedback("%g fps" % fps(), 2.0);

	def __init__(self):
		MinorMode.__init__(self)
		self.init("py-mystuff-mode",
		          [  ],
		          None,
		          [ ("MyStuff",
		             [ ("Start Wing IDE", self.wing, "alt W", None),
		               ("Mark Annotated Frames", self.markAnnotatedFrames, None, None),
		               ("Export Annotated Frames", self.exportAnnotatedFrames, None, None),
		               ("Export Annotations", self.saveAnnotationShit, None, None),] )] )
"""
("key-down-->", self.faster, "speed up fps"),
("key-down--<", self.slower, "slow down fps")
"""
def createMode():
	return PyMyStuffMode()