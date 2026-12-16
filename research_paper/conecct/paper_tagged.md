# Reading the Radiograph or the Prior? Panoramic Caries and Bone-Loss Estimates Tested Against Image-Blind Baselines

<!-- authors: paper/authors.tex -->

## Abstract

Caries sits mostly on the molars, so a system that reports decay tooth by tooth can score well by knowing where decay usually is, without reading the radiograph {C001}. We ask whether panoramic findings come from the image or from this prior. We derive the fixed list of tooth codes with the best F1, the constant, and score a six-stage pipeline beside it on three cohorts {C002} {C003}. The main measure is lesion agreement, the share of marked lesions that fall in a flagged tooth, with the constant placed on the molars that the pipeline finds. On four pooled Ningxia test sets a standard crop classifier could not be told apart from the placed constant (+0.89 points, 95% interval [-3.86, +5.57]), although it flagged 29% more teeth {C022}. On CariesXrays it was 22.42 points behind [20.18, 24.62], and 3.51 [1.61, 5.38] at equal flag volume {C023} {C065}. A lesion detector led on Ningxia by 9.28 points [4.72, 13.73] with 39% fewer flags {C004} {C026}. By this measure the order was reversed on development data, where the classifier led {C062}. The detector's lead is not shown for a new site, and these results had informed the choice of models {C028} {L003}. In a pre-registered test within one hospital (197 patients), a model reading only the radiograph estimated worst-tooth bone loss with a mean absolute error of 0.104 of root length, against 0.136 for age and sex {C045}; an exploratory analysis places most of the gain in advanced cases {C048}. We propose reporting tooth-level scores beside an image-blind row and flag counts {C007}.

**Index Terms**: panoramic radiography, dental caries, bone loss, shortcut learning, image-blind baselines

## I. Introduction

A panoramic radiograph, or orthopantomogram (OPG), shows both jaws on one low-dose X-ray. A dentist charts decay (caries), bone levels and missing teeth from it. Each tooth has a two-digit code from the FDI World Dental Federation: the quadrant, then the position counted from the midline, so 36 is the lower-left first molar. A system that marks findings for a dentist to confirm could help, but only if they come from the image. One that follows the usual pattern would miss decay in unusual places and send the dentist to sound molars.

On the development images used here, 60.0% of the carious teeth are first or second molars, so a system can earn part of its score by knowing where decay usually is, and a list of likely teeth needs no image at all {C001} {C066}. We ask whether panoramic findings come from the radiograph or from this prior {C057}. **RQ1:** does a standard tooth-level caries classifier do better than a fixed answer that never looks for decay? **RQ2:** does a detector that has to locate the lesion do better than the same baseline? **RQ3:** within one hospital, does a model that reads the whole radiograph estimate bone loss better than priors on age and sex?

Other fields have met this problem. In chest radiography, sorting pneumonia images by hospital alone gave an area under the ROC curve (AUC) of 0.861, because prevalence differed between hospitals [@zech2018variable] {C053}. Such shortcuts pass benchmarks and fail elsewhere [@geirhos2020shortcut]. Visual question answering rebalanced its benchmark because models ignored the image [@goyal2017making], and language inference gained a baseline that sees half of the input [@poliak2018hypothesis] {C055}. In dental imaging, a model for apical lesions fell from 54.1% to 32.7% F1 at a second centre [@krois2021generalizability] {C054}. In our own non-systematic review of 117 papers, 49 on tooth detection, caries or bone loss, we noticed no baseline that withholds the image, though we had not recorded baselines {C051}.

Bone loss has been read from OPGs before. One system traced the bone level, the enamel edge and the teeth, and its percentage loss per tooth was compared with radiologists' stages [@chang2020deep]; another judged image segments beside six dentists [@krois2019deep] {C070}. We ask what the image adds to age and sex.

