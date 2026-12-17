@@PART title
# From Survey Gaps to Image-Blind Baselines: A Review of Deep Learning for Panoramic Dental Radiographs and a Six-Stage Tooth-Level System Tested at External Sites

@@PART abstract
## Abstract

Deep learning on the panoramic dental radiograph, or orthopantomogram (OPG), reports near-perfect tooth numbering and caries accuracies of 86–96%, yet rarely at a second clinic and, in the records we audited, never beside a baseline that ignores the image. We combine a review of this literature with a working system that tests its gaps. The review covers 70 studies from 2021 to 2026, defines six components a complete tooth-level system needs, and finds five field gaps: single-disease models, rare severity staging, little explainability, fragmented private data and no clinical integration. A counted audit of 49 task-relevant papers adds evaluation gaps: 2 validate externally, and none of the 49 extracted records shows an image-blind comparator. We then built a six-stage assistant on public data only — detection, numbering, caries localisation, caries severity, an abnormality flag and a per-tooth report — and scored it beside an image-blind constant whose optimum we derive in closed form, here the eight first and second molars. With a crop classifier the pipeline did not beat that constant; a whole-image lesion detector led it at four external sites by 9.28 points of lesion agreement with fewer flags, though not demonstrably at an unseen site. The severity head beat a position prior (macro-F1 0.772 against 0.483), and a separate whole-radiograph estimate of bone loss beat age-and-sex priors at one hospital (mean absolute error 0.104 against 0.136). The evaluation gaps close for caries; the field gaps narrow but stay open.

**Index Terms**: dental caries, deep learning, external validation, image-blind baselines, panoramic radiography, periodontal bone loss, review, shortcut learning, tooth numbering

@@PART intro_review_paragraph
**What a review adds.** Reviews of this field count architectures and accuracies; few ask what the accuracies are evidence of. Systematic reviews report heterogeneity of 88–96% ($I^2$) across caries and periodontal studies [@luke2025accuracy,iacob2025automated], and the most integrated new systems are vision-language models trained on private corpora — more than 101,000 patients in one case and 110,447 images in another [@zhu2026dentfound,meng2026dentvlm] — whose results a third party cannot re-run. We therefore read the literature as a set of claims to be tested. Sections II–V review 70 studies, define what a complete tooth-level system must do and name the gaps; Sections VI–IX test those gaps on a system we built, beside an image-blind constant and at external sites; and Section X reports, gap by gap, what closed and what did not. This article merges and extends two manuscripts of our own, a survey and a research paper [ASK AUTHOR: confirm that neither is published or under review; if the six-page conference version (CONECCT 2027) is submitted or accepted, cite it here, state what this article adds, and say so in the cover letter].

@@PART contributions
1. A review of 70 studies (2021–2026) on panoramic caries, periodontal, multi-task, explainability, dataset and numbering work, organised by a six-component definition of a complete system and a taxonomy of system archetypes, with a counted audit of external validation and image-blind comparators (Sections II–V).
2. An application of F1-optimal thresholding [@lipton2014optimal] to tooth-level caries scoring: the best image-blind tooth list and its selection rule, set against our data post hoc, and a flag-all floor that any published tooth-level F1 can be read against (Section VI, Table 8) {C002}.
3. A constant-baseline protocol: two metric families, three cohorts, four external sites, paired cluster-bootstrap intervals (Sections VIII–IX) {C003}.
4. A reformulation of the caries stage as lesion detection, adopted under a rule committed before its adopted arm was trained, which led the constant on the pooled external sites while flagging fewer teeth; the change of task is confounded with a new training mixture (Section IX-D) {C004}.
5. An evidence audit of the whole system, including its negative results — the crop classifier tracked the prior, and the abnormality flag supports no periodontal claim — with a pre-registered single-pass test of a patient-level bone-loss estimate against image-blind priors, and a gap-by-gap account of what the system closes (Sections VII, IX-F, IX-G, X, XII) {C005}.

@@PART review
## II. Review Method

**Search.** We searched IEEE Xplore, PubMed/MEDLINE, Scopus, Google Scholar and SpringerLink for papers from 2020 onward, in three rounds: January to December 2024, an update to March 2025, and a final update in August 2026 that added arXiv, Nature Portfolio, MDPI and NeurIPS/MICCAI venues to capture vision-language and benchmark systems. Queries formed five clusters: caries on panoramic radiographs; periodontal disease and alveolar bone loss, including the cemento-enamel junction (CEJ) and bone crest; multi-disease and end-to-end systems; explainable AI; and datasets and clinical validation.

**Selection.** A paper was included if it applied machine or deep learning to dental radiographs; used panoramic, bitewing or periapical images as primary input; targeted detection, segmentation, classification or staging of caries, periodontal disease or related pathology; and reported quantitative results. Papers on CBCT or other 3D imaging alone, on non-dental imaging, or without reproducible quantitative results were excluded; clinical reviews without a model were kept only for clinical definitions. Seventy papers were included: 19 from 2026, 31 from 2025, 17 from 2024, 2 from 2023 and 1 from 2021. Systems outside the criteria that bear on the argument, such as DentVLM, which spans seven oral imaging modalities, are cited for context and not counted [@meng2026dentvlm].

