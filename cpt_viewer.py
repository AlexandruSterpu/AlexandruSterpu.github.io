import marimo

__generated_with = "0.19.9"
app = marimo.App(width="columns", layout_file="layouts/cpt_viewer.grid.json")


@app.cell(column=0)
async def _():
    import micropip
    await micropip.install("plotly")
    import marimo as mo
    import pandas as pd
    import altair as alt
    import plotly.graph_objects as go
    import matplotlib.pyplot as plt
    import numpy as np


    return alt, go, mo, pd


@app.cell
def _(mo):
    file_area = mo.ui.file(kind="area",
                          filetypes=['.gef'],
                          multiple=True,
                          label='Add GEF files')

    file_area
    return (file_area,)


@app.cell
def _(file_area, pd):
    class CPT:
        def __init__(self, name, bytes):
            self.name = name
            self.string = bytes.decode('windows-1252')
            self.lines = self.string.split('\r\n')

            self.values()

        def header(self):
            return [l for l in self.lines if l.startswith('#')]

        def get_location(self):
            line = [l for l in self.lines if l.startswith('#XYID=')][0]
            return line.split()[2:4]

        def values(self):
            data = [list(map(float, row.split())) for row in [l for l in self.lines if not l.startswith('#')]]

            self.df = pd.DataFrame(data, columns=self.columns())

        def columns(self):
            lines = [l for l in self.lines if l.startswith('#COLUMNINFO=')]
            labels = [l.split(',')[2].strip() + l.split(',')[1] for l in lines]
            return labels

        def df_header(self):
            return ['name', 'x', 'y']


    CPT_list = []

    for _f in file_area.value:
        _c = CPT(_f.name, _f.contents)
        CPT_list.append(_c)


    CPT_df = pd.DataFrame(columns=['name', 'x', 'y']) #, 'CPT_object'])
    # for _c in CPT_list:
    #     CPT_df['name'] = _c.name
    #     CPT_df['x'], CPT_df['y'] = _c.get_location()

    CPT_df['name'] = [_c.name for _c in CPT_list]
    CPT_df['x'] = [_c.get_location()[0] for _c in CPT_list]
    CPT_df['y'] = [_c.get_location()[1] for _c in CPT_list]
    # CPT_df['CPT_object'] = [_c for _c in CPT_list]
    return CPT_df, CPT_list


@app.cell(column=1)
def _(CPT_df, alt, mo):
    chart = mo.ui.altair_chart(alt.Chart(CPT_df).mark_point().encode(
        x="x",
        y="y")
        .properties(height = 500)
                              )

    chart
    return (chart,)


@app.cell
def _(CPT_df, chart):
    selected_CPTs = chart.value if not chart.value.empty else CPT_df

    selected_CPTs
    return (selected_CPTs,)


@app.cell(column=2)
def _(CPT_list, go, mo, selected_CPTs):
    qc_fig = go.Figure()

    for name in selected_CPTs['name']:
        CPT_obj = [c for c in CPT_list if c.name == name][0]
        print(CPT_obj.name)

        qc_fig.add_trace(
            go.Scatter(
                x=CPT_obj.df['Puntweerstand MPa'],
                y=-CPT_obj.df['penetration length m'],
                mode="lines",
                name=CPT_obj.name
            )
        )

    qc_fig.update_layout(
        height=1000,
        width=600,
        plot_bgcolor='white',
        paper_bgcolor='white',
        title='qc [MPa]'
    )

    qc_fig.update_yaxes(showgrid=True, gridcolor='lightgray', zerolinecolor='lightgray', zerolinewidth=0.5)
    qc_fig.update_xaxes(showgrid=True, gridcolor='lightgray', zerolinecolor='black', zerolinewidth=3)

    mo.ui.plotly(qc_fig)
    return


@app.cell(column=3, hide_code=True)
def _(mo):
    mo.md(r"""
    #CPT demo

    1. drag and drop some GEF files in the box to the right
    2. view and filter CPTs below. left click and drag to make a selection
    3. view the q_c plot of selected CPTs
    """)
    return


@app.cell(hide_code=True)
def _(CPT_list):
    print('Uploaded the following CPTs')

    for _c in CPT_list:
        print(_c.name)
    return


if __name__ == "__main__":
    app.run()
