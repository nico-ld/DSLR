from dataclasses import dataclass

from srcs.describe.describe import describe
from srcs.logistic_regression.logreg_helper import DEFAULT_WEIGHTS
from srcs.logistic_regression.logreg_predict import predict
from srcs.logistic_regression.logreg_predict_helper import DEFAULT_OUTPUT
from srcs.logistic_regression.logreg_train import train
from srcs.visualization.histogram import histogram
from srcs.visualization.pair_plot import pair_plot
from srcs.visualization.scatter_plot import scatter_plot

FUNCTIONS: list[str] = [
    "Describe",
    "Histogram",
    "Pair plot",
    "Scatter plot",
    "Train model",
    "Predict house"
]


@dataclass
class Model:
    dataset_train: str = "data/dataset_train.csv"
    dataset_test: str = "data/dataset_test.csv"

    weights: str = DEFAULT_WEIGHTS
    output: str = DEFAULT_OUTPUT

    epochs: int = 1000
    learning_rate: float = 0.20
    gradient = "Gradient descent"

    def call(self, function: int) -> None:
        match function:
            case 0: describe(self.dataset_train)
            case 1: histogram(self.dataset_train)
            case 2: pair_plot(self.dataset_train)
            case 3: scatter_plot(self.dataset_train)
            case 4: train(self.dataset_train, self.weights)
            case 5:
                predict(self.dataset_test, self.weights, self.output)