**Categories.** Each paper is assigned to one of six functional categories, which organise Section IV: caries detection and severity (C1, 21 papers), periodontal disease and bone loss (C2, 18), multi-task and end-to-end diagnosis (C3, 14), explainable AI (C4), datasets, benchmarks and clinical validation (C5), and tooth segmentation and numbering (C6, 7).

**Counting.** For counts we use the project's review sheet, an extraction of 117 screened papers into model, dataset, metric, best-result and validation fields, of which 49 are task-relevant after de-duplication (tooth detection and numbering, caries, and periodontal bone loss). External validation was counted from the validation field. For image-blind comparators, a script searched each task-relevant paper's extracted metric, result, validation and model fields for any baseline, prior, chance or constant comparator, and every hit was read. Both counts are over our extraction, not over the papers' full texts [ASK AUTHOR: state who coded the sheet and how the 117-paper sheet relates to the 70-study corpus]. The review was not registered, and we drew no PRISMA flow diagram and made no formal risk-of-bias assessment (Section XII).

## III. Taxonomy and Task Hierarchy

### A. What a complete tooth-level system must do

A panoramic reading is a set of linked decisions, not one prediction. We define a complete system by six components and count how often the corpus reaches each.

- **Detection**: finding caries, bone loss, periapical lesions or impacted teeth. YOLO-family detectors dominate [@ayhan2025detection,nassiri2025yolo,chen2024cariesxrays,bizjak2024advancing,pornprasertsuk2025clinical].
- **Localisation**: attaching each finding to a tooth by box or mask and FDI code. Pipelines do so [@jundaeng2025advanced,bizjak2024advancing,pornprasertsuk2025clinical]; classifiers of crops or whole images do not [@kaushik2025densenet201,mathur2025comparative,ozdemir2026enhanced].
- **Severity staging**: grading progression — enamel, dentine or pulp for caries; Stages I–IV of the 2018 AAP/EFP classification for periodontitis [@chmielewski20252018]. Three C1 papers grade caries [@asadi2024detection,bizjak2024advancing,wang2026transformer] and two C2 systems stage periodontal severity [@le2026automated,li2025novel]; neither is confirmed to map onto the AAP/EFP stages.
- **Quantification**: measuring the CEJ-to-crest distance or percentage bone loss. Four studies do so [@jundaeng2025advanced,wimalasiri2025ai,tian2025development,le2026automated], one of them with a rule-based model rather than deep learning.
- **Explainability**: visual evidence a clinician can check. 9 of 70 papers (12.9%) provide any, up from 3 of 47 (6.4%) before the August 2026 update.
- **Clinical integration**: reports, workflow and regulatory fit. In the base corpus only a cost-effectiveness model [@schwendicke2021cost] and a 65-dentist usability survey [@lee2025evaluation] measured it.

No study in the corpus covers all six reproducibly on panoramic images. The closest, DentFound, covers detection, localisation, explainability and clinical integration from a private corpus of over 101,000 patients, without quantitative staging or bone-loss measurement and without public weights or training data [@zhu2026dentfound].

### B. System archetypes

The corpus falls into four archetypes and a fifth that appeared in 2026 (Figure 11, Table 12). **Single-task** systems, most of C1 and C2, optimise one objective — AP50 84.1% for caries boxes on CariesXrays [@chen2024cariesxrays], recall 0.96 for caries segmentation [@pornprasertsuk2025clinical] — and produce no grade, periodontal assessment or explanation. **Multi-task** systems share a network across tasks and expose an asymmetry: structure is near ceiling and pathology is not, and one fell from F1 0.60 internally to 0.47 at an external site [@muresanu2024automating]. **Pipelines** chain stages as a dentist does — teeth, then landmarks, then findings [@jundaeng2025advanced,pornprasertsuk2025clinical] — and inherit every early error, the dependence that Section VI-A writes as a product. **End-to-end** transformers map the image to labels without tooth localisation [@bhoopalan2026self] or at 40 s per image [@vannistelrooij2024combining]. **Vision-language** systems write tooth-level narrative reports from private multi-hospital corpora [@zhu2026dentfound,meng2026dentvlm].

![Figure 11*0.82](figures/S01_taxonomy.jpg)

**Figure 11.** System-level taxonomy of dental AI for panoramic radiographs, from our survey: four archetypes and their coverage of detection, localisation, severity, quantification and explainability (H: well addressed in the literature; L: partly addressed; –: not addressed), converging on a complete system as the target. The vision-language archetype of 2026 and this article's system are rows of Table 12.

**Table 12*.** System archetypes against the six components, adapted from our survey. Yes: addressed; partial: partly addressed; no: not addressed; not coded: not assessed in the review; Open: weights and training data public. Last row: this article's system, detailed in Section X.

