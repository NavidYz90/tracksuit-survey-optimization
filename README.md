# Tracksuit - Data Scientist (Survey) Interview: Technical Take-Home Solution

## 1- Overview

This project addresses a survey design and allocation problem that arises in real-world market research operations. The objective is to determine how to structure surveys in advance so that each category receives the required number of qualified respondents, while minimizing overall cost and maintaining a good respondent experience.

At its core, the problem is a combinatorial optimization problem, and can be considered **NP-hard**. This is because we must decide how to group categories into surveys under multiple constraints, and the number of possible survey configurations grows exponentially as the number of categories increases. As a result, exact methods are not practical, and heuristic or metaheuristic approaches are required.


To provide a high-level overview, the following diagram summarizes the end-to-end solution pipeline:

```mermaid
flowchart LR
    A[Input Data<br/>Incidence Rate, Length] --> B[Feature Engineering<br/>E_i, T_i]
    B --> C[Optimization Models]
    
    C --> C1[Greedy]
    C --> C2[GA + SA]
    C --> C3[Hybrid Greedy + GA + SA]
    
    C1 --> D[Survey Allocation]
    C2 --> D
    C3 --> D
    
    D --> E[Monte Carlo Simulation]
    E --> F[Evaluation Metrics<br/>Cost, Burden, Success Rate]

```
The data provided for each category includes:
  
* an **incidence rate**, representing the probability that a respondent qualifies for that category
* a **category survey length**, representing the time required to complete that category’s questions
  
Using this information, we can estimate:
  
* the number of respondents required to achieve the target number of qualified completes
* the expected time a respondent spends when exposed to a survey
  
A key concept in this problem is respondent burden, which refers to the expected total time a respondent spends completing a survey. In this project, burden is modeled as:
  
* the sum of expected category completion times
* plus an additional penalty for each category qualifier shown to the respondent
  
This reflects the practical reality that longer and more complex surveys reduce engagement and data quality.
  
The goal is to design survey structures such that:
  
* each category receives approximately 200 qualified respondents per month
* the average respondent burden remains below 480 seconds (8 minutes)
* the total number of respondents (i.e., cost) is minimized
* the number of categories shown in a single survey remains feasible
  
This 8-minute constraint is critical, as it directly impacts respondent engagement, data quality, and contractual obligations with survey providers.
  
In this task, category qualifiers are assumed to take no time for simplicity. However, I explicitly considered that in real-world settings, showing too many qualifiers introduces additional screening time and can negatively affect respondent experience and survey flow. As a result, the solution controls both the number of categories per survey and the overall expected survey length to ensure feasibility and realism.
  
These objectives introduce important trade-offs:
  
* combining many categories into a single survey reduces the total number of respondents required
* but increases respondent burden
* while splitting categories across surveys improves user experience but increases cost
  
In addition, the problem is inherently probabilistic, since qualification depends on incidence rates. Therefore, any proposed solution must be validated through simulation to ensure that it reliably meets the required targets over time. To address this, I use Monte Carlo simulation to evaluate how each survey design performs over repeated realizations of respondent behavior.
  
To solve this problem, I developed an interactive optimization framework that allows the user to:
  
* select different solution approaches
* adjust key parameters such as the maximum number of categories (K) and qualifier penalty (q)
* control optimization priorities through weighted objectives in the metaheuristic models
  
Within this framework, three complementary approaches are implemented:
  
* a **Greedy baseline**, which incrementally constructs survey groupings by prioritizing categories with higher required exposure and packing them into feasible surveys under time and size constraints. This provides a fast and interpretable solution, but its local decision-making limits its ability to capture global trade-offs between cost and burden.
  
* a **Pure Metaheuristic approach (Genetic Algorithm with Local Search)**, which formulates the problem as a search over survey configurations. A population of candidate solutions is evolved through selection, crossover, and mutation, while a local search component refines high-quality solutions. This enables the model to explore a much broader solution space and better balance competing objectives such as respondent cost, burden, and survey count.
  
* a **Hybrid Greedy-Seeded Metaheuristic**, which initializes the search process using the greedy solution and its perturbations. This combines the strong feasibility and structure of the greedy approach with the global exploration capability of the metaheuristic, improving convergence speed and leading to higher-quality solutions in practice.
  
