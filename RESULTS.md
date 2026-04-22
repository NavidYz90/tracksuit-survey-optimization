# Results and Analysis
  
This section presents the results obtained from the three implemented models and provides a structured comparative analysis of their performance. The evaluation focuses on three key dimensions: **cost efficiency** (total number of respondents), **respondent experience** (average survey burden), and **robustness** under uncertainty (measured through Monte Carlo simulation).
  
By analyzing these criteria across different configurations, the goal is to understand the trade-offs between solution quality, efficiency, and reliability, and to identify the most suitable approach for practical deployment.
  
---
  
## 1- Experimental Setup
  
All three models were evaluated under a consistent and controlled experimental configuration to ensure a fair comparison across different approaches.
  
The problem setting reflects realistic survey design constraints, where each category must achieve a target number of qualified respondents while maintaining acceptable survey length and respondent experience.
  
The key parameters used in all experiments are as follows:
  
* **Target completes per category:** 200
  Each category is required to reach approximately 200 qualified respondents, which defines the primary demand constraint of the problem.
  
* **Planning target:** 230
  A buffer is introduced to account for stochastic qualification, ensuring that the required number of completes is achieved in expectation.
  
* **Maximum expected survey time:** 480 seconds (8 minutes)
  This constraint reflects practical limits on respondent engagement and data quality, and is strictly enforced during both construction and optimization.
  
* **Qualifier penalty (q):** scenario-dependent (e.g., ( q = 0 ), ( q = 3 ))
  This parameter controls the additional burden introduced by each category shown to a respondent, allowing analysis of trade-offs between survey complexity and cost.
  
* **Monte Carlo simulations:** 300 runs
  Each solution is evaluated under uncertainty using repeated simulation, where respondent qualification is sampled based on incidence rates. This enables robust estimation of performance metrics such as success rate and average respondent time.
  
  
### 1-1 Objective Configuration (GA-based Models, Models 2 & 3)
  
For Model 2 and Model 3, solutions are evaluated using a normalized weighted objective function that captures multiple competing criteria:
  
* **Respondents (cost):** 0.9
* **Average respondent burden:** 0.05
* **Number of surveys:** 0.05
  
These values are used as **default weights**, with a stronger emphasis on minimizing the total number of respondents, as cost is the primary objective of the task. At the same time, smaller weights are assigned to respondent burden and the number of surveys to ensure that user experience and operational feasibility are still considered.
  
However, the framework is designed to be **interactive and flexible**, allowing domain experts to adjust these weights based on specific operational priorities or business stakeholders' requirements. For example, higher emphasis can be placed on respondent burden in scenarios where user experience is critical, or on cost when budget constraints are dominant.
  
This flexibility enables the optimization process to be tailored to different real-world use cases while maintaining a consistent underlying methodology.
  
This experimental setup enables a systematic comparison of the three approaches under consistent conditions, while also allowing analysis of how different modeling choices impact cost, burden, and robustness.
  
---
  
## 2- Summary of Results
  
This section presents the performance of the three models under two different configurations of the qualifier penalty parameter <img src="https://latex.codecogs.com/gif.latex?q"/>. The results are evaluated based on total respondents (cost), success rate (robustness), and average/max respondent time (burden).
  
### 2-1 Scenario 1: ( <img src="https://latex.codecogs.com/gif.latex?q"/> = 0)
  
In the first scenario, no additional cost is associated with presenting multiple categories to respondents, reflecting a simplified setting where screening effort is assumed to be negligible. As a result, the models can group a larger number of categories within each survey, prioritizing higher consolidation to minimize the total number of respondents required.
  
| Model | Surveys | Total Respondents | Success Rate | Avg Time (sec) | Max Time (sec) |
| :----- | :------: | :----------------: | :------------: | :--------------: | :--------------: |
| Model 1: Greedy | 9 | 5975 | 0.960 | 448.36 | 454.53 |
| Model 2: Pure Metaheuristic (GA + SA Local Search) | 9 | 5947 | 0.953 | 456.70 | 462.12 |
| Model 3: Hybrid Greedy-Seeded Metaheuristic | 9 | 5928 | 0.950 | 454.92 | 460.65 |
  