| Archetype | Representative studies | Detect | Localise | Severity | Quant. | XAI | Multi-disease | Open |
|---|---|---|---|---|---|---|---|---|
| Single-task | [@ayhan2025detection,alharbi2023detection,khuwaja2024ai,chen2024cariesxrays,perez2024ai,zancan2025ai,ozdemir2026enhanced] | yes | partial | no | no | no | no | not coded |
| Multi-task | [@nassiri2025yolo,chen2023deep,gamal2025automated,vannistelrooij2024combining,muresanu2024automating,bhoopalan2026self] | yes | yes | no | no | partial | partial | not coded |
| Pipeline | [@jundaeng2025advanced,chen2024cariesxrays,bizjak2024advancing,pornprasertsuk2025clinical] | yes | yes | no | partial | no | no | not coded |
| End-to-end | [@vannistelrooij2024combining,bhoopalan2026self] | yes | partial | no | no | no | partial | not coded |
| Vision-language | [@zhu2026dentfound] | yes | yes | no | no | partial | yes | no |
| Complete (target) | none openly reproducible | yes | yes | yes | yes | yes | yes | yes |
| This work | Sections VII–IX | yes | yes | partial | partial | no | partial | data yes, weights no |

### C. Task hierarchy

Clinicians read an OPG in the sequence Figure 12 makes explicit, from image quality through tooth detection, FDI numbering, disease detection, severity and measurement to explanation and a report, and performance falls along it. The structural stages are near ceiling — pooled tooth-segmentation sensitivity 0.92 and specificity 0.94 [@bonfanti2025deep], enumeration mAP50 0.978 on DENTEX [@nassiri2025yolo] — while pathology detection on the same images peaks at mAP50 0.61 [@nassiri2025yolo], severity staging appears in three of 21 caries papers, and structured reports appeared only in 2026 [@zhu2026dentfound,balel2026hybrid]. Two consequences shape the rest of this article. Errors propagate: a lesion attached to the wrong tooth is a wrong report however well it was seen, which Section VI-A states as a product of probabilities. And a score reported at the end of the chain says nothing about the stages before it, or about how much of it an answer that ignores the image would earn (Section VI-B).

![Figure 12*0.95](figures/S02_task_hierarchy.jpg)

**Figure 12.** Task hierarchy of panoramic analysis, from image quality to a structured clinical report, after our survey. The early stages are near ceiling in the literature; severity, measurement and explanation are rarely reached.

## IV. State of the Art

### A. Caries detection and severity (C1)

Caries is the most studied task, with 21 papers. Detectors dominate panoramic work: a two-stage YOLOv7 with attention found caries beneath fixed prostheses at mAP 0.846 [@ayhan2025detection]; a two-step YOLOv8 on DENTEX held lesion sensitivity at 0.70 internally and 0.67 at an external clinic, one of the few cross-site tests in the corpus [@bizjak2024advancing]; YOLOv5s with an attention U-Net reached recall 0.96 against bitewing-confirmed truth [@pornprasertsuk2025clinical]; and CariesXrays, 6,000 panoramic images with 13,783 boxes, set AP50 84.1% for its contrastive detector [@chen2024cariesxrays]. Segmentation reaches Dice 0.60 for U-Net3+ on 1,500 images [@alharbi2023detection] and 0.743 for a two-stage network [@lim2024dual], with higher figures on small sets without external tests [@vickram2025extraction]; a controlled benchmark of twelve CNN, transformer and state-space models found a plain CNN best (Dice 0.7345) [@ghimire2025cnns], a ceiling against which a reported Dice of 0.9482 could not be verified [@kim2026automated]. Tooth-crop classifiers report accuracies of 93.17% and 0.94 [@ozdemir2026enhanced,zancan2025ai], and class imbalance can hide failure: one reported 91% accuracy with a cavity F1 of 0.27 [@kaushik2025densenet201].

Severity is rare. Faster R-CNN on 1,000 panoramic images reached 94% accuracy but recalled mild caries (0.64) less often than severe (0.69), the inverse of clinical need [@asadi2024detection]; a hierarchical transformer graded D1–D4 on a private three-hospital corpus of 3,856 images with a patient-level test split, reaching mAP 87.3% and D1 sensitivity 81.3% [@wang2026transformer]. Reviews agree on the pattern — accuracies from 73% to 98%, heterogeneity ($I^2$) of 88–96%, single-task formulations and no severity grade [@albano2024artificial,luke2025accuracy,zanini2024systematic]. On bitewings a detector matched individual experts on a six-dentist consensus set [@perez2024ai], and a lifetime cost model found AI-assisted caries detection cost-dominant [@schwendicke2021cost].

### B. Periodontal disease and bone loss (C2)

Periodontal assessment is a measurement: bone level is read against the CEJ and the root, and the 2018 AAP/EFP classification stages periodontitis from bone loss, probing depth, tooth loss and risk factors [@chmielewski20252018,tonetti2018staging]. Eighteen papers address it. Binary classifiers dominate — VGG-16 on 1,874 panoramic images reached 89.27% accuracy with no stage [@mathur2025comparative], and a five-block CNN with Grad-CAM reached 98.39% on a sample that began as 50 positive and 50 negative cases [@bilal2024pdcnet]. Measurement is harder: a dual YOLOv8 detected the CEJ and bone level at mAP50 0.995 on 2,000 single-centre images [@jundaeng2025advanced], keypoints on periapical images reached ICC 0.80 for severity [@wimalasiri2025ai], and a hybrid staging model reached F1 0.29 for light-to-moderate loss and 0 for severe loss [@cerda2024determining]. A CNN trained against the measured percentage of loss reached accuracy 0.81 [@krois2019deep], and a hybrid method located the bone level and CEJ to stage periodontitis radiographically [@chang2020deep]. Meta-analyses report pooled sensitivity 87% and specificity 76% [@khubrani2025detection] and heterogeneity too high to pool [@iacob2025automated].