Each approach generates a survey policy, which is then evaluated using Monte Carlo simulation to verify that it satisfies all constraints in expectation.
  
---
  
## 2- Approaches Implemented
  
### 2-1 **Model 1: Greedy Approach**
  
The first approach is a structured greedy heuristic designed to construct feasible survey configurations before the month begins. The key idea is to prioritize the most difficult categories and pack them into surveys while respecting feasibility constraints, then allocate respondents in a way that efficiently satisfies all category requirements. This approach builds the solution step by step using locally optimal decisions, without performing global search.
  
It serves as an acceptable baseline by balancing interpretability, computational efficiency, and strict adherence to constraints. While it does not guarantee global optimality, it provides a fast and reliable method for generating valid and practical solutions.
  
The approach operates in two main stages:
  
  
#### a. Survey Construction
  
Each category is characterized by two key quantities:
  
* its **required exposure volume**, defined as:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?E_i%20=%20\frac{P}{r_i}"/></p>  
  
  
  where <img src="https://latex.codecogs.com/gif.latex?P"/> is  the planning target and <img src="https://latex.codecogs.com/gif.latex?r_i"/> is the incidence rate. This captures how many respondents must be exposed to the category in order to achieve the required number of qualified completes.
  
* its **expected time contribution**, given by <img src="https://latex.codecogs.com/gif.latex?r_i%20\cdot%20l_i"/>, which reflects the expected burden added to a respondent.
  
Categories are then explicitly sorted by difficulty (i.e., decreasing <img src="https://latex.codecogs.com/gif.latex?E_i"/>), ensuring that low-incidence, high-cost categories are handled first. This is a critical design choice, as these categories dominate the total respondent cost and must be placed carefully.
  
Surveys are constructed using a greedy packing strategy:
  
* categories are added sequentially to the current survey
* each addition is accepted only if it satisfies:
  
  * the maximum expected survey length (480 seconds)
  * the maximum number of categories per survey (( K ))
* if adding a category violates feasibility, the current survey is closed and a new one is started
  
The expected burden of a survey is computed as:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?B_j%20=%20\sum_{i%20\in%20S_j}%20(r_i%20\cdot%20l_i)%20+%20q%20\cdot%20|S_j|"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?S_j"/> is the set of categories in survey ( j ), and ( q ) is a small penalty per qualifier.
  
This process produces a set of survey structures that are feasible with respect to both time and practical survey size constraints.
  
---
  
#### b. Respondent Allocation
  
Once the survey structures are defined, the algorithm determines how many respondents to assign to each survey.
  
For each survey ( j ), the required number of respondents is driven by the most demanding category:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?N_j%20=%20\left\lceil%20\max_{i%20\in%20S_j}%20\left(%20\frac{R_i}{r_i}%20\right)%20\right\rceil"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?r_i"/> is the remaining required completes for category <img src="https://latex.codecogs.com/gif.latex?i"/>.
  
This ensures that the hardest category in each survey reaches its target, while other categories receive proportional expected completes. After each allocation:
  
* expected completes are updated for all categories
* remaining requirements are reduced accordingly
  
Any categories that still have unmet targets after this process are handled through repair surveys, typically consisting of single-category surveys to guarantee feasibility.
  
---
  
#### c. Validation
  
Because qualification is probabilistic, the deterministic plan must be validated through simulation. This is done using Monte Carlo simulation, where:
  
* respondent qualification is sampled based on incidence rates
* achieved completes and respondent time are tracked
* success is evaluated over repeated simulation runs
  
This ensures that the constructed policy satisfies all constraints in expectation.
  
  
#### 2-1-1 Strengths
  
* Fast and computationally efficient
* Produces feasible solutions by construction
* Easy to interpret and communicate
* Provides a reliable baseline
  
#### 2-1-2 Limitations
  
* Relies on local decisions rather than global optimization
* Sensitive to category ordering
  
  
This greedy approach provides a reliable starting point, motivating the use of more advanced search-based methods in subsequent models.
  
