import os
import pandas as pd, matplotlib.pyplot as plt, numpy as np
from ipywidgets import interact, interactive, fixed, interact_manual,IntRangeSlider
from ipywidgets import IntRangeSlider, Dropdown
import ipywidgets as widgets

CSV = r'C:\qvisten_pipeline\qshot-dev\qshot\scripts\ipython\cache\facts.csv'\
    if os.path.exists(r'C:\qvisten_pipeline\qshot-dev')\
    else r'C:\qvisten_pipeline\qshot\qshot\scripts\ipython\cache\facts\facts.csv'



pivot = {'values': ['work_avg', 'cpu_avg','cpu_hours', 'frames'],
         'aggfunc': {'work_avg':np.mean, 'cpu_avg':np.mean,
                     'frames':np.sum, 'cpu_hours':np.sum}}

pivot_args2 = {'values': ['work_avg', 'frames'],
               'aggfunc': {'work_avg':np.mean,
                           'frames': np.sum, }}

##class QubePandas(object):
##
##    def __init__(self):
##        self._df = None
##
##    @property
##    def df(self):
##        if not self._df:
##            self._df = self.read_csv()
##        return self._df
##
##    def read_csv(self):
##        df = pd.read_csv(CSV)
##        df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
##        df['shotname'] = df['job_name'].map(lambda x: x.split(' ')[1][:13])
##        df['seqname']  = df['job_name'].map(lambda x: x.split(' ')[1][:6])
##        df['username'] = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
##
##        return df
##
##    def refresh(self):
##        self._df = self.read_csv()



def read_csv():
    df = pd.read_csv(CSV)
    df = df.round({'cpu_avg': 1, 'work_avg': 1, 'cpu_hours':1})
    df['shotname'] = df['job_name'].map(lambda x: x.split(' ')[1][:13])
    df['seqname']  = df['job_name'].map(lambda x: x.split(' ')[1][:6])
    df['username'] = df['job_name'].map(lambda x: x.split(' (arnold, ')[-1].split(')')[0].capitalize())
    return df

df = read_csv()

class QubePivotTable(object):

    def __init__(self, pivot_columns, slider_columns, show=True):
        self.options = {}
        self.pivot_columns = pivot_columns
        self.slider_columns = slider_columns
        for k in slider_columns:
            if k not in pivot_columns:
                min,max = self.max_column_value(k)
                self.options[k] = 0,max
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
        return df

    def _map_column_types(self, piv):
        piv['cpu_hours'] = piv['cpu_hours'].map(int)
        piv['cpu_avg']   = piv['cpu_avg'].map(int)
        piv['work_avg']  = piv['work_avg'].map(int)
        #piv.round({'cpu_avg': 1, 'work_avg': 1})

    def max_column_value(self, column):
        piv = pd.pivot_table(df,index=self.pivot_columns, **pivot)
        return piv[column].min().min(), piv[column].max().max()

    def filter(self, piv):
        self.options.pop('Show', None)
        self.options.pop('seqname', None)
        for k, (min,max) in self.options.items():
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
    def __init__(self, pivot_columns, slider_columns, weeks, show=True):
        super(WeekPivotTable, self).__init__(pivot_columns, slider_columns, show)
        self.options['week'] = weeks
        self.options_original['week'] = weeks

    def _filter_df(self):
        df2 = df[ df['week'] >= self.options['week'][0]]
        df2 = df2[df2['week']<= self.options['week'][1]]
        return df2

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
    columns = (' ','cpu_hours/frames', 'cpu_avg/work_avg',
               'cpu_hours','frames','cpu_avg','work_avg', )
    interact(plot, column=Dropdown(options=columns))


def plot(piv, columns):
    piv.pivot_table[columns].plot(kind='bar', figsize=(18, 5))