The 2026 update brought the strongest periodontal evidence: a six-keypoint YOLOv11 pipeline that stages periodontitis with per-tooth-type agreement for bone loss on 607 panoramic images [@le2026automated], and HC-Net+, built from OPGs linked to clinical diagnoses, with AUROC 94.2% against 85.6% for specialists on a multicentre cohort and 0.967 on a second external cohort, though it missed 20.6% of Stage II cases [@li2025novel]. A meta-analysis of 23 further studies separates binary detection from staging and finds staging harder [@lee2025radiographic], and a public dataset, BRAR, offers 1,104 patients with inter-rater agreement $\kappa$ 0.88 [@xia2025brar]. No system is confirmed to output AAP/EFP stages on panoramic images.

### C. Multi-task, end-to-end and vision-language systems (C3)

Fourteen papers combine tasks. On periapical images, YOLOv7 with EfficientNet-B0 classified caries and periodontitis per tooth with AUC above 98% and Grad-CAM [@chen2023deep]. On DENTEX, YOLOv9 reached mAP50 0.978 for enumeration and 0.61 for pathology [@nassiri2025yolo], and a YOLO26 study 0.976 and 0.591 [@asif2026yolo26]; Mask DINO with Swin-B reached FROC 0.988 at 40 s per image [@vannistelrooij2024combining]; and a detect-then-classify pipeline assigned 14 pathology categories to individual teeth and was tested across datasets on Tufts [@eftimie2025tooth]. The external drop is the recurring result: F1 0.60 to 0.47 for YOLOv8 [@muresanu2024automating], and mAP@0.5 0.857 to 0.806 for a YOLOv11 detector of 13 conditions, weakest on subtle pathology such as caries [@mutlu2026comparison].

In 2026 the field moved to language. DentFound injects tooth-instance masks into a vision-language model and writes tooth-level reports across 98 disease categories; trained on more than 101,000 patients at four centres, its reports were rated superior or comparable to human ones by 12 dentists and radiologists on 595 radiographs, but it reports no quantitative staging and releases neither weights nor training data [@zhu2026dentfound]. DentVLM, trained on 110,447 images and 2.46 million question-answer pairs, outperformed 13 junior dentists on 21 of 36 tasks [@meng2026dentvlm]. Benchmarks ask whether general models can substitute for task-specific pipelines, and answer no: on MMOral, GPT-4o, the best proprietary model of 64 tested zero-shot, reached 43.3% [@hao2025mmoral], PanDent found fluent but clinically inconsistent reports [@li2026pandent], and DentiAsk found failures on the spatial and counting questions that panoramic diagnosis depends on [@jha2026dentiask]; commercial cloud language models hallucinated findings in every generated report in one study [@balel2026hybrid]. Our own zero-shot comparators agree (Section IX-B).

### D. Explainability (C4)

Nine of 70 papers (12.9%) give any explanation, up from 3 of 47 (6.4%) before the 2026 update: Grad-CAM for caries and periodontitis [@chen2023deep,bilal2024pdcnet], attention maps [@chen2024cariesxrays,wang2026transformer], and post-hoc maps in systems of 2025–2026 [@zhu2026dentfound,alnasser2026advanced,li2025novel]. Two papers test explanations rather than only showing them: Grad-CAM reached 84% concordance with radiologist annotations in a 50-image check [@george2026explainable], and XGrad-CAM was the strongest of five CAM methods for caries [@ren2026dualbranch]. A synthesis of 11 studies found accuracy and trustworthiness correlated anywhere from 0.367 to 0.987 depending on design [@mehta2026explainability]. No method outside the CAM family has been applied to panoramic diagnosis in the corpus.

### E. Datasets, benchmarks and validation (C5)

Public panoramic resources include DENTEX, with hierarchical quadrant, enumeration and diagnosis labels [@hamamci2023dentex]; the Tufts Dental Database of 1,000 OPGs with expert tooth and abnormality annotations [@panetta2022tufts]; the CariesXrays lesion benchmark [@chen2024cariesxrays]; the multi-centre dataset of Li et al., collected at three hospitals in Ningxia and Shenzhen [@li2024multicenter]; UFBA-425 [@budagam2024oralbbnet]; MMOral, the largest at 20,563 radiographs but built for instruction and question answering [@hao2025mmoral]; and BRAR [@xia2025brar]. Roughly 60% of the base corpus nevertheless used private single-centre data, and the largest 2026 systems are private [@zhu2026dentfound,wang2026transformer,balel2026hybrid]. External testing is where reported numbers fall. Of 516 medical-imaging AI studies from 2018, only 31 (6%) validated externally [@kim2019design]; in dentistry an apical-lesion model fell from F1 54.1% to 32.7% at a second centre [@krois2021generalizability], and caries AUCs of 0.76–0.98 under internal validation fell to 0.53–0.57 under domain shift [@wang2026artificial]. A review of 15 studies against translational-readiness criteria found clinical workflow and outcome evaluation to be the exception [@ardila2026algorithmic].

### F. Tooth segmentation and numbering (C6)

