# Multi-Cloud Cost Optimization & Resilience Framework

## Features

- Multi-cloud deployment (AWS + Azure)
- Automatic failover system
- Cost-based decision making (simulated)
- Logging and monitoring
- Graph-based analysis

## Technologies Used

- Python
- Flask
- AWS EC2
- Azure VM
- Matplotlib

## How to Run

1. Deploy flask_app.py on AWS & Azure
2. Run main.py locally
3. Generate logs
4. Run graph.py for visualization

### Resource-Aware Monitoring

The framework collects CPU utilization, memory utilization, response
time, and availability data for workload-placement decisions.

### Dynamic Pricing Engine

The pricing engine calculates an estimated hourly cost for AWS and
Azure using configurable base prices and utilization-based adjustment.
The framework selects the lowest-cost eligible provider.

### Predictive Policy-Based Auto Scaling

The prediction engine uses recent CPU history to estimate future
utilization. The policy engine evaluates the predicted load against
scale-out and scale-in thresholds. The autoscaler currently operates
in simulation mode to prevent accidental creation of billable cloud
resources.

### Scaling Policies

- Scale out when predicted CPU is 75% or higher
- Scale in when predicted CPU is 30% or lower
- Minimum instances: 1
- Maximum instances: 5
- Scaling increment: 1 instance

### Safety

Real cloud scaling is disabled by default. Set:

AUTOSCALER_SIMULATION=true
