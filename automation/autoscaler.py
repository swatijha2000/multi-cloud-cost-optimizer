import os
from datetime import datetime


SIMULATION_MODE = (
    os.getenv("AUTOSCALER_SIMULATION", "true").lower() == "true"
)


class AutoScaler:
    def __init__(self):
        self.instance_counts = {
            "AWS": int(os.getenv("AWS_INITIAL_INSTANCES", "1")),
            "AZURE": int(os.getenv("AZURE_INITIAL_INSTANCES", "1")),
        }

    def get_instance_count(self, provider):
        return self.instance_counts.get(provider.upper(), 1)

    def apply_action(self, provider, policy_result):
        provider = provider.upper()
        action = policy_result["action"]
        target_instances = policy_result["target_instances"]

        current_instances = self.get_instance_count(provider)

        if action == "NO_ACTION":
            return {
                "provider": provider,
                "action": action,
                "previous_instances": current_instances,
                "target_instances": current_instances,
                "simulation": SIMULATION_MODE,
                "timestamp": datetime.now().isoformat(),
            }

        if SIMULATION_MODE:
            print(
                f"[SIMULATION] {provider}: {action}, "
                f"{current_instances} -> {target_instances} instances"
            )

            self.instance_counts[provider] = target_instances

        else:
            # Future implementation:
            # call AWS Auto Scaling or Azure VM Scale Sets here.
            raise NotImplementedError(
                "Real cloud scaling has not been enabled. "
                "Set AUTOSCALER_SIMULATION=true."
            )

        return {
            "provider": provider,
            "action": action,
            "previous_instances": current_instances,
            "target_instances": target_instances,
            "simulation": SIMULATION_MODE,
            "timestamp": datetime.now().isoformat(),
        }