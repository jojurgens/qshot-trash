import time
from qshot.lib.dicts import sdict
import qshot.apps.qcut.projectpaths.jinpath as jinpath
from qshot.lib.qpath import Path

class Paths(object):
	def __init__(self):
		self.edit_paths = None

	def set_edit_paths(self, **kwargs):
		tm = time.time()
		#print 'Import EditPaths in %s seconds' % round(time.time()-tm, 4)
		tm = time.time()
		self.edit_paths = jinpath.EditPaths(**kwargs)

	def get_edit_paths(self, placeholder_strings=True, **kwargs):
		if not self.edit_paths:
			self.set_edit_paths(**kwargs)
		#if not placeholder_strings:
		return self.edit_paths



if __name__=='__main__':
	'''
	self.edit_paths = jinpath.EditPaths(
				projectname = 'solan',
				project_type = 'feature',
				seq_based = True,
				projectdir = 'N:/solan/',
				SEQ_NAME = 'SEQ_NAME',
				shotname = 'SHOT_NAME',
				step = 'animatic',
				imseq_separator = '_'
			)
	'''
	pp = Paths().get_edit_paths('q019.0', 'q019.0_s001.0', 0)
	123