Numbering is the most mature step. A meta-analysis of 20 studies pooled sensitivity 0.92 and specificity 0.94 [@bonfanti2025deep]; a multi-stage system reached AP50 97.3% on Tufts [@zhang2025reliable]; a ten-backbone U-Net benchmark on Tufts reports Dice up to 0.9259 [@yalim2026comparative]; and a YOLOv11 detector for mixed dentition lost under one point of mAP@50–95 at an unseen centre (0.904 to 0.896), the strongest cross-centre result in the corpus [@hao2026robust]. As Section I notes, these figures usually score teeth that were correctly detected.

### G. Shortcuts, baselines, calibration and abstention

Outside dentistry, shortcut learning — a learner's use of any cue that predicts the label [@geirhos2020shortcut] — is tested with baselines that withhold the input the task is about. Visual-question-answering models answered from language priors [@goyal2017making] and lost accuracy when those priors differed between training and test [@agrawal2018dont]; a model that never sees the premise beats the majority class in natural-language inference [@poliak2018hypothesis]; COVID-19 detectors relied on confounders and failed at new hospitals [@degrave2021ai]; aggregate metrics can hide failures on clinically important subsets [@oakdenrayner2020hidden]; and biases enter medical-imaging evaluation at every step [@varoquaux2022machine]. Temperature scaling [@guo2017calibration] and isotonic regression [@zadrozny2002isotonic] are our calibration comparators, abstention follows selective classification [@geifman2017selective], and Qwen2.5-VL [@bai2025qwen25vl] serves as a general vision-language comparator that needs no task training. Translating such systems into care requires clinical evaluation beyond retrospective accuracy [@kelly2019key,schwendicke2020artificial].

## V. Evidence Audit and Gaps

### A. What the reported numbers rest on

Table 11 compresses the survey's comparison of 25 representative studies that report one clear headline metric. Of the 25, 14 are single-task, 6 multi-task, 2 multi-stage and 3 reviews; 19 validate only internally and 3 on an external cohort [@perez2024ai,bizjak2024advancing,muresanu2024automating]; 2 apply a Grad-CAM output and 1 shows unvalidated attention maps; and 17 are panoramic. The metrics are fragmented — 7 studies report an mAP-family metric, 8 accuracy or AUC, 3 Dice and 7 a metric used nowhere else in the table — so the table is a landscape, not a ranking. Only one of the 25 grades caries severity [@asadi2024detection], and none reports a bone-loss quantity on panoramic images.

**Table 11*.** Representative studies, compressed from our survey's comparison. Metrics are as each study reports them and are not comparable across rows: tasks, data and protocols differ. Validation: internal (same centre), external cohort, or review.

| Ref | Task | Data | Modality | Best metric | Validation | Main limitation |
|---|---|---|---|---|---|---|
| [@ayhan2025detection] | Caries detection | 1,004 private | OPG | mAP 0.846 | internal | no external test |
| [@jundaeng2025advanced] | Bone loss and periodontal | 2,000 private | OPG | mAP50 0.995 | internal | single centre |
| [@chen2023deep] | Multi-disease detection | 11k | periapical | AUC about 98% | internal | not panoramic |
| [@alharbi2023detection] | Caries segmentation | 1,500 | OPG | Dice 0.60 | internal | small dataset |
| [@asci2024deep] | Caries segmentation | 6,075 paediatric | OPG | F1 0.867 | internal | no severity |
| [@gamal2025automated] | Multi-disease classification | 1,075 | OPG | accuracy 92.9% | internal | no explanation |
| [@chen2024cariesxrays] | Caries detection | 6,000 | OPG | AP50 84.1% | internal | single disease |
| [@perez2024ai] | Caries detection | 13k | bitewing | mAP 0.647 | external | not panoramic |
| [@nassiri2025yolo] | Multi-task analysis | about 1,000 | OPG | mAP 0.978 | internal | limited pathology |
| [@vannistelrooij2024combining] | Tooth and diagnosis | 1,661 + 682 | OPG | FROC 0.988 | internal | 40 s per image |
| [@zancan2025ai] | Tooth and caries | 935 / 7,304 teeth | OPG | accuracy 0.94 | internal | no localisation |
| [@lim2024dual] | Caries segmentation | 597 | OPG | Dice 0.743 | internal | single disease |
| [@bizjak2024advancing] | Caries detection | DENTEX + external | OPG | mAP 0.95 | external | no segmentation |
| [@asadi2024detection] | Caries severity | 1,000 | OPG | accuracy 94% | internal | weak on mild caries |
| [@pornprasertsuk2025clinical] | Caries detection | 500 | OPG | recall 0.96 | internal | single disease |
| [@mathur2025comparative] | Bone-loss classification | 1,874 | OPG | accuracy 89.27% | internal | no localisation |
| [@lee2025evaluation] | Bone-loss detection | 550 | bitewing | accuracy about 85% | internal | limited modality |
| [@wimalasiri2025ai] | Bone-loss severity | 1,000 | periapical | ICC 0.80 | internal | not panoramic |
| [@kong2024integrating] | Bone-loss segmentation | 100 + about 600 | OPG | Dice 0.91 | internal | no detection |
| [@muresanu2024automating] | Multi-disease detection | multi-centre | OPG | F1 0.60 to 0.47 | external | poor transfer |
| [@zhang2025reliable] | Tooth segmentation | Tufts + O2PR | OPG | AP50 97.3% | internal | no disease labels |
| [@bonfanti2025deep] | Segmentation review | 20 studies | multiple | sensitivity 0.92 | review | heterogeneity |
| [@khubrani2025detection] | Bone-loss review | 30 studies | multiple | accuracy 84% | review | no standardisation |
| [@zhou2025deep] | Deep-learning survey | 260 studies | multiple | — | review | no unified system |
| [@bilal2024pdcnet] | Periodontal classification | about 1,000 | X-ray | accuracy 98.39% | internal | no localisation |

