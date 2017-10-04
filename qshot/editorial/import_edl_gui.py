import os, sys

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot.lib.spyder.formlayout as formlayout


if __name__ == "__main__":
	main = [('PROJECT', 'kutoppen'),
		    ('SEQUENCE', 'q001.0'),
		    ('VERSION', 'animatic_v001'),
		    ('ROOT', [0, 'N:','P:','G:','S:'])]

	overrides = [('PROJECTDIR',    r'ROOT\PROJECT'),
		         ('Import Folder', r'PROJECTDIR\editorial\qshot_import\SEQUENCE_animatic_v001'),
		         ('Movie Path',    r'PROJECTDIR\editorial\qshot_import\SEQUENCE\SEQUENCE_VERSION.edl'),
		         ('Audio Path',    r'PROJECTDIR\editorial\qshot_import\SEQUENCE\SEQUENCE_VERSION.wav'),
		         ('Edl Path',      r'PROJECTDIR\editorial\qshot_import\SEQUENCE\SEQUENCE_VERSION.edl'),
		         ('Shot Mov Path', r'PROJECTDIR\editorial\qshot_import\SEQUENCE\SEQUENCE_VERSION.edl'),
		         ('Audio Output',  r'PROJECTDIR\editorial\sequences\SEQUENCE\animatic\SHOT_VERSION.wav')]
	data = [(main, 'Main', ("Please edit the values for project, sequence and version.\n"
		                    "The remaining values will be filled automatically, unles you change the values in the 'Overrides' tab"),),
		    (overrides, 'Overrides', 'The following only need to be changed when overriding the default template:                        ')]

	def apply_test(*x):
		print(x)

	fedit(data, title="Import Sequence",
		  comment=("Please edit the values for project, sequence and version.\n"
		           "The remaining values will be filled automatically"),
		  apply=apply_test)