We built a six-stage pipeline for OPGs and scored its outputs beside fixed answers of this kind. Our main contribution is a paired comparison of a standard crop classifier with an image-blind constant on three cohorts. Outside its development data the classifier could not be told apart from the constant, once placed on the teeth in the image, on one cohort and was behind it on the other {C003} {C022} {C023}. We also give the condition for the list of tooth codes with the best F1, from F1-optimal thresholding [@lipton2014optimal] {C002}; a lesion detector, which changes the task rather than repairing the classifier, and which led the placed constant with fewer flags on Ningxia, a cohort that had helped to choose it {C034} {C004} {C061}; a pre-registered, single-pass test within one hospital, in which a whole-radiograph model estimated bone loss with less error than age and sex {C045} {C050}; and a proposal for what to report {C007}.

## II. Data

**DENTEX** [@hamamci2023dentex] is the development cohort: OPGs from three hospitals in Türkiye and one type of X-ray unit, from patients aged 12 and over. Dental students marked the findings and one of two experts checked each image {C069}. From the 250 annotated OPGs of its disease set we removed 86 that were byte-identical to our training images, leaving 164 with 477 carious teeth; a search for re-saved copies found none {C015}.

**Ningxia** [@li2024multicenter] is the public release of a dataset of adults from three hospitals in China. Two dentists outlined the lesions and two others reviewed them {C069}. We use its four caries test sets (337 images, 1,013 lesions) as four *sites*. Its article places one at the hospital of its training images and the other three at different ones, so at least two of our sites must share a hospital {L020}.

**CariesXrays** [@chen2024cariesxrays] (1,200 images, 2,815 lesions) was marked by “dental professionals”; neither their number nor the hospital is given {C069}. It is the lesion detector's validation split, so only Ningxia is external to that detector. Four of the 1,200 are byte-identical to training images {C074}, and the release's 6,000 images come from 5,380 patients, so a patient can sit on both sides {C056} {L015}.

None of the three articles reports how far annotators agreed on caries {L018}. Ningxia and CariesXrays share no byte-identical image with the Tufts and DENTEX images we trained on {C071}. No caries cohort labels healthy patients, so specificity per patient cannot be estimated {L010}. An unmarked tooth is scored as not carious, although its state is unknown. The caries releases carry no patient identifiers, so we split them by image {C033}.

**BRAR** [@xia2025brar] tests bone loss: one OPG each from patients aged 18 to 75 at one hospital in Shanghai, on one X-ray unit {C069}. Its label, a released column, is the loss at the worst tooth: the distance from the enamel–root junction to the bone crest, divided by the root length. Its article grades this ratio divided by age; two examiners agreed at $\kappa = 0.88$ on 50 images, and no measurement error is given {C069}. The release holds 988 of the 1,104 patients its article describes, and 143 are entered as exactly zero {L011}. Two more corpora test numbering: the test split of Tufts [@panetta2022tufts] (143 images), whose other images trained or validated our models, and UFBA-425 [@budagam2024oralbbnet] (425 images), on which no part of the pipeline trained.

## III. Methods

### A. The Pipeline

The pipeline turns an OPG into one record per tooth in six stages (Table 1), kept separate so that each can be scored, replaced or withheld {C030}. **Stage 1** finds the teeth with a YOLOv11l *tooth detector* [@jocher2024yolo11] trained on Tufts, DENTEX and a Kaggle set with FDI labels. **Stage 2** names them: a ResNet18 [@he2016resnet], trained on DENTEX and Tufts crops, scores every FDI code from the crop and four box-position features, and the Hungarian algorithm [@kuhn1955hungarian] gives each code to at most one tooth.

**Stage 3a** finds caries in one of two ways. The *crop classifier*, a ResNet18 trained on 4,750 DENTEX crops, sees one tooth at a time and flags it when caries is the likelier of its two classes {C060}. The *lesion detector*, now the default, is a YOLOv11l that sees the whole image and draws boxes; a box with confidence of at least 0.25 flags the tooth that contains most of it. It was trained on 4,800 CariesXrays images with lesion boxes and 650 DENTEX images with whole-tooth boxes, the latter repeated to fill half of each epoch {C060}. Both thresholds are defaults that we did not tune. **Stage 3b** grades a flagged tooth as caries or deep caries, the two DENTEX labels. **Stage 4**, built for bone loss, flags teeth that overlap an abnormality outlined by the Tufts expert, such as an apical lesion. **Stages 5 and 6** write the record and an overlay. The detectors read 1024-pixel images and trained for at most 150 (teeth) and 120 (lesions) epochs; the ResNet18s of Stages 2 and 3a trained for 15, all from a learning rate of $10^{-3}$ ($10^{-4}$ for the pretrained layers of Stage 2) {C072}. The system ran at 1.70 s per image on a laptop CPU [ASK AUTHOR: CPU model] {C031}.

