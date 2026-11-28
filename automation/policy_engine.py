from dataclasses import dataclass


@dataclass
class ScalingPolicy:
    scale_out_cpu: float = 75.0
    scale_in_cpu: float = 30.0
    minimum_instances: int = 1
    maximum_instances: int = 5
    scale_step: int = 1


DEFAULT_POLICY = ScalingPolicy()


def evaluate_scaling_policy(
    predicted_cpu,
    current_instances,
    policy=DEFAULT_POLICY,
):
    """
    Return SCALE_OUT, SCALE_IN, or NO_ACTION.
    """

    predicted_cpu = float(predicted_cpu)
    current_instances = int(current_instances)

    if (
        predicted_cpu >= policy.scale_out_cpu
        and current_instances < policy.maximum_instances
    ):
        return {
            "action": "SCALE_OUT",
            "reason": (
                f"Predicted CPU {predicted_cpu:.2f}% is at or above "
                f"the {policy.scale_out_cpu:.2f}% scale-out threshold"
            ),
            "target_instances": min(
                current_instances + policy.scale_step,
                policy.maximum_instances,
            ),
        }

    if (
        predicted_cpu <= policy.scale_in_cpu
        and current_instances > policy.minimum_instances
    ):
        return {
            "action": "SCALE_IN",
            "reason": (
                f"Predicted CPU {predicted_cpu:.2f}% is at or below "
                f"the {policy.scale_in_cpu:.2f}% scale-in threshold"
            ),
            "target_instances": max(
                current_instances - policy.scale_step,
                policy.minimum_instances,
            ),
        }

    return {
        "action": "NO_ACTION",
        "reason": (
            f"Predicted CPU {predicted_cpu:.2f}% is within "
            "the permitted operating range"
        ),
        "target_instances": current_instances,
    }