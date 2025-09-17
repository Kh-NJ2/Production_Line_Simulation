import random
import simpy
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plt

machines_config = [
    {'name': 'Fabric Cutting', 'process_time': (5, 7, 6), 'failure_rate': 0.02, 'repair_time': (5, 10)},
    {'name': 'Screen Printing', 'process_time': (7, 12, 9), 'failure_rate': 0.08, 'repair_time': (10, 15)},
    {'name': 'Heat Pressing', 'process_time': (3, 6, 4.5), 'failure_rate': 0.03, 'repair_time': (4, 8)}
]

class TshirtProductionLine:
    def __init__(self, env, simulation_time, seed):
        self.env = env
        self.seed = seed
        self.machines = [simpy.Resource(env, capacity=1) for _ in machines_config]
        self.simulation_time = simulation_time

        self.product_data = []
        self.machine_utilization = defaultdict(list)
        self.queue_history = defaultdict(list)
        self.downtime_log = []
        self.completed_products = 0
        self.output_lines = []

        self.env.process(self.run())

    def run(self):
        product_id = 0
        while self.env.now < self.simulation_time and product_id < 20:
            interarrival = random.expovariate(1/10)     # Exponential distribution for interarrival times
            yield self.env.timeout(interarrival)
            product_id += 1
            self.env.process(self.process_product(product_id))

    def process_product(self, pid):
        arrival = self.env.now      # Record arrival time of product
        current_time = arrival      
        times = {'ID': pid, 'Arrival': round(arrival, 2)}
        wait_time = 0
        process_time = 0

        for i, machine in enumerate(self.machines):
            m_conf = machines_config[i]
            res = self.machines[i]
            

            with res.request() as req:
                queue_len = len(res.queue)      # Get current queue length for this machine
                self.queue_history[i].append((self.env.now, queue_len))     # Log queue length over time
                times[f"{m_conf['name']} Queue"] = queue_len  # Track queue in table
                yield req       # Wait until machine resource is available

                start = self.env.now
                times[f"{m_conf['name']} Start"] = round(start, 2)
                wait_time += start - current_time

                # Simulate possible machine failure
                failed = random.random() < m_conf['failure_rate']
                if failed:
                    repair = random.uniform(*m_conf['repair_time'])
                    self.downtime_log.append({'machine': m_conf['name'], 'time': self.env.now, 'duration': repair})
                    yield self.env.timeout(repair)      # Simulate repair time delay

                duration = random.triangular(*m_conf['process_time'])   # Processing time for this machine
                self.machine_utilization[i].append((self.env.now, 1))   # Mark machine as busy
                yield self.env.timeout(duration)    # Simulate processing delay
                self.machine_utilization[i].append((self.env.now, 0))   # Mark machine as idle

                end = self.env.now
                times[f"{m_conf['name']} End"] = round(end, 2)
                process_time += duration
                current_time = end

        # Record overall wait, processing, and exit times for product
        times['Wait Time'] = round(wait_time, 2)
        times['Process Time'] = round(process_time, 2)
        times['Exit'] = round(current_time, 2)

        self.product_data.append(times)
        self.completed_products += 1

    def print_event_table(self):
        self.output_lines.append("\nSimulation Table (20 T-Shirts):")
        # Create table headers: ID | Arrival | each machine's Queue - Start - End times | Wait | Process | Exit
        headers = ['ID', 'Arrival'] + [f"{m['name']} {stage}" for m in machines_config for stage in ('Queue', 'Start', 'End')] + \
                  ['Wait Time', 'Process Time', 'Exit']
        self.output_lines.append(" | ".join(f"{h:<18}" for h in headers))
        for data in self.product_data:
            self.output_lines.append(" | ".join(f"{str(data.get(h, '')):<18}" for h in headers))

    def print_stats(self):
        self.output_lines.append(f"\nSimulation Results ({self.simulation_time} minutes):")
        self.output_lines.append(f"Seed used: {self.seed} \n")
        self.output_lines.append(f"Total T-shirts produced: {self.completed_products}")

        if self.product_data:
            # Calculate average wait time across all products
            avg_wait = sum(d['Wait Time'] for d in self.product_data) / len(self.product_data)
            # Calculate average processing time across all products
            avg_process = sum(d['Process Time'] for d in self.product_data) / len(self.product_data)
            self.output_lines.append(f"Average wait time: {avg_wait:.2f} minutes")
            self.output_lines.append(f"Average processing time: {avg_process:.2f} minutes")

        self.output_lines.append("\nMachine Statistics:")
        bottleneck_index = None     # Track which machine is bottleneck
        max_queue = -1      # Highest average queue length found
        max_util = -1       # Highest average utilization length found

        for i, m in enumerate(machines_config):
            usage = self.machine_utilization[i]     # Utilization events for each machine 
            if usage:
                utilizations = [val for time, val in usage]
                avg_util = sum(utilizations) / len(utilizations)
                queue_lengths = [q[1] for q in self.queue_history[i]]
                avg_queue = sum(queue_lengths) / len(queue_lengths) if queue_lengths else 0
                self.output_lines.append(f"\n{i + 1} ({m['name']}):")
                self.output_lines.append(
                    f"  Average queue length: {avg_queue:.1f}" +
                    (f" (about {round(avg_queue)} shirt{'s' if round(avg_queue) != 1 else ''})" if round(avg_queue) != 0 else "")
                )
                self.output_lines.append(f"  Average utilization: {avg_util * 100:.1f}%")

                # Identify bottleneck as machine with highest queue or tied queue but higher utilization
                if avg_queue > max_queue or (avg_queue == max_queue and avg_util > max_util):
                    max_queue = avg_queue
                    max_util = avg_util
                    bottleneck_index = i

                # Identifying performance issues
                if avg_util > 0.85:
                    self.output_lines.append(" High utilization - likely a bottleneck.")
                    self.output_lines.append(" Cause: Long processing times.")
                elif avg_util < 0.30:
                    self.output_lines.append(" Low utilization - might be idle often.")
                    self.output_lines.append(" Cause: Either demand is too low or other machines are too slow.")
                else:
                    self.output_lines.append("  Balanced utilization.")

                if avg_queue >= 2:
                    self.output_lines.append("  High queue length - likely a bottleneck.")
                    self.output_lines.append("  Cause: Machine is too slow.")
    

        if bottleneck_index is not None:
            self.output_lines.append(f"\nBottleneck identified: Machine {bottleneck_index + 1} ({machines_config[bottleneck_index]['name']})")

        # Log downtime events or state no failures occurred
        self.output_lines.append("\nDowntime Events:")
        if not self.downtime_log:
            self.output_lines.append("  No machine failures occurred.")
        else:
            for event in self.downtime_log:
                self.output_lines.append(f"  {event['machine']} failed at {event['time']:.2f} min for {event['duration']:.2f} min")

    def plot_results(self):
        # Plot queue lengths over time
        plt.figure(figsize=(12, 6))
        for i, m in enumerate(machines_config):
            if self.queue_history[i]:
                times, lengths = zip(*self.queue_history[i])    # Separate times and queue lengths
                plt.plot(times, lengths, label=f"{m['name']} Queue")
        plt.title("Queue Lengths Over Time")
        plt.xlabel("Time (minutes)")
        plt.ylabel("Queue Length")
        plt.legend()
        plt.grid(True)
        plt.show()

        # Plot utilization over time
        plt.figure(figsize=(12, 6))
        for i, m in enumerate(machines_config):
            if self.machine_utilization[i]:
                times = [t for t, val in self.machine_utilization[i]]    # Extract time points
                utils = [val for t, val in self.machine_utilization[i]]  # Extract utilization values (1 or 0)
                plt.step(times, utils, where='post', label=f"{m['name']} Utilization")
        plt.title("Machine Utilization Over Time")
        plt.xlabel("Time (minutes)")
        plt.ylabel("Utilization (1=busy, 0=idle)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()   # To prevent overlap
        plt.show()


def run_factory_sim():
    seed = int(input("Enter desired seed value: "))
    random.seed(seed)
    np.random.seed(seed)
    env = simpy.Environment()   # Initialize SimPy simulation environment
    sim_time = int(input("Enter simulation time: "))
    factory = TshirtProductionLine(env, sim_time, seed)
    env.run(until=sim_time)     # Run the simulation until the specified time
    factory.print_event_table()
    factory.print_stats()
    with open("simulation_output.txt", "w") as f:   # Save all output lines to simulation_output.txt file
        f.write("\n".join(factory.output_lines))

    factory.plot_results()    

        
if __name__ == '__main__':
    run_factory_sim()
