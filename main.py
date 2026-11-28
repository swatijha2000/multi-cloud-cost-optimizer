from monitoring.monitor import check_aws, check_azure
from decision.decision_engine import decide_cloud
from automation.actions import switch_to_aws, switch_to_azure
from datetime import datetime
from monitoring.metrics import get_metrics
import time
import os

print(" Multi-Cloud Failover System Started...\n")

while True:
    aws_status = check_aws()
    azure_status = check_azure()
    metrics = get_metrics()

    cpu = metrics["cpu"]
    memory = metrics["memory"]
    response_time = metrics["response_time"]

    

    print(f"AWS Status: {aws_status}, Azure Status: {azure_status}")

    print(
        f"CPU:{cpu}% "
        f"MEM:{memory}% "
        f"RT:{response_time}ms"
    )

    decision = decide_cloud(aws_status, azure_status)

    # Decision handling
    if decision == "USE_AWS":
        switch_to_aws()
    elif decision == "USE_AZURE":
        switch_to_azure()
    else:
        print(" No server available")

    log_file = os.path.join(os.path.dirname(__file__), "logs.txt")

    #  Logging
    with open(log_file, "a") as f:
        f.write(
    f"{datetime.now()} | "
    f"AWS:{aws_status} | "
    f"Azure:{azure_status} | "
    f"CPU:{cpu} | "
    f"MEM:{memory} | "
    f"RT:{response_time} | "
    f"Decision:{decision}\n"
)

    print("-" * 40)

    time.sleep(10)