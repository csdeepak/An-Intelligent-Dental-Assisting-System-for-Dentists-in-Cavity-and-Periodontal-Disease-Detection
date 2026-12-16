# Other explanations for the main findings, and where the six pages deal with them

| Finding | Other explanation | Where | Status |
|---|---|---|---|
| Classifier leans on the positional prior | caries is under-annotated on molars; part of the prior is a labelling prior | Results B, Limitations | not excluded |
| Classifier's F1 lead on development data | the list names teeth that are absent | Results B, restricted list (+0.41, not separable) | tested: the lead does not survive |
| Agreement swings between cohorts | ordinary domain shift; a different front end | Methods C, Discussion RQ1 | not excluded |
| Lesion detector reads the image | higher threshold, fewer flags; new training mixture | Results C | not excluded |
| Lesion detector's external lead | the cohort informed the adoption | Data, Results C, Limitations | disclosed |
| Bone-loss estimate beats age and sex | visible tooth loss or restorations, not bone; one export format holds the gain | Results D, Limitations | not excluded |
| Bone-loss estimate beats age and sex | chance choice among three runs | Results D: seed fixed in advance, weakest of three | tested |
| Lesion detector's external lead | miscoded molars cost only the placed constant (80 of 939 on Tufts; about 6 points on Ningxia at that rate) | Methods D, Results B, Limitations | not excluded |
| Classifier's 22.42-point deficit on CariesXrays | it flags 31% fewer teeth | Results A: 3.51 points at equal volume | tested: smaller, still separable |
| Classifier level with the constant on Ningxia | it reads images but does not transfer | Discussion RQ1 | not excluded |
| Lesion detector's CariesXrays lead | four validation images repeat training images | Data; 15.37 points without them | tested: no effect |
