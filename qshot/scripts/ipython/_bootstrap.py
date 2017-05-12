# import required modules
import sys
import pandas as pd
import numpy as np
from ipywidgets import interact,IntRangeSlider,Dropdown,Checkbox,Button,Layout
sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
import qshot
print 'Qshot', qshot.__detailed_version__
print qshot.ROOT