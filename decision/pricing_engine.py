import os
from dataclasses import dataclass


@dataclass
class CloudPrice:
    provider: str
    base_hourly_price: float
    utilization_surcharge: float
    estimated_hourly_cost: float


def _read_float(variable_name, default_value):
    """
    Read pricing configuration from an environment variable.
    Return the default value if the variable is missing or invalid.
    """
    try:
        return float(os.getenv(variable_name, default_value))
    except (TypeError, ValueError):
        return float(default_value)


def calculate_dynamic_price(provider, cpu_percent=0.0, memory_percent=0.0):
    """
    Calculate an estimated hourly cloud cost.

    This is a prototype pricing model:
    estimated cost = base price + utilization surcharge
    """

    provider = provider.upper()

    if provider == "AWS":
        base_price = _read_float("AWS_BASE_HOURLY_PRICE", 0.096)
    elif provider == "AZURE":
        base_price = _read_float("AZURE_BASE_HOURLY_PRICE", 0.0832)
    else:
        raise ValueError(f"Unsupported cloud provider: {provider}")

    cpu_percent = max(0.0, min(float(cpu_percent), 100.0))
    memory_percent = max(0.0, min(float(memory_percent), 100.0))

    # CPU has 60% weight and memory has 40% weight.
    utilization_factor = (
        (cpu_percent / 100.0) * 0.60
        + (memory_percent / 100.0) * 0.40
    )

    # Maximum prototype surcharge is 25% of the base price.
    utilization_surcharge = base_price * utilization_factor * 0.25
    estimated_cost = base_price + utilization_surcharge

    return CloudPrice(
        provider=provider,
        base_hourly_price=round(base_price, 6),
        utilization_surcharge=round(utilization_surcharge, 6),
        estimated_hourly_cost=round(estimated_cost, 6),
    )


def get_cloud_prices(
    aws_cpu=0.0,
    aws_memory=0.0,
    azure_cpu=0.0,
    azure_memory=0.0,
):
    aws_price = calculate_dynamic_price(
        provider="AWS",
        cpu_percent=aws_cpu,
        memory_percent=aws_memory,
    )

    azure_price = calculate_dynamic_price(
        provider="AZURE",
        cpu_percent=azure_cpu,
        memory_percent=azure_memory,
    )

    return {
        "AWS": aws_price,
        "AZURE": azure_price,
    }


def get_cheapest_cloud(
    aws_available,
    azure_available,
    aws_cpu=0.0,
    aws_memory=0.0,
    azure_cpu=0.0,
    azure_memory=0.0,
):
    prices = get_cloud_prices(
        aws_cpu=aws_cpu,
        aws_memory=aws_memory,
        azure_cpu=azure_cpu,
        azure_memory=azure_memory,
    )

    if aws_available and azure_available:
        if (
            prices["AWS"].estimated_hourly_cost
            <= prices["AZURE"].estimated_hourly_cost
        ):
            selected_cloud = "AWS"
        else:
            selected_cloud = "AZURE"

    elif aws_available:
        selected_cloud = "AWS"

    elif azure_available:
        selected_cloud = "AZURE"

    else:
        selected_cloud = None

    return selected_cloud, prices