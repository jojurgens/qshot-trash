#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys
import unittest

os.environ['QSHOT_TEST_DB'] = '1'

sys.path.insert(0, os.path.dirname(__file__))
import _bootstrap
_bootstrap.unittesting_bootstrap(sqlite=False)
##_setup_testdata.create_current_user()
sys.path.pop(0)

import qshot.sql.model as m

class test_Naming_Validators(unittest.TestCase):

	def test_change_projectname_on_children(self):
		prj = m.Project(code='unittest', name=u'Øl i Bøtte')
		#prj.add_to_session()
		shot  = m.Shot('s001', project=prj)
		asset = m.Asset('thing', project=prj)

		self.assertEqual(shot.projectname,  'unittest')
		self.assertEqual(asset.projectname, 'unittest')

		prj.code  = 'megaGigaTest'
		self.assertEqual(shot.projectname,  'megaGigaTest')
		self.assertEqual(asset.projectname, 'megaGigaTest')

	def test_change_seqname_on_seq_children(self):
		prj = m.Project(code='unittest')
		seq = m.Sequence('seq1', project=prj)

		task     = m.Task('seq1_anim', sequence=seq)
		shot     = m.Shot('shot1', sequence=seq)
		take     = m.Take('take1', sequence=seq)
		version1 = m.Version('version1', shot=shot)
		version2 = m.Version('version2', shot=shot, sequence=seq)

		assert shot.seqname == take.seqname == 'seq1'
		version1.seqname == ''
		version2.seqname == 'seq1'

		seq.code = 'foo'

		self.assertEqual(task.code,       'foo_anim')
		self.assertEqual(shot.seqname,    'foo')
		self.assertEqual(take.seqname,    'foo')
		self.assertEqual(version1.seqname, None)
		self.assertEqual(version2.seqname, 'foo')

	def test_change_shotname_on_shot_children(self):
		shot     = m.Shot('shot1')
		task     = m.Task('shot1_anim', shot=shot)
		#note     = m.Note('take1', shots=[shot])
		cutitem  = m.CutItem('cut1', shot=shot)
		version  = m.Version('version1', shot=shot)

		assert cutitem.shotname == version.shotname == 'shot1'

		shot.code = 'foo'

		self.assertEqual(task.code,       'foo_anim')
		self.assertEqual(cutitem.shotname,    'foo')
		self.assertEqual(version.shotname, 'foo')

if __name__=='__main__':
	unittest.main()