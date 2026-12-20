# 🚦 UrbanFlow — Optimise roads before building them

**Road Safety Hackathon 2027 · Centre of Excellence for Road Safety (CoERS), IIT Madras**
**Theme 01 — Safer Speeds on Rural Roads and Highways · Team Flow**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg?logo=react&logoColor=black)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev/)
[![Leaflet](https://img.shields.io/badge/Leaflet-1.9-199900.svg?logo=leaflet&logoColor=white)](https://leafletjs.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)

**UrbanFlow** is a working full-stack proof of concept (PoC) that models congestion on real road networks and finds **zero-construction road-use fixes before recommending expensive widening**. It simulates Wardrop User Equilibrium, detects bottlenecks and Braess-paradox shortcuts, tests **one-way street conversions first**, adds widenings only when needed, and lets planners compare all three scenarios on an interactive map.

### Submission pack (Online Hackathon Submission Guidelines)

| Card | Requirement | Submission file / link | Compliance |
|---|---|---|---|
| **01 · Idea submission** (required) | PDF/doc/PPT covering all 8 points (Theme, Problem definition, Road users and place, Proposed solution, Novelty, Road safety impact, Evidence, Feasibility) | [`presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf) | **1 page**, plain text, heading + all 8 labelled points in order |
| **02 · Proof of Concept** (optional) | One repository with source, configuration, sample data, scripts + README covering all 8 sections | This repository / ZIP of repo · README below | Source, config, sample data, tests, `scripts/reproduce_poc.py`, results JSON; README has all 8 required sections; 13/13 tests pass |
| **03 · Demo video** (optional) | Working product, **2 minutes max**, Google Drive link with view access | https://youtu.be/9bdTs4jLGm8 · local [`presentations/UrbanFlow_Demo_Subtitled.mp4`](presentations/UrbanFlow_Demo_Subtitled.mp4) | **56 s** (< 2 min), screen recording of live prototype with captions |
| **04 · Pitch deck** (optional) | PDF or PPT, **50 MB max**, ≤10 slides recommended, **novelty first**, all 8 topics | [`presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf) · editable [`.pptx`](presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pptx) | **10 slides**, **~1.2 MB** (< 50 MB), starts with Novelty (slide 2), covers all 8 topics in order + evidence/links slide |
| **PoC results (machine-readable)** | Reproducible numbers | [`data/processed/poc_results.json`](data/processed/poc_results.json) | Regenerate with `python3 scripts/reproduce_poc.py` |

> **Before uploading to Google Drive:** put the idea PDF, repository ZIP, demo MP4 and pitch deck PDF in one Drive folder, set sharing to “Anyone with the link can view”, replace the YouTube link in this README with the Drive video link if required by the organisers, and test every link in an incognito window. See [Submission checklist (Google Drive)](#10-submission-checklist-google-drive).

---

## 📑 Contents

1. [Theme and problem](#1-theme-and-problem)
2. [Solution overview](#2-solution-overview)
3. [How it works](#3-how-it-works)
4. [Setup and run](#4-setup-and-run)
5. [Data or Components](#5-data-or-components)
6. [Results](#6-results)
7. [Demo and pitch links](#7-demo-and-pitch-links)
8. [Team](#8-team)
9. [Technical references & repository layout](#9-technical-references--repository-layout)
10. [Submission checklist (Google Drive)](#10-submission-checklist-google-drive)

---

## 1. Theme and problem

### Theme
**Theme 01 — Safer Speeds on Rural Roads and Highways.**
UrbanFlow targets the **road-design and low-cost intervention** side of the theme: reducing peak-hour oversaturation, stop-go queuing and speed variance on high-speed arterial/highway corridors by changing how existing road space is used (one-way conversions) before spending on new lanes or flyovers. The engine runs on any OpenStreetMap road network; the PoC is demonstrated on Kochi's arterial network.

### Clear problem definition
Peak-hour demand oversaturates arterial corridors, producing stop-go queues and speed variance that increase crash risk. Agencies typically respond with expensive widening or flyovers, while cheap changes in how existing roads are used—such as converting a corridor to one-way—are rarely simulated before money is spent. UrbanFlow gives planners a fast, reproducible way to test those low-cost changes first and quantify the effect before a field trial.

### Road users and place
- **Who gets hurt:** commuters, two-wheeler riders, pedestrians and freight users who share congested junctions and corridors. Two-wheeler occupants (46.2%) and pedestrians (20.6%) together made up more than two-thirds of India's road deaths in 2024 (CoERS hackathon brief / MoRTH 2024 data).
- **Where and when:** congested arterial corridors and junctions during morning/evening peak hours. The PoC models **Kochi Central, Kerala** — 490 junctions and 1,200 directed links — at 100% baseline demand (27,300 vph) and a **200% surge** (54,600 vph). The same pipeline applies to state highways and rural district networks with OSM coverage.
- **Evidence of harm (national):** in 2024, **70.8%** of road deaths occurred in rural areas, over-speeding was linked to about **70%** of crashes, and National Highways carried **36.6%** of deaths on about **31%** of accidents (source: MoRTH 2024 data cited in the [CoERS Road Safety Hackathon 2027 brief](https://coers.iitm.ac.in/road-safety-hackathon-2027/)).
- **Evidence from the PoC:** on the Kochi arterial network at 200% demand, **295 of 1,200 links** are severely congested (V/C ≥ 0.95) and average trip time is **77.1 min**.

### Why this matters for road safety
Oversaturated, stop-go traffic creates speed differentials, queuing and conflict exposure at junctions. Removing unnecessary counter-flow/shortcut movements with a one-way conversion can reduce conflict points and smooth flow without new construction. **UrbanFlow measures congestion and travel-time proxies now; crash reduction must be validated in a field pilot.**

---

## 2. Solution overview

### What it does
UrbanFlow loads a real OSM road network, solves traffic equilibrium, finds where traffic breaks down, and recommends the cheapest effective road-use intervention:
1. **Load roads** — OpenStreetMap network (built-in Kochi/NYC datasets or any bbox/city on demand).
2. **Simulate** — Wardrop User Equilibrium with BPR congestion functions and the Method of Successive Averages (MSA).
3. **Find** — severe bottlenecks (V/C ≥ 0.95), Braess-paradox shortcuts, and corridors with viable parallel alternatives (Tarjan bridge safeguard prevents cutting off connectivity).
4. **Test one-ways first** — converting a road to one-way removes counter-flow and gives **+40% forward capacity** with **zero new construction**.
5. **Widen only if needed** — +1 lane / +50% capacity on remaining bottlenecks.
6. **Compare** — three scenarios (one-ways only, widenings only, combined) side-by-side on an interactive Leaflet map, with live streaming progress and ETA.

### What it does and who uses it
| User | Use |
|---|---|
| Municipal corporation / city traffic police road-safety cell | Screen low-cost corridor changes before field trials; compare scenarios with stakeholders. |
| PWD / state highway authority / NHAI planners | Prioritise bottleneck fixes and test one-way/flow redistribution before capital works. |
| Transport & road-safety consultants | Reproducible before/after equilibrium analysis with open data. |
| Researchers / students | Benchmark Braess-paradox interventions, OSM network experiments and optimization heuristics. |

### Novelty (what is new and why it matters)
- **Braess Paradox as a design tool, not just a textbook demo.** UrbanFlow searches for shortcut/counter-flow links whose restriction improves network-wide travel time, and recommends a **designated one-way conversion** rather than closing local access.
- **Directional, capacity-aware one-way conversion.** The forward edge is preserved, the opposing edge is removed, and forward capacity is increased by 40% to reflect reallocated road space. The user can flip direction and inspect the effect.
- **Topology-safe candidate search.** A Tarjan/bridge check and major-arterial filter prevent candidates that would disconnect the network or strangle trunk corridors.
- **Every recommendation is proven by re-simulation.** Nothing is a black-box score: each candidate is simulated under equilibrium, and the combined package is re-simulated before display.
- **Live, multi-core, browser-native decision support.** Candidate evaluations run in parallel threads; results stream over SSE with ETA; a 3-scenario bottom dock lets planners compare outcomes instantly.

### Current stage
**Working full-stack PoC** — not just a concept:
- React 18 + TypeScript + Vite + Leaflet dashboard; FastAPI + Python simulation/optimization engine.
- Real Kochi OSM arterial network: 490 junctions, 1,200 directed links, 14 OD corridors, 27,300 vph (54,600 vph at 200% surge).
- Live MSA/optimizer streaming, interactive route inspector, directional one-way arrows, scenario comparison dock.
- **13/13 backend tests pass** (`pytest`); full PoC is reproducible from this repository with one command.

---

## 3. How it works

### Approach and pipeline
```mermaid
flowchart LR
    A["1 · OSM network<br/>490 junctions / 1,200 links<br/>+ OD demand"] --> B["2 · BPR + MSA<br/>Wardrop equilibrium"]
    B --> C["3 · Bottlenecks<br/>V/C >= 0.95<br/>Braess shortcuts"]
    C --> D["4 · Candidate search<br/>parallel corridor check<br/>Tarjan bridge filter"]
    D --> E["5 · Simulate each fix<br/>ONE_WAY first (+40% fwd)<br/>WIDEN if needed (+50%)"]
    E --> F["6 · Compare 3 scenarios<br/>one-ways · widenings · combined"]
```

### Key algorithms
- **BPR link delay:** $t_e(v_e) = t_{0,e}\,[1 + \alpha (v_e/C_e)^\beta]$, with defaults $\alpha = 0.15$, $\beta = 4.0$.
- **Wardrop User Equilibrium via MSA:** repeated all-or-nothing shortest-path assignment, averaged with step size $\lambda_k = 1/(k+1)$ until relative flow gap < tolerance. Origins are batched across CPU threads; Rustworkx Dijkstra is used when installed, with NetworkX fallback.
- **Corridor Alternative Analysis:** excludes bridges (Tarjan/NetworkX bridge finding) and major multilane arterials from closure; scores active non-bridge links by V/C and alternative-path hops; selects severe bottlenecks (V/C ≥ 0.70) for widening; deduplicates candidates so no edge gets both interventions.
- **One-way conversion (`ONE_WAY`):** finds opposing edge $v \to u$, deletes it, adds opposing lanes to forward edge and multiplies forward capacity by 1.40. If no opposing edge exists, removes the directed shortcut.
- **Widening (`WIDEN`):** adds +1 lane and expands capacity by ×1.50.
- **Three scenarios:** all one-way recommendations, all widening recommendations, and a non-conflicting combined package (one-way priority or widening priority).

Full mathematical derivations and implementation details are in [`architecture/README.md`](architecture/README.md) and [`specs/`](specs/).

### System architecture & components
```mermaid
flowchart TD
    subgraph UI["Frontend — React 18 + TypeScript + Vite + Leaflet"]
        MAP["Interactive map: V/C colours, one-way arrows, route inspector"]
        DOCK["3-scenario comparison dock"]
        SSE["EventSource SSE client (simulation + optimizer progress / ETA)"]
    end
    subgraph API["Backend — FastAPI + Uvicorn + Pydantic"]
        REST["REST endpoints + SSE streams"]
        OPT["Multi-core optimizer / candidate evaluation"]
        SIM["Traffic assignment engine (BPR + MSA)"]
        OSM["OSM Overpass loader + disk cache"]
    end
    subgraph CORE["Algorithms"]
        BPR["BPR volume-delay"]
        MSA["MSA user equilibrium"]
        BRAESS["Braess shortcut / corridor alternative analysis"]
        TARJAN["Tarjan bridge protection"]
        INTERV["ONE_WAY / WIDEN / CLOSE interventions"]
    end
    UI --> API
    REST --> SIM --> BPR
    SIM --> MSA
    REST --> OPT --> BRAESS
    OPT --> TARJAN
    OPT --> INTERV
    OPT --> SIM
    REST --> OSM
```

- **Frontend:** [`frontend/src/App.tsx`](frontend/src/App.tsx), [`frontend/src/services/api.ts`](frontend/src/services/api.ts), [`frontend/src/types/index.ts`](frontend/src/types/index.ts).
- **Backend:** [`backend/app/main.py`](backend/app/main.py), API routers in [`backend/app/api/`](backend/app/api/), engine in [`backend/app/core/`](backend/app/core/).
- **Core modules:** `assignment.py` (MSA + shortest paths), `bpr.py` (delay functions), `optimizer.py` (candidate discovery), `intervention.py` (one-way/widening/closure), `osm_loader.py` (live OSM import), `graph_model.py` (schemas), `bottleneck.py`.
- **Sample datasets:** [`data/processed/`](data/processed/); synthetic benchmark graphs: [`backend/app/data/synthetic_graphs.py`](backend/app/data/synthetic_graphs.py).

### Interactive workflow
1. **Step 1 — Baseline:** choose network/demand, run equilibrium; see average trip time, average speed, congested links and V/C-coloured map.
2. **Step 2 — Optimizer:** evaluates up to 20 candidates concurrently; streams progress, ETA and recommendation cards (`Convert to 1-way`, `Add +1 lane`) with change + effect.
3. **Compare scenarios:** bottom dock shows One-Ways Only, Corridor Widenings and Combined; click any action chip to inspect/focus the corridor on the map.

### API reference
| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Health check. |
| `/api/graphs` | GET | List available networks. |
| `/api/graphs/{graph_id}` | GET | Fetch graph topology and geometry. |
| `/api/graphs/{graph_id}/demand` | GET | Fetch default OD demand matrix. |
| `/api/simulate` | POST | Run MSA equilibrium simulation. |
| `/api/simulate/stream` | GET (SSE) | Stream MSA iterations with ETA, then final result. |
| `/api/optimizer/recommend` | POST | Synchronous candidate discovery and recommendations. |
| `/api/optimizer/stream-optimize` | GET (SSE) | Multi-core optimizer with live progress, discoveries, ETA, final result. |
| `/api/interventions/evaluate` | POST | Simulate proposed interventions vs baseline. |
| `/api/osm/locations` | GET | Curated city list for random sampling. |
| `/api/osm/fetch` | POST | Fetch OSM network for a bounding box. |
| `/api/osm/random` | GET/POST | Fetch a random curated city/area and simulate. |
| `/api/analysis/area` | POST | Analyse a selected bounding box / area. |
| `/api/benchmarks/braess` | GET | Classic Braess Paradox benchmark. |

Interactive OpenAPI docs: [http://localhost:8000/docs](http://localhost:8000/docs).

---

## 4. Setup and run

### Prerequisites
- **Python** 3.10+ (tested with Python 3.14)
- **Node.js** 18+ (`pnpm` recommended, `npm` supported)

### One-command start (Linux / macOS)
```bash
chmod +x run.sh
./run.sh
```
The launcher creates the Python venv, installs backend/frontend dependencies, loads `.env` files, starts FastAPI on `http://localhost:8000` and Vite on `http://localhost:3000`, and shuts both down on `Ctrl+C`.

### One-command start (Windows)
```cmd
run.bat
```
(or double-click `run.bat` / `start.bat`).

### Manual setup
**Terminal 1 — backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
PYTHONPATH=. uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
**Terminal 2 — frontend:**
```bash
cd frontend
pnpm install                      # or: npm install
pnpm run dev                      # or: npm run dev
```
Environment templates are in [`backend/.env.example`](backend/.env.example) and [`frontend/.env.example`](frontend/.env.example).

### Reproduce the PoC results (no server needed)
From the repository root:
```bash
python3 scripts/reproduce_poc.py
```
This runs baseline simulation → 20-candidate optimizer → three scenario evaluations through the FastAPI app and writes [`data/processed/poc_results.json`](data/processed/poc_results.json). Expected output on the included Kochi dataset:
```text
Baseline: 77.1 min | 35.7 km/h | 295 congested links
Optimizer: 14 recommendations (9 one-way, 5 widening)
One-way only: 52.2 min (-32.2%)
Widening only: 64.9 min (-15.8%)
Combined: 45.9 min (-40.5%)
```

### Tests
```bash
PYTHONPATH=backend python3 -m pytest backend/tests/ -q
```
Result: **13 passed** (simulation/optimizer/API tests plus OSM import/area tests; OSM tests require internet access to Overpass). Frontend type-check/build:
```bash
cd frontend && pnpm install && pnpm run build
```
Basic benchmark (Braess proof) is also available at `GET /api/benchmarks/braess` when the backend is running.

---

## 5. Data or Components

### Datasets included
| Dataset | Location | Size / content | Source & notes |
|---|---|---|---|
| **Kochi arterial network** (demo network) | `data/processed/kochi_arterial_graph.json`, `kochi_arterial_network.geojson`, `kochi_arterial_od_matrix.json` | 490 junctions, 1,200 directed links; 14 OD corridors, 27,300 vph baseline; morning-peak synthetic OD | OpenStreetMap via OSMnx/Overpass, extracted by `scripts/extract_kochi_network.py`; capacities/free-flow speeds assigned from IRC:106 road-class heuristics. |
| **Kochi full network** | `data/processed/kochi_graph.json`, `kochi_network.geojson`, `kochi_od_matrix.json` | 8,337 junctions, 21,974 directed links; same 14 OD corridors | Same OSM extraction, stored for larger-network experiments. |
| **New York Midtown arterial grid** | `data/processed/new_york_graph.json`, `new_york_od_matrix.json` | 1,255 nodes, 1,502 directed links; 16 OD corridors, 19,200 vph | Included sample city network (also available as `new_york` graph). |
| **Synthetic benchmark networks** | `backend/app/data/synthetic_graphs.py` | Braess 4-node, Braess 3-route, expanded 8-node, 3×3 grid, bottleneck bridge | Used by unit tests to verify equilibrium, Braess detection and bridge protection. |
| **Live OSM import** | `/api/osm/fetch`, `/api/osm/random`, `/api/analysis/area` | Any bounding box/city on demand; local cache | OpenStreetMap contributors, ODbL; curated city presets in `backend/app/api/routes_osm.py`. |

**Data limitations:** OD demand is generated by a synthetic gravity/hub model (not calibrated to field traffic counts); BPR parameters (α=0.15, β=4.0) and IRC:106 class-based capacities are defaults; OSM geometry/attributes may contain omissions. See [Results → Where it fails](#where-it-fails).

### Software components and cost
| Component | Choice | Cost |
|---|---|---|
| Frontend | React 18, TypeScript, Vite 5, Leaflet 1.9, Lucide icons | ₹0 (open source) |
| Backend / API | Python 3.10+, FastAPI, Uvicorn, Pydantic v2, SSE | ₹0 |
| Simulation & optimization | NumPy, SciPy, NetworkX (optional Rustworkx/PyTorch acceleration if installed), OSMnx/GeoPandas/Shapely for data prep | ₹0 |
| Data | OpenStreetMap extracts (ODbL), included sample datasets | ₹0 |
| Local deployment | Laptop / workstation | **₹0** — no licences, paid APIs or cloud GPU needed |
| Hosted deployment (larger/multi-city use) | 4 vCPU / 16 GB VM estimate (compute ~₹7,500 + storage/DB ~₹1,000 + bandwidth ~₹1,000) | **≈ ₹9,500/month (≈ $115)** |
| Field pilot | Signage, road markings, traffic management, monitoring/enforcement; no new road construction | To be estimated with pilot municipality; substantially lower than widening/flyover works |

Hardware: no hardware is required for the PoC; optional future hardware is limited to traffic-count cameras/speed sensors for live calibration.

---

## 6. Results

### Road safety target and how we measure it
- **Target outcome:** a **≥30% reduction in peak-hour oversaturation and stop-go/queuing exposure** on treated corridors, without new construction. One-way conversions remove counter-flow conflicts and smooth flow (reducing speed variance and junction conflict exposure), which is the pathway to fewer crashes/injuries.
- **Measured in the PoC:** average trip time, number of links with V/C ≥ 0.95, average network speed, and side-by-side comparison of one-ways only, widenings only and combined.
- **Measured in the field pilot:** 7-day before/after traffic counts, speed and conflict surveys, a road-safety audit, and police crash/FIR data over 3–6 months. **Simulation metrics are proxies, not crash counts; crash reduction will be measured in the pilot, not claimed from simulation alone.**

### Test conditions (reproducible)
- **Network:** Kochi Central arterial network, OpenStreetMap — 490 junctions, 1,200 directed links; 14 OD corridors; 27,300 vph baseline demand, **54,600 vph at 200% surge**.
- **Simulation:** BPR cost model, α=0.15, β=4.0; MSA user equilibrium, 30 iterations, relative-flow-gap tolerance 1e-3; static deterministic assignment.
- **Optimizer:** 20 candidates evaluated (14 one-way candidates + 6 widening candidates), minimum 0.5% travel-time savings threshold; 14 recommendations accepted (9 one-way, 5 widening).
- **Environment:** developer laptop (Linux, Python 3.14); full reproduction script wall time ~11 s. Run `python3 scripts/reproduce_poc.py` to regenerate [`data/processed/poc_results.json`](data/processed/poc_results.json).

### Headline numbers — live prototype, 200% surge demand
| Scenario | Actions applied | Avg trip time | Change vs baseline | Severely congested links (V/C ≥ 0.95) |
|---|---:|---:|---:|---:|
| **Baseline (no action)** | 0 | **77.1 min** | — | 295 |
| **One-Way Conversions only** | 9 | **52.2 min** | **−32.2%** (zero construction) | 276 |
| **Corridor Widenings only** | 5 | **64.9 min** | **−15.8%** (needs construction) | 300 |
| **Combined package** | 14 | **45.9 min** | **−40.5%** | 264 |

- Baseline average network speed: **35.7 km/h** → 36.2 km/h (one-way) / 36.0 km/h (widening) / **36.3 km/h** (combined).
- **One-way conversions deliver ~80% of the combined travel-time benefit with no new lanes** (−32.2% vs −40.5%).
- Top single recommendations at 200% surge: `Road 1048` one-way (−20.4%, 77.1→61.4 min), `Lakeshore-Madavana Service Road` one-way (−10.0%), `Mahatma Gandhi Road` widening (+1 lane, −9.2%), `Road 523` widening (−5.0%), `Jew Street` one-way (−4.8%).
- Synthetic Braess test: adding shortcut B→C increases equilibrium travel time (asserted in tests and at `/api/benchmarks/braess`); optimizer removes/converts the shortcut and recovers travel time.

### Tests
- Backend test suite: **13/13 passing** (`PYTHONPATH=backend python3 -m pytest backend/tests/ -q`, 2026-12-20).
  - `test_simulation_and_optimizer.py` (7 tests): BPR formula, Braess paradox increase, expanded-network Braess detection, 3-route Braess optimizer, API optimizer recommendation, SSE simulation/optimizer streaming with ETA.
  - `test_osm_and_random_selection.py` (6 tests): health/root endpoints, curated locations, random OSM city (incl. Paris), custom bbox fetch, area analysis.
- Frontend build command configured (`tsc && vite build`); run after `pnpm install`.

### Where it fails / limitations
We report these openly:
1. **Not a crash-prediction model.** Results are travel-time, speed and V/C congestion proxies. Crash/conflict reduction is not simulated; it must be measured in a field pilot with before/after counts, speed/conflict surveys and police crash (FIR) data.
2. **Static, deterministic equilibrium.** No time-of-day dynamics, signal timing, ramp metering or stochastic demand; OD demand is synthetic and not calibrated to real traffic counts.
3. **Default parameters.** BPR α=0.15/β=4.0 and IRC:106 class-based lanes/capacities are heuristics, not surveyed values; OSM data quality varies.
4. **Mixed Indian traffic not explicitly modelled.** Two-wheelers, pedestrians, auto-rickshaws and heterogeneous lane behaviour are not separate agent classes yet; speed variance / vulnerable-user exposure is not yet a metric.
5. **One-way conversion trade-offs.** The model assumes +40% forward capacity; reverse-direction trips and local property access may suffer, and flow can shift to parallel streets (widen-only scenario shows severely congested links 295→300). Direction choice and field safety audit are essential.
6. **Heuristic optimization.** Corridor Alternative Analysis evaluates single-action candidates + a combined package; it is not a globally optimal network design solver.
7. **Convergence cap.** Demo uses 30 MSA iterations for interactivity (convergence flag `false` at 30 iterations in the 200% run); higher iteration budgets improve equilibrium convergence at the cost of runtime.
8. **Validation scope.** Tested on synthetic benchmark graphs and Kochi OSM data; no rural/highway field validation yet. OSM-dependent endpoints require internet access.

---

## 7. Demo and pitch links
- **Demo video (YouTube):** https://youtu.be/9bdTs4jLGm8 — 56 s screen recording of the working prototype with captions (under the 2-minute limit); local copy: [`presentations/UrbanFlow_Demo_Subtitled.mp4`](presentations/UrbanFlow_Demo_Subtitled.mp4), subtitles: [`presentations/UrbanFlow_Demo_Subtitles.srt`](presentations/UrbanFlow_Demo_Subtitles.srt).
- **Pitch deck (10 slides, PDF, ~1.2 MB):** [`presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf) — editable source: [`presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pptx`](presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pptx). Ordered **Novelty first** (slide 2), then The solution, Current stage, Road safety impact, Feasibility & adoption, Scalability, Team, Roadmap, plus an Evidence/Validation/Links slide.
- **Idea description (1 page, PDF):** [`presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf) — covers all 8 idea-submission points (Theme; Problem definition; Road users and place; Proposed solution; Novelty; Road safety impact; Evidence; Feasibility).
- **Repository:** https://github.com/JVN321/flow
- **Presenter:** John Varghese Nettady (Team Flow).

---

## 8. Team

**Team Flow** — built by **John Varghese Nettady** (Team Lead).

| Who | What they built |
|---|---|
| **John Varghese Nettady** | Full-stack development (React/TypeScript/Leaflet UI, FastAPI backend, SSE streaming); traffic simulation and optimization algorithms (BPR, MSA, Braess/corridor analysis, Tarjan bridge protection, one-way/widening interventions); OSM/geospatial data pipeline and IRC:106 capacity heuristics; test suite, documentation, pitch deck and demo video. |

Skills: Python/FastAPI, React/TypeScript, graph algorithms, traffic assignment, OpenStreetMap/GeoPandas, product design, technical writing.

---

## 9. Technical references & repository layout

- **Architecture & algorithm manual:** [`architecture/README.md`](architecture/README.md)
- **Engineering specs:** [`specs/00_SYSTEM_ARCHITECTURE.md`](specs/00_SYSTEM_ARCHITECTURE.md), [`specs/01_BACKEND_SPEC.md`](specs/01_BACKEND_SPEC.md), [`specs/02_FRONTEND_SPEC.md`](specs/02_FRONTEND_SPEC.md), [`specs/03_MAP_DATA_PIPELINE_SPEC.md`](specs/03_MAP_DATA_PIPELINE_SPEC.md), [`specs/04_SIMULATION_AND_OPTIMIZER_ENGINE_GUIDE.md`](specs/04_SIMULATION_AND_OPTIMIZER_ENGINE_GUIDE.md)
- **PoC reproduction:** [`scripts/reproduce_poc.py`](scripts/reproduce_poc.py) → [`data/processed/poc_results.json`](data/processed/poc_results.json)
- **Data extraction/experiment scripts:** [`scripts/extract_kochi_network.py`](scripts/extract_kochi_network.py), [`scripts/run_kochi_optimization_experiment.py`](scripts/run_kochi_optimization_experiment.py)
- **Launchers:** [`run.sh`](run.sh) (Linux/macOS), [`run.bat`](run.bat) (Windows), [`setup_env.sh`](setup_env.sh), [`setup_env.bat`](setup_env.bat)

```text
urbanflow/
├── backend/
│   ├── app/
│   │   ├── api/               # FastAPI routes (graphs, simulate, optimizer, interventions, osm, analysis, benchmarks)
│   │   ├── core/              # BPR, MSA assignment, optimizer, interventions, OSM loader, schemas
│   │   ├── data/              # Synthetic benchmark graphs
│   │   └── main.py
│   ├── tests/                 # 13 backend tests (pytest)
│   └── requirements.txt
├── frontend/
│   └── src/                   # React + TypeScript + Leaflet dashboard, API client, types
├── data/processed/            # Kochi arterial/full graphs + OD matrices, NYC dataset, PoC results JSON
├── scripts/                   # OSM extraction, experiment runner, reproduce_poc.py
├── presentations/             # Pitch deck (PPTX/PDF), idea description PDF, demo video + subtitles
├── architecture/              # Architecture & algorithm reference manual
├── specs/                     # System, backend, frontend, data pipeline, engine specs
├── run.sh / run.bat           # One-command launchers
└── README.md                  # This hackathon README
```

**Attribution:** Road-network data © OpenStreetMap contributors (ODbL), extracted with OSMnx/Overpass. Congestion formulas follow the US Bureau of Public Roads BPR function; capacity/speed assumptions reference IRC:106 road-class guidance. National harm statistics are from MoRTH 2024 data as cited in the CoERS Road Safety Hackathon 2027 brief. All other code and sample data are original work for this submission.

---

## 10. Submission checklist (Google Drive)

Per the **Online Hackathon Submission Guidelines** (Card 01 required; Cards 02–04 optional but recommended):

- [ ] **Card 01 — Idea submission (required):** upload [`presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Idea_Description.pdf) — 1 page, all 8 points covered.
- [ ] **Card 02 — Proof of Concept:** create and upload one ZIP of this repository (source, configuration, sample data, tests, scripts, README):

  ```bash
  zip -r UrbanFlow_PoC_Repository.zip . \
    -x '.git/*' 'backend/venv/*' 'frontend/node_modules/*' '**/__pycache__/*' '.pytest_cache/*'
  ```
  Confirm the ZIP extracts and the README covers all 8 sections (Theme and problem; Solution overview; How it works; Setup and run; Data or Components; Results; Demo and pitch links; Team).
- [ ] **Card 03 — Demo video:** upload [`presentations/UrbanFlow_Demo_Subtitled.mp4`](presentations/UrbanFlow_Demo_Subtitled.mp4) (56 s, under the 2-minute limit) to Google Drive, or use https://youtu.be/9bdTs4jLGm8 if external links are accepted; ensure view access.
- [ ] **Card 04 — Pitch deck:** upload [`presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf`](presentations/UrbanFlow_RoadSafetyHackathon2027_Pitch_Deck.pdf) (10 slides, ~1.2 MB, novelty first, all 8 topics) — PDF or editable `.pptx` is available.
- [ ] Put all files in one Google Drive folder, set sharing to **“Anyone with the link can view”**, and copy the folder link.
- [ ] Update the links in this README (Section 7) and re-upload the ZIP/PDF if you replace the YouTube link with the Google Drive video link.
- [ ] Open every link in a private/incognito window and confirm files open and download without signing in.