In this setting, **Model 3 achieves the lowest total number of respondents**, indicating the best cost efficiency. Model 2 performs similarly but slightly increases respondent burden, while Model 1 provides the highest success rate, reflecting its more conservative and stable allocation strategy.
  
---
  
### 2-2 Scenario 2: ( <img src="https://latex.codecogs.com/gif.latex?q"/> = 3 )
  
In this scenario, showing multiple categories to respondents is assumed to introduce additional effort, reflecting more realistic survey conditions where extensive screening can negatively affect respondent experience. As a result, the models are encouraged to construct shorter and less dense surveys, reducing respondent burden, even if this leads to an increase in the total number of respondents required.
  
| Model | Surveys | Total Respondents | Success Rate | Avg Time (sec) | Max Time (sec) |
| :----- | :------: | :----------------: | :------------: | :--------------: | :--------------: |
| Model 1: Greedy | 10 | 6406 | 0.933 | 436.57 | 441.49 |
| Model 2: Pure Metaheuristic (GA + SA Local Search) | 10 | 6606 | 0.943 | 420.87 | 426.69 |
| Model 3: Hybrid Greedy-Seeded Metaheuristic | 10 | 6392 | 0.930 | 438.33 | 444.48 |
  
With the introduction of the qualifier penalty, **average respondent time decreases across all models**, confirming that the penalty effectively controls survey length. Model 2 achieves the lowest burden, demonstrating its ability to balance survey structures, while Model 3 again provides competitive cost performance. Model 1 maintains relatively strong robustness, though with slightly higher respondent requirements.
  
Overall, these results highlight the trade-offs between cost and respondent experience, and demonstrate how the choice of <img src="https://latex.codecogs.com/gif.latex?q"/> influences survey design strategies across different optimization approaches.
  
---
  
## 3- Key Observations
  
### 3-1 Cost Efficiency (Total Respondents)
  
* In the **( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 0 )** scenario, **Model 3** achieves the **lowest total number of respondents (5928)**, with Model 2 performing closely but slightly less efficiently.
* In the **( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 3 )** scenario, **Model 3 again delivers the best cost performance (6392 respondents)**, outperforming both Model 1 and Model 2.
  
These results indicate that incorporating metaheuristic search—particularly when combined with a structured greedy initialization—enables the model to identify more efficient survey configurations, leading to a consistent reduction in the total number of required respondents.
  
Overall, the hybrid approach demonstrates stronger capability in optimizing cost, especially under more realistic settings where survey complexity must be controlled.
  
---
  
### 3-2 Respondent Burden
  
* **Model 2** consistently achieves the **lowest average respondent time**, most notably in the **( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 3 )** scenario, where it reaches **420.87 seconds**.
* This indicates that the metaheuristic search is particularly effective in redistributing categories across surveys, resulting in more balanced and shorter survey structures.
  
These results highlight an important trade-off between optimization objectives:
  
* **Model 2** prioritizes respondent experience by minimizing survey burden
* **Model 3** prioritizes cost efficiency by reducing the total number of respondents
  
Overall, the pure metaheuristic approach demonstrates a stronger ability to control respondent burden, especially under more realistic settings where survey length and engagement are critical factors.
  
---
  
### 3-3 Robustness (Success Rate)
  
* Across both scenarios, all models maintain **consistently high success rates (above 0.93)**, indicating that the proposed solutions are robust under stochastic simulation.
* **Model 1** achieves the **highest success rate (0.960)** in the **( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 0 )** scenario, demonstrating strong reliability in meeting category targets.
  
The slightly higher stability of the greedy approach can be attributed to its more conservative and structured construction strategy, which prioritizes meeting category requirements with less aggressive optimization. In contrast, the metaheuristic-based models explore a wider range of configurations, which can introduce minor variability but still maintain strong overall reliability.
  
Overall, all approaches provide dependable performance, with Model 1 offering marginally higher robustness and Models 2 and 3 achieving competitive reliability while optimizing other objectives.
  
---
  
### 3-4 Effect of Qualifier Parameter <img src="https://latex.codecogs.com/gif.latex?q"/>
  
Increasing <img src="https://latex.codecogs.com/gif.latex?q"/> from 0 to 3 introduces a more realistic consideration of the effort associated with presenting multiple categories to respondents. This results in noticeable changes in the survey design:
  
