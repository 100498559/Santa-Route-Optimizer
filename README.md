# 🎅 Santa Route Optimizer

**What if Santa had to deliver presents to every capital in the world in a single night?**

Santa Route Optimizer is an interactive route optimization application that explores this challenge using the **Travelling Salesman Problem (TSP)**.

The application calculates and compares routes connecting the North Pole with 195 capital destinations around the world, returning to the starting point. It combines optimization algorithms, geographic visualization, performance benchmarking and an interactive educational interface.

The goal is not only to find shorter routes, but also to understand how different optimization strategies perform when solving the same problem.

## 🌍 Overview

The application provides an interactive globe where users can explore destinations, visualize optimized routes and compare the results of different algorithms.

**Main features**

- **195 destinations:** A global route covering 193 UN member states, Vatican City and Palestine.
- **Interactive 3D-style globe:** Explore destinations and visualize the calculated route.
- **Five optimization algorithms:** Compare different approaches to the Travelling Salesman Problem.
- **Live computation progress:** Follow optimization progress and cancel running computations.
- **Algorithm benchmarking:** Compare route distances and execution times.
- **Interactive itinerary:** Explore the sequence of destinations in the optimized route.
- **CSV export:** Export benchmark results for further analysis.
- **Educational section:** Learn how the algorithms work and explore their Python implementations.
- **Windows launcher:** Start and stop the application without manually using a terminal.

## 🧠 Optimization Algorithms

The project implements five approaches to the Travelling Salesman Problem:

| Algorithm | Approach |
|---|---|
| Nearest Neighbor | Greedy construction of a route by selecting the closest unvisited destination. |
| 2-opt | Improves an initial route by removing crossing edges and reducing total distance. |
| Simulated Annealing | Uses probabilistic exploration and gradual cooling to search for better solutions. |
| Genetic Algorithm | Evolves a population of candidate routes through selection, crossover and mutation. |
| OR-Tools | Uses Google OR-Tools with Guided Local Search to improve candidate routes. |

The algorithms provide different trade-offs between solution quality and computational time.

**Important:** Finding the globally optimal route for this full-size problem is not guaranteed. The application compares heuristic and local-search approaches rather than proving optimality.

## 📊 Benchmarking

The application includes benchmarking functionality to compare algorithms under controlled conditions.

Results can be evaluated using:

- Total route distance.
- Execution time.
- Best, average, median and worst results.
- Standard deviation across repeated runs.

Benchmark results can be exported to CSV.

The project also includes reproducible benchmark configurations. Results depend on the machine and computational budget, so execution times should be interpreted in that context.

## 🛠️ Technology Stack

**Backend**
- Python 3.12
- FastAPI
- NumPy
- Google OR-Tools
- Multiprocessing

**Frontend**
- React
- TypeScript
- Vite
- MapLibre GL
- Recharts

**Other**
- REST API
- CSV data processing
- Geographic distance calculations
- Windows batch launchers

## 🖥️ Screenshots

| Main application | Algorithm comparison |
|---|---|
| ![Main application](docs/desktop.png) | ![Algorithm comparison](docs/compare.png) |

| Educational section | Mobile layout |
|---|---|
| ![Learn section](docs/learn.png) | ![Mobile layout](docs/mobile.png) |

## 🚀 Getting Started

### Windows — Easy installation

The project includes a Windows launcher designed for users without programming experience.

1. Install **Python 3.12 (64-bit)** from [python.org](https://www.python.org/downloads/).
2. Download and extract the Windows ZIP package.
3. Double-click `START.bat`.
4. Wait for the initial setup to complete. Your browser will open automatically.
5. Keep the terminal window open while using the application.

To stop the application, close the terminal window or double-click `STOP.bat`.

For installation or environment repair, use `SETUP.bat`.

The first launch requires an internet connection to install the Python dependencies. Subsequent launches are faster.

**The Windows launcher has been tested on a real Windows computer.**

### Manual installation

For developers who prefer running the application manually:

```bash
# Create a virtual environment
python -m venv .venv

# Activate it (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start the backend
uvicorn main:app --reload
```

The API is available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

The frontend is already included as a prebuilt application in the Windows package.

To build it independently, install Node.js 20+ and run:

```bash
cd frontend
npm ci
npm run build
```

## 🏗️ Project Structure

```text
santa-route-optimizer/
│
├── algorithms/       # Optimization algorithms
├── docs/             # Application screenshots
├── frontend/         # React + TypeScript application
├── results/          # Benchmark results
│
├── main.py           # FastAPI application
├── engine.py         # Optimization engine and distance calculations
├── worker.py         # Computation process management
├── build_data.py     # Geographic data generation
├── capitals.csv      # Capital destinations and coordinates
│
├── START.bat         # Start the application
├── STOP.bat          # Stop the application
├── SETUP.bat         # Setup and repair environment
│
├── requirements.txt
├── constraints.txt
└── README.md
```

## 📐 Mathematical Model

The application uses the Haversine formula to calculate great-circle distances between geographic coordinates.

- Earth radius: 6,371.0088 km.
- Distances are calculated using a symmetric distance matrix.
- The route starts and ends at the North Pole.
- The model estimates geographic distance, not real-world flight paths.

Travel time is estimated using distance, assumed speed and stop duration. Changing these assumptions affects the time estimate, not the route optimization itself.

Capital selection and geographic data are documented in `capitals.csv`.

## ⚠️ Limitations

- Routes represent great-circle distances, not actual flight paths.
- The model does not account for weather, air traffic, geopolitical restrictions or other real-world flight constraints.
- Heuristic algorithms do not guarantee a globally optimal solution.
- Benchmark results vary depending on hardware and computational budget.
- The application is designed as an educational and experimental optimization project, not a real-world navigation system.

## 🎯 Project Motivation

The idea came from a simple Christmas question:

**How would Santa plan the most efficient journey to visit every capital in the world?**

What starts as a festive thought becomes a challenging optimization problem involving graph theory, combinatorial optimization, algorithm design and data visualization.

This project explores how different computational strategies approach the same problem, making their results visible and comparable through an interactive application.

---

**Built as a personal project combining optimization algorithms, software engineering, data visualization and a little Christmas magic.** 🎄