if __name__=='__main__':
    import matplotlib
    matplotlib.rcParams.update({'font.size': 8,
                                'axes.linewidth': 0.5,
                                #'savefig.facecolor': 'gainsboro',
                                #'axes.facecolor': 'gainsboro'
                                })
    week = WeekPivotTable(['week'],[],[5,10]).table()
    days = WeekPivotTable(['week','completed'],[],[5,10]).table()
    seqs = QubePivotTable(['seqname'],  ['cpu_avg','work_avg', 'cpu_hours', 'frames']).table()
    plt = seqs.plot()
    plt.set_yscale
    for (name, plot) in [
        ('week_cpu_frames',   week[['cpu_hours','frames']].plot(kind='barh', figsize=(5, 3))),
        ('week_cpu_work_avg', week[['cpu_avg','work_avg']].plot(kind='barh', figsize=(5, 3))),
        ('seq_cpu_hours',     seqs[['cpu_hours']].plot(kind='barh', figsize=(5, 8))),
        ('seq_cpu_avg',       seqs[['cpu_avg']].plot(kind='barh', figsize=(5, 8)))]:
        fig = plot.get_figure()
        fig.savefig(r'N:\elias\.config\statistics\%s.png' % name, bbox_inches='tight')



    from qshot import Path


    html_tpl = Path(__file__).parent / 'web/qube_pivot_tpl.html'
    source = html_tpl.read()
    source = source.replace('{WEEK_PIVOT}', week._repr_html_())
    source = source.replace('{DAY_PIVOT}', days._repr_html_())
    source = source.replace('{SEQ_PIVOT}', seqs._repr_html_())

    html = Path(r'N:\elias\.config\statistics\qube_pivot.html')
    html.write(source)