**Table 1.** The stages and their evidence. Stage 2: teeth found and numbered; DENTEX marks only about six teeth per image. DENTEX and Tufts also train Stages 1 and 2. 3a: against the placed constant. A position prior predicts from the tooth code alone. Brackets: 95% intervals.

| Stage | Model | Evidence |
|---|---|---|
| 1 Detect | YOLOv11l | recall 89.3% Tufts test, 66.6% UFBA-425 (95.6% with its squashed images widened) |
| 2 Number | ResNet18 + box position | 63.5% [59.3, 67.5] Tufts, 44.5% [42.4, 46.6] UFBA-425 (77.2% widened), 92.8% [90.6, 94.9] DENTEX |
| 3a Detector | YOLOv11l | Ningxia (used to choose it) +9.28 points, 39% fewer flags |
| 3a Classifier | ResNet18 | Ningxia +0.89 points, 29% more flags; CariesXrays -22.42, 31% fewer |
| 3b Grade | ResNet18 | macro-F1 0.772 [0.711, 0.828] vs 0.483 for a position prior |
| 4a Abnormal | ResNet18 | sensitivity 27.5%, 16.5%, 11.0% (three runs) at specificity 95.9–98.6% |
| 4b Its grade | ResNet18 | macro-F1 0.294, 0.328, 0.382 vs 0.334 for a position prior; withheld |

### B. How the Models Were Chosen

No caries cohort is untouched. DENTEX is in-domain, because the tooth detector trained on other images from the same source {L001}. Nothing was trained or tuned on Ningxia, but its caries images had been scored in 14 full passes before the current tooth detector was chosen, with the results in view {L003}. That detector replaced one trained on Tufts alone, the *previous* tooth detector. Our written rule asked for better numbering on DENTEX, which it gave, for agreement on external caries images to fall by at most 2 points, and for box accuracy on Tufts within 4 points of a Tufts-only control. It failed the last (mAP@0.5 of 0.587 against 0.723), as an earlier candidate had failed another Tufts check, and we adopted it all the same {C017} {L002}.

The rule for the lesion detector, committed before the adopted version was trained, asked for a separable lead over both the constant and the crop classifier on two of the three cohorts, with at most 1.5 times the constant's flags {C016}. Under the previous tooth detector, the second of two versions met it on Ningxia and on CariesXrays, its own validation split, and tied with both on DENTEX {C061}.

### C. An Image-Blind Constant

The *constant* answers every radiograph with the same set of tooth codes. Let a set $S$ be scored on $N$ images that hold $P$ carious teeth in total, and let $n_c$ be the number of images in which tooth $c$ is carious. The micro-averaged F1 of $S$ is

$$
F_1(S) = \frac{2 \sum_{c \in S} n_c}{|S|\,N + P}.
$$

Adding a code $c$ raises this score if and only if its prevalence $p_c = n_c/N$ is above half the current F1, the set form of a known result on F1-optimal thresholds [@lipton2014optimal]. The best set is therefore found by adding codes from the most prevalent down until one fails this test {C002}.

On the fit set, 78 DENTEX training images with caries, the rule admits the eight first and second molars, with prevalences from 0.372 down to 0.205, and rejects tooth 15, at 0.128 against a threshold of 0.196 {C011}. Frozen, this set scores F1 0.392 on the fit images and 0.320 on the 164 scored images {C011}; a constant fitted on the scored images themselves reaches only 0.330 {C012}. That the same molars suit other cohorts is an assumption.

### D. Lesion Agreement and the Placed Constant

