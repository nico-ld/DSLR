class Model:
    def __init__(self) -> None:
        self.dataset_train: str = "data/dataset_train.csv"
        self.dataset_test: str = "data/dataset_test.csv"
        self.epochs: int = 1000
        self.learning_rate: float = 0.20