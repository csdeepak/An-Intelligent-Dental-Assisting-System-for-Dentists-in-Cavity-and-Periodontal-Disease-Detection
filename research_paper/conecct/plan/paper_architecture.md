# Outline of the six-page paper, for approval

**Title (unchanged):** Reading the Radiograph or the Prior? Panoramic Caries and Bone-Loss Estimates Tested Against Image-Blind Baselines

**One sentence to remember:** a standard tooth-level caries classifier did no better on outside hospitals than a fixed list of eight molars; a lesion detector did.

Story pattern: question-led. Reader: an engineering or machine-learning reviewer who does not know dentistry. Length: six pages, about 3,700 words of prose (now 3,787), because the six additions below take back most of what the cuts save. Page limit assumed; neither venue has confirmed one.

## What changes

| Change | Why |
|---|---|
| The question appears in paragraph 2, not paragraph 4 | a reviewer should know the point by the first column |
| Data comes before Methods | the Methods now use cohort names before they are explained |
| Results follow RQ1, RQ2, RQ3; the other stages get one short part each | the main finding is now buried between side results |
| Differences move from the text into Tables 2 and 3 | eight of the 23 bracketed intervals leave the prose |
| The abnormality flag opens the bone-loss part | it is why a different approach to bone loss was needed |
| Limitations: the authors' own first, then "Additional caveats" | they now sit in one 216-word block |
| Longest sentence 30 words or so (now 65) | readability |

## What is added (all from the project's own records, missing from the current six pages)

1. The derivation of the list was written after the measurements.
2. The list restricted to detected molars was added in review, after the fact.
3. Part of the molar pattern may be a labelling habit, because every label was read from a panoramic image.
4. The theory was checked on one corpus, and the classifier's lean on position on 34 radiographs.
5. The tooth detector was adopted against two failed registered guards, not one. *(Corrected 14 Dec, after approval: two successive detectors each failed a Tufts check of their own, and the second was adopted.)*
6. Under the previous tooth detector the classifier's development lead was not there: -2.61 points [-5.99, +0.64].

## What is reworded (the source says less than the sentence did)

- "Radiographs found only 24-42% of lesions": the figure goes. A 2021 correction to that review is behind a paywall and unread.
- Goyal et al. are cited for models that ignore the image, Poliak et al. for the input-blind baseline. The current sentence credits both with the baseline.
- "Published systems are rarely scored beside an image-blind baseline": limited to the 49 papers we reviewed.

No experiment is added. No result or limitation is dropped.

## Paragraph by paragraph