The review sheet gives the same picture as counts. Of its 49 task-relevant papers, 2 (4%) validate on a genuinely external or multi-centre cohort — a two-step caries detector tested at an external clinic [@bizjak2024advancing] and a periodontitis model with a multicentre cohort and two external ones [@li2025novel] — 10 (20%) state that they have none, and 37 (76%) use an internal split, cross-validation or an unstated protocol. None of the 49 extracted records shows a comparator that ignores the image: the only two that mention a baseline mean a model baseline, a YOLOv8x detector and an EfficientNet-B0 classifier [@asif2026yolo26,xia2025brar].

### B. Five field gaps

Across the six categories, five gaps recur. The August 2026 update narrows each and closes none.

- **G1, single-disease focus.** In the base corpus only one system detected caries and periodontal disease together, on periapical images [@chen2023deep]. DentFound reports both on panoramic images, but no publicly reproducible pipeline combines caries detection, severity staging and bone-loss quantification.
- **G2, severity staging.** Three of 21 caries papers grade severity, and three periodontal systems grade or stage loss [@wimalasiri2025ai,le2026automated,li2025novel]; none is confirmed to output AAP/EFP stages on panoramic images.
- **G3, explainability.** 61 of the 70 systems give no explanation, although high-risk diagnostic AI is expected to offer transparency and human oversight.
- **G4, data fragmentation.** About 60% of the base corpus used private single-centre data, heterogeneity of 88–96% blocks pooling, and F1 fell 22% from internal to external data [@muresanu2024automating]; no public panoramic dataset carries standardised per-tooth caries and periodontal labels.
- **G5, clinical integration.** Outside a cost model, a usability survey and two 2026 reader studies [@schwendicke2021cost,lee2025evaluation,zhu2026dentfound,balel2026hybrid], no system was evaluated in a clinical workflow.

### C. Three evaluation gaps

The audit adds three gaps that concern evidence rather than capability: each is about how a reported number should be read, and each can be tested on a single system.

- **P1, a reproducible end-to-end system.** No publicly reproducible system — open in weights and training data — takes a panoramic radiograph through detection and severity to periodontal measurement in one pipeline; the most integrated, DentFound, is closed [@zhu2026dentfound].
- **P2, external testing.** Only 2 of 49 task-relevant papers validate externally, and reported figures fall when they do (Section IV-E).
- **P3, an image-blind floor.** None of the 49 extracted records shows a comparator that ignores the image, so no reported tooth-level figure can be separated from what the anatomy of caries alone would earn (Section VI-B).

### D. From gaps to research questions

Sections VI–IX test these gaps on one system. RQ1 and RQ2 address P3 and P2 for caries; RQ3 examines outputs a constant cannot produce, which bear on G3 and G5; RQ4 tests a bone-loss estimate against image-blind priors, which bears on G1 and G2; and the system itself is the test of P1. Section X collects the outcome.

@@PART floor_corollary
**A floor for any published figure.** Equation (2) also bounds results we did not produce. A system that flags all 32 codes in every image is a constant with $|S| = 32$ and recall 1; writing $p = P/(32N)$ for the tooth-level prevalence, its F1 is $2p/(1+p)$. Any study that reports a tooth-level caries F1 together with its prevalence can be read against this flag-all floor, and the molar constant shows how far above it a prior can sit: on the 164 scored DENTEX images $p = 0.091$, the flag-all floor is 0.167 and the constant reaches 0.320. Applying the floor across the reviewed studies needs their tooth-level prevalence, which our extraction did not record.

@@PART system_bridge
In the terms of Section III, the system is a pipeline that adds two components the archetype usually lacks — a severity grade and a written per-tooth report — and it is trained and tested only on public data (Section VIII); Table 12 places it among the archetypes.

@@PART brar_cohort
BRAR [@xia2025brar] supplies one OPG per patient from one hospital and one device, labelled with the bone loss that periodontists measured at the patient's most affected tooth, as a fraction of root length; the release holds 988 of the 1,104 patients its article describes, 143 of them entered as exactly zero, and we split them by patient into 692, 99 and 197 (Section IX-G).

@@PART brar_rule
The bone-loss test of Section IX-G was pre-registered in full — split, model, priors, decision rule and the reported seed — before training, and its test split was scored once.

@@PART brar_results
### G. RQ4: radiographic bone loss from the whole radiograph

