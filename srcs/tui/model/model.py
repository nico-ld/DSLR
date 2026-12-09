from dataclasses import dataclass
from time import sleep
from random import randint

from srcs.describe.describe import describe
from srcs.logistic_regression.logreg_helper import DEFAULT_WEIGHTS
from srcs.logistic_regression.logreg_predict import predict
from srcs.logistic_regression.logreg_predict_helper import DEFAULT_OUTPUT
from srcs.logistic_regression.logreg_train import train
from srcs.logistic_regression.logreg_train_helper import (
    DEFAULT_ALGORITHM,
    DEFAULT_BATCH_SIZE,
    DEFAULT_EPOCHS,
    DEFAULT_LEARNING_RATE,
)
from srcs.visualization.histogram import histogram
from srcs.visualization.pair_plot import pair_plot
from srcs.visualization.scatter_plot import scatter_plot

# TUI label -> algorithm name used by train()
GRADIENTS: dict[str, str] = {
    "batch": "Gradient descent",
    "stochastic": "Stochastic",
    "mini-batch": "Mini-batch",
}
ALGORITHM_OF: dict[str, str] = {
    label: algorithm for algorithm, label in GRADIENTS.items()
}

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

    epochs: int = DEFAULT_EPOCHS
    learning_rate: float = DEFAULT_LEARNING_RATE
    gradient: str = GRADIENTS[DEFAULT_ALGORITHM]
    batch_size: int = DEFAULT_BATCH_SIZE

    def call(self, function: int) -> None:
        match function:
            case 0: describe(self.dataset_train)
            case 1: histogram(self.dataset_train)
            case 2: pair_plot(self.dataset_train)
            case 3: scatter_plot(self.dataset_train)
            case 4:
                train(
                    self.dataset_train,
                    self.weights,
                    ALGORITHM_OF[self.gradient],
                    self.epochs,
                    self.learning_rate,
                    self.batch_size,
                )
            case 5:
                self.__improved_predict()

    def __improved_predict(self) -> None:
        predict(self.dataset_test, self.weights, self.output)

        if (randint(0, 67) > 42):
            return

        print()
        joined: str = ""
        for i, letter in enumerate("CEEEEEEPEEEEEEEENDAAANT"):
            joined += letter
            print("\r\033[0K" + ("" if i % 2 else "\033[1m"), end="")
            print(f"{joined}\033[0m", end="", flush=True)
            sleep(0.21)
        print("\n\n")

        print(
            "Pour s'être trompée et avoir accusé injustement un professeur, "
            "mais avoir cru jusqu'au bout en ses idées, j'offre 500 points"
            "à Texas Granger !\n"
        )
        sleep(1)

        print(
            "A Henry PotdeBeurre, pour avoir compris l'intrigue et réussi "
            "un délit de fuite sans se faire prendre, j'offre 500 points"
            "à Nintendor !\n"
        )
        sleep(1)

        print(
            "Et enfin ! A la nana qui est là-bas - et parce qu'elle est "
            "vachement bonne - et puis d't'façon j'fais qu'est c'que j'veux,"
            "10 milliards de points pour \n"
        )
        sleep(0.42)

        for letter in "NINTENDOOOOOOOR":
            print(letter, end="", flush=True)
            sleep(0.1)
        print()
