# import required modules

import pandas as pd
import numpy as np
#from ipywidgets import interact,IntRangeSlider,Dropdown,Checkbox,Button,Layout
import qshot
print 'Qshot', qshot.__detailed_version__
print qshot.ROOT

import os, sys
sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')

from qshot.scripts.ipython._bootstrap import pd, np, qshot
CSV = r'n:\elias\.config\agendas.csv'

df = pd.read_csv(CSV)
df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
df['projectname'] = df['job_name'].map(lambda x: x.split(':')[0])
df['shotname'] = df['job_name'].map(lambda x: x.split(' ')[1][:13])
df['seqname']  = df['job_name'].map(lambda x: x.split(' ')[1][:6])
df['username'] = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())

from fnmatch import fnmatch
import sys
sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
import qb
jobs = qb.jobinfo(status=['blocked', 'pending','running'])

jobs1 = [j for j in jobs if fnmatch(j['name'], 'elias*main*arnold*')]
print 'elias main pending ', sum([job['todotally']['pending']  for job in jobs1])
print 'elias main blocked ', sum([job['todotally']['blocked']  for job in jobs1])
print 'elias main waiting ', sum([job['todotally']['waiting']  for job in jobs1])
print 'elias main running ', sum([job['todotally']['running']  for job in jobs1])
print 'elias main failed  ', sum([job['todotally']['failed']   for job in jobs1])
print 'elias main killed  ', sum([job['todotally']['killed']   for job in jobs1])
print 'elias main complete', sum([job['todotally']['complete'] for job in jobs1])
print

jobs2 = [j for j in jobs if fnmatch(j['name'], 'elias*arnold*') and 'main' not in j['name']]
print 'elias extra pending ', sum([job['todotally']['pending']  for job in jobs2])
print 'elias extra blocked ', sum([job['todotally']['blocked']  for job in jobs2])
print 'elias extra waiting ', sum([job['todotally']['waiting']  for job in jobs2])
print 'elias extra running ', sum([job['todotally']['running']  for job in jobs2])
print 'elias extra failed  ', sum([job['todotally']['failed']   for job in jobs2])
print 'elias extra killed  ', sum([job['todotally']['killed']   for job in jobs2])
print 'elias extra complete', sum([job['todotally']['complete'] for job in jobs2])
print


jobs3 = [j for j in jobs if fnmatch(j['name'].lower(), 'olsen*arnold*')]
print 'olsen pending ', sum([job['todotally']['pending']  for job in jobs3])
print 'olsen blocked ', sum([job['todotally']['blocked']  for job in jobs3])
print 'olsen waiting ', sum([job['todotally']['waiting']  for job in jobs3])
print 'olsen running ', sum([job['todotally']['running']  for job in jobs3])
print 'olsen failed  ', sum([job['todotally']['failed']   for job in jobs3])
print 'olsen killed  ', sum([job['todotally']['killed']   for job in jobs3])
print 'olsen complete', sum([job['todotally']['complete'] for job in jobs3])
                                                                               