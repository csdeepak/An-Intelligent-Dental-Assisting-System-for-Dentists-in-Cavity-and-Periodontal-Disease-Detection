# Reading the Radiograph or the Prior? Panoramic Caries and Bone-Loss Estimates Tested Against Image-Blind Baselines

[ASK AUTHOR: author names, affiliations and e-mail addresses]

## Abstract

Panoramic dental radiographs (OPGs) show every tooth on one image, and systems that chart findings on them report high tooth-level accuracy. Caries, however, clusters on the molars, so a model can score well by knowing where decay usually is without reading the image, and published systems are rarely scored beside an image-blind baseline. We derive the best image-blind list of tooth codes in closed form, the eight first and second molars on our development data, and score a six-stage pipeline (tooth detection, FDI numbering, caries localisation and grade, an abnormality flag, a tooth-level report) beside it, with paired cluster-bootstrap intervals, on one development and two external cohorts. A tooth-crop caries classifier was level with the list on development data once the list was restricted to detected teeth, and 22.42 points below it on one external cohort. Reformulated as whole-image lesion detection, the stage raised development F1 from 0.362 to 0.498 but tied the list on development lesion agreement; on four pooled external sites it led by 9.28 points [4.72, 13.73] while flagging fewer teeth, though the interval for an unseen site includes zero. The abnormality flag supports no periodontal claim. In a pre-registered single test pass on 197 held-out patients from one hospital, a ResNet18 reading only the radiograph estimated radiographic bone loss at the most affected tooth with mean absolute error 0.104 [0.093, 0.116], against 0.136 [0.119, 0.154] for a median regression on age and sex. Scores on dental radiographs should travel with an image-blind row.

**Index Terms**: panoramic radiography, dental caries, radiographic bone loss, tooth numbering, shortcut learning, image-blind baselines, external cohorts

## I. Introduction

A panoramic radiograph, or orthopantomogram (OPG), is one low-dose X-ray of both jaws. A dentist reads it by eye, tooth by tooth, charting caries, bone levels and missing teeth in the two-digit notation of the FDI World Dental Federation: the first digit is the quadrant, the second the position counted from the midline, so tooth 36 is the lower-left first molar. The reading is hard. Across 117 studies, radiographs found only 24–42% of carious lesions of any stage [@schwendicke2015radiographic], and periodontitis is staged from bone loss relative to root length together with probing measures that the radiograph does not carry [@tonetti2018staging].

An assistant that pre-charts findings could shorten the reading, provided its findings come from the image. Chest radiography shows how that proviso fails: sorting pneumonia radiographs by hospital alone reached an area under the ROC curve (AUC) of 0.861, because prevalence differed between sites [@zech2018variable], and a learner will use any cue that predicts the label [@geirhos2020shortcut]. Teeth carry such a cue in their anatomy. Caries concentrates on the first and second molars, so a model can earn part of its score by knowing where caries usually is rather than seeing where it is. A tooth-level report must decide that a tooth is present, which tooth it is, and whether it carries a finding; a score on the last decision has a floor set by the prior, and a set of tooth codes can be chosen without any image.

Reported figures rarely separate the two. Detect-then-classify numbering reached a sensitivity of 0.9800 [@tuzoff2019tooth], and a systematic review found panoramic caries accuracies of 86.1–96.1% in studies whose quality it judged low [@mohammadrahimi2022deep]. Only 31 of 516 medical-imaging AI studies (6%) used external test data [@kim2019design], and dental models degrade when they do: an apical-lesion model fell from F1 54.1% to 32.7% at a second centre [@krois2021generalizability]. Other fields guard against shortcuts with a baseline that withholds the input the task is about, in visual question answering [@goyal2017making] and in natural-language inference [@poliak2018hypothesis]. In the 49 task-relevant papers of our review of 117 on tooth detection, caries and bone loss, we noticed none.

This capstone set out to build a dentist-facing assistant for caries and periodontal disease on OPGs, and we score every part of it against image-blind baselines. RQ1: does tooth-level caries agreement separate the pipeline from the best image-blind list, on development and on external data? RQ2: does reformulating caries classification as lesion localisation separate them? RQ3: does a model reading the whole radiograph estimate radiographic bone loss better than image-blind priors on age and sex? The contributions are:

