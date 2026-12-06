Development process used OpenAI GPT.

- Links for dataset sources:
  - https://www.kaggle.com/datasets/resulcaliskan/diamonds, License: Data files © Original Authors
  - https://www.kaggle.com/datasets/mathurinache/quakes, License: CC0: Public Domain
  - https://www.kaggle.com/datasets/arunjathari/bostonhousepricedata, License: CC0: Public Domain
  - https://www.kaggle.com/competitions/nyc-taxi-trip-duration

Set up instructions:
- Download the source code
  - `git clone https://github.com/apaluri-alt/CS263_Final_Project.git`
  - `cd CS263_Final_Project`
- Download large dataset: https://www.kaggle.com/competitions/nyc-taxi-trip-duration/data (you might need to click on "Late Submission" before being allowed to download it)
  - Open the train.zip to get train.csv
  - Change the name of the file to taxi.csv
  - Move taxi.csv into CS263_Final_Project/CPU_bound/Data_Preprocessing/Datasets 
- Set up virtual environment
  - `python3 -m venv .venv`
  - `source .venv/bin/activate`
  - `python3 -m pip install -r requirements.txt`
- Run benchmarks
  - From the project root, cd into CPU_bound or IO_bound
  - cd into respective workload folder
  - Run `python3 run_benchmarks.py` to get the results CSV for that workload.
- Create graphs
  - From the project root, run `python3 plot_benchmarks.py` to plot every workload with a results CSV.
  - To plot just one workload, run `python3 plot_benchmarks.py matrix`, replacing `matrix` with `preprocess`, `network`, or `db` for the respective workload.
  - To plot every workload, make sure that all the results CSV files are available and run `python3 plot_benchmarks.py` with no arguments.
