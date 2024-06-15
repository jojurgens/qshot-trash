import sys
import os
import unittest
sys.path.insert(1, os.path.abspath(__file__).split('tests')[0])
from qshot.editorial.subtitling.tests import *

if __name__ == '__main__':
	unittest.main()