1. A closed-form image-blind constant for tooth-level caries scoring, from F1-optimal thresholding [@lipton2014optimal] (Section II-B).
2. A paired protocol: two metric families, three cohorts, four external sites, cluster-bootstrap and random-effects intervals (Sections II-C to IV).
3. A lesion-detection caries stage that led the constant on pooled external sites with fewer flags, confounded with a new training mixture (Section IV-C).
4. A pre-registered single-pass test of a whole-radiograph bone-loss estimate against image-blind priors on a public dataset [@xia2025brar], beside an abnormality flag reported as a negative result (Sections IV-D and IV-E).

## II. Methods

### A. The pipeline

The pipeline maps an OPG to a record for each tooth in six stages, kept separate so that each can be scored, swapped and withheld on its own (Table 1). **Stage 1** is a YOLOv11l detector [@jocher2024yolo11] trained on Tufts [@panetta2022tufts], DENTEX [@hamamci2023dentex] and a Kaggle FDI set. **Stage 2** scores every FDI code for each tooth crop with a ResNet18 [@he2016resnet] and four box-position features; the Hungarian algorithm [@kuhn1955hungarian] makes the assignment one-to-one, and codes below a confidence of 0.30 are marked unsure. **Stage 3a** is by default a whole-image YOLOv11l lesion detector, trained on 9,600 samples per epoch from 4,800 CariesXrays [@chen2024cariesxrays] and 650 replicated DENTEX images, whose boxes go to the tooth containing most of each; the retained variant classifies each tight tooth crop with a ResNet18 and is the comparison arm throughout. **Stage 3b** grades flagged teeth as caries or deep caries; it was tested once, under a pre-registration, on annotated carious teeth rather than on the teeth the pipeline flags. **Stage 4** flags a tooth crop that overlaps an abnormality the Tufts expert marked (apical lesions, sclerosis, cysts); it was built for bone loss and is named for its label, and its grade head is withheld. **Stages 5–6** join the outputs on the FDI code into a JSON record and an annotated overlay carrying the checkpoint hashes. The default configuration has 95.34 M parameters and ran at 1.70 s per image on a laptop CPU [ASK AUTHOR: CPU model]. No threshold was tuned on an evaluation cohort.

**Table 1.** Each stage, its model and its held-out evidence. End to end: tooth detected and numbered exactly, with 95% cluster-bootstrap intervals; DENTEX is in-domain. Constant: the image-blind list of Section II-B.

| Stage | Model | Held-out evidence |
|---|---|---|
| 1 Detect | YOLOv11l | tooth recall 89.3% Tufts test, 66.6% UFBA-425 |
| 2 Number | ResNet18 + position | end to end 63.5% [59.3, 67.5] Tufts, 44.5% [42.4, 46.6] UFBA-425; 92.8% [90.6, 94.9] DENTEX |
| 3a Lesion det. | YOLOv11l | Ningxia +9.28 points over the constant |
| 3a Crop clf. | ResNet18 | Ningxia +0.89, CariesXrays -22.42 points |
| 3b Caries grade | ResNet18 | macro-F1 0.772 [0.711, 0.828] vs 0.483 for a position prior |
| 4a Abnormality | ResNet18 | sensitivity 27.5%, 16.5%, 11.0% (three runs) at specificity 95.9–98.6% |
| 4b Its grade | ResNet18 | macro-F1 0.294 vs 0.334 for a position prior; withheld |

### B. An image-blind constant in closed form

Let $N$ images be scored, $P$ be the number of carious teeth over all of them, and $n_c$ the number of images in which tooth code $c$ is carious, so that $p_c = n_c/N$ is the prevalence of caries at position $c$. A constant answers the same set $S$ of codes for every image, so its micro-averaged F1 is

$$
F_1(S) = \frac{2 \sum_{c \in S} n_c}{|S|\,N + P}.
$$

Adding a code $c \notin S$ raises the score if and only if $p_c > \tfrac{1}{2} F_1(S)$, the set-prediction form of the result that the F1-optimal threshold is half the optimal F1 [@lipton2014optimal]. For any size the best set is the most prevalent codes, F1 rises along that prefix to a single peak, and the optimum holds exactly the codes with $p_c > \tfrac{1}{2}F_1^{*}$: a functional of the caries prior alone, with no image in it. On the fit set, 78 DENTEX training images with caries, the rule admits the eight first and second molars {16, 17, 26, 27, 36, 37, 46, 47}, with prevalences from 0.372 to 0.205, and rejects tooth 15 at 0.128 against a threshold of 0.196. Frozen, the set scores F1 0.392 on the fit images and 0.320 on the 164 scored ones; its recall there, 0.600, is the share of carious teeth that lie on those molars. An oracle constant fitted on the scored images themselves reaches only 0.330.

