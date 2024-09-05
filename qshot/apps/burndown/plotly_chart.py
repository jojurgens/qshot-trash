import os, sys
from datetime import datetime, timedelta

if __name__=='__main__':
    try:
        import plotly
    except:
        # c:\Python37\Scripts\pip.exe install plotly
        pyscripts = os.path.dirname(sys.executable)
        os.chdir(pyscripts + '\\Scripts')
        os.system('pip install plotly')
        import plotly

    # Add this version of Qshot to top of sys.path when running this file directly
    x = os.path.dirname(__file__)
    while not os.path.exists(x + '/_qshot_bootstrap.py'):
        x = os.path.dirname(x)
    sys.path.insert(1, x)

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

import qshot.apps.burndown.query as burnquery

API = os.getenv('QAPI_URL')=='http://localhost/qapi/v1/'

class TimelinePlot:
    def __init__(self, data, monthly_data, end_date, total_framecount):
        self.data = data
        self.monthly_data = monthly_data
        self.end_date = end_date
        self.total_framecount = total_framecount

    def create_framecount_line(self):
        x_dates = sorted(self.data.keys())
        y_frame_total = [self.data[date]["framecount_total"] for date in x_dates]

        plot = go.Scatter()
        plot.x = x_dates
        plot.y = y_frame_total
        plot.mode = "lines+markers"
        plot.name = "Cumulative Frame Count"
        frames2minutes = lambda frames: frames / 24 / 60
        data = self.data
        plot.text = [
            f"Frames: {data[date]['framecount_change']}<br>"
            f"Frames Total: {data[date]['framecount_total']}"
            f" ({frames2minutes(data[date]['framecount_total']):.1f}))<br>"
            f"Percent Done: {data[date]['percent_done']:.1f}%<br>"
            f"This month: {self.monthly_data[date[:7]]['framecount_change']} frames "
            f"({self.monthly_data[date[:7]]['percent_change']:.1f}%)"
            for date in x_dates
        ]
        plot.marker = dict(size=4, color='lightgreen')
        plot.line = dict(width=2, color='green')

        plot.hoverinfo = "text+x"
        return plot

    def create_burndown_line(self):
        x_dates = sorted(self.data.keys())
        plot = go.Scatter()
        plot.x = [x_dates[0], self.end_date.strftime("%Y-%m-%d")]
        plot.y = [0, self.total_framecount]
        plot.mode = "lines"
        plot.name = "Baseline"
        plot.line = dict(color="gray", width=1, dash="dash")
        return plot

    def add_to_fig(self, fig, row, col):
        fig.add_trace(self.create_framecount_line(), row=row, col=col)
        fig.add_trace(self.create_burndown_line(), row=row, col=col)

class BarPlot:
    def __init__(self, data, monthly_data, end_date, total_framecount):
        self.data = data
        self.monthly_data = monthly_data
        self.end_date = end_date
        self.total_framecount = total_framecount

    def create_frame_count_change_bar(self):
        x_dates = sorted(self.data.keys())
        y_frame_count_change = [self.data[date]['framecount_change'] for date in x_dates]

        # Set color based on value
        colors = ['red' if value > 2000 else 'blue' for value in y_frame_count_change]

        # Limit values to show up to 2000
        y_frame_count_limited = [min(value, 2000) for value in y_frame_count_change]

        plot = go.Bar()
        plot.x = x_dates
        plot.y = y_frame_count_limited
        plot.name = "Frame Count Change"
        plot.marker = dict(
            color=colors     # Marker color based on condition
        )

        return plot

    def _create_total_shot_count_bar(self): # not used
        x_dates = sorted(self.data.keys())
        y_shot_count_total = [self.data[date]['framecount_total'] for date in x_dates]

        plot = go.Bar()
        plot.x = x_dates
        plot.y = y_shot_count_total
        plot.name = "Total Shot Count"
        plot.marker = dict(
            #size=3,          # Smaller marker size
            color='blue'     # Marker color
        )
        return plot

    def add_to_fig(self, fig, row, col):
        fig.add_trace(self.create_frame_count_change_bar(), row=row, col=col)


