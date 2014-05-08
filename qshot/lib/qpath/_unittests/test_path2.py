#!/usr/bin/python
# -*- coding: utf-8-*-
import os
import unittest
import doctest
from random import randint
from qlib.unittests import raises, run_test
from qpath import Path, PathStr

testfiles = Path.gettempdir()

class test_WalkList(unittest.TestCase):

	def test_listdir(self):
		files = ['a.exr', 'b.exr', 'c.exr',
				 'a.png', 'b.png', 'c.png',
				 'a.jpg', 'b.jpg', 'c.jpg']
		os_listdir = os.listdir
		os.listdir = lambda x: files
		assert os.listdir('x') == files

		x = Path().listdir()
		assert Path().listdir(fast=True) == ['./'+f for f in files]
		assert Path().listdir() == [Path('./'+f) for f in files]
		assert Path().listdir('*a*', fast=True) == [u'./a.exr', u'./a.jpg', u'./a.png']
		assert Path().listdir(['*a*', 'b*'], fast=True) == [u'./a.exr', u'./a.jpg', u'./a.png',
				                                            u'./b.exr', u'./b.jpg', u'./b.png']

		assert Path().listdir('*a*', 'jpg', fast=True)         == [u'./a.jpg']
		assert Path().listdir('*a*', ['jpg','exr'], fast=True) == [u'./a.exr', u'./a.jpg']
		assert Path().listdir(['*a*','b*'], 'jpg', fast=True)  == [u'./a.jpg', u'./b.jpg']
		assert Path().listdir(['*a*','b*'], ['jpg','exr'], fast=True) ==[u'./a.exr', u'./a.jpg', u'./b.exr', u'./b.jpg']
		os.listdir = os_listdir



def main(cover):
	if cover:
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()


	run_test(test_WalkList)

	if cover:
		cov.stop()
		cov.html_report(directory=cov_dir)
		# WHAT IN FUCKS NAME. SERIOUS BUG, MAN!!!
		#os.startfile(cov_dir / '/_scripts_jjscripts_beta_qbrain_files_path.html')
		os.startfile(str(cov_dir) + '/_scripts_jjscripts_beta_qbrain_files_path.html')


if __name__=='__main__':
	main(0)

