from collections import deque


class LoadPredictor:
    def __init__(self, history_size=10):
        if history_size < 2:
            raise ValueError("history_size must be at least 2")

        self.history_size = history_size
        self.cpu_history = deque(maxlen=history_size)

    def add_cpu_value(self, cpu_percent):
        cpu_percent = max(0.0, min(float(cpu_percent), 100.0))
        self.cpu_history.append(cpu_percent)

    def moving_average(self):
        if not self.cpu_history:
            return 0.0

        return sum(self.cpu_history) / len(self.cpu_history)

    def predict_next_cpu(self):
        """
        Predict the next CPU level using the average recent trend.

        This provides a lightweight predictive model suitable for
        a prototype without requiring external ML libraries.
        """
        values = list(self.cpu_history)

        if not values:
            return 0.0

        if len(values) == 1:
            return round(values[0], 2)

        changes = [
            values[index] - values[index - 1]
            for index in range(1, len(values))
        ]

        average_change = sum(changes) / len(changes)
        prediction = values[-1] + average_change

        prediction = max(0.0, min(prediction, 100.0))
        return round(prediction, 2)

    def get_prediction(self):
        return {
            "samples": len(self.cpu_history),
            "moving_average": round(self.moving_average(), 2),
            "predicted_cpu": self.predict_next_cpu(),
        }