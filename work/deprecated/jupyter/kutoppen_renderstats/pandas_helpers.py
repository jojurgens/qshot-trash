from __future__ import print_function
import os, sys
import pandas as pd
import numpy as np
#, matplotlib.pyplot as plt, numpy as np
CSV_FILE = r"n:\elias\.config\qube_facts.csv"

def __get_jobs():
    QUERY = """
    SELECT job_name AS JobName,
        DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d') AS 'Completed',
        SUM(`work_count`) AS 'Frames',
        CAST(((`cpu_seconds` / work_count) / 60) AS UNSIGNED) AS 'Avg/frame',
        COUNT(job_id) AS 'JobCount'
    FROM job_fact
    WHERE job_id > 187455 AND `cpu_seconds`>0
    AND job_name LIKE 'kutoppen%arno%'
    AND DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d') >= '2017-12-15'
    GROUP BY job_name
    ORDER BY job_timecomplete""".replace('%','%%')

    from sqlalchemy import create_engine
    url = database_config._get('_mysql_url').split('/qshot')[0]+'/pfx_dw' # outdated 2018-10-27!
    engine = create_engine(url)
    df = pd.read_sql_query('SELECT * FROM job_fact LIMIT 100', engine)
    df = pd.read_sql_query(QUERY, engine)
    return cleanup(df)

def cleanup(df):
    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
    df['projectname'] = df['JobName'].map(lambda x: x.split(':')[0])
    df['shotname']    = df['JobName'].map(lambda x: x.split(' ')[1][:13])
    df['seqname']     = df['JobName'].map(lambda x: x.split(' ')[1][:6])
    df['username']    = df['JobName'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
    df['layertype']   = df['JobName'].map(get_jobtype)
    return df

def get_jobtype(x):
    #print x
    if 'main' in x:
        return 'main'
    elif 'still' in x:
        return 'still'
    elif 'water' in x:
        return 'water'
    else:
        return 'other'

if __name__=='__main__':
    get_jobs()

def read_csv():
    df = pd.read_csv(CSV_FILE)
    return cleanup(df)

def cleanup(df):
    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
    df['projectname'] = df['JobName'].map(lambda x: x.split(':')[0])
    df['shotname']    = df['JobName'].map(lambda x: x.split(' ')[1][:13])
    df['seqname']     = df['JobName'].map(lambda x: x.split(' ')[1][:6])
    df['username']    = df['JobName'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
    df['layertype']   = df['JobName'].map(get_jobtype)
    return df

def __make_dataframe(mainonly=False, bgonly=False,
                   start_week='', end_week='',
                   start_date='', end_date=''):
    df = qbpiv.read_csv()
    df = df.rename(index=str, columns={"shotname": "ShotCount",
                                       "frames": "Frames",
                                       'work_avg':'Avg/frame'})
    if start_week:
        df = df[df['week'] >= start_week]
    if end_week:
        df = df[df['week'] <= end_week]
    if start_date:
        df = df[df['completed']>=start_date]
    if end_date:
        df = df[df['completed']>=start_date]

    if mainonly:
        df = df[df['JobName'].str.contains('main')]
    elif bgonly:
        df = df[~df['JobName'].str.contains('main')]

    df = df[df['Frames'] > 1]
    df = df[df['Avg/frame'] > 1] # work_avg
    df = df[df['Avg/frame'] < 21700]
    return cleanup(df)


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
    if df is None:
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
    print(piv)