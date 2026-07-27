# Evidence schema and audit rules

## Contents

1. Unit of extraction
2. Required fields
3. Confound taxonomy
4. Bias and reporting audit
5. Evidence classification
6. Communication score

## 1. Unit of extraction

Use one row per independently interpretable experiment or cohort. Split rows when sex, age, vendor, strain, intervention, exposure, or outcome definition differs materially.

## 2. Required fields

### Citation identity

- record ID
- title
- year
- journal
- DOI
- PMID
- PMCID
- discovery route

### Model identity

- species
- complete model or strain name
- genetic background
- substrain or stock
- vendor and stock number
- breeding site or facility
- sex
- age at baseline and endpoint

### Experimental context

- disease stage
- intervention and dose
- treatment timing
- comparator
- sample size by group
- randomization
- allocation concealment
- blinding
- exclusions and attrition
- housing, diet, microbiome, fasting, anesthesia, and collection conditions

### Suspected confounder

- factor name
- measured, reported, inferred, or absent
- measurement method
- threshold or definition
- time course
- distribution by group
- whether the intervention can alter it

### Outcomes

- endpoint class: functional, pathological, molecular, behavioral, survival
- exact endpoint
- assay and normalization
- time point
- effect estimate and uncertainty
- reported statistical result
- association or causal design

### Validation

- alternative or derivative model
- non-confounded replication
- human sample or dataset
- mechanistic intervention
- negative or contradictory evidence

### Reuse

- article access
- figure number
- article and figure license
- attribution text
- reuse decision

## 3. Confound taxonomy

### Biological

- sex and reproductive state
- age and disease stage
- body weight and composition
- glycemia, insulin, lipids, renal or endocrine function
- comorbid disease
- immune baseline
- microbiome

### Genetic and source

- strain and substrain
- congenic interval
- vendor or colony
- drift, passenger mutations, and breeding strategy

### Environmental

- diet and water
- housing density
- specific-pathogen-free status
- temperature and light cycle
- handling and stress

### Procedural

- anesthesia and analgesia
- fasting and hydration
- sample collection
- dosing vehicle and route
- assay calibration and normalization

### Analytical and reporting

- outcome switching
- missing time points
- post hoc exclusions
- pseudoreplication
- batch effects
- incomplete reporting

## 4. Bias and reporting audit

Use ARRIVE 2.0 to judge whether essential design information is reported. Use SYRCLE domains to structure internal risk-of-bias review. Do not merge reporting quality and risk of bias into one score.

Minimum questions:

- Was allocation randomized?
- Were baseline characteristics comparable?
- Was allocation concealed?
- Were cages and assessments randomized?
- Were caregivers and outcome assessors blinded?
- Were incomplete data and exclusions explained?
- Were all prespecified outcomes reported?
- Were unit of analysis and sample size appropriate?
- Could background, vendor, sex, age, or environment change the result?

References:

- ARRIVE 2.0: https://arriveguidelines.org/arrive-guidelines
- SYRCLE risk-of-bias tool: https://pmc.ncbi.nlm.nih.gov/articles/PMC4230647/

## 5. Evidence classification

Classify the factor, not the paper:

| Class | Required interpretation |
|---|---|
| supported-confounder | Factor is associated with group assignment or intervention and with the outcome; reasonable alternative explanations have been considered. |
| plausible-modifier | Factor changes outcome magnitude or direction, but it is not shown to distort the exposure-outcome estimate. |
| reporting-gap | Missing information prevents assessment. |
| not-supported | Direct evidence argues against a material role under the studied conditions. |
| unclear | Sparse, inconsistent, or methodologically weak evidence. |

Confidence:

- High: direct manipulation or strong longitudinal evidence plus independent replication.
- Moderate: consistent association with triangulation across models or datasets.
- Low: single small study, indirect evidence, or substantial reporting gaps.

## 6. Communication score

Score each 0, 1, or 2:

1. Consequence for interpretation.
2. Evidence directness and replication.
3. Neglectedness in the active literature.
4. Explainability without causal overstatement.
5. Visual and licensing feasibility.

Report the total and the weakest dimension. A high total does not upgrade evidence confidence.