F1 needs the code of every carious tooth, which only DENTEX gives. On all three cohorts we therefore also use *lesion agreement*, the share of expert-marked lesions that fall in a flagged tooth. It is a lesion-level sensitivity, not agreement between readers. A lesion counts if its centre lies in a flagged tooth. DENTEX outlines whole teeth, so there marked and flagged teeth are paired one to one, by an intersection over union of at least 0.30 or else by the centre.

To score the constant in this way, its codes must be found in the image. The *placed constant* flags those of its eight molars that the pipeline detects and numbers. It uses the image to find teeth, never to look for decay. Its agreement is 0.494 to 0.709 at the Ningxia sites {C007}.

*Flag volume.* Lesion agreement has no penalty for false alarms and can only rise as more teeth are flagged, and the constant is the best list for F1, not for this measure. We therefore give flag counts {C059}, and also compare at equal volume: the system with more flags loses flags at random until the cohort totals match, in expectation {C065}. That is harsh on it, because a system would drop its weakest flags first. The lesion detector has the fewest flags, so its lead needs no such cut.

*Numbering.* A tooth that is not found is lost to all three methods. One that is found but miscoded, or left without a code, costs only the placed constant, because the two systems match by place. On the Tufts test split 80 of 939 first and second molars were found but got no code on its list, and 92 were not found {C013}. On DENTEX it costs the placed constant nothing overall: 60.0% of the carious teeth carry a listed code and it scores 0.630 by place, since a miscoded neighbour can also earn it a lesion {C066}. Ningxia and CariesXrays carry no tooth codes, so there the cost is unknown {L017}. A change of tooth detector moved the placed constant from 0.399 to 0.591 on Ningxia {C007}, and both systems by about as much, so we compare only under the same tooth detector.

### E. Statistics

Teeth in one radiograph share a patient, an exposure and an annotator, so we resample radiographs, not teeth. This cluster bootstrap [@field2007bootstrapping] gives 95% percentile intervals from 10,000 resamples unless stated {C003}. Differences are system minus comparator in percentage points. We call a difference *separable* when its interval excludes zero. Across sites we also pool by DerSimonian–Laird random effects [@dersimonian1986meta], with the Hartung–Knapp–Sidik–Jonkman interval [@inthout2014hartung] and a prediction interval, the range expected at a new site [@riley2011interpretation]. Nothing is corrected for multiple comparisons. Each caries system is one training run, whose variation the intervals leave out.

### F. Bone Loss From the Whole Radiograph

The protocol was committed to our own repository on 24 November 2026, before training; the test split was scored once, later that day {C050}. Patients were split at random, within strata of grade and loss, into 692 for training, 99 for validation and 197 for test. An ImageNet-pretrained ResNet18 reads the whole radiograph, letterboxed to 1024 $\times$ 512, and no table column. It was trained with L1 loss and Adam (learning rate $10^{-4}$) for at most 50 epochs, stopping early on validation error. Three registered priors are fitted on the training patients: the median, and linear median regressions on age and on age with sex. A fourth, secondary, adds tooth counts. The criterion is met if the model's mean absolute error (MAE) minus each registered prior's has a 95% upper bound below zero {C050}. Of three runs, seed 42 was fixed in advance as the one to report. The protocol had reserved this result for a longer paper; we moved it here after seeing it, so its presence here is not independent of its success {L014}.

## IV. Results

### A. RQ1: The Crop Classifier Against the Constant

**Table 2*.** Tooth-level caries prediction on the 164 DENTEX images (477 carious teeth), micro-averaged by tooth code. Last columns: F1 difference in points with paired 95% interval, from the constant, the placed constant, and a constant extended by prevalence until it names as many codes as the system. The last two were added later {L008}.