The abnormality flag could not become a periodontal model because its label was not periodontal (Section IX-F). BRAR supplies such a label at the patient level, so we asked a narrower question under a full pre-registration: does a network that sees only the radiograph estimate bone loss at the worst tooth better than priors that never see it? The target is the BRAR fraction itself — loss from the cemento-enamel junction to the crest, over the junction-to-apex length — rather than the age-normalised grade that the dataset's article classifies. A ResNet18 pretrained on ImageNet reads the whole OPG, letterboxed to 1024 by 512 pixels, trained with an L1 loss and Adam at a learning rate of $10^{-4}$ for up to 50 epochs with early stopping on the validation split; age, sex and the release's other columns are withheld from it. The registered priors, fitted on the 692 training patients, are the training median and median regressions on age and on age and sex; a regression that also uses the release's tooth counts is secondary. The result counts as eligible only if, for every registered prior, the upper bound of the 95% patient-bootstrap interval of seed 42's MAE minus the prior's lies below zero. Seeds 42, 43 and 44 were each trained once, seed 42 was named as the reported run beforehand, and the 197 test patients were scored once.

**Table 9.** RQ4 on 197 held-out BRAR patients: mean absolute error (MAE) of the bone-loss fraction at the most affected tooth, with 95% patient-bootstrap intervals (10,000 resamples). Seed 42 was fixed before training; the priors never see the image, and + counts (secondary) adds the release's tooth counts to age and sex. $\rho$: Spearman correlation with the label. Last column: seed 42 minus the row, paired.

| Arm | MAE [95% CI] | $\rho$ | Seed 42 minus arm |
|---|---|---|---|
| Seed 42 | 0.104 [0.093, 0.116] | 0.79 | — |
| Seed 43 | 0.097 [0.087, 0.108] | 0.82 | — |
| Seed 44 | 0.097 [0.086, 0.109] | 0.81 | — |
| Median | 0.171 [0.149, 0.195] | — | -0.067 [-0.088, -0.047] |
| Age | 0.137 [0.119, 0.155] | 0.65 | -0.032 [-0.048, -0.017] |
| Age, sex | 0.136 [0.119, 0.154] | 0.66 | -0.032 [-0.047, -0.017] |
| + counts | 0.140 [0.121, 0.159] | 0.67 | -0.035 [-0.051, -0.020] |

Seed 42 erred by 0.104 [0.093, 0.116] of root length on average, against 0.136 [0.119, 0.154] for the prior on age and sex, a paired difference of -0.032 [-0.047, -0.017] (Table 9). Every registered prior's interval lies below zero, so the result meets the committed rule, and the reported seed is the weakest of the three: seeds 43 and 44 reached 0.097. The image carries information beyond age. Given age, the estimate's Spearman correlation with the label is 0.60, against 0.06 for the age-and-sex prior, and the estimate also beats the secondary regression that knows each patient's counts of missing teeth, implants and residual roots. Which image features it uses is not shown; no attribution analysis was registered.

Exploratory analyses made after the test place the gain in advanced loss. For the 77 patients whose worst tooth had lost more than 33% of its root length, the estimate's AUC was 0.898 against 0.813 for age and sex (+0.084 [+0.031, +0.142]); at a threshold of 15% the two were level (0.833 against 0.835). In three bands (below 15%, 15–33% and above 33%) it placed 134 of 197 patients correctly against 122 for age and sex (exact McNemar p = 0.16), and it never returned zero: the 27 test patients labelled 0 received 0.150 on average. The label is radiographic and patient-level — not a periodontitis diagnosis, stage or grade — and the model sits outside the six-stage pipeline, which still makes no periodontal claim.

@@PART gap_closure
## X. Gap Closure

Table 13 sets each gap of Section V against what Sections VI–IX measured. We count a gap as closed only where a measurement answers it on public data with an interval; otherwise it is narrowed, and the last column says what remains.

**Table 13*.** Gap closure: the review's gaps (Section V) against this article's measurements. Closed: answered on public data with intervals; narrowed: partly answered.

| Gap | What this article measured | Where | Status | Still needed |
|---|---|---|---|---|
| P1 Reproducible system | a six-stage per-tooth pipeline built and tested on public data only, writing a JSON report and overlay, 1.70 s per image on a laptop CPU | VII, VIII | narrowed: data public, weights not yet released | public weights and code; severity and bone loss in one pipeline |
| P2 External testing | four Ningxia sites and CariesXrays, per site, with paired cluster-bootstrap intervals and random-effects pooling | IX-C, IX-D | closed for caries | an unseen site under a rule fixed in advance |
| P3 Image-blind floor | a closed-form constant (eight molars), its matched-volume and detected-molar variants, and zero-shot VLMs below it; age-and-sex priors for bone loss | VI-B, IX-B, IX-G | closed for caries and bone loss | the same floor reported by other groups |
| G1 Single disease | caries; an abnormality flag; a patient-level bone-loss estimate outside the pipeline | IX-D, IX-F, IX-G | narrowed | tooth-level bone-level labels; one pipeline for both diseases |
| G2 Severity | caries against deep caries, macro-F1 0.772 against 0.483 for a position prior; bone-loss fraction MAE 0.104 against 0.136 | VII, IX-G | narrowed | ICCMS or D1–D4 grades; AAP/EFP stages; grading of the pipeline's own flags |
| G3 Explainability | lesion boxes on the image, numbering confidence, calibration (ECE 0.136 to 0.043) and shuffle-controlled abstention | IX-E | narrowed: no saliency map or validated explanation | an explanation validated against expert localisation |
| G4 Data | public releases only, DENTEX de-duplicated by hash; no new data | VIII | narrowed | a public multi-site set with per-tooth caries and periodontal labels |
| G5 Clinical integration | a per-tooth report carrying limitations and checkpoint hashes; a browser demonstration | VII | narrowed: no reader study or workflow test | a reader study and prospective evaluation |

