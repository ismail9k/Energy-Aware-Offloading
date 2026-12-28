# P08 | Energy-Aware Task Offloading

This project uses three optimization algorithms (GA, PSO and Black Widow Optimization) to assign tasks to local, edge or cloud with the least energy.

## Team

- Ahmed Boray (2633275031)
- Abdelrahman Issam Elsayed Ismail (2633275072)

## Folders

- `js/`: the JavaScript implementation, which we wrote first.
- `python/`: the Python implementation, mapped from the JavaScript one and used for the experiments.
- `report/`: the report (`report/AO5015_P08_Report_Boray_Ismail.pdf`) and the experiment results.

## How to run

Run all commands from the main folder. You need Python 3. No packages to install.

### Quick example

> Takes a few seconds.

Uses `data.json` (3 tasks). Runs each algorithm once with one configuration: population 300, 100 iterations.

```bash
python3 python/index.py
```

### Full experiment

> Takes about 2 to 9 hours, depending on the device.

Uses `data-experiment.json` (300 tasks). Runs 63 configurations (9 GA, 27 PSO, 27 BWO) with 10 seeds each, 630 runs in total: population 100, 500 iterations. 

```bash
python3 experiment.py
```

We ran it on two devices:

| Campaign | Device | Python | Total time | Results |
|---|---|---|---|---|
| A | PC with NVIDIA RTX 4050 | 3.12 | about 9 hours | `report/campaign_A_results.log` |
| B | Apple M5 Pro | 3.9.18 | about 2 hours | `report/campaign_B_results.log` |

The code runs on the CPU only.