| System | P | R | F1 | vs constant | vs placed constant | vs constant, same volume |
|---|---|---|---|---|---|---|
| Lesion detector | 0.439 | 0.574 | 0.498 | +17.80 [+13.48, +22.02] | +13.94 [+9.63, +18.15] | +22.35 [+17.42, +27.18] |
| Crop classifier | 0.237 | 0.765 | 0.362 | +4.27 [+1.58, +7.05] | +0.41 [-2.24, +3.14] | +5.50 [+2.84, +8.22] |
| Placed constant | 0.259 | 0.581 | 0.358 | — | — | — |
| Constant | 0.218 | 0.600 | 0.320 | — | — | — |
| Qwen2.5-VL 32B | 0.250 | 0.243 | 0.246 | -7.32 [-11.23, -3.42] | — | +0.39 [-4.90, +5.63] |
| Qwen2.5-VL 7B | 0.248 | 0.107 | 0.149 | -17.04 [-21.22, -12.66] | — | +1.39 [-2.06, +4.85] |

**Development data.** Here the classifier seems to read the image: its F1 of 0.362 is 4.27 points above the constant (Table 2) {C020}. But the constant names its eight molars even where a tooth is missing. The placed constant, which knows the teeth present and nothing about decay, scores 0.358, and the classifier's lead of +0.41 points over it is not separable from zero {C044}. With the previous tooth detector the classifier was 1.95 points behind the constant [-5.31, +1.25] {C058}. Its lead does hold against a constant extended to its 1,537 codes {C020}. Two general vision-language models [@bai2025qwen25vl], told the FDI codes and asked for the carious teeth, scored below the constant {C019} and cannot be told apart from one that names as many teeth {C064}.

**Table 3*.** Lesion agreement, teeth flagged per image and lesions found per flag, for the crop classifier (Clf.), the placed constant (Const.) and the lesion detector (Les.); differences in points with paired 95% intervals. Ningxia: four sites pooled. DENTEX: 479 marks on the 148 images with caries, matched by its own rule {C003} {C065}.

| Cohort | Agreement: Clf. | Const. | Les. | Flags per image: Clf. | Const. | Les. | Lesions per flag: Clf. | Const. | Les. | Clf. minus const. | Les. minus const. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DENTEX | 0.802 | 0.630 | 0.595 | 9.72 | 6.68 | 4.07 | 0.27 | 0.31 | 0.47 | +17.12 [+12.15, +21.89] | -3.55 [-10.11, +2.64] |
| CariesXrays | 0.379 | 0.604 | 0.757 | 4.84 | 7.05 | 2.16 | 0.18 | 0.20 | 0.82 | -22.42 [-24.62, -20.18] | +15.38 [+12.96, +17.73] |
| Ningxia | 0.600 | 0.591 | 0.684 | 9.21 | 7.15 | 4.35 | 0.20 | 0.25 | 0.47 | +0.89 [-3.86, +5.57] | +9.28 [+4.72, +13.73] |
| Site test1 | 0.519 | 0.709 | 0.677 | 7.94 | 7.25 | 3.67 | 0.15 | 0.23 | 0.43 | -18.99 [-26.32, -11.84] | -3.16 [-10.56, +3.97] |
| Site test2 | 0.702 | 0.579 | 0.748 | 9.95 | 7.02 | 4.81 | 0.22 | 0.26 | 0.49 | +12.32 [+5.01, +19.20] | +16.91 [+9.17, +24.62] |
| Site test3 | 0.512 | 0.494 | 0.611 | 8.08 | 7.25 | 5.00 | 0.26 | 0.28 | 0.50 | +1.85 [-10.07, +11.56] | +11.73 [+1.07, +21.34] |
| Site test4 | 0.624 | 0.500 | 0.640 | 11.75 | 7.09 | 4.60 | 0.19 | 0.25 | 0.49 | +12.37 [-0.50, +24.35] | +13.98 [+2.34, +24.34] |

**Ningxia and CariesXrays.** Elsewhere the lead does not hold up (Table 3). On pooled Ningxia the classifier is 0.89 points ahead of the placed constant [-3.86, +5.57], not separable, with 29% more flags {C022} {C059}. It is 18.99 points behind at test1 but 12.32 ahead at test2 (Figure 1) {C007} {C073}. (We chose this comparison after reading the main results; under the previous tooth detector it was +0.79 [-3.27, +4.71] {C075}.) On CariesXrays the classifier is 22.42 points behind {C023}, with 31% fewer flags. At equal volume it is still behind, by 3.51 points [1.61, 5.38], although the cut falls on the constant {C059} {C065}. On Ningxia the cut falls on the classifier and leaves it 12.53 points behind [8.49, 16.53], and behind at every site, separably at three. That may overstate its deficit: on DENTEX the same cut puts it 8.01 points behind [3.61, 12.33], yet there it led the extended constant on F1 (Table 2) {C065}.