### C. Lesion agreement

The second metric family scores lesions rather than codes. With $L$ expert lesions, $T(\ell)$ the detected tooth that contains lesion $\ell$, and $\mathcal{F}$ the set of flagged teeth, lesion agreement is

$$
A(\mathcal{F}) = \frac{1}{L} \sum_{\ell} \mathbf{1}\big[\, T(\ell) \in \mathcal{F} \,\big].
$$

On the external cohorts a lesion counts if its centre lies in a flagged tooth; DENTEX annotations outline the whole tooth, so there they are matched by an intersection over union of at least 0.30. $A$ has no negative class and only rises as $\mathcal{F}$ grows, so it is read beside the number of teeth flagged. For the constant, $\mathcal{F}$ is the eight molar boxes our front end finds, so $A$ is the cohort's prior mass on those molars: 0.630 on DENTEX, 0.604 on CariesXrays, 0.591 on Ningxia and from 0.494 to 0.709 between Ningxia sites. Changing only the tooth detector moved it from 0.399 to 0.591 on Ningxia, so systems are compared only when paired on the same images.

### D. Statistics

Teeth within one radiograph share exposure, anatomy and annotator, so we resample images, not teeth, in a cluster bootstrap [@field2007bootstrapping]: 10,000 resamples, seed 42, 95% percentile intervals, with paired differences recomputed on each resample. Differences are system minus comparator in percentage points. Across sites, differences are pooled by DerSimonian–Laird random effects [@dersimonian1986meta], with the Hartung–Knapp–Sidik–Jonkman (HKSJ) interval [@inthout2014hartung] and a prediction interval for a new site [@riley2011interpretation]. We report estimates with intervals, with no multiplicity correction.

### E. Bone loss from the whole radiograph

The BRAR dataset [@xia2025brar] gives one OPG per patient from one hospital and one device. Its label is the bone loss at the patient's most affected tooth, measured by periodontists as a fraction of root length (cemento-enamel junction to crest, over junction to apex): one value per patient. The release holds 988 of the 1,104 patients the article describes, 143 of them entered as exactly zero. The article grades an age-normalised version of this ratio with an image classifier compared with chance; we regress the fraction itself and compare it with priors that never see the image. Everything below was committed before training. Patients were split 70/10/20, stratified, into 692, 99 and 197. An ImageNet ResNet18 reads the whole radiograph letterboxed to 1024 $\times$ 512, trained with L1 loss and Adam (learning rate $10^{-4}$) for at most 50 epochs, with early stopping on validation error; age, sex and every table column are withheld from it. The priors, fitted on the training patients, are the training median and median regressions on age and on age and sex; a regression that adds the release's tooth counts is secondary. The rule: the result is eligible if seed 42's mean absolute error (MAE) minus each registered prior's has a 95% patient-bootstrap upper bound below zero. Three seeds were trained once each, seed 42 was fixed as the reported model in advance, and the test split was scored once. The plan placed this result outside the six-page version; that placement, and nothing else, was amended after the test, in a dated note in the repository.

## III. Data

DENTEX's disease subset has 250 annotated OPGs; MD5 hashing found 86 byte-identical to images our models trained on, leaving 164 scored, with 477 carious teeth. Ningxia is the public release of the three-hospital dataset of Li et al. [@li2024multicenter], whose four test sets we treat as four sites (337 images, 1,013 lesions). No model was trained or tuned on it, but it is not blind: its caries images had been scored in 14 full passes before the current tooth detector was chosen, with that result in view. CariesXrays (1,200 images, 2,815 lesions) is external except to the lesion detector, whose validation split it is; that split is by image, and the release's 6,000 images come from 5,380 patients, so a patient can sit on both sides of it. Numbering is also scored on the Tufts test split (143 images) and on UFBA-425 [@budagam2024oralbbnet] (425 images), on which no model trained. BRAR contributes 197 test patients. All are public, de-identified releases; no new patient data were collected. No caries cohort carries healthy-control labels, so specificity cannot be estimated. Two caveats attach to the committed rules: the tooth detector was made the default against its pre-registered Tufts guard (box mAP@0.5 0.587 against 0.723 for a Tufts-only control), and the lesion detector's adoption rule, committed before its adopted arm was trained, counted the detector's own validation split as one of its three cohorts.

