import psutil
import random

def get_metrics():

    cpu = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory().percent

    response_time = random.randint(50, 200)

    return {
        "cpu": cpu,
        "memory": memory,
        "response_time": response_time
    }