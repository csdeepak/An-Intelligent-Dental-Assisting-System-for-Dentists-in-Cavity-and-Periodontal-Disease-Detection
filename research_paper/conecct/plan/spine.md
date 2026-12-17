# Spine of the six-page paper

1. Problem: caries sits mostly on the molars, so a system that reports decay tooth by tooth can score well by knowing where decay usually is, without reading the radiograph {C001} {C053}.
2. Gap: in the 49 task-relevant papers of our review we noticed no baseline that withholds the image, and few medical-imaging studies test on outside data {C051} {C054}.
3. Question: does the model read the radiograph, or the prior? RQ1 asks it of tooth-level caries scores, RQ2 of caries recast as lesion detection, RQ3 of a whole-radiograph bone-loss estimate {C057}.
4. Approach: we work out a fixed answer that never looks for decay, and score each output beside it on the same radiographs, on development data, two further cohorts and one bone-loss dataset {C002} {C003} {C050}.
5. Key finding: on the four pooled external sites the standard tooth-crop caries classifier could not be told apart from a fixed list of eight molars (+0.89 points), while a lesion detector led the list by 9.28 points and flagged fewer teeth {C022} {C004}.
6. Meaning: a good tooth-level score on development data is weak evidence that a model reads the image; the same test, passed by a bone-loss estimate at one hospital, shows what such evidence looks like {C007} {C008} {C045}.
7. Main limit: the lesion detector's lead is not shown for a new site (its prediction interval includes zero) and the external cohort informed its adoption; the bone-loss result is one hospital, one device, one test {L003} {L011}.