**Position.** The classifier leans on tooth position. On its 863 held-out DENTEX crops, from 34 radiographs, the mean score of teeth with no marked caries rises from 0.075 on incisors to 0.478 on molars, as the share of carious teeth rises from 3.0% to 33.6% {C014}. It is not blind: among teeth of one type (incisor, canine, premolar or molar, averaged by size) its AUC is 0.745 [0.660, 0.842], against 0.855 over all teeth (5,000 resamples here and in the next paragraph) {C014}.

**Repairs.** Five attempts on the same crops gave no separable gain on the measure they were judged by. Thresholds per tooth type moved F1 by only +0.006. Nearly tripling the carious training crops moved average precision by -0.15 points [-8.86, +8.21]. Against a control trained the same day, contrast equalisation came closest, at +4.88 points [-0.31, +9.93], ahead of wider crops and position-balanced sampling {C024}.

### B. RQ2: The Lesion Detector Against the Constant

![Figure 1 0.62](figures/R14_ningxia_sites.pdf)

**Figure 1.** Ningxia by site, paired 95% intervals; right of zero, the system finds more lesions than the placed constant. Diamonds, thick lines: random-effects mean and interval; dotted: prediction interval for a new site (the classifier's, -78 to +81, is cut) {C073} {C028}.

The lesion detector led the placed constant by 9.28 points [+4.72, +13.73] on pooled Ningxia {C004}, with 39% fewer flags {C026}; each flag found about twice as many lesions (0.47 against 0.25) {C065}. It also led on CariesXrays, its validation split. On DENTEX it leads both forms of the constant on F1 (Table 2) {C021}, but is not separable from the placed one on lesion agreement. There, 47.2% of the first and second molars it flags are carious, against 30.9% for the classifier and 25.9% for the placed constant {C027}. By lesion agreement it trails the classifier there by 20.67 points [15.06, 26.39], with less than half its flags {C062}.

What helped is open. Under the previous tooth detector, a version trained on CariesXrays alone, with lesion boxes only, found fewer lesions on Ningxia than the placed constant, 0.240 against 0.399 (-15.89 points [-19.63, -12.12]), but with 1.28 flags per image against 5.79; with the harsh cut falling on the constant, it leads by 15.18 points [12.58, 17.84] {C067}. On DENTEX it found almost nothing, 0.086, with no separable lead at equal volume (+2.42 [-0.07, +4.97]) {C008}. With DENTEX images added, the adopted version raised 3.85 flags per image on Ningxia and reached 0.500 {C008}. Training data thus set how much the detector flags. It also differs from the classifier in network, size, view and threshold, so we cannot say where its lead comes from {C008}.

Three things limit the lead. *Selection:* Ningxia helped to choose the detector. *Numbering:* miscoded molars cost only the placed constant, so part of the lead may be an artefact of unknown size. At the Tufts rate, with average lesions per molar, the constant would gain about 6 points and the lead would be about 3, before any lesion earned through a miscoded neighbour {L017} {C076}. Missed teeth do not explain it: when the tooth detector changed, all three methods gained 18 to 19 points on Ningxia and the lead went from +10.07 [+6.10, +14.00] to +9.28 {C068}. *Sites:* the lead is separable at three of the four, not at test1. With the sites treated as a sample, the mean lead is +9.61 points [-0.54, +19.76], or [-5.02, +24.24] by the Hartung–Knapp–Sidik–Jonkman method, and the prediction interval is [-36.08, +55.29] {C028}.

### C. RQ3: Bone Loss

**Table 4.** Worst-tooth bone loss, as a fraction of root length, on 197 held-out patients: three runs (seed 42 reported) and four priors without the image (+ counts is secondary). $\rho$: Spearman correlation with the label.

| Arm | MAE [95% CI] | $\rho$ | Seed 42 minus arm |
|---|---|---|---|
| Seed 42 | 0.104 [0.093, 0.116] | 0.79 | — |
| Seed 43 | 0.097 [0.087, 0.108] | 0.82 | — |
| Seed 44 | 0.097 [0.086, 0.109] | 0.81 | — |
| Median | 0.171 [0.149, 0.195] | — | -0.067 [-0.088, -0.047] |
| Age | 0.137 [0.119, 0.155] | 0.65 | -0.032 [-0.048, -0.017] |
| Age, sex | 0.136 [0.119, 0.154] | 0.66 | -0.032 [-0.047, -0.017] |
| + counts | 0.140 [0.121, 0.159] | 0.67 | -0.035 [-0.051, -0.020] |

**Registered result.** On 197 held-out patients from one hospital and one device (BRAR), a ResNet18 reading only the panoramic radiograph estimated radiographic bone loss at the most affected tooth (as a fraction of root length) with MAE 0.104 [0.093, 0.116], against 0.136 [0.119, 0.154] for a median regression on age and sex (difference -0.032 [-0.047, -0.017]) {C045}. The registered criterion is met for all three priors, and the reported run is the weakest of three (Table 4) {C046}. The label is radiographic and patient-level; it is not a diagnosis, stage or grade of periodontitis. Given age, the estimate's Spearman correlation with the label is 0.60, against 0.06 for the prior on age and sex {C047}. What the model reads is not shown {L013}.

**Exploratory.** Analyses chosen after the test place most of the gain in advanced loss {C048}. For finding the 77 patients with loss above 33% of root length, the estimate's AUC was 0.898, against 0.813 for age and sex (difference +0.084 [+0.031, +0.142]); at 15% there was no gain (0.833 against 0.835) {C048}. Between the two its error was higher, though not separably, at 0.084 against 0.067 (+0.016 [-0.001, +0.034]) {C048}. These cut-offs are those used for staging [@chang2020deep] but assign no stage here. The estimate put 134 of 197 patients in the right band, against 122 for age and sex (exact McNemar p = 0.16), and none a zero: the 27 labelled zero averaged 0.150 {C048}. The gain sits almost entirely in one image format (1316 pixels high; 159 of 197 patients; MAE 0.107 against 0.146), so it does not come from telling formats apart but is shown for one only {L012}.

### D. Numbering and the Other Stages

The pipeline found and numbered 63.5% of teeth on Tufts and 44.5% on UFBA-425, or 77.2% once its squashed images are widened, against 92.8% of the marked teeth on DENTEX (Table 1) {C010} {C029}. Of 63 wrong DENTEX codes, 51 (81.0%) name a neighbouring tooth in the right quadrant {C029}. Leaving out the least-confident quarter raises numbering accuracy from 0.932 to 0.980 {C035}.

Stage 4 supports no claim about bone, because its label is overlap with a marked abnormality {L004}. An early version reported a macro-F1 of 0.923, but its validation radiographs had also supplied training crops; on 125 unseen ones it found 6 of 175 labelled teeth (3.4%). Retrained with whole radiographs kept apart, it stays weak (Table 1), with 25–29% of flags right {C038}. On the 48 test radiographs with an abnormality its average precision was 0.35, against 0.25 for a position prior; the head that grades the abnormality did not reliably beat such a prior {C063} {L005}.

Stage 3b was retrained under a registered rule: a macro-F1 separably above three priors without the image on 395 annotated carious teeth from 98 held-out DENTEX radiographs. It met the rule and replaced an earlier model (Table 1); two further runs gave 0.745 and 0.817 {C049}. It is untested on the teeth the pipeline flags, some of which carry no caries {L016}.

## V. Discussion

**RQ1: not reliably.** The crop classifier led on its development data, could not be told apart from the placed constant on pooled Ningxia, with sites on both sides, and fell behind on CariesXrays {C022} {C023}. Two readings fit. It may score by position, as its scores on unmarked teeth suggest, or read images but not transfer, as its ranking of teeth of one type suggests {C014}; the external runs were saved as counts, so we cannot separate the two there {L019}. Either way, its development score did not foretell its external results {C007}. That is one case, not a rule: the lesion detector's larger F1 lead on DENTEX did carry over {C021} {C004}.

**RQ2: this detector did, on a cohort that helped to choose it.** It led the placed constant on Ningxia and on its own validation split {C004} {C026}. We cannot say whether locating lesions is what helped, since data and network changed too {C008}, and miscoded molars leave the size of the lead uncertain {L017}.

**RQ3: yes, within one hospital.** The estimate had less error than every prior without the image {C045}. This is in-domain evidence: its counterpart is Table 2, where the crop classifier also led the constant, and not Table 3. The gain lies almost wholly in one image format {L012}, and another hospital is untested {L011}.

**What to report.** We propose publishing a tooth-level score beside the constant, fitted away from the test set, and beside the same constant placed on the teeth found, with flag counts for all, numbering accuracy, and results per site {C032} {C059}. On DENTEX these two already reach an F1 of 0.320 and 0.358, against the classifier's 0.362 {C044}. The first needs only tooth-coded training labels, the second also numbered teeth; for a whole-image measure, priors on age and sex take their place. They say little where a finding has no preferred place; our case rests on two systems and three cohorts.

**In use.** The system is a research prototype. Its output is meant for a dentist who confirms each flag, but no reader study was done and no benefit to patients has been shown {C039}. By tooth code, the default pipeline left 203 of 477 annotated carious teeth (42.6%) unflagged on DENTEX, and 350 of its 624 flags (56.1%) named teeth without a caries mark {C043}. On Ningxia 320 of 1,013 lesions (31.6%) fell outside flagged teeth {C004}. Trusting an empty chart would leave decay untreated; trusting a false flag could mean a needless filling.

## VI. Limitations

**Caries.** The detector's lead is the weakest point: Ningxia entered its selection, the intervals for the average site and for a new one include zero {L003}, and miscoded molars may inflate it {L017}. DENTEX figures are in-domain and likely optimistic {L001}, and the current tooth detector failed its registered check {L002}. Every caries label was read from a panoramic image, so part of the molar pattern may be a labelling habit, which would flatter the constant {L006}. Chosen after the main results were read: the derivation (checked on one corpus), the classifier's lesion agreement against the constant's under the current tooth detector, the random-effects pooling, two columns of Table 2, and the equal-volume, duplicate and per-tooth checks {L007} {L008}.

**Bone loss.** The result rests on one hospital, one device and one test {L011}; one image format holds 64 of the 77 advanced cases, and another carries a printed footer that a model could read {L012}.

**Additional caveats.** Only we vouch for the dates of our registrations. A rerun on a second machine, which also supplied the detected-molar lists of Table 2, flagged different teeth on 12 of 164 images (F1 0.490 against 0.498) {L010}.

## VII. Conclusion

A tooth-level caries score mixes what a system sees with where caries usually is, and the second part can be estimated without looking for decay. Outside its development data, a standard crop classifier was not shown to add to it {C022} {C023}. A lesion detector did, with fewer flags, on a cohort that had helped to choose it; a lead at a new site is not shown {C004} {C028}. Within one hospital, a whole-radiograph estimate of bone loss had less error than age and sex {C045}, in exploratory analyses mainly for advanced cases in one image format {C048}. We propose reporting tooth-level scores beside both forms of the constant.

## Data, Code and Ethics

All datasets are available for research: DENTEX (CC BY-NC-SA 4.0), BRAR and UFBA-425 (CC BY 4.0), Tufts (its own terms; pixels may not be redistributed) and Ningxia (non-commercial use requested). CariesXrays and the Kaggle set state no licence that we found {L009}. Code and registrations are in the authors' repository [ASK AUTHOR: address, release]: lesion detector, commit ef3f453 (4 September 2026); caries grade, cf3090a, and bone loss, c816524 (both 24 November 2026).

We collected no new patient data. The DENTEX, Ningxia and BRAR articles report ethics approval {C069}. [ASK AUTHOR: exemption statement needed?]

## References
