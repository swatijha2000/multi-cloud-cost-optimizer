from datetime import datetime
import os
import time

from monitoring.monitor import check_aws, check_azure
from monitoring.metrics import get_metrics

from decision.decision_engine import decide_cloud
from decision.prediction_engine import LoadPredictor

from automation.actions import switch_to_aws, switch_to_azure
from automation.policy_engine import evaluate_scaling_policy
from automation.autoscaler import AutoScaler


CHECK_INTERVAL_SECONDS = 10

predictors = {
    "AWS": LoadPredictor(history_size=10),
    "AZURE": LoadPredictor(history_size=10),
}

autoscaler = AutoScaler()


def normalize_metrics(raw_metrics):
    """
    Support both provider-specific metrics and the older common format.
    """

    if "aws" in raw_metrics and "azure" in raw_metrics:
        return raw_metrics

    common = {
        "cpu": float(raw_metrics.get("cpu", 0.0)),
        "memory": float(raw_metrics.get("memory", 0.0)),
        "response_time": float(
            raw_metrics.get("response_time", 0.0)
        ),
    }

    return {
        "aws": common.copy(),
        "azure": common.copy(),
    }


def log_result(
    aws_status,
    azure_status,
    metrics,
    decision,
    prices,
    prediction,
    scaling_result,
):
    log_file = os.path.join(
        os.path.dirname(__file__),
        "logs.txt",
    )

    aws = metrics["aws"]
    azure = metrics["azure"]

    aws_cost = prices["AWS"].estimated_hourly_cost
    azure_cost = prices["AZURE"].estimated_hourly_cost

    with open(log_file, "a", encoding="utf-8") as file:
        file.write(
            f"{datetime.now().isoformat()} | "
            f"AWS:{aws_status} | "
            f"Azure:{azure_status} | "
            f"AWS_CPU:{aws['cpu']} | "
            f"AWS_MEM:{aws['memory']} | "
            f"AWS_RT:{aws['response_time']} | "
            f"AZURE_CPU:{azure['cpu']} | "
            f"AZURE_MEM:{azure['memory']} | "
            f"AZURE_RT:{azure['response_time']} | "
            f"AWS_COST:{aws_cost} | "
            f"AZURE_COST:{azure_cost} | "
            f"PREDICTED_CPU:{prediction} | "
            f"SCALE_ACTION:{scaling_result['action']} | "
            f"TARGET_INSTANCES:"
            f"{scaling_result['target_instances']} | "
            f"Decision:{decision}\n"
        )


print("Multi-Cloud Cost Optimization System Started...\n")


while True:
    try:
        aws_status = check_aws()
        azure_status = check_azure()

        raw_metrics = get_metrics()
        metrics = normalize_metrics(raw_metrics)

        aws = metrics["aws"]
        azure = metrics["azure"]

        decision, prices = decide_cloud(
            aws_status=aws_status,
            azure_status=azure_status,
            aws_cpu=aws["cpu"],
            aws_memory=aws["memory"],
            aws_response_time=aws["response_time"],
            azure_cpu=azure["cpu"],
            azure_memory=azure["memory"],
            azure_response_time=azure["response_time"],
        )

        print(f"AWS available: {aws_status}")
        print(f"Azure available: {azure_status}")
        print(
            f"AWS estimated cost: "
            f"${prices['AWS'].estimated_hourly_cost}/hour"
        )
        print(
            f"Azure estimated cost: "
            f"${prices['AZURE'].estimated_hourly_cost}/hour"
        )
        print(f"Decision: {decision}")

        if decision == "USE_AWS":
            selected_provider = "AWS"
            selected_metrics = aws
            switch_to_aws()

        elif decision == "USE_AZURE":
            selected_provider = "AZURE"
            selected_metrics = azure
            switch_to_azure()

        else:
            selected_provider = None
            selected_metrics = None
            print("No eligible cloud server is available")

        if selected_provider:
            predictor = predictors[selected_provider]
            predictor.add_cpu_value(selected_metrics["cpu"])

            prediction_result = predictor.get_prediction()
            predicted_cpu = prediction_result["predicted_cpu"]

            current_instances = autoscaler.get_instance_count(
                selected_provider
            )

            policy_result = evaluate_scaling_policy(
                predicted_cpu=predicted_cpu,
                current_instances=current_instances,
            )

            scaling_result = autoscaler.apply_action(
                provider=selected_provider,
                policy_result=policy_result,
            )

            print(f"Predicted CPU: {predicted_cpu}%")
            print(f"Scaling decision: {policy_result['action']}")
            print(f"Reason: {policy_result['reason']}")

        else:
            predicted_cpu = 0.0
            scaling_result = {
                "action": "NO_ACTION",
                "target_instances": 0,
            }

        log_result(
            aws_status=aws_status,
            azure_status=azure_status,
            metrics=metrics,
            decision=decision,
            prices=prices,
            prediction=predicted_cpu,
            scaling_result=scaling_result,
        )

        print("-" * 70)
        time.sleep(CHECK_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nMulti-cloud optimizer stopped by user.")
        break

    except Exception as error:
        print(f"Processing error: {error}")
        time.sleep(CHECK_INTERVAL_SECONDS)