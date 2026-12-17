# Research questions, stress-tested for the six pages

- RQ1 (does a standard tooth-level caries classifier do better than a fixed answer that never looks for decay? Reworded 14 Dec 2026 from 'the best image-blind list', because the list is best for F1 only): answerable from saved results on three cohorts and four sites. What would count against the pipeline: a difference whose interval includes zero, or a negative one. Both occurred.
- RQ2 (does recasting caries as lesion detection separate them?): answerable, but the change of task came with new training data, and the external cohort informed the adoption. The paper says both.
- RQ3 (does a whole-radiograph model estimate bone loss better than image-blind priors on age and sex?): registered before training, one test pass, one hospital. What would have counted against it: an upper bound at or above zero against any registered prior.
- Changed after the measurements, and said so in the paper: the derivation of the constant was written after the measurements; the constant restricted to detected molars was added in review; the bone-loss result was moved into the six pages after its test.
- RQ3 replaces the long paper's RQ3 (outputs a constant cannot produce). Numbering and abstention stay as supporting results, not as a question.