→ Implemented in: `greedy_simple.py`
  
---
  
### 2-2 **Model 2: Pure Metaheuristic (Genetic Algorithm with Local Search Refinement)**
  
The second approach formulates the survey design problem as a search over survey configurations, and applies a population-based metaheuristic to explore this space more effectively than the greedy baseline. This model is implemented within an **interactive framework that allows practitioners to adjust key parameters, such as objective weights and constraint settings, based on specific requirements and operational priorities**.
  
The key idea is to represent each candidate solution as a mapping from categories to surveys, and iteratively improve a population of such solutions using evolutionary operators combined with local refinement.
  
  
#### a. Solution Representation
  
Each solution is encoded as a **chromosome**, where:
  
* each gene corresponds to a category
* the gene value represents the survey to which the category is assigned
  
This representation allows the algorithm to explore different groupings of categories across surveys in a flexible and scalable way. 
  
---
  
#### b. Initialization
  
The initial population is generated randomly, ensuring diversity across candidate solutions:
  
* each category is assigned to a randomly chosen survey label
* chromosomes are relabeled to maintain a compact and consistent representation
  
This enables the algorithm to start from a wide range of possible configurations rather than relying on a single heuristic solution. 
  
---
  
#### c. Decoding and Feasibility Repair
  
Each chromosome is decoded into a set of surveys. Since arbitrary assignments may violate constraints, a repair mechanism is applied:
  
* surveys are split or reorganized to satisfy:
  
  * maximum survey length constraint
  * maximum number of categories per survey
* categories are reordered based on difficulty during repair to improve feasibility
  
This ensures that all candidate solutions evaluated by the algorithm are **valid and comparable**. 
  
---
  
#### d. Objective Function
  
Each solution is evaluated using a **normalized weighted objective**, combining three criteria:
  
* **Total number of respondents (cost):**
  The total number of respondents assigned across all surveys, representing the overall operational cost.
  
* **Weighted average respondent burden:**
  The average expected survey time per respondent, weighted by how many respondents are assigned to each survey.
  
* **Number of surveys:**
  The total number of surveys created, reflecting operational complexity and management overhead.
  
These objectives are normalized and combined using user-defined weights to balance cost efficiency, respondent experience, and practical feasibility.
  
  
The fitness is computed as a normalized weighted combination of the three objectives:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?\text{Fitness}%20=%20%20%20%20w_1%20\cdot%20\text{Respondents}%20%20%20%20+%20w_2%20\cdot%20\text{Burden}%20%20%20%20+%20w_3%20\cdot%20\text{Surveys}"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?w_1\,%20w_2\,%20w_3"/> are user-defined weights that control the trade-off between cost, respondent experience, and operational complexity.
  
  
This formulation allows the algorithm to balance cost efficiency, respondent experience, and operational simplicity in a unified framework. 
  
---
  
#### e. Genetic Operators
  
The population evolves over generations using standard genetic operators:
  
* **Selection (Tournament Selection):**
  better-performing individuals are more likely to be selected
  
* **Crossover (Uniform Crossover):**
  categories are swapped between parent solutions to create new survey groupings
  
* **Mutation (Neighborhood-based Mutation):**
  instead of random changes, mutation applies structured modifications such as:
  
  * moving categories between surveys
  * swapping categories
  * splitting or merging surveys
  
These mutation operators are derived from domain-specific heuristics, enabling more meaningful exploration of the solution space. 
  
---
  
#### f. Local Search (Simulated Annealing)
  
To further refine solutions, a local search procedure is applied to the best individual (solution) of each generation:
  
* candidate solutions are generated using the same neighborhood operators
* improvements are accepted directly
* worse solutions may be accepted probabilistically based on a temperature parameter
  
This mechanism helps:
  
* escape local minima
* refine promising regions of the search space
  
The temperature is gradually reduced over time, following a cooling schedule. 
  
---
  
#### g. Evolution Process
  
At each generation:
  
* offspring are generated through crossover and mutation
* parent and offspring populations are combined
* the best individuals are selected (elitist replacement)
* local search is applied to the current best solution
  
The algorithm also tracks a global best solution across all generations to ensure stability of results. 
  