| # | Section | Nodes | Reader's question | Point of the paragraph | Claims | Words |
|---|---|---|---|---|---|---|
| A | Abstract | all | What is this about? | Problem, question, what was done, the caries answer, the bone-loss answer, the main limit; about eight numbers instead of 13 | C001 C022 C004 C028 C045 | 200 |
| I.1 | Introduction | N02 N09 | What is a panoramic radiograph, and why help read it? | One X-ray shows every tooth, and reading it tooth by tooth is slow and misses early decay. | C052 C042 | 90 |
| I.2 | Introduction | N01 N06 N07 N08 | What is the problem? | Caries sits mostly on the molars, so a system can score well without looking: does the model read the radiograph, or the prior? | C001 C057 | 100 |
| I.3 | Introduction | N03 N04 N05 | Has nobody checked? | Other fields test for this by withholding the input; in the 49 dental papers we reviewed we noticed no such test. | C053 C054 C055 C040 C051 | 130 |
| I.4 | Introduction | N12 N13 N31 N32 N33 N34 | What did you do and find? | We score each output beside the best answer that never sees the image. Three questions, four contributions, each with its result. | C002 C003 C004 C050 | 190 |
| II.1 | Data | N14 | What was tested on what? | Caries: DENTEX is development data; Ningxia has four outside sites; CariesXrays is outside for the classifier only. | C015 C056 L001 L015 | 130 |
| II.2 | Data | N35 N36 | Was the test data really unseen? | No model trained on Ningxia, but its results informed which models were adopted; splits are by image because the releases carry no patient IDs. | C016 C017 C032 C033 L002 L003 | 90 |
| II.3 | Data | N16 | And for bone loss and numbering? | BRAR gives one bone-loss value per patient, from one hospital; Tufts and UFBA-425 test numbering. | C050 L011 | 80 |
| III.1 | Methods | N12 | What is the system? | Six separate stages turn a radiograph into a record per tooth (Table 1). | C030 C031 C039 | 210 |
| III.2 | Methods | N10 N17 N31 | What is the best answer without the image? | The best fixed list holds exactly the teeth carious in more than half the list's own F1; here, eight molars. | C002 C011 C012 | 200 |
| III.3 | Methods | N11 | How are lesions scored? | Lesion agreement is the share of expert lesions inside a flagged tooth; it must be read beside the number of flags. | C003 C007 | 120 |
| III.4 | Methods | N13 | How do you know a difference is real? | We resample radiographs, not teeth, and pair every comparison on the same images. | C003 | 90 |
| III.5 | Methods | N16 | How was the bone-loss test kept fair? | Target, split, priors and pass rule were fixed before training, and the test set was scored once. | C050 L014 | 190 |
| IV.1 | Results A: numbering | N26 | Are findings put on the right tooth? | A wrong tooth code misplaces a correct finding, and that happens often outside the training data. | C010 C029 C035 | 80 |
| IV.2 | Results B: RQ1 | N18 | Does the classifier beat the list at home? | Its lead disappears once the list names only teeth that are present (Table 2). | C019 C020 C044 | 130 |
| IV.3 | Results B: RQ1 | N20 | And elsewhere? | No: level on Ningxia, 22.42 points below on CariesXrays (Table 3). | C022 C023 C007 | 100 |
| IV.4 | Results B: RQ1 | N19 N15 | Why? | Its score on teeth without marked caries follows how often that tooth type decays; five repairs did not change this, so we changed the task. | C014 C024 C034 | 100 |
| IV.5 | Results C: RQ2 | N21 | Does asking for a location help? | The lesion detector leads the list on the pooled outside sites and flags fewer teeth (Figure 1). | C021 C004 C026 C027 | 130 |
| IV.6 | Results C: RQ2 | N22 | How far can that be trusted? | It holds at three of four sites, not shown for a new one, and needs the mixed training data. | C028 C008 | 130 |
| IV.7 | Results D: RQ3 | N25 | Did the pipeline's own bone-loss stage work? | No: it finds few teeth, and its label is not bone loss. | C038 L004 L005 | 100 |
| IV.8 | Results D: RQ3 | N23 N30 | Does reading the whole radiograph work? | Yes, at one hospital: error 0.104 against 0.136 for age and sex (Table 4). Registered wording kept. | C045 C046 C047 | 150 |
| IV.9 | Results D: RQ3 | N24 | Where does the gain come from? | From advanced loss, found after the fact; nothing at the 15% threshold. | C048 | 80 |
| IV.10 | Results E: caries grade | N27 | Is the grade tested? | On annotated carious teeth only. | C049 L016 | 40 |
| V.1 | Discussion | N28 | Answer to RQ1? | Not reliably: a good development score is weak evidence that a model reads the image. | C001 C007 | 80 |
| V.2 | Discussion | N29 | Answer to RQ2? | On pooled outside sites, yes; whether the box or the new data did it is open. | C008 | 80 |
| V.3 | Discussion | N30 | Answer to RQ3? | At one hospital, yes, mainly in advanced loss. | C045 C048 | 60 |
| V.4 | Discussion | N40 | What should others do? | Print an image-blind row and per-site results beside every tooth-level score. | C032 C054 | 70 |
| VI.1 | Limitations | N35 N36 N37 N38 N39 | What do the authors concede? | Each limit with the claim it weakens, the heaviest first; includes the 203 of 477 carious teeth left unflagged. | L001-L009 L011-L016 C043 C005 | 270 |
| VI.2 | Limitations | N39 | Anything further? | "Additional caveats": no healthy controls, mostly single runs, no reader study, a rerun that flagged 12 of 164 images differently. | L010 | 70 |
| VII | Conclusion | N40 N41 | What is now known? | What the test showed, its boundary, and the two next steps. | C001 C004 C028 C045 | 100 |
| S | Statements | - | - | Data and code, ethics, AI use (required; four items wait on the authors) | - | 90 |

## Tables and figure

| Item | Reader's job | Change |
|---|---|---|
| Table 1, the stages | see what each stage is and how well it is supported | none |
| Table 2, development data | compare every system with the list | two new columns: difference from the list, and from the restricted list |
| Table 3, three cohorts | see the lead flip between cohorts | new column: classifier minus list |
| Figure 1, per site | see the spread between sites | none |
| Table 4, bone loss | compare three runs with four priors | none |

## Left to the long paper

None of these is in the current six pages either: calibration (C036, C009), the vision-language models on blank images (C037), the list of theory checks (C006), how often a molar code is right (C013), the single-corpus detector's own-split score (C018), the rule's outcome under the previous detector (C025), and the example radiographs.
