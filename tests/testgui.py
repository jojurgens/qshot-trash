# -*- coding: utf-8-*-
import os,sys
os.environ['QSHOT_SQLITE'] = 'True'
sys.path.insert(0, os.path.dirname(__file__))
import qshot
qshot.qshot()