---
  
#### 2-2-1 Strengths
  
* Explores a large and complex solution space
* Balances multiple competing objectives
* Incorporates domain-specific mutation operators
* Combines global search (GA) with local refinement (SA)
* Produces significantly improved solutions compared to greedy methods
  
#### 2-2-2 Limitations
  
* Higher computational cost compared to the greedy baseline
* Requires tuning of multiple hyperparameters
* Does not leverage structured initialization (addressed in Model 3)
  
  
This metaheuristic approach provides a powerful framework for navigating the combinatorial search space, significantly improving solution quality while maintaining flexibility across different objective preferences.
  
→ Implemented in: `ga_sa.py`
  
---
  
### 2-3 **Model 3: Hybrid Greedy-Seeded Metaheuristic**
  
The third approach extends the pure metaheuristic model by incorporating **problem-specific knowledge into the initialization phase**, resulting in faster convergence and improved solution quality. Similar to Model 2, this approach is implemented within an **interactive framework that allows practitioners to adjust parameters and optimization priorities based on specific operational requirements**.
  
The key idea is to **start the search from a strong, structured solution rather than a purely random population**, while still maintaining sufficient diversity to explore alternative configurations. This method tries to provide a clear trade-off between exploration and exploitation.
  
  
#### a. Greedy-Based Initialization
  
Instead of initializing the population randomly, this model seeds it using:
  
* the **greedy solution**, which provides a feasible and well-structured baseline
* multiple **perturbed variants of the greedy solution**, generated by applying small modifications such as:
  
  * moving categories between surveys
  * splitting or merging surveys
* additional **random individuals** to preserve diversity and avoid premature convergence
  
This hybrid initialization balances:
  
* **solution quality** (from the greedy baseline)
* **exploration capability** (from randomized variants)
  
---
  
#### b. Evolutionary Optimization
  
After initialization, the algorithm follows the same evolutionary framework as Model 2:
  
* candidate solutions are represented as category-to-survey assignments
* genetic operators (selection, crossover, mutation) are applied to evolve the population
* Mutation is implemented using **domain-specific neighborhood operators**, which generate meaningful variations of a solution while preserving feasibility:
  
* **Moving high-cost categories to better-matched surveys:**
  Categories with high required exposure (i.e., low incidence) are relocated to surveys where their difficulty better aligns with other categories, reducing imbalance and improving allocation efficiency.
  
* **Swapping categories to reduce exposure mismatch:**
  Categories are exchanged between surveys to balance exposure requirements across surveys, preventing cases where a single difficult category dominates respondent allocation.
  
* **Splitting overloaded surveys:**
  Surveys that exceed or approach feasibility limits (in terms of time or category count) are divided into smaller surveys to reduce respondent burden and maintain constraint satisfaction.
  
* **Merging compatible surveys:**
  Surveys with similar characteristics are combined when feasible, reducing the total number of surveys without violating time or size constraints.
  
These operators guide the search toward more balanced and efficient survey configurations, rather than relying on purely random mutations.
  
---
  
#### c. Local Search Refinement
  
A **local search procedure based on Simulated Annealing (SA)** is applied to refine high-quality solutions identified by the genetic algorithm.
  
Starting from the current best solution, the method iteratively explores nearby configurations using the same domain-specific neighborhood operators (e.g., move, swap, split, merge). At each step:
  
* improving solutions are accepted directly
* non-improving solutions are accepted with probability:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?P(\text{accept})%20=%20\exp\left(-\frac{\Delta}{T}\right)"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?Delta"/> is the increase in objective value (i.e., worsening of the solution) and <img src="https://latex.codecogs.com/gif.latex?T"/> is the current temperature.
  
This probabilistic acceptance mechanism allows the search to **escape local minima** and explore promising regions that would be inaccessible under purely greedy improvement.
  
The temperature <img src="https://latex.codecogs.com/gif.latex?T"/> is gradually reduced according to a cooling schedule, making the algorithm more selective over time and shifting from exploration to exploitation.
  
This process enables **fine-grained optimization of survey configurations**, complementing the global exploration performed by the genetic algorithm and improving overall solution quality.
  
