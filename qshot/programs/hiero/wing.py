'''Set up WingIDE as Python debugger'''
import os, sys
##try:
##    import wingdbstub
##except:
sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
import wingdbstub

Ensure = wingdbstub.Ensure
Ensure()