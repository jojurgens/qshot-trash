import os
import pandas as pd, matplotlib.pyplot as plt, numpy as np
from ipywidgets import interact, interactive, fixed, interact_manual,IntRangeSlider
from ipywidgets import IntRangeSlider, Dropdown
import ipywidgets as widgets

CSV = r"n:\elias\.config\qube_facts.csv"
WEEKS = [5,12]


pivot = {'values': ['work_avg', 'frames'], # 'cpu_avg','cpu_hours', 
         'aggfunc': {'work_avg':np.mean,
                     #'cpu_avg':np.mean,
                     'frames':np.sum, 
                     #'cpu_hours':np.sum
                     }}

pivot_args2 = {'values': ['work_avg', 'frames'],
               'aggfunc': {'work_avg':np.mean,
                           'frames': np.sum, }}


def read_csv():
    df = pd.read_csv(CSV)
    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
    df['shotname'] = df['job_name'].map(lambda x: x.split(' ')[1][:13])
    df['seqname']  = df['job_name'].map(lambda x: x.split(' ')[1][:6])
    df['username'] = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
    return df

##def __read_db():
##    import sys
##    sys.path.append(r'c:\qvisten_pipeline\qshot')
##    sys.path.append(r'c:\qvisten_pipeline\qshot\external\sqlalchemy')
##    import database_config as dbc
##    from sqlalchemy import create_engine
##    engine = create_engine(dbc.mysql_url)
##    cnx = pd.io.sql.connect(host=dbc.mysql_hostname,
##                            user=dbc.mysql_user,
##                            password=dbc.mysql_password,
##                            database='pfx_status')
##    querystr = """
##    SELECT
##        WEEK(DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d')) AS 'week',
##        job_id,
##        `job_name`,
##        `cpu_seconds`/60/60 AS 'cpu_hours',
##        `work_count` AS frames,
##        (`cpu_seconds` / work_count) / 60 AS cpu_avg,
##        `worktime_avg`/60 AS 'work_avg',
##        DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d') AS 'completed'
##    FROM job_fact
##    WHERE job_id > 148203
##    AND `cpu_seconds`>0
##    AND job_name LIKE 'elias%main%arno%'""".strip().replace('\t', ' ')
##    df = pd.read_sql_query(querystr, engine)
##
##    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
##    df['shotname'] = df['job_name'].map(lambda x: x.split(' ')[1][:13])
##    df['seqname']  = df['job_name'].map(lambda x: x.split(' ')[1][:6])
##    df['username'] = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
##
##    return df

df = read_csv()

class QubePivotTable(object):

    def __init__(self, pivot_columns, slider_columns, week=None, show=True):
        self.options = {}
        self.pivot_columns = pivot_columns
        self.slider_columns = slider_columns
        for k in slider_columns:
            if k not in pivot_columns:
                min,max = self.max_column_value(k)
                self.options[k] = 0,max

        if week:
            self.options['week'] = week

        import copy
        self.options_original = copy.deepcopy(self.options)


    def table(self, **kwargs):
        if not kwargs.pop('Show', True):
            print 'table hidden'
            return
        self.options.update(kwargs)
        df2 = self._filter_df()
        piv = self.pivot_table = pd.pivot_table(df2, index=self.pivot_columns, **pivot)
        piv = self.filter(piv)
        self._map_column_types(piv)
        return piv

    def _filter_df(self):
        if self.options.get('week'):
            df2 = df[ df['week'] >= self.options['week'][0]]
            df2 = df2[df2['week']<= self.options['week'][1]]
            return df2
        return df

    def _map_column_types(self, piv):
        # piv['cpu_hours'] = piv['cpu_hours'].map(int)
        #piv['cpu_avg']   = piv['cpu_avg'].map(int)
        piv['work_avg']  = piv['work_avg'].map(int)
        #piv.round({'cpu_avg': 1, 'work_avg': 1})

    def max_column_value(self, column):
        piv = pd.pivot_table(df,index=self.pivot_columns, **pivot)
        return piv[column].min().min(), piv[column].max().max()

    def filter(self, piv):
        self.options.pop('Show', None)
        self.options.pop('seqname', None)
        for k, (min,max) in self.options.items():
            if k =='week':
                continue
            if k not in self.pivot_columns:
                piv = piv[piv[k] >= min]
                piv = piv[piv[k] <= max]
        return piv

    def show(self):
        self.widgets()

    def plot(self, *args, **kwargs):
        return self.pivot_table.plot(*args, **kwargs)

    def widgets(self, columns=None):
        interact(self.table, Show=True)
        columns = columns or self.slider_columns
        for k in columns:
            (min,max) = self.options[k]
            interact(self.table, **{k: IntRangeSlider(value=self.options_original[k],
                                                      min=self.options_original[k][0],
                                                      max=self.options_original[k][1])})


