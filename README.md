# T-Shirt Production Line Simulation

This project is a discrete-event simulation of a T-shirt manufacturing process, built using Python and the `simpy` library. It models the flow of products through a series of machines, collects performance data, and analyzes the system to identify production bottlenecks.

## Project Overview

The simulation models a three-stage production line:

1.  Fabric Cutting
2.  Screen Printing
3.  Heat Pressing

The script simulates product arrivals, processing times, and random machine failures to provide insights into the system's efficiency. Key performance indicators (KPIs) such as machine utilization, queue lengths, and product wait times are tracked and analyzed.

## Features

- **Discrete-Event Simulation**: Accurately models a sequential manufacturing process.
- **Stochastic Events**: Incorporates randomness for product inter-arrival times, processing durations, and machine failures to mimic real-world variability.
- **Bottleneck Analysis**: Automatically identifies the machine with the highest average queue length and utilization, pointing to the primary constraint in the production line.
- **Data Logging**: Generates a detailed report (`simulation_output.txt`) containing an event table and summary statistics for each simulation run.
- **Visualization**: Creates plots for machine queue lengths and utilization over time using `matplotlib` for clear visual analysis.

## Project Structure

- `Factory_simulation.py`: The main Python script containing the simulation logic. It defines the production line, runs the simulation, and generates all outputs.
- `simulation_output.txt`: A text file that is generated after a simulation run. It contains the detailed event log and the final statistical report.

## Requirements

The script requires the following Python libraries:

- `simpy`
- `numpy`
- `matplotlib`

You can install them by running:

```bash
pip install simpy numpy matplotlib
```

## How to Run it

1.  **Run the script from the terminal:**
    Navigate to the project's directory and execute the script.

    ```bash
    python Factory_simulation.py
    ```

2.  **Provide input:**
    The program will prompt you to enter a seed value for the random number generator and the total simulation time in minutes.

3.  **View the results:**
    Once the simulation is complete, the summary report will be saved to `simulation_output.txt`, and the plots will be displayed on the screen.
