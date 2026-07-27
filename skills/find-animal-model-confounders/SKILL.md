---
name: find-animal-model-confounders
description: Systematically discover and audit hidden confounders, effect modifiers, reporting gaps, and external-validity problems in animal disease models. Use when searching biomedical literature from a seed paper or disease/model pair; checking whether intervention studies controlled factors such as substrain, vendor, sex, age, metabolic state, microbiome, housing, diet, stress, or assay conditions; comparing alternative models; building citation chains and evidence matrices; or deciding whether a finding is strong enough for research communication. Produces a reproducible query log, screened study matrix, evidence dossier, figure-license ledger, and next-search recommendations.
---

# Find animal model confounders

Build an auditable evidence chain around a suspected weakness in an animal model. Treat exact model identity and experimental context as data, not background detail.

## Required outputs

Create these files in a task-specific working directory:

1. `query-log.md`: databases, complete query strings, search dates, filters, and result counts.
2. `study-matrix.csv`: one row per experiment or independently interpretable cohort.
3. `evidence-dossier.md`: claim, evidence, counterevidence, causal boundary, model alternatives, and practical implications.
4. `figure-license-ledger.md`: candidate figures, source URLs, figure numbers, licenses, and reuse decisions.
5. `next-searches.md`: unresolved questions and the queries most likely to answer them.

Use `scripts/init_evidence_pack.py` to create the pack. Use the templates in `assets/` if working manually.

## Workflow

### 1. Frame the question

Record:

- disease and outcome of interest;
- exact animal model or strain family;
- suspected confounder or open-ended confounder categories;
- intervention class, if auditing therapies;
- required date range and databases;
- whether the goal is hypothesis generation, systematic review, protocol design, or public communication.

Do not begin with a causal conclusion. Write a falsifiable audit question such as: "Does hyperglycemia influence salivary-flow endpoints in female NOD mice independently of glandular inflammation?"

### 2. Build the search lattice

Read `references/search-playbook.md`. Run at least four blocks:

1. model plus disease plus endpoint;
2. model plus known confounder vocabulary;
3. model plus intervention plus off-target or metabolic effects;
4. alternative or derivative models that remove the suspected confounder.

If a seed paper exists, add:

- backward references;
- forward citations;
- related-article searches;
- papers that cite the seed claim but use a different model.

Use current web search for medical claims. Prefer PubMed, Europe PMC, Crossref, journal pages, registries, and full-text repositories. Use `scripts/pubmed_search.py` for reproducible PubMed retrieval and `scripts/europe_pmc_chain.py` for citation expansion.

Stop only when either:

- two consecutive query or citation-expansion rounds yield no new eligible study; or
- the user specified a search budget or date boundary.

Record the stopping reason.

### 3. Screen records

Prioritize original in vivo studies and human translational comparisons. Reviews may map terminology and references but cannot be the sole support for an experimental claim.

Include a study when it provides at least one of:

- direct measurement of the suspected confounder;
- a relevant functional, pathological, molecular, or treatment endpoint;
- a comparison across substrains, vendors, sexes, ages, environments, or model backgrounds;
- an alternative model that removes or isolates the suspected confounder;
- human data used to test model concordance.

Record exclusions with a short reason. Do not silently discard negative studies.

### 4. Extract exact model context

Read `references/evidence-schema.md` before extraction.

Always capture the complete strain or stock name, vendor, sex, age, disease stage, intervention timing, assay conditions, and diabetes or metabolic definition when available.

Never convert:

- "not reported" into "not measured";
- "not significant" into "no effect";
- one substrain into the whole strain family;
- one vendor cohort into a universal incidence estimate;
- an association into a causal mechanism.

When a paper contains multiple cohorts, sexes, time points, or interventions that answer the question differently, use separate matrix rows.

### 5. Audit bias and confounding

Use the compact checklist in `references/evidence-schema.md`.

Evaluate separately:

- reporting completeness, informed by ARRIVE 2.0;
- internal risk of bias, informed by SYRCLE domains;
- model-specific confounding and effect modification;
- external validity and human concordance.

Classify each suspected factor as exactly one:

- `supported-confounder`: evidence links it to group assignment or intervention and to the outcome;
- `plausible-modifier`: it changes outcome magnitude or direction, but confounding is not established;
- `reporting-gap`: the study cannot be audited because the factor was not reported or measured;
- `not-supported`: available evidence does not support a material role;
- `unclear`: evidence is contradictory or too sparse.

Explain the classification. Scores never replace prose.

### 6. Triangulate

Seek at least three evidence directions:

1. within-model evidence, such as longitudinal measurement or stratification;
2. between-model evidence, such as vendor, substrain, congenic, or non-confounded derivative comparison;
3. human concordance, such as patient tissue, omics modules, biomarkers, or clinical phenotype.

Actively search for disconfirming evidence. A strong dossier states what would change the conclusion.

### 7. Decide communication value

Score five dimensions from 0 to 2:

- consequence for interpreting published experiments;
- directness and replication of evidence;
- likelihood the issue is overlooked;
- explainability without distorting uncertainty;
- availability of legally reusable figures or data-driven visuals.

Interpret totals:

- 8 to 10: strong candidate for research communication;
- 5 to 7: promising, but resolve named evidence gaps first;
- 0 to 4: archive unless strategically important.

Do not promote a topic solely because it is surprising.

### 8. Write the dossier

The dossier must contain:

- one-sentence audit question;
- provisional answer with confidence;
- strongest supporting evidence;
- strongest counterevidence or alternative explanation;
- causal limits;
- consequences for therapy studies;
- better model or validation strategies;
- exact studies that should be replicated;
- communication score and rationale;
- reference list with DOI, PMID, or stable URL.

For medical communication, include a statement that animal evidence cannot be directly extrapolated to patients.

## Quality gates

Before completion, verify:

- every numerical claim maps to a matrix row and primary source;
- strain and vendor names match the source exactly;
- dates and citation metadata are current;
- absent reporting is visibly marked;
- association and causation are visually and verbally separated;
- figure licenses are checked at article or figure level;
- recommendations distinguish better reporting, better controls, and different models;
- all searches and exclusions can be reproduced.

## Bundled resources

- `scripts/pubmed_search.py`: reproducible PubMed search and metadata export.
- `scripts/europe_pmc_chain.py`: retrieve forward citations or backward references.
- `scripts/init_evidence_pack.py`: create a new evidence-pack directory from templates.
- `references/search-playbook.md`: query construction and saturation strategy.
- `references/evidence-schema.md`: extraction fields, confound taxonomy, and scoring.
- `assets/study-matrix-template.csv`: extraction matrix.
- `assets/evidence-dossier-template.md`: report structure.
- `assets/query-log-template.md`: reproducible search log.
- `assets/figure-license-ledger-template.md`: image reuse ledger.