## IV. Results

### A. Identity before disease

A wrong tooth number moves a correct finding to the wrong tooth. End to end, the pipeline detected and numbered exactly 63.5% of teeth on the Tufts test split and 44.5% on UFBA-425 as distributed, and 92.8% of labelled DENTEX teeth, an in-domain figure (Table 1). Of 63 wrong DENTEX codes, 51 (81.0%) name an adjacent tooth in the correct quadrant. Declining the least-confident quarter raises numbering accuracy from 0.932 to 0.980 (+4.76 points [+3.29, +6.54]); with confidences shuffled the gain is -0.06 points, so the confidence ranks the system's own errors.

### B. RQ1 on development data

**Table 2.** Tooth-level caries prediction on 164 DENTEX images (477 carious teeth), micro-averaged. P: precision; R: recall.

| System | P | R | F1 |
|---|---|---|---|
| Pipeline, lesion detector | 0.439 | 0.574 | 0.498 |
| Pipeline, crop classifier | 0.237 | 0.765 | 0.362 |
| Constant (image-blind) | 0.218 | 0.600 | 0.320 |
| Constant on detected molars | 0.259 | 0.581 | 0.358 |
| Qwen2.5-VL-32B, zero-shot | 0.250 | 0.243 | 0.246 |
| Qwen2.5-VL-7B, zero-shot | 0.248 | 0.107 | 0.149 |

Two general vision-language models [@bai2025qwen25vl] see the radiograph and score below a list that does not (Table 2): -7.32 points [-11.23, -3.42] for the 32B model and -17.04 [-21.22, -12.66] for the 7B. The crop-classifier pipeline leads the constant by +4.27 points [+1.58, +7.05] while naming 1,537 teeth to its 1,312, at barely higher precision. The constant names its molars even where a tooth is missing; restricted to the molars our front end detected, it reaches F1 0.358, and the crop classifier's lead over it is +0.41 [-2.24, +3.14]: not separable. The lesion detector leads by +17.80 [+13.48, +22.02], and by +13.94 [+9.63, +18.15] over the restricted constant, naming 624 codes, 43.9% of them carious. A constant matched to each system's volume leaves both leads standing (+5.50 [+2.84, +8.22] and +22.35 [+17.42, +27.18]).

The classifier leans on the prior. On 863 held-out crops from 34 radiographs, its mean score on teeth not annotated carious climbs from 0.075 on incisors to 0.478 on molars, tracking the training base rate, and it flags 48.2% of such molars. Its within-type AUC, which holds position fixed, is 0.745 [0.660, 0.842] against a pooled 0.855: a reader whose score is inflated by a prior the constant captures for free. Five direct repairs (contrast equalisation, wider crops, position-balanced sampling, more positives, per-type thresholds), each against a same-day control under a rule fixed in advance, did not separate from zero, so we changed the task rather than the model.

### C. RQ1 and RQ2 on external data

**Table 3.** Lesion agreement of the crop classifier (Clf.), the constant (Const.) and the lesion detector (Det.); last column, detector minus constant in points, paired 95% interval. CariesXrays is the detector's validation split.

| Cohort | Clf. | Const. | Det. | Det. minus const. |
|---|---|---|---|---|
| DENTEX | 0.802 | 0.630 | 0.595 | -3.55 [-10.11, +2.64] |
| CariesXrays | 0.379 | 0.604 | 0.757 | +15.38 [+12.96, +17.73] |
| Ningxia | 0.600 | 0.591 | 0.684 | +9.28 [+4.72, +13.73] |

On the four Ningxia sites the crop classifier and the constant are level when pooled, a difference of +0.89 points [-3.86, +5.57], but per site it runs from -18.99 [-26.32, -11.84] to +12.32 [+5.01, +19.20], a 31-point swing within one cohort (Figure 1). On CariesXrays the constant wins outright, -22.42 points [-24.62, -20.18], while flagging 46% more teeth, so volume does not explain it. The pipeline leads only where its detector trained.

