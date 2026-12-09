# DSLR
Data Science × Logistic Regression — a Sorting Hat that predicts the Hogwarts house of each student from their grades.

## Installation

Requires Python 3.10+.

```sh
make install    # creates .venv, installs dependencies, creates models/
```

Datasets are in `data/` (`dataset_train.csv`, `dataset_test.csv`).

Run `make help` to list every command.

## Interactive menu (TUI)

```sh
make tui
```

Every part of the project can be run from this menu.
Use the arrow keys to move, `Enter` to select, and `q` or `Esc` to quit.
**Settings** lets you change the datasets, the training options and the output files.

## Command line

Arguments are passed through `ARGS`.

### Data analysis

```sh
make describe ARGS=data/dataset_train.csv
```

Shows statistics for every numerical feature. Bonus: `Missing` and `Range` rows were added to the ones required by the subject.

### Data visualization

```sh
make histogram    ARGS=data/dataset_train.csv
make scatter_plot ARGS=data/dataset_train.csv
make pair_plot    ARGS=data/dataset_train.csv
```

| Script | Question | Answer |
|---|---|---|
| histogram | Which course has a homogeneous score distribution between the four houses? | **Arithmancy** (highlighted in red), followed closely by Care of Magical Creatures |
| scatter_plot | Which two features are similar? | **Astronomy** and **Defense Against the Dark Arts** (correlation −1) |
| pair_plot | Which features should the logistic regression use? | Every course except **Arithmancy**, **Care of Magical Creatures** (they don't separate the houses) and **Defense Against the Dark Arts** (a duplicate of Astronomy) |

### Training

```sh
make train ARGS="data/dataset_train.csv"
```

The weights are saved to `models/weights.json` (another path can be passed as a second argument).

| Option | Default | Description |
|---|---|---|
| `-a`, `--algorithm` | `batch` | `batch`, `stochastic` or `mini-batch` gradient descent |
| `-e`, `--epochs` | `1000` | Number of passes over the dataset |
| `-l`, `--learning-rate` | `0.1` | Learning rate |
| `-b`, `--batch-size` | `32` | Batch size (mini-batch only) |

Examples for the bonus optimizers:

```sh
make train ARGS="data/dataset_train.csv -a stochastic -e 50"
make train ARGS="data/dataset_train.csv -a mini-batch -e 200"
```

Stochastic and mini-batch need far fewer epochs than batch to give the same result.
Training uses a fixed random seed, so the same settings always give the same weights.

### Prediction

```sh
make predict ARGS=data/dataset_test.csv
```

Writes `houses.csv` from `models/weights.json`. Other paths can be given:

```sh
make predict ARGS="data/dataset_test.csv models/weights.json houses.csv"
```

### Checking the accuracy

Here's how to compare `houses.csv` with the truth file:

```sh
.venv/bin/pip install scikit-learn
.venv/bin/python3 -c "
import csv
from sklearn.metrics import accuracy_score
truth = [r['Hogwarts House'] for r in csv.DictReader(open('dataset_truth.csv'))]
pred  = [r['Hogwarts House'] for r in csv.DictReader(open('houses.csv'))]
print(f'Accuracy: {accuracy_score(truth, pred) * 100:.2f}%')"
```

## Bonus

- `describe` shows extra statistics (`Missing`, `Range`).
- Stochastic gradient descent (`-a stochastic`).
- Mini-batch gradient descent (`-a mini-batch`).
- Interactive menu (`make tui`).

## Cleaning

```sh
make clean      # removes caches and houses.csv
make fclean     # also removes the trained models
make uninstall  # also removes .venv
```
