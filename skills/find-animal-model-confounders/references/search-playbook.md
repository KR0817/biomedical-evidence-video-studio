# Search playbook

## Contents

1. Search lattice
2. Query blocks
3. Seed-paper expansion
4. Therapy audit
5. Saturation and logging

## 1. Search lattice

Build searches from four concept groups:

- Disease: formal name, old name, abbreviation, phenotype.
- Model: species, complete strain, substrain, vendor stock, congenic derivative.
- Outcome: functional, pathological, molecular, behavioral, or survival endpoint.
- Confounder: biological, environmental, procedural, analytical, or reporting factor.

Search both narrow exact phrases and broad synonyms. Preserve exact query strings in `query-log.md`.

## 2. Query blocks

### Baseline model map

```text
("DISEASE" OR synonym) AND
(mouse OR mice OR rat OR "MODEL_NAME" OR "STRAIN") AND
(phenotype OR pathogenesis OR model)
```

### Hidden confounders

```text
("MODEL_NAME" OR "STRAIN") AND
(confound* OR modifier OR heterogeneity OR reproducibility OR variability OR
 substrain OR vendor OR supplier OR colony OR facility OR housing OR diet OR
 microbiome OR sex OR gender OR age OR circadian OR stress OR anesthesia OR
 body-weight OR obesity OR glucose OR hyperglycemia OR diabetes OR insulin)
```

### Endpoint audit

```text
("MODEL_NAME" OR "STRAIN") AND
("ENDPOINT" OR functional synonym) AND
(longitudinal OR correlation OR dissociation OR independent OR predictor OR
 mechanism OR inflammation OR metabolism)
```

### Therapy and off-target effects

```text
("MODEL_NAME" OR "STRAIN") AND
("INTERVENTION" OR drug-class) AND
(efficacy OR treatment) AND
(glucose OR insulin OR weight OR appetite OR microbiome OR sedation OR
 anti-inflammatory OR off-target OR pharmacology)
```

### Alternative models

```text
("DISEASE" OR phenotype) AND
(congenic OR derivative OR "non-diabetic" OR knockout OR humanized OR
 alternative-model OR different-background) AND
(replication OR validation OR treatment OR mechanism)
```

For PubMed, translate important concepts into both free text and MeSH when useful. Do not rely on MeSH alone for recent or inconsistently indexed papers.

## 3. Seed-paper expansion

For every seed paper:

1. Extract PMID, PMCID, DOI, full citation, exact model names, and key references.
2. Retrieve backward references.
3. Retrieve forward citations.
4. Search the exact title in quotation marks.
5. Search the first or corresponding author plus model and endpoint.
6. Search papers citing the seed result in reviews, then return to their primary sources.
7. Search for corrigenda, retractions, comments, and replication studies.

Tag each discovered paper with its route:

- `database-query`
- `backward-reference`
- `forward-citation`
- `related-article`
- `author-search`
- `review-to-primary`

## 4. Therapy audit

For each intervention paper, search the intervention separately for effects on:

- the suspected confounder;
- body weight, feeding, hydration, locomotion, stress, and anesthesia sensitivity;
- assay performance or sample collection;
- the same endpoint in healthy or alternative-model animals.

An intervention that changes both the proposed disease pathway and the suspected confounder needs mechanistic separation. Do not label that automatically as invalid efficacy.

## 5. Saturation and logging

Record:

- database or service;
- date and timezone;
- exact query;
- filters;
- raw result count;
- screened count;
- included count;
- duplicate count;
- notes about indexing or access limitations.

Stop after two consecutive expansion rounds add no eligible study, or at a user-defined limit. State which rule ended the search.

Recommended authoritative services:

- PubMed and NCBI E-utilities: https://www.ncbi.nlm.nih.gov/home/develop/api/
- Europe PMC REST API: https://europepmc.org/RestfulWebService
- Crossref REST API: https://api.crossref.org/
- ClinicalTrials.gov for human translation: https://clinicaltrials.gov/
