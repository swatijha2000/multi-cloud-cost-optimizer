from decision.pricing_engine import get_cheapest_cloud


CPU_LIMIT = 80.0
MEMORY_LIMIT = 85.0
RESPONSE_TIME_LIMIT = 500.0


def _resource_is_healthy(cpu, memory, response_time):
    return (
        float(cpu) < CPU_LIMIT
        and float(memory) < MEMORY_LIMIT
        and float(response_time) < RESPONSE_TIME_LIMIT
    )


def decide_cloud(
    aws_status,
    azure_status,
    aws_cpu=0.0,
    aws_memory=0.0,
    aws_response_time=0.0,
    azure_cpu=0.0,
    azure_memory=0.0,
    azure_response_time=0.0,
):
    """
    Select a cloud based on:
    1. Availability
    2. Resource thresholds
    3. Estimated dynamic price
    """

    aws_eligible = bool(aws_status) and _resource_is_healthy(
        aws_cpu,
        aws_memory,
        aws_response_time,
    )

    azure_eligible = bool(azure_status) and _resource_is_healthy(
        azure_cpu,
        azure_memory,
        azure_response_time,
    )

    selected_cloud, prices = get_cheapest_cloud(
        aws_available=aws_eligible,
        azure_available=azure_eligible,
        aws_cpu=aws_cpu,
        aws_memory=aws_memory,
        azure_cpu=azure_cpu,
        azure_memory=azure_memory,
    )

    if selected_cloud == "AWS":
        return "USE_AWS", prices

    if selected_cloud == "AZURE":
        return "USE_AZURE", prices

    return "NO_SERVER", prices