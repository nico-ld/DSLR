class Model:
    def __init__(
        self, dataset_train: str = "data/dataset_train.csv",
        dataset_test: str = "data/dataset_test.csv",
        epochs: int = 1000,
        learning_rate: float = 0.20,
        gradient = "Gradient descent"
    ) -> None:
        self.dataset_train: str = dataset_train
        self.dataset_test: str = dataset_test

        self.epochs: int = epochs
        self.learning_rate: float = learning_rate

        self.gradient = gradient
