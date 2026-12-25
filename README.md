# P08 | Energy-Aware Task Offloading 

These projects use three different optimization algorithms: genetic algorithm, PSO, and Black Widow algorithm for optimizing task efficiency, locally on edge or on compute cloud. 

Run all commands from the main folder. No packages to install.

## JS
This is the algorithm implementations in JavaScript. Then we mapped them to Python.

```bash
node js/index.js
```

## Python
This is where the Python implementation lives, and we used this for our evaluation and running scripts.

```bash
python3 python/index.py
```

To generate new test data (replaces the existing `data-*.json` files):

```bash
python3 generate_data.py
```

To run the experiments

```bash
python3 experiment.py
```