---
  
#### d. Objective and Evaluation
  
Solutions are evaluated using the same **normalized weighted objective** as Model 2, balancing:
  
* **Total number of respondents (cost):**
  The total number of respondents assigned across all surveys, representing the overall operational cost.
  
* **Weighted average respondent burden:**
  The average expected survey time per respondent, weighted by how many respondents are assigned to each survey.
  
* **Number of surveys:**
  The total number of surveys created, reflecting operational complexity and management overhead.
  
These objectives are normalized and combined using user-defined weights to balance cost efficiency, respondent experience, and practical feasibility.
  
  
The fitness is computed as a normalized weighted combination of the three objectives:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?\text{Fitness}%20=%20%20%20%20w_1%20\cdot%20\text{Respondents}%20%20%20%20+%20w_2%20\cdot%20\text{Burden}%20%20%20%20+%20w_3%20\cdot%20\text{Surveys}"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?w_1\,%20w_2\,%20w_3"/> are user-defined weights that control the trade-off between cost, respondent experience, and operational complexity.
  
Feasibility is enforced through repair mechanisms, and final solutions are validated using **Monte Carlo simulation** to ensure performance under stochastic qualification behavior.
  
  
#### 2-3-1 Strengths
  
* Faster convergence due to strong initial solutions (Reaching to a high-quality solution faster)
* Improved solution quality compared to purely random initialization
* Combines domain knowledge with global search
* Maintains exploration through GA and its controlled diversity
* Maintains exploitation through SA local search
  
#### 2-3-2 Limitations
  
* Still requires parameter tuning (weights, mutation rate, etc.)
* Slightly higher implementation complexity
  
  
This hybrid approach effectively combines **constructive heuristics (Greedy), global search (Genetic Algorithm), and local refinement (Simulated Annealing)**, making it the most balanced and practically effective solution among the three models.
  
→ Implemented in: `greedy_ga_sa.py`
  
---
  
## 3- Key Concepts
  
### 3-1 Survey Constraints
  
The survey design must satisfy both **explicit task constraints** and **practical modeling constraints** introduced to ensure feasible and realistic solutions.
  
**Task constraints:**
  
* Each category must achieve approximately **200 qualified respondents per month**
* The **average interview length must remain below 480 seconds (8 minutes)**
  
**Modeling constraints (to reflect practical limitations):**
  
* **Maximum categories per survey ((K))**
  Although not explicitly defined in the task, a limit on the number of qualifiers per survey is introduced to reflect real-world constraints on survey complexity and respondent experience.
  
* **Qualifier penalty ((q))**
  While the task assumes zero time for qualifiers, an optional penalty (q) is included to model screening overhead in more realistic scenarios.
  
  
The expected burden of a survey is computed as:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?B_j%20=%20\sum_{i%20\in%20S_j}%20(r_i%20\cdot%20l_i)%20+%20q%20\cdot%20|S_j|"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?S_j"/> is the set of categories in survey (j). In the default setting, (q = 0), consistent with the task assumption, but the framework allows this to be relaxed if needed.
  
  
### 3-2 Objective Function (GA Models)
  
The GA-based models optimize a **normalized weighted objective function**, combining three competing criteria:
  
  
* **Total respondents (cost):**
  The total number of respondents required across all surveys:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?R%20=%20\sum_{j}%20N_j"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?N_j"/> is the number of respondents assigned to survey (j).
  
  
* **Weighted average respondent burden:**
  The average expected survey time per respondent:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?B%20=%20\frac{\sum_{j}%20N_j%20\cdot%20B_j}{\sum_{j}%20N_j}"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?B_j"/> is the expected burden of survey (j).
  
  
* **Number of surveys:**
  The total number of distinct surveys:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?S%20=%20|{S_j}|"/></p>  
  
  
  
Each objective is **normalized using predefined upper bounds** and combined into a single fitness value:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?\text{Fitness}%20=%20%20%20%20w_1%20\cdot%20\text{Respondents}%20%20%20%20+%20w_2%20\cdot%20\text{Burden}%20%20%20%20+%20w_3%20\cdot%20\text{Surveys}"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?w_1\,%20w_2\,%20w_3"/> control the trade-off between cost, respondent experience, and operational complexity.
  
  
By default, the model prioritizes cost minimization:
  