**What closed.** The two evaluation gaps a single project can close are closed for caries. An image-blind floor, derived in closed form, is scored beside every caries figure in this article, and the external results are reported per site with paired intervals. They change how the system's own numbers read: the crop classifier's favourable development figure did not survive the floor, and the lesion detector's lead holds at three of four sites, not demonstrably at a new one. The same idea carries to bone loss, where priors on age and sex play the part of the constant.

**What narrowed.** On public data the system reaches detection and tooth-level localisation, partly reaches severity, quantification and clinical integration, and does not reach explainability: quantification exists only as a patient-level estimate outside the pipeline, and its explanation is evidence a clinician can check — boxes, confidences and calibration — not a validated saliency method. Each of G1–G5 is narrower for it; none is closed, and P1 waits on a release decision.

**What this does not show.** Closing P2 and P3 does not make the system clinically valid. No dentist has used it, and Section XII lists the ways in which each number could still mislead.

@@PART rq4_discussion
**RQ4.** At one hospital, the whole-radiograph estimate erred less than every image-blind prior on age and sex, chiefly in advanced loss, and gained nothing at the 15% threshold; it reads something that age does not carry, but what it reads is not shown.

@@PART roadmap
**A roadmap revised by the results.** Our survey's roadmap asked, in order, for a public multi-disease dataset, explanation by default, a unified system and prospective validation. The results reorder it. First, every new tooth-level figure should travel with an image-blind row and per-site results, which needs no new data and would let readers separate prior from perception now. Second, the periodontal gap needs labels before models: the abnormality flag failed for want of a periodontal label, and the bone-loss estimate succeeded where one existed, so tooth-level bone-level labels from more than one site are the binding constraint. Third, explanations should be validated against expert localisation rather than only shown [@george2026explainable], and outputs should follow clinical scales — ICCMS for caries and the AAP/EFP stages for periodontitis [@chmielewski20252018]. Last, value in care needs reader studies and prospective evaluation [@kelly2019key,schwendicke2021cost].

@@PART limitations_extra
- The bone-loss estimate comes from one hospital, one device and a single test; the release holds 988 of its article's 1,104 patients, 143 entered as exactly zero; the gain over age and sex sits almost entirely in one export format (1316 px; 159 of 197 test patients, 0.107 against 0.146), which holds 64 of the 77 advanced cases, while another format carries a printed footer; no tooth-level bone-loss label exists anywhere in this project; and the result's place in the six-page conference version was amended after the test.
- The review was not registered and has no PRISMA flow or risk-of-bias assessment; its search ended in August 2026; its counts come from our extraction rather than from full texts; and literature figures are reported as each study gives them, including one we could not verify [@kim2026automated] [ASK AUTHOR: verify every reviewed citation against its source before submission].

@@PART conclusion
## XIII. Conclusion

Two questions about deep learning on panoramic radiographs are usually asked apart: what the field can do, and what its numbers are evidence of. Reviewing 70 studies, we found the first answered stage by stage — numbering near ceiling, pathology well below it, severity, measurement and explanation rarely reached — and the second rarely asked: 2 of 49 task-relevant papers validate externally, and none of their extracted records shows a comparator that ignores the image. Testing those gaps on a six-stage system built only on public data, we derived the image-blind floor in closed form, here the eight first and second molars; a crop classifier did not beat it, and a whole-image lesion detector led it at three of four external sites with fewer flags, though not demonstrably at an unseen site. Severity grading beat a position prior on annotated carious teeth, and a whole-radiograph bone-loss estimate beat priors on age and sex at one hospital. The evaluation gaps closed for caries; the capability gaps narrowed. A caries claim for clinical use still needs a reader study, a periodontal claim needs tooth-level bone-level labels from more than one site, and every tooth-level score should travel with an image-blind row and per-site results.

@@PART availability
## Data and Code Availability

[ASK AUTHOR: release decision.] All cohorts are public releases: DENTEX, CariesXrays, Ningxia, UFBA-425, BRAR (CC BY 4.0) and Tufts (under its own licence; its pixels may not be redistributed). The pipeline, evaluation scripts, dated pre-registrations, the per-claim number checker, and the review sheet's extraction with the counting script of Section II are in the authors' repository [ASK AUTHOR: public anchor for the repository and for the commits that fix the adoption and bone-loss rules].

@@PART acknowledgment
## Acknowledgment

The authors thank Dr. Mamatha H R, Director, Bajaj Engineering Skills Training @PESU, PES University, for guidance and supervision throughout this work [ASK AUTHOR: confirm wording, and whether the guide is a co-author]. This article was drafted with AI assistance (the Research Communication Engine and Claude Opus 5.5, Anthropic), which assembled it from the authors' survey and research manuscripts and the project's saved artifacts; the authors reviewed it and are responsible for its content [ASK AUTHOR: confirm the disclosure against IEEE's policy on AI-generated text].