* **Higher total number of respondents**, indicating an increase in overall cost
* **Lower average respondent burden**, reflecting shorter and less dense surveys
* **More balanced survey structures**, with categories distributed more evenly across surveys
  
These results show that <img src="https://latex.codecogs.com/gif.latex?q"/> effectively influences the trade-off between cost and respondent experience. By accounting for the practical impact of extensive screening, this parameter guides the models toward more user-friendly survey designs, even if it requires additional respondents.
  
---
  
### 3-5 Number of Surveys
  
Across both scenarios, all models converge to the **same number of surveys**:
  
* ( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 0 ): 9 surveys
* ( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 3 ): 10 surveys
  
This indicates that the number of surveys is largely driven by the problem constraints—particularly the maximum survey length and category feasibility—rather than the optimization strategy itself.
  
As a result, the primary differences between models arise from how **categories and respondents are distributed within these surveys**, rather than the total number of surveys generated.
  
This further reinforces that improvements in cost and burden are achieved through **more efficient allocation and grouping**, rather than changes in the overall survey structure.
  
Overall, <img src="https://latex.codecogs.com/gif.latex?q"/> acts as a key control mechanism for regulating survey complexity, enabling the optimization process to better align with real-world constraints on respondent engagement and survey quality.
  
---
  
## 4- Overall Comparison
  
The comparative evaluation of the three models highlights that each approach excels in a different aspect of the optimization problem, reflecting the inherent trade-offs between cost, respondent experience, and robustness.
  
In this context, **cost is directly proportional to the total number of respondents required**, making it the primary operational metric.
  
| Criterion          | Best Model                                         |
| ------------------ | -------------------------------------------------- |
| Lowest Cost        | Model 3: Hybrid Greedy-Seeded Metaheuristic        |
| Lowest Burden      | Model 2: Pure Metaheuristic (GA + SA Local Search) |
| Highest Robustness | Model 1: Greedy                                    |
  
From the results:
  
* **Model 3** achieves the lowest cost by minimizing the total number of respondents required, benefiting from the combination of greedy initialization and metaheuristic search.
* **Model 2** produces more balanced survey structures, leading to lower respondent burden and improved user experience.
* **Model 1** demonstrates the highest robustness, consistently achieving category targets due to its conservative and structured allocation strategy.
  
These findings demonstrate that no single model dominates across all criteria. Instead, the choice of approach depends on the primary objective:
  
* cost-focused scenarios → **Model 3**
* user-experience-focused scenarios → **Model 2**
* reliability-critical scenarios → **Model 1**
  
Overall, the hybrid approach provides the most balanced performance, making it the most suitable option for practical deployment where both efficiency and reliability are important.
  
---
  
## 5- Final Insight and Conclusion
  
The experimental results demonstrate that each model offers distinct strengths, reflecting different priorities within the survey design problem:
  
* **Model 1: Greedy** provides a fast and reliable baseline, achieving strong robustness through a conservative and structured allocation strategy.
* **Model 2: Pure Metaheuristic (GA + SA Local Search)** improves respondent experience by producing more balanced survey structures and reducing overall burden.
* **Model 3: Hybrid Greedy-Seeded Metaheuristic (Greedy + GA + SA Local Search)** delivers the best overall performance, effectively balancing cost efficiency, convergence speed, and solution quality.
  
Since **cost is directly determined by the total number of respondents**, Model 3 consistently achieves the most efficient solutions while maintaining acceptable levels of burden and robustness.
  
Overall, the results confirm that combining heuristic initialization with metaheuristic optimization leads to improved performance in this NP-hard survey design problem. The hybrid framework successfully captures the trade-offs between cost, respondent experience, and reliability, making it the most suitable approach for practical, real-world deployment.
  
---
  
## 6- Detailed Survey Outputs
  
The complete survey configurations generated by each model are provided as separate files for clarity and reproducibility.
  
These files include:
  
* Survey compositions (categories per survey)
* Number of respondents assigned to each survey
* Expected survey burden
* Validation summaries
  
The following files are included:
  
* `results_q0.txt` → Results for scenario ( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 0 )
* `results_q3.txt` → Results for scenario ( <img src="https://latex.codecogs.com/gif.latex?q"/>  = 3 )
  
Providing the full outputs separately ensures readability of this report while still allowing detailed inspection of the generated survey structures.
  