* Respondents: **0.9**
* Burden: **0.05**
* Surveys: **0.05**
  
These weights can be **adjusted interactively** to reflect different business stakeholders' requirements and operational priorities.
  
---
  
### 3-3 Local Search (Simulated Annealing (SA))
  
A local search procedure based on **Simulated Annealing (SA)** is used to refine high-quality solutions produced by the GA.
  
Neighbor solutions are generated using **domain-specific operators** that preserve feasibility and target key inefficiencies:
  
* **Category move:** relocating a category between surveys to improve balance
* **Category swap:** exchanging categories across surveys to reduce exposure mismatch
* **Survey split / merge:** restructuring surveys to manage burden and reduce redundancy
* **Exposure-aware adjustments:** prioritizing “hard” categories (low incidence) and placing them in better-matched surveys
  
At each step:
  
* improving solutions are accepted directly
* non-improving solutions are accepted with probability:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?P(\text{accept})%20=%20\exp\left(-\frac{\Delta}{T}\right)"/></p>  
  
  
where <img src="https://latex.codecogs.com/gif.latex?Delta"/> is the increase in objective value and <img src="https://latex.codecogs.com/gif.latex?T"/> is the current temperature.
  
The temperature is gradually reduced over time, allowing the search to transition from exploration to exploitation. This enables the algorithm to **escape local minima** and perform fine-grained optimization of survey configurations.
  
---
  
## 4- Data Processing
  
The input dataset contains the following information for each category:
  
* **Category ID**
* **Incidence rate ((r_i))** — the probability that a respondent qualifies for the category
* **Category length ((l_i))** — the expected time (in seconds) required to complete the category survey
  
  
### 4-1 Derived Features
  
To support optimization, two key features are computed for each category:
  
* **Required exposure volume:**
  The number of respondents that must be exposed to the category in order to achieve the target number of qualified completes:
  
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?E_i%20=%20\frac{P}{r_i}"/></p>  
  
  
  
where <img src="https://latex.codecogs.com/gif.latex?P"/> is the planning target (e.g., 200 completes per category).
  
  
* **Expected time contribution:**
  The expected time a category adds to a respondent, accounting for probabilistic qualification:
  
<p align="center"><img src="https://latex.codecogs.com/gif.latex?T_i%20=%20r_i%20\cdot%20l_i"/></p>  
  
  
  
These derived features play a central role in the optimization process:
  
* <img src="https://latex.codecogs.com/gif.latex?E_i"/> captures **category difficulty (cost)** and is used to prioritize low-incidence categories
* <img src="https://latex.codecogs.com/gif.latex?T_i"/> contributes to **survey burden estimation**, ensuring time constraints are respected
  
Together, they enable the models to balance cost efficiency and respondent experience in a principled way.
  
---
  
## 5- How to Run
  
Run the main script:
  
```bash
python main.py
```
  
### 5-1 Interactive Execution
  
The program provides an **interactive interface** that guides the user through the full optimization workflow.
  
  
### Step a - Select Approach
  
You will be prompted to choose one of the three models:
  
* **1 → Greedy Approach**
* **2 → Pure Metaheuristic (GA + SA Local Search)**
* **3 → Hybrid Greedy-Seeded Metaheuristic**
  
---
  
### Step b - Set Survey Parameters (Optional)
  
You can optionally override default configuration values:
  
* **K** — maximum number of categories (qualifiers) per survey
* **q** — additional time penalty per qualifier (in seconds)
  
If left empty, the system uses default values:
  
* (K = 76)
* (q = 0) 
  
---
  
### Step c - Set Objective Weights (GA Models Only)
  
For Models 2 and 3, you can define the optimization priorities:
  
* weight for **total respondents (cost)**
* weight for **average respondent burden**
* weight for **number of surveys**
  
If no values are provided, the default weights are used:
  
* Respondents: **0.9**
* Burden: **0.05**
* Surveys: **0.05** 
  
Weights are automatically normalized before optimization.
  
---
  