class WeekPivotTable(QubePivotTable):
    def __init__(self, pivot_columns, slider_columns, week, show=True):
        super(WeekPivotTable, self).__init__(pivot_columns, slider_columns, show)
        self.options['week'] = week
        self.options_original['week'] = week

class ShotPivot(QubePivotTable):
    def _filter_df(self):
        df2 = df[ df['seqname'] == self.options['seqname']]
        return df2

def shot_pivot(weeks=None):
    seqnames = sorted(set(df['seqname']))
    if weeks:
        shotpivot = ShotPivot(['shotname','week'],  [], weeks)
    else:
        shotpivot = ShotPivot(['shotname'],  [])
    interact(shotpivot.table, seqname=Dropdown(options=seqnames))
    return shotpivot

def plot_weeks(piv):
    #Job per week/day graphs. Use the pulldown to select what to show.plot_weeks(piv)
    #plot(piv, ['cpu_hours'])
    def plot(column):
        if column != ' ':
            piv.pivot_table[column.split('/')].plot(kind='bar', figsize=(17, 5))
    columns = (' ', # 'cpu_hours/frames', 'cpu_avg/work_avg',
               'cpu_hours','frames','cpu_avg','work_avg', )
    interact(plot, column=Dropdown(options=columns))


def plot(piv, columns):
    piv.pivot_table[columns].plot(kind='bar', figsize=(18, 5))

if __name__=='__main__':
    df = read_csv()
    

    QubePivotTable(['completed'],  slider_columns=[], week=(8,11)).table()
    import matplotlib
    matplotlib.rcParams.update({'font.size': 8,
                                'axes.linewidth': 0.5,
                                #'savefig.facecolor': 'gainsboro',
                                #'axes.facecolor': 'gainsboro'
                                })
    week = WeekPivotTable(['week'],[],WEEKS).table()
    days = WeekPivotTable(['week','completed'],[], WEEKS).table()
    seqs = QubePivotTable(['seqname'],  ['work_avg', 'frames']).table()

    plt = week.plot()
    plt.set_yscale
    for (name, plot) in [
        ('work_avg-frames',   week[['work_avg','frames']].plot(kind='barh', figsize=(5, 3))),
        #('week_cpu_work_avg', week[['cpu_avg','work_avg']].plot(kind='barh', figsize=(5, 3))),
        #('seq_cpu_hours',     seqs[['cpu_hours']].plot(kind='barh', figsize=(5, 8))),
        ('work_avg',          seqs[['work_avg']].plot(kind='barh', figsize=(5, 8))),
        ('frames',            seqs[['frames']].plot(kind='barh', figsize=(5, 8)))]:
        fig = plot.get_figure()
        fig.savefig(r'N:\elias\.config\statistics\%s.png' % name, bbox_inches='tight')



    from qshot import Path


    html_tpl = Path(__file__).parent.parent / 'resources/qube_pivot_tpl.html'
    source = html_tpl.read()
    source = source.replace('{WEEK_PIVOT}', week._repr_html_())
    source = source.replace('{DAY_PIVOT}',  days._repr_html_())
    source = source.replace('{SEQ_PIVOT}',  seqs._repr_html_())

    html = Path(r'N:\elias\.config\statistics\qube_pivot.html')
    html.write(source)

    html = html_tpl.replace('qube_pivot_tpl', 'qube_pivot_output')
    html.write(source)

##options = {}
##for k in ('week', 'cpu_avg', 'cpu_hours', 'work_avg', 'frames'):
##    options[k] = [df[k].min(), df[k].max()]
##options['frames'][1] = 6000
##"""
##for k in ('cpu_avg', 'cpu_hours', 'work_avg', 'frames'):
##    df[k]  = df[k].map(float)
##
##def widgets(table, columns=None):
##    columns = columns or options.keys()
##    for k in columns:
##        (min,max) = options[k]
##        interact(table, **{k: IntRangeSlider(value=(min,max), min=min, max=max)})

##def filter_frame(**kwargs):
##    global df
##    df2 = df
##    options.update(kwargs)
##    for k, (min,max) in options.items():
##        df2 = df2[df2[k] >= min]
##        df2 = df2[df2[k] <= max]
##    return df2


"""
SELECT
	WEEK(DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d')) AS 'week',
	job_id,
	`job_name`,
	`cpu_seconds`/60/60 AS 'cpu_hours',
	`work_count` AS frames,
	(`cpu_seconds` / work_count) / 60 AS cpu_avg,
	/*`worktime_min`/60 as 'worktime_min',*/
	`worktime_avg`/60 AS 'work_avg',
	/*`worktime_max`/60 as 'worktime_max',*/
	DATE_FORMAT(FROM_UNIXTIME(`job_timecomplete`),'%Y-%m-%d') AS 'completed'
FROM job_fact
WHERE job_id > 148203
AND `cpu_seconds`>0
AND job_name LIKE 'elias%main%arno%' AND job_name NOT LIKE '%frame%'
/*and job_id=153614*/
"""