"""
matplotlib.rcParams.keys()
[u'agg.path.chunksize',
 u'animation.avconv_args',
 u'animation.avconv_path',
 u'animation.bitrate',
 u'animation.codec',
 u'animation.convert_args',
 u'animation.convert_path',
 u'animation.ffmpeg_args',
 u'animation.ffmpeg_path',
 u'animation.frame_format',
 u'animation.html',
 u'animation.mencoder_args',
 u'animation.mencoder_path',
 u'animation.writer',
 u'axes.axisbelow',
 u'axes.edgecolor',
 u'axes.facecolor',
 u'axes.formatter.limits',
 u'axes.formatter.use_locale',
 u'axes.formatter.use_mathtext',
 u'axes.formatter.useoffset',
 u'axes.grid',
 u'axes.grid.axis',
 u'axes.grid.which',
 u'axes.hold',
 u'axes.labelcolor',
 u'axes.labelpad',
 u'axes.labelsize',
 u'axes.labelweight',
 u'axes.linewidth',
 u'axes.prop_cycle',
 u'axes.spines.bottom',
 u'axes.spines.left',
 u'axes.spines.right',
 u'axes.spines.top',
 u'axes.titlesize',
 u'axes.titleweight',
 u'axes.unicode_minus',
 u'axes.xmargin',
 u'axes.ymargin',
 u'axes3d.grid',
 u'backend',
 u'backend.qt4',
 u'backend.qt5',
 u'backend_fallback',
 u'boxplot.bootstrap',
 u'boxplot.boxprops.color',
 u'boxplot.boxprops.linestyle',
 u'boxplot.boxprops.linewidth',
 u'boxplot.capprops.color',
 u'boxplot.capprops.linestyle',
 u'boxplot.capprops.linewidth',
 u'boxplot.flierprops.color',
 u'boxplot.flierprops.linestyle',
 u'boxplot.flierprops.linewidth',
 u'boxplot.flierprops.marker',
 u'boxplot.flierprops.markeredgecolor',
 u'boxplot.flierprops.markerfacecolor',
 u'boxplot.flierprops.markersize',
 u'boxplot.meanline',
 u'boxplot.meanprops.color',
 u'boxplot.meanprops.linestyle',
 u'boxplot.meanprops.linewidth',
 u'boxplot.medianprops.color',
 u'boxplot.medianprops.linestyle',
 u'boxplot.medianprops.linewidth',
 u'boxplot.notch',
 u'boxplot.patchartist',
 u'boxplot.showbox',
 u'boxplot.showcaps',
 u'boxplot.showfliers',
 u'boxplot.showmeans',
 u'boxplot.vertical',
 u'boxplot.whiskerprops.color',
 u'boxplot.whiskerprops.linestyle',
 u'boxplot.whiskerprops.linewidth',
 u'boxplot.whiskers',
 u'contour.corner_mask',
 u'contour.negative_linestyle',
 u'datapath',
 u'docstring.hardcopy',
 u'errorbar.capsize',
 u'examples.directory',
 u'figure.autolayout',
 u'figure.dpi',
 u'figure.edgecolor',
 u'figure.facecolor',
 u'figure.figsize',
 u'figure.frameon',
 u'figure.max_open_warning',
 u'figure.subplot.bottom',
 u'figure.subplot.hspace',
 u'figure.subplot.left',
 u'figure.subplot.right',
 u'figure.subplot.top',
 u'figure.subplot.wspace',
 u'figure.titlesize',
 u'figure.titleweight',
 u'font.cursive',
 u'font.family',
 u'font.fantasy',
 u'font.monospace',
 u'font.sans-serif',
 u'font.serif',
 u'font.size',
 u'font.stretch',
 u'font.style',
 u'font.variant',
 u'font.weight',
 u'grid.alpha',
 u'grid.color',
 u'grid.linestyle',
 u'grid.linewidth',
 u'image.aspect',
 u'image.cmap',
 u'image.composite_image',
 u'image.interpolation',
 u'image.lut',
 u'image.origin',
 u'image.resample',
 u'interactive',
 u'keymap.all_axes',
 u'keymap.back',
 u'keymap.forward',
 u'keymap.fullscreen',
 u'keymap.grid',
 u'keymap.home',
 u'keymap.pan',
 u'keymap.quit',
 u'keymap.save',
 u'keymap.xscale',
 u'keymap.yscale',
 u'keymap.zoom',
 u'legend.borderaxespad',
 u'legend.borderpad',
 u'legend.columnspacing',
 u'legend.edgecolor',
 u'legend.facecolor',
 u'legend.fancybox',
 u'legend.fontsize',
 u'legend.framealpha',
 u'legend.frameon',
 u'legend.handleheight',
 u'legend.handlelength',
 u'legend.handletextpad',
 u'legend.isaxes',
 u'legend.labelspacing',
 u'legend.loc',
 u'legend.markerscale',
 u'legend.numpoints',
 u'legend.scatterpoints',
 u'legend.shadow',
 u'lines.antialiased',
 u'lines.color',
 u'lines.dash_capstyle',
 u'lines.dash_joinstyle',
 u'lines.linestyle',
 u'lines.linewidth',
 u'lines.marker',
 u'lines.markeredgewidth',
 u'lines.markersize',
 u'lines.solid_capstyle',
 u'lines.solid_joinstyle',
 u'markers.fillstyle',
 u'mathtext.bf',
 u'mathtext.cal',
 u'mathtext.default',
 u'mathtext.fallback_to_cm',
 u'mathtext.fontset',
 u'mathtext.it',
 u'mathtext.rm',
 u'mathtext.sf',
 u'mathtext.tt',
 u'nbagg.transparent',
 u'patch.antialiased',
 u'patch.edgecolor',
 u'patch.facecolor',
 u'patch.linewidth',
 u'path.effects',
 u'path.simplify',
 u'path.simplify_threshold',
 u'path.sketch',
 u'path.snap',
 u'pdf.compression',
 u'pdf.fonttype',
 u'pdf.inheritcolor',
 u'pdf.use14corefonts',
 u'pgf.debug',
 u'pgf.preamble',
 u'pgf.rcfonts',
 u'pgf.texsystem',
 u'plugins.directory',
 u'polaraxes.grid',
 u'ps.distiller.res',
 u'ps.fonttype',
 u'ps.papersize',
 u'ps.useafm',
 u'ps.usedistiller',
 u'savefig.bbox',
 u'savefig.directory',
 u'savefig.dpi',
 u'savefig.edgecolor',
 u'savefig.facecolor',
 u'savefig.format',
 u'savefig.frameon',
 u'savefig.jpeg_quality',
 u'savefig.orientation',
 u'savefig.pad_inches',
 u'savefig.transparent',
 u'svg.fonttype',
 u'svg.image_inline',
 u'svg.image_noscale',
 u'text.antialiased',
 u'text.color',
 u'text.dvipnghack',
 u'text.hinting',
 u'text.hinting_factor',
 u'text.latex.preamble',
 u'text.latex.preview',
 u'text.latex.unicode',
 u'text.usetex',
 u'timezone',
 u'tk.window_focus',
 u'toolbar',
 u'verbose.fileo',
 u'verbose.level',
 u'webagg.open_in_browser',
 u'webagg.port',
 u'webagg.port_retries',
 u'xtick.color',
 u'xtick.direction',
 u'xtick.labelsize',
 u'xtick.major.pad',
 u'xtick.major.size',
 u'xtick.major.width',
 u'xtick.minor.pad',
 u'xtick.minor.size',
 u'xtick.minor.visible',
 u'xtick.minor.width',
 u'ytick.color',
 u'ytick.direction',
 u'ytick.labelsize',
 u'ytick.major.pad',
 u'ytick.major.size',
 u'ytick.major.width',
 u'ytick.minor.pad',
 u'ytick.minor.size',
 u'ytick.minor.visible',
 u'ytick.minor.width']
 """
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
AND job_name LIKE 'elias%main%arno%'
/*and job_id=153614*/
"""