### Step d - Optimization and Output
  
After configuration:
  
* the selected model is executed
* the best survey allocation plan is generated
* results are printed, including:
  
  * survey structure
  * number of respondents per survey
  * expected burden
  
---
  
### Step e - Validation (Monte Carlo Simulation)
  
The generated solution is automatically validated using simulation:
  
* respondent qualification is sampled based on incidence rates
* multiple simulations are run
* the following metrics are reported:
  
  * success rate (meeting all targets)
  * average respondent time
  * worst-case respondent time 
  
  
This interactive workflow allows users to experiment with different configurations, explore trade-offs, and evaluate solution robustness in a realistic setting.
  
---
  
## 6- Default Parameters
  
The framework is configured with a set of default parameters that control survey feasibility, optimization behavior, and simulation validation. These values are defined centrally and can be overridden interactively at runtime.
  
---
  
### 6-1 Global Parameters
  
These parameters define the core problem setting:
  
* **Maximum categories per survey (K):** 76 as a default value
* **Qualifier penalty (q):** 0 seconds per category as a default value
* **Target completes per category:** 200
* **Planning target:** 230 (buffer to account for stochastic qualification)
* **Maximum expected survey time:** 480 seconds (8 minutes)
  
In addition:
  
* **Number of Monte Carlo simulations:** 300
* **Random seed:** 42 (ensures reproducibility) 
  
---
  
### 6-2 Model 2 — Pure Metaheuristic (GA + SA) Parameters
  
The Genetic Algorithm is  configured for deep exploration of the solution space, with additional local refinement:
  
**Genetic Algorithm parameters:**
  
* Population size: **100**
* Generations: **1000**
* Crossover rate: **0.9** (uniform crossover)
* Mutation rate: **0.3** (domain-specific neighborhood mutation)
* Tournament size: **2**
  
**Local Search (Simulated Annealing):**
  
* Enabled: **True**
* Outer iterations: **100**
* Inner iterations: **50**
* Initial temperature: **5.0**
* Cooling rate: **0.95**
* Early stopping: 20 iterations without improvement
  
**Normalization bounds (for fitness scaling):**
  
* Respondents upper bound: **9000**
* Burden upper bound: **480**
* Surveys upper bound: **20** 
  
---
  
### 6-3 Model 3 — Hybrid Greedy-Seeded Metaheuristic Parameters
  
This model uses the same optimization framework as Model 2, but with a **different initialization strategy and faster convergence setup**:
  
**Genetic Algorithm parameters:**
  
* Population size: **100**
* Generations: **100** (reduced due to better initialization)
* Crossover rate: **0.9**
* Mutation rate: **0.3**
* Tournament size: **2**
  
**Local Search (Simulated Annealing):**
  
* Enabled: **True**
* Outer iterations: **100**
* Inner iterations: **50**
* Initial temperature: **5.0**
* Cooling rate: **0.95**
  
**Normalization bounds:**
  
* Respondents upper bound: **9000**
* Burden upper bound: **480**
* Surveys upper bound: **20** 
  
---
  
### 6-4 Remarks
  
* The **planning target (230)** introduces a safety margin to ensure that the required **200 completes** are achieved under stochastic qualification.
* The **time constraint (480 seconds)** is strictly enforced during both construction and optimization phases.
* The **normalization bounds** ensure that all objective components are comparable within the weighted fitness function.
* The **hybrid model reduces generations** because the greedy-seeded initialization already starts near high-quality regions of the search space.
  
  
These default settings were selected based on repeated experimental runs and empirical evaluation to achieve a balanced trade-off between solution quality, computational cost, and robustness.
  
However, the framework is flexible, and more systematic parameter tuning approaches, such as grid search, random search, or design of experiments (e.g., Taguchi methods), can be applied to further optimize the parameter configuration for specific problem instances or operational requirements.

→ Implemented in: `config.py`
  
---
  
## 7- Validation
  
Because respondent qualification is inherently **probabilistic**, the proposed survey allocation policies are evaluated using **Monte Carlo simulation**.
  
  
### 7-1 Simulation Process
  
Each simulation run represents one synthetic “month” of survey execution:
  
