import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    slider = mo.ui.slider(label='Test', start=0, stop=10)
    slider
    return (slider,)


@app.cell(hide_code=True)
def _(mo, slider):
    mo.md(rf"""
    slider has value {slider.value}
    """)
    return


if __name__ == "__main__":
    app.run()