![Figure 1 0.80](figures/R07_paired_differences.pdf)

**Figure 1.** Lesion agreement of each Stage-3a option minus the constant, paired 95% cluster-bootstrap intervals. (a) Per cohort; DENTEX is development data and CariesXrays the lesion detector's validation split. (b) The four Ningxia sites, the pooled difference with sites fixed, and the random-effects mean for the lesion detector (diamond; dotted: prediction interval for a new site).

The lesion detector leads with fewer flags: 4.35 teeth per image against the constant's 7.15 on Ningxia. On DENTEX, where per-type records exist, 46.3% of the molars it flags carry caries, against 28.4% for the crop classifier and 21.8% for the constant, though at a lower volume, and precision usually rises as flags fall. Per site it is separated from the constant at test2, test3 and test4 (+16.91 [+9.17, +24.62], +11.73 [+1.07, +21.34], +13.98 [+2.34, +24.34]) and not at test1 (-3.16 [-10.56, +3.97]), where the constant is strongest. Treating the sites as a sample gives +9.61 [-0.54, +19.76] (HKSJ [-5.02, +24.24]), $I^2 = 81\%$, and a prediction interval of [-36.08, +55.29]: the lead holds at three of these four sites and is not shown for an unseen one. The training mixture explains much of the transfer: trained on CariesXrays alone, the same detector reached 0.694 [0.674, 0.714] on CariesXrays and collapsed to 0.086 [0.055, 0.119] on DENTEX and 0.240 [0.209, 0.272] on Ningxia.

### D. The abnormality flag

Stage 4's first model reported 0.923 macro-F1 on a crop-level split that let every validation radiograph supply training crops, and found 3.4% of labelled teeth (6 of 175) on 125 unseen radiographs. Retrained with a radiograph-level split, three runs found 27.5%, 16.5% and 11.0% (50, 30 and 20 of 182) on 143 held-out radiographs, at 95.9–98.6% specificity, with positive predictive values of 0.25–0.29. Its grade head, retrained on the intended overlap bands, reached macro-F1 0.294 [0.214, 0.385] against 0.334 for an image-blind position prior and stays withheld. The flag's label is overlap with an expert abnormality mask, not bone loss, and we make no periodontal claim for it.

### E. RQ3: bone loss from the whole radiograph

**Table 4.** Bone loss at the most affected tooth, as a fraction of root length, on 197 held-out BRAR patients. Seeds: three ResNet18 runs, seed 42 fixed in advance. Priors: median regressions fitted on the training patients, which never see the image; + counts (secondary) adds the release's tooth counts to age and sex. MAE with 95% patient-bootstrap interval (10,000 resamples); $\rho$: Spearman correlation with the label; last column, seed 42's MAE minus the arm's, paired.

| Arm | MAE [95% CI] | $\rho$ | Seed 42 minus arm |
|---|---|---|---|
| Seed 42 | 0.104 [0.093, 0.116] | 0.79 | — |
| Seed 43 | 0.097 [0.087, 0.108] | 0.82 | — |
| Seed 44 | 0.097 [0.086, 0.109] | 0.81 | — |
| Median | 0.171 [0.149, 0.195] | — | -0.067 [-0.088, -0.047] |
| Age | 0.137 [0.119, 0.155] | 0.65 | -0.032 [-0.048, -0.017] |
| Age, sex | 0.136 [0.119, 0.154] | 0.66 | -0.032 [-0.047, -0.017] |
| + counts | 0.140 [0.121, 0.159] | 0.67 | -0.035 [-0.051, -0.020] |

On 197 held-out patients from one hospital and one device (BRAR), a ResNet18 reading only the panoramic radiograph estimated radiographic bone loss at the most affected tooth, as a fraction of root length, with MAE 0.104 [0.093, 0.116], against 0.136 [0.119, 0.154] for a median regression on age and sex (difference -0.032 [-0.047, -0.017]). Two further runs gave 0.097 [0.087, 0.108] and 0.097 [0.086, 0.109]. Every registered prior's difference has an upper bound below zero, so the result is eligible under the rule fixed in advance (Table 4), and seed 42, fixed in advance, is the weakest of the three runs. The label is radiographic and patient-level; it is not a periodontitis diagnosis, stage or grade. The estimate carries more than age: its Spearman correlation with the label given age is 0.60, against 0.06 for the age-and-sex prior, and it also beats the regression on the release's counts of missing teeth, implants and residual roots. What it reads is not shown; no attribution analysis was registered.

