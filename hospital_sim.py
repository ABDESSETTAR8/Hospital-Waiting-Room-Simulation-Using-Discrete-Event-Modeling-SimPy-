#import libraries
import simpy
#simpy → simulation engine (handles time, events, queues)
import random
#random → generates randomness (arrivals, service times)
#Without randomness → simulation is not realistic


RANDOM_SEED = 42
#ensures same results every run (important for reproducibility)
SIM_TIME = 200
#simulation runs from time 0 → 200


def run_simulation(num_patients, arrival_rate, service_time_max, num_doctors):
    #Runs one complete simulation and Returns performance metrics
    random.seed(RANDOM_SEED)
    #Fixes randomness → same experiment each run
    env = simpy.Environment()
    #Creates the simulation clock
    doctor = simpy.Resource(env, capacity=num_doctors)
    #Models the doctor(s) and how many patients can be treated at once
    waiting_times, start_times, end_times = [], [], []

    # One patient's journey: arrive → wait → treat → leave
    def patient(name):
        arrival = env.now
        print(f"{name} arrives at {arrival:.2f}")
        #env.now → current simulation time / This is an event: patient arrives
        with doctor.request() as req:
            yield req
        #If doctor free → continue immediately
        #If busy → wait in queue 
        #This is where queue is implemented automatically    
            start = env.now
            waiting_times.append(start - arrival)
            start_times.append(start)
        # Compute waiting time
        # Store metrics   
            print(f"{name} starts treatment at {start:.2f} (waited {start - arrival:.2f})")
            yield env.timeout(random.randint(5, service_time_max))
        # Patient is being treated
        # Doctor is busy during this time    
            end_times.append(env.now)
            print(f"{name} leaves at {env.now:.2f}")
        #Patient leaves system

    # Spawn patients one by one with random gaps between arrivals
    def generator():
    #This creates multiple patients over time
        for i in range(num_patients):
            yield env.timeout(random.expovariate(1.0 / arrival_rate))
            #Sometimes patients arrive quickly
            #Sometimes there are gaps
            env.process(patient(f"Patient {i}"))
            # Adds patient to simulation
            # Runs in parallel with others

    env.process(generator())
    env.run(until=SIM_TIME)
    #Start generating patients
    #Run simulation until time = 200

    if not waiting_times:
        return None
    #Avoid division by zero if no patients processed

    busy_time = sum(end_times[i] - start_times[i] for i in range(len(end_times)))
    return {
        #Total time doctors were working
        "avg_wait":    sum(waiting_times) / len(waiting_times),
        "patients":    len(end_times),
        "utilization": busy_time / (SIM_TIME * num_doctors)
    }


def main():
    print("\n========== HOSPITAL WAITING ROOM SIMULATION ==========\n")

    scenarios = [
        {"name": "Base Case",         "num_patients": 50, "arrival_rate": 5, "service_time_max": 8, "num_doctors": 1},
        {"name": "More Doctors",      "num_patients": 50, "arrival_rate": 5, "service_time_max": 8, "num_doctors": 2},
        {"name": "High Arrival Rate", "num_patients": 50, "arrival_rate": 2, "service_time_max": 8, "num_doctors": 1},
        {"name": "Faster Service",    "num_patients": 50, "arrival_rate": 5, "service_time_max": 5, "num_doctors": 1},
    ]

    results = []
    for s in scenarios:
        print(f"\n--- Running Scenario: {s['name']} ---\n")
        res = run_simulation(s["num_patients"], s["arrival_rate"], s["service_time_max"], s["num_doctors"])
        if res:
            results.append((s["name"], s["num_doctors"], res))

    print("\n========== FINAL RESULTS ==========\n")
    print(f"{'Scenario':<20}{'Doctors':<10}{'Avg Wait':<15}{'Utilization':<15}{'Patients'}")
    for name, doctors, res in results:
        print(f"{name:<20}{doctors:<10}{res['avg_wait']:<15.2f}{res['utilization']:<15.2f}{res['patients']}")
    print("\n=====================================================\n")


if __name__ == "__main__":
    main()