class StatusPlot:
    def __init__(self, data, monthly_data, total_framecount):
        self.data = data
        self.monthly_data = monthly_data
        self.total_framecount = total_framecount
        self.start_date = datetime.strptime("2024-05-01", "%Y-%m-%d")
        self.end_date = datetime.strptime("2024-10-31", "%Y-%m-%d")
        self.first_days_of_month = self.generate_first_days_of_month()
        self.outfile = ''

    def generate_first_days_of_month(self):
        first_days_of_month = []
        current_date = self.start_date
        while current_date <= self.end_date:
            first_days_of_month.append(current_date.strftime("%Y-%m-%d"))
            current_date = (current_date.replace(day=28) + timedelta(days=4)).replace(day=1)
        return first_days_of_month

    def show_plots(self, plot1=True, plot2=True, layout='vertical'):
        if layout not in ['vertical', 'horizontal']:
            raise ValueError("Layout must be 'vertical' or 'horizontal'")

        # Adjust the layout dynamically based on which plots are shown
        if plot1 and plot2:
            if layout == 'horizontal':
                rows, cols = 1, 2
            else:
                rows, cols = 2, 1
        elif plot1 or plot2:
            rows, cols = 1, 1
        else:
            raise ValueError("At least one of the plots must be set to True")

        # Create subplot titles based on what is shown
        titles = []
        if plot1:
            titles.append("Approved Frames")
        if plot2:
            titles.append("Approved Frames per day")

        self.fig = fig = make_subplots(rows=rows, cols=cols, subplot_titles=titles)

        if plot1:
            self.linePlot = TimelinePlot(
                self.data, self.monthly_data, self.end_date, self.total_framecount
            )
            self.linePlot.add_to_fig(fig, row=1, col=1)
            #self.add_current_graph(fig, row=1, col=1)
        if plot2:
            if plot1:
                row, col = (2, 1) if layout == 'vertical' else (1, 2)
            else:
                row, col = 1, 1
            self.bar_plot = BarPlot(
                self.data, self.monthly_data, self.end_date, self.total_framecount
            )
            self.bar_plot.add_to_fig(fig, row=row, col=col)
            #self.add_data_with_variables(fig, row=row, col=col)

        self.customize_layout(fig)

    def customize_layout(self, fig):
        tick_interval = 20000
        top_tick = (self.total_framecount // tick_interval + 1) * tick_interval
        tick_values = list(range(0, top_tick + 1, tick_interval))
        if self.total_framecount not in tick_values:
            tick_values.append(self.total_framecount)
            tick_values.sort()

        tick_labels = [
            f'{tick//1000}k<br>{(tick//24)/60:.0f} min'
            if tick > 0 else '0<br>0 min'
            for tick in tick_values
        ]

        fig.update_layout(
            title="Render Buuuuuurn",
            plot_bgcolor='rgb(55,55,55)',
            paper_bgcolor='rgb(55,55,55)',
            font=dict(color='rgb(200,200,200)'),
            xaxis=dict(
                tickmode="array",
                tickvals=self.first_days_of_month,
                ticktext=[
                    datetime.strptime(date, "%Y-%m-%d").strftime("%b %Y")
                    for date in self.first_days_of_month
                    ],
                tickangle=45,
                gridcolor='rgb(80,80,80)',
                showgrid=True
            ),
            yaxis=dict(
                autorange='reversed',
                tickmode='array',
                tickvals=tick_values,
                ticktext=tick_labels,
                gridcolor='rgb(80,80,80)'
            ),
            hovermode="x unified",
            legend=dict(
                bgcolor='rgb(55,55,55)'
            ),
            xaxis_showspikes=False,
            yaxis_showspikes=False
        )

    def write(self, filepath=''):
        if not filepath:
            import tempfile
            self.outfile = tempfile.gettempdir() + "/burndown.html"
        else:
            self.outfile = filepath
        self.fig.write_html(self.outfile)
        return self.outfile


def main(projectname, show=True, write=False):
    data = burnquery.get_tasks(projectname)
    data, monthly = burnquery.organize_data(data)
    plot = StatusPlot(data, monthly, burnquery.TOTAL_FRAMECOUNT)
    plot.show_plots(
        plot1=True, plot2=True, layout='horizontal'
    )  # Use 'vertical' or 'horizontal' for layout
    if show:
        plot.fig.show()
    elif write:
        # get os tempdir
        import tempfile
        temp_dir = tempfile.gettempdir()
        plot.outfile = (temp_dir + "/render_buuurn_chart.html")
        return plot
    plot.fig.write_html("render_buuurn_chart.html")
    return plot

def dialog(parent, projectname):
    from qshot.qt import QtCore, QtGui, _PYQT4, _ENABLE_WEBVIEW
    if _ENABLE_WEBVIEW:
        from qtpy.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings

        plot = main(projectname, show=False, write=True)

        dialog = QtGui.QDialog(parent)
        dialog.setWindowTitle('Render Burn')
        dialog.resize(800, 600)

        webWidget = QWebEngineView(dialog)

        outfile = plot.write()
        webWidget.setUrl(QtCore.QUrl.fromLocalFile(outfile))
        webWidget.settings().setAttribute(QWebEngineSettings.PluginsEnabled, True)
        webWidget.page().runJavaScript("document.body.style.overflowX = 'hidden';")
        webWidget.page().runJavaScript("document.body.style.overflowY = 'scroll';")

        layout = QtGui.QVBoxLayout()
        layout.addWidget(webWidget)
        dialog.setLayout(layout)
        dialog.show()
        return dialog
    else:
        main(projectname, show=True, write=False)

if __name__=='__main__':
    main('sabeltann2')

