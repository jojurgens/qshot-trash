#!/usr/bin/python
# -*- coding: utf-8-*-
import qshot.projects.elias.qube_statistics2 as qbpiv
import os, sys
import pandas as pd
import numpy as np

START_WEEK = 1
END_WEEK = 25

def dataframe(start_week=START_WEEK, end_week=None, mainonly=True, bgonly=False):
    df = qbpiv.read_csv()
    df = df.rename(index=str, columns={"shotname": "ShotCount",
                                       "frames": "Frames",
                                       'work_avg':'Avg/frame'})
    #df = df[df['projectname']] == 'elias'

    df = df[df['week'] >= start_week]
    # if end_week:
    #     df = df[df['week'] <= end_week]
    # if mainonly:
    #     df = df[df['job_name'].str.contains('main')]
    # elif bgonly:
    #     df = df[~df['job_name'].str.contains('main')]

    #df = df[df['Frames'] > 1]
    #df = df[df['Avg/frame'] > 1]
    #df = df[df['Avg/frame'] < 21700]
    return df

def week_framecount():
    piv = qbpiv.make_pivot(None, 'week', ['shotname', 'work_avg', 'frames'])
    piv = piv.round({'work_avg':1})
    piv.index.rename('Week', inplace=True)
    columnnames = {'work_avg': 'Avg/frame',
                   'shotname': 'ShotCount', 'frames': 'Frames'}
    piv.columns = [columnnames[x] for x in piv.columns.values]
    flattened = pd.DataFrame(piv.to_records())
    return piv
print week_framecount()

df = dataframe(start_week=START_WEEK, mainonly=True)

piv1 = pd.pivot_table(df, index=['seqname'],
                      values=['Avg/frame', 'Frames', 'ShotCount', 'layertype'],
                      aggfunc={'Avg/frame':np.mean,
                               'Frames':np.sum,
                               'ShotCount':'count'}).round({'Avg/frame':1})
flattened = pd.DataFrame(piv1.to_records())

over_3000_frames = flattened.loc[flattened['Frames'] > 3000]
over_200_frames = flattened.loc[flattened['Frames'] > 3000]


piv2 = pd.pivot_table(df, index=['seqname'],
                      values=['Avg/frame', 'Frames', 'ShotCount', 'layertype'],
                      aggfunc={'Avg/frame':np.mean,
                               'Frames':np.sum,
                               'ShotCount':'count'}).round({'Avg/frame':1})
weeks = pd.DataFrame(piv1.to_records())

WEEK_FRAMECOUNT = week_framecount()

##piv2 = pd.pivot_table(df, index=['seqname'],
##                      values=['Avg/frame', 'Frames', 'ShotCount', 'layertype'],
##                      aggfunc={'Avg/frame':np.mean,
##                               'Frames':np.sum,
##                               'ShotCount':'count'}).round({'Avg/frame':1})
## [('%s-%s' % (x.left, x.right) if isinstance(x, float) else 'huh') for x in df2['time_range'] ]
##weeks = pd.DataFrame(piv1.to_records())


import dash
import dash_core_components as dcc
import dash_html_components as html
import plotly.graph_objs as go

app = dash.Dash()


app.layout = html.Div(children=[
    html.H1(children='Hello Dash'),
    ##[html.Tr([
    ##        html.Td(df.iloc[i][col]) for col in df.columns
    ##    ]) for i in range(min(len(df), max_rows))],
    ##
    html.Div(children='''
        Dash: A web application framework for Python.
    '''),

    dcc.Graph(
                id='ma2pbox',
                figure={
                    'data': [go.Bar(
                        x = WEEK_FRAMECOUNT['Week'],
                        y = WEEK_FRAMECOUNT['Frames'])
                    ],
                    'layout': go.Layout(
                        legend={'x': 0, 'y': 1},
                        title = 'Seqs with over 3000 frames',
                        hovermode='closest')
                }
        ),

    dcc.Graph(
        id='mapbox3232',
        figure={
            'data': [go.Pie(labels=WEEK_FRAMECOUNT['week'],
                            values=WEEK_FRAMECOUNT['Frames'])
            ],
            'layout': go.Layout(
                legend = {'x': 0, 'y': 1},
                hovermode = 'closest',
                title = 'Frames per Week',
            )
        }
    ),

    dcc.Graph(
        id='mapbox3232',
        figure={
            'data': [go.Pie(labels=over_3000_frames['seqname'],
                            values=over_3000_frames['Frames'])
            ],
            'layout': go.Layout(
                legend = {'x': 0, 'y': 1},
                hovermode = 'closest',
                title = 'Seqs with over 3000 frames',
            )
        }
    ),
    dcc.Graph(
                id='ma2pbox',
                figure={
                    'data': [go.Bar(
                        x = over_3000_frames['seqname'],
                        y = over_3000_frames['Frames'])
                    ],
                    'layout': go.Layout(
                        legend={'x': 0, 'y': 1},
                        title = 'Seqs with over 3000 frames',
                        hovermode='closest')
                }
        ),
    dcc.Graph(
                id='mapbox',
                figure={
                    'data': [go.Bar(x = over_200_frames['seqname'],
                                    y = over_200_frames['Frames'])
                    ],
                    'layout': go.Layout(legend={'x': 0, 'y': 1},
                                        hovermode='closest')
                }
        ),

    dcc.Graph(
                id='mapbox2',
                figure={
                    'data': [go.Scatter(
                            x = over_200_frames['seqname'],
                            y = over_200_frames['Frames'],
                            )
                    ],
                    'layout': go.Layout(
                        legend={'x': 0, 'y': 1},
                        hovermode='closest'
                    )
                }
        ),

    dcc.Graph(
        id='example-graph',
        figure={
            'data': [
                {'x': [1, 2, 3], 'y': [4, 1, 2], 'type': 'bar', 'name': 'SF'},
                {'x': [1, 2, 3], 'y': [2, 4, 5], 'type': 'bar', 'name': u'Montréal'},
            ],
            'layout': {
                'title': 'Dash Data Visualization'
            }
        }
    )
])

if __name__ == '__main__':
    app.run_server(debug=True)