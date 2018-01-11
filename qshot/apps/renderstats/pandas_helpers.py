import os, sys
import pandas as pd, matplotlib.pyplot as plt, numpy as np

CSV_FILE = r"n:\elias\.config\qube_facts.csv"

def get_jobtype(x):
    if 'main' in x:
        return 'main'
    elif 'still' in x:
        return 'still'
    elif 'water' in x:
        return 'water'
    else:
        return 'other'

def read_csv():
    df = pd.read_csv(CSV_FILE)
    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
    df['projectname'] = df['job_name'].map(lambda x: x.split(':')[0])
    df['shotname']    = df['job_name'].map(lambda x: x.split(' ')[1][:13])
    df['seqname']     = df['job_name'].map(lambda x: x.split(' ')[1][:6])
    df['username']    = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
    df['layertype']   = df['job_name'].map(get_jobtype)
    return df

def make_dataframe(mainonly=False, bgonly=False,
                   start_week='', end_week='',
                   start_date='', end_date=''):
    df = read_csv()
    #df = df.rename(index=str, columns={"shotname": "ShotCount",
    #                                   "frames": "Frames",
    #                                   'work_avg':'Avg/frame'})
    if start_week:
        df = df[df['week'] >= start_week]
    if end_week:
        df = df[df['week'] <= end_week]
    if start_date:
        df = df[df['completed']>=start_date]
    if end_date:
        df = df[df['completed']>=start_date]

    if mainonly:
        df = df[df['job_name'].str.contains('main')]
    elif bgonly:
        df = df[~df['job_name'].str.contains('main')]

    df = df[df['frames'] > 1]
    df = df[df['work_avg'] > 1]
    df = df[df['work_avg'] < 21700]
    return df

def make_pivot(df, index, values=None,
               mainonly=False, bgonly=False,
               start_week='', end_week='',
               aggfunc=None):
    if not df:
        df = make_dataframe(mainonly=mainonly, bgonly=bgonly,
                           start_week=start_week, end_week=end_week)
    if not aggfunc:
        aggfunc = {'work_avg': np.mean,
                   'frames': np.sum,
                   'shotname': 'count'}
    piv = pd.pivot_table(df, index=index,
                         values=values,
                         aggfunc=aggfunc).round({'work_avg':1})
    return piv

if __name__=='__main__':
    piv = make_pivot(None, 'week', ['work_avg', 'shotname', 'frames'])
    piv.index.rename('Week', inplace=True)
    piv.columns = ['Avg/frame','ShotCount','Frames']
    print piv