Post hoc, and therefore exploratory, the gain lies in advanced loss. For the 77 test patients whose worst tooth had lost more than 33% of root length, the estimate's AUC was 0.898 against 0.813 for age and sex (difference +0.084 [+0.031, +0.142]). For loss of 15% or more it was 0.833 against 0.835. It placed 134 of 197 patients in the right band (below 15%, 15–33%, above 33%) against 122 for age and sex (exact McNemar p = 0.16), and it never estimated zero: the 27 patients labelled 0 received a mean estimate of 0.150.

## V. Discussion and Limitations

**RQ1.** With the crop classifier, the pipeline's lead over the constant ran from +17.12 points of agreement on DENTEX to -22.42 on CariesXrays (the matching rule differs on DENTEX), and over 31 points across one cohort's sites; on development data its F1 lead did not survive a constant restricted to detected teeth. A favourable tooth-level figure on development data is weak evidence that a model reads the image. **RQ2.** A detector that must place lesion boxes can express a positional prior only by paying for each box in precision. It led the constant at three of four external sites with fewer flags, but Ningxia informed its adoption, the change of task is confounded with new training data, and the interval for a new site includes zero. **RQ3.** At one hospital, the whole-radiograph estimate erred less than every image-blind prior on age and sex, chiefly in advanced loss; at the 15% threshold it gained nothing over them. **What to report.** A tooth-level score should travel with an image-blind row fitted off the test set, the identity factors of Table 1 and per-site external results with paired intervals.

**Limitations.** DENTEX is in-domain for the tooth detector, which was adopted against its pre-registered guard, and only Ningxia is external to the lesion detector. Most models are single runs; a rerun of the pipeline on a second machine flagged different codes on 12 of 164 images (F1 0.490 against 0.498). There was no reader study and no healthy-control cohort, and every caries label is a panoramic reading. A caries flag is a radiographic finding, not a confirmed lesion: on the development images the default pipeline left 203 of 477 annotated carious teeth (42.6%) unflagged. For bone loss: one hospital, one device and one test; 988 of the article's 1,104 patients released, 143 entered as exactly 0; and the gain over age and sex sits almost entirely in one export format (1316 px; 159 of 197 test patients, 0.107 against 0.146), which holds 64 of the 77 advanced cases, while another format carries a printed footer. No tooth-level bone-loss label exists anywhere in this project. The bone-loss result's placement in this paper was amended after the test. One training corpus of the default detector, a Kaggle FDI set, states no licence. The system is a research prototype for decision support, has not been evaluated with dentists or patients, and every finding needs a dentist's confirmation on the image.

## VI. Conclusion

A tooth-level caries score mixes what a system sees with where caries usually is, and its image-blind part has a closed form: here, the eight first and second molars. With the crop classifier our pipeline was level with that constant on development data and on pooled external sites; a lesion detector led it on four pooled external sites with fewer flags, a lead not shown for an unseen site. On radiographic bone loss, a whole-radiograph estimate beat image-blind priors on age and sex at one hospital, chiefly in advanced loss. Scores on dental radiographs should travel with an image-blind row and per-site results. A periodontal claim would need tooth-level bone-level labels from more than one site, and a caries claim for use in practice would need a reader study.

## Data and Code Availability

[ASK AUTHOR: release decision.] All cohorts are public releases: DENTEX, CariesXrays, Ningxia, UFBA-425, BRAR (CC BY 4.0) and Tufts (under its own licence; its pixels may not be redistributed). The pipeline, evaluation scripts, number checks and dated pre-registrations are in the authors' repository [ASK AUTHOR: public anchor for the repository].

## Ethics Statement

This study used only public, de-identified radiograph datasets released for research and collected no new patient data. [ASK AUTHOR: confirm whether the institution requires an exemption statement.]

## Acknowledgment

[ASK AUTHOR: confirm wording] Drafted with Claude Opus 5.5 from the project's saved artifacts and a longer manuscript; the authors are responsible for its content.

## References
