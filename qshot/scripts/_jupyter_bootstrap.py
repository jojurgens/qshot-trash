import sys
import pandas as pd
from ipywidgets import interact,IntRangeSlider,Dropdown,Checkbox,Button,Layout
import qshot

import qshot.programs.qube.pandas_pivot as qbpiv
df, QubePivotTable, plot_weeks = qbpiv.df, qbpiv.QubePivotTable, qbpiv.plot_weeks
WeekPivotTable, plot_weeks, plot  = qbpiv.WeekPivotTable, qbpiv.plot_weeks, qbpiv.plot
shot_pivot = qbpiv.shot_pivot
print sys.executable
print 'Qshot', qshot.__detailed_version__