* For each survey, respondents are simulated individually
* For each respondent:
  
  * qualification for each category is sampled based on its **incidence rate**
  * if qualified, the corresponding category completion time is added
* Total respondent time includes:
  
  * category completion time
  * optional qualifier penalty (q \cdot \text{number of categories})
  
This process captures realistic stochastic behavior of respondents and survey outcomes. 
  
---
  
### 7-2 Repeated Evaluation
  
To ensure robustness, the simulation is repeated multiple times:
  
* **Number of simulations:** 300 (default) 
  
Each run evaluates whether all categories successfully reach the required number of completes.
  
---
  
### 7-3 Performance Metrics
  
The final solution is evaluated using aggregated statistics across simulations:
  
* **Success rate:**
  Fraction of simulations in which *all categories* reach the target number of completes
  
* **Mean average respondent time:**
  Average survey duration per respondent across simulations
  
* **Maximum observed average time:**
  Worst-case average respondent burden observed across runs
  
---
  
### 7-4 Purpose
  
This validation step ensures that:
  
* the deterministic allocation plan is **robust under uncertainty**
* all constraints are satisfied **in expectation**, not just theoretically
* trade-offs between cost and respondent experience remain valid in practice
  
  
→ Implemented in: `simulation.py`
  
---
  
## 8- Output
  
The program generates a detailed, structured summary of the optimized survey plan, followed by a validation report.
  
  
### 8-1 Survey Plan Summary
  
For each generated survey, the program reports:
  
* **Survey ID**
* **Number of assigned respondents**
* **Number of categories included**
* **Expected respondent burden (seconds)**
* **List of category names**
  
In addition, the program prints:
  
* **Total number of respondents required across all surveys**
  
These values are computed from the final allocation plan produced by the selected optimization approach. 
  
---
  
### 8-2 Optimization Details (GA-based models only)
  
For metaheuristic approaches, the output also includes:
  
* **Normalized GA weights** (respondents, burden, number of surveys)
* **Best fitness value achieved**
  
This provides transparency into the optimization objective and trade-offs.
  
---
  
### 8-3 Validation Summary
  
After generating the survey plan, the solution is evaluated using simulation, and the following metrics are reported:
  
* **Success rate:**
  Percentage of simulations where all categories reach the target completes
  
* **Mean average respondent time:**
  Average survey duration across simulations
  
* **Maximum observed average time:**
  Worst-case respondent burden across simulations
  
These metrics are aggregated from multiple simulation runs to ensure robustness under uncertainty. 
  
---
  
### 8-4 Execution Flow
  
The output is produced in two stages:
  
1. **Plan generation →** optimized survey allocation
2. **Validation →** simulation-based performance evaluation
  
  
→ Reporting handled in: `reporting.py`
  
---
  
## 9- Final Notes
  
The three approaches represent different levels of modeling and optimization capability:
  
* **Model 1 (Greedy):**
  A fast and interpretable baseline that produces feasible solutions with minimal computation. Suitable for quick deployment and initial benchmarking.
  
* **Model 2 (Pure Metaheuristic):**
  A population-based search that explores a wide range of survey configurations using evolutionary operators and local refinement. Offers improved solution quality at the cost of higher computational effort.
  
* **Model 3 (Hybrid Greedy-Seeded Metaheuristic):**
  Combines a good greedy initialization with evolutionary search and local optimization, enabling faster convergence and more stable performance across runs.
  
  
In practice, the **hybrid approach (Model 3)** provides the most effective balance between:
  
* **solution quality** (lower cost and better allocations)
* **convergence speed** (fewer generations needed)
* **robustness** (more consistent performance under simulation)
  
This makes it the preferred approach for real-world deployment, while the greedy model remains valuable as a fast and reliable baseline.
  
---
  
## 10- Project Structure
  
```
.
├── main.py
├── config.py
├── data_loader.py
├── models.py
├── greedy_simple.py
├── ga_sa.py
├── greedy_ga_sa.py
├── heuristic_mid.py
├── simulation.py
├── reporting.py
└── fake_category_data.csv
```
  
---
  
## Author
  
Navid Yazdanjue
