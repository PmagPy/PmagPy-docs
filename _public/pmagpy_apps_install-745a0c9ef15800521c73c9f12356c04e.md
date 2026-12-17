# Installing PmagPy Apps locally

PmagPy Apps (Convert, Directions, Intensity, Rock Magnetism and Anisotropy) run in the web browser at [pmagpy.github.io/apps](https://pmagpy.github.io/apps/) with nothing to install. They can also be run on your own computer from a Python installation of PmagPy. Running them locally has two advantages:

- **Speed.** In the browser, Python runs inside the page (via Pyodide), which is slower than Python running directly on your computer. Large studies and long calculations are noticeably faster locally.
- **Analyses that need a local installation.** A few methods rely on packages that cannot run in the browser:
  - Rock Magnetism: LOWESS smoothing (statsmodels) and Bayesian coercivity unmixing (dynesty)
  - Intensity: BiCEP with Stan (cmdstanpy)

When run locally, the applications work directly on the folders on your computer: they read MagIC tables from a study folder and write session files and exported tables back into it.

The applications are a beta version and are not yet part of a PmagPy release or packaged as stand-alone programs. Until they are, they are installed from PmagPy's GitHub repository into a Python environment, as described below.

## Step 1: Install conda (if you don't have it)

If you don't already have a conda-based Python distribution, install [miniforge](https://github.com/conda-forge/miniforge) (recommended) or [Anaconda](https://www.anaconda.com/download). See the [PmagPy installation instructions](pip_install.md) for details.

## Step 2: Create an environment for the applications

Open a terminal (on Windows, the **Miniforge Prompt** or **Anaconda Prompt**) and create an environment called `pmagpy_apps` with the packages the applications use:

```bash
conda create -n pmagpy_apps -c conda-forge python=3.12 \
    numpy scipy matplotlib pandas pytz requests openpyxl \
    panel bokeh param git pip
```

Then activate it:

```bash
conda activate pmagpy_apps
```

To be able to use the analyses that need a local installation, add their packages as well:

```bash
conda install -c conda-forge statsmodels dynesty cmdstanpy
```

## Step 3: Install PmagPy with the applications

With the `pmagpy_apps` environment active, install PmagPy from the branch of the GitHub repository that holds the applications:

```bash
pip install "pmagpy[apps] @ git+https://github.com/PmagPy/PmagPy.git@demag_gui_playground"
```

The `[apps]` part installs the additional packages the applications need.

## Step 4: Start the applications

```bash
pmagpy-apps
```

This starts a local server and opens PmagPy Apps in a browser tab. From the start page you can open a folder of MagIC tables, convert laboratory files, download a contribution from MagIC, or explore the example study. The applications keep running until you close the terminal or press Ctrl-C in it.

Options:

```bash
pmagpy-apps --dir /path/to/study      # open a study folder at once
pmagpy-apps --port 5200               # use another port (the default is 5010)
pmagpy-apps --no-show                 # start without opening a browser tab
```

## Updating

To get the latest version of the applications, run the install command again with `--upgrade`:

```bash
conda activate pmagpy_apps
pip install --upgrade "pmagpy[apps] @ git+https://github.com/PmagPy/PmagPy.git@demag_gui_playground"
```

## Reporting problems

Report problems on [PmagPy's issue tracker](https://github.com/PmagPy/PmagPy/issues). Please include the application, what you did, what happened and what you expected, and, if possible, a data file that shows the problem.
