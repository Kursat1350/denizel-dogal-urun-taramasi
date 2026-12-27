// URETILEN DOSYA -- ELLE DUZENLEME.
// Kaynak: src/sayfa_ingilizce.py ve src/katalog_ingilizce.py.
// Yeniden uretmek icin: py -3 -X utf8 src/sayfa_dili.py --yaz
// Anahtar, Turkce metnin (sayilari {0},{1}.. yapilmis) ozetidir.
window.OnkoDilENSayfa = {
"s.327484fe0afe1844": [
{
"b": "ADMET/BBB gate."
},
" All ",
{
"b": "{0}"
},
" ligands passed the rule; the safety net never ran. The safety-net threshold in this run was ",
{
"b": "{1}"
},
" ligands: if fewer ligands than this pass the gate, the rest are filled in here by composite score."
],
"s.06863bb6561bd116": [
{
"b": "How were the candidates chosen?"
},
" This run worked in ",
{
"b": "screening mode"
},
": of the ",
{
"b": "{0}"
},
" scored molecules, only the best ",
{
"b": "{1}"
},
" were docked. The mode was chosen because the dockable pool (",
{
"b": "{2}"
},
" ligands) was above the ",
{
"b": "{3}"
},
" limit; docking all of them would have taken days. Molecules that were not docked were ",
{
"b": "not thrown away"
},
" and their scores stay in the table — only the three-dimensional docking was skipped."
],
"s.0729a3b2ca2def88": [
{
"b": "Candidates:"
},
" the table of all candidates (every column, no hidden rows) and “What happened to each ligand”: no ligand drops out silently."
],
"s.1b6608a22077c7ac": [
{
"b": "Main route:"
},
" you set up the screen ",
{
"i": "on this site"
},
"; the computation runs in ",
{
"b": "your own Google Colab account"
},
", on your own free quota. Your molecule is ",
{
"b": "encrypted in your browser"
},
" and the key never reaches the server — so the person running the server cannot read your molecule. Nothing to install. ",
{
"b": "No queue, no waiting room, no tracking code."
}
],
"s.ce8a68669ba23174": [
{
"b": "The runs below are examples made with this tool."
},
" They are not a discovery claim, a findings announcement or a finished study; they are here to show what the tool produces. You can run the same screen with your own molecules — from the ",
{
"i": "Try it with your own molecule"
},
" box above."
],
"s.27d543f2b26643ec": [
{
"b": "This is a PREDICTION."
},
" The pose you see below is a ",
{
"i": "docking prediction"
},
" computed by the computer; it is not a structure measured by experiment. It is common for the right molecule to score well in the wrong pose."
],
"s.22f2cb835aed66eb": [
{
"b": "What these numbers do not mean."
},
" \"Past the threshold\" means the candidate got a better Vina score on that target than the clinical reference drug — it does ",
{
"i": "not"
},
" mean it will become a drug. A docking score is a ranking tool, not a measurement of binding free energy. Vina scores cannot be compared directly across different receptors; each target is compared only with ",
{
"i": "its own"
},
" reference. No result replaces experimental validation."
],
"s.7c640ef2a4627f1e": [
{
"b": "Figures:"
},
" the plots produced by the stages."
],
"s.846aa951b1cd8781": [
{
"b": "The targets did not pass the same gate."
},
" For targets marked as brain targets, pre-filtering used the ",
{
"i": "blood-brain barrier"
},
" rule; for the others, the ",
{
"i": "drug-likeness"
},
" (Lipinski+Veber) rule. So whether VEGFR2 candidates can reach the brain was ",
{
"b": "never measured"
},
". The \"past the threshold\" counts of these targets did not go through the same filter as the brain targets; do not set them side by side and compare them directly.",
{
"b": "Why this gate was chosen:"
},
" ",
{
"b": "VEGFR2:"
},
" VEGFR2 works on the blood-side surface of the ENDOTHELIAL cells lining tumour vessels; a molecule does not have to enter brain tissue to reach it. In glioblastoma, bevacizumab, which cuts the vessel signal, is an ANTIBODY — antibodies cannot cross an intact barrier effectively (van Tellingen et al. {0}) — yet it prolongs progression-free survival (Le Rhun et al. {1}); so this target is reachable from the blood side. The sentence drawing this conclusion from the two facts is THE PROJECT'S OWN INTERPRETATION; the sources give the facts separately. LIMIT: the barrier leaks in the tumour core but resembles an intact barrier at the edge where the tumour spreads (van Tellingen et al. {2}); this gate does NOT mean the barrier is unimportant — brain entry of the candidates is NOT MEASURED for this target."
],
"s.556998c518659cfd": [
{
"b": "A source list."
},
" An article without sources is not published here."
],
"s.47055ec2af496be6": [
{
"b": "Try it with your own molecule."
},
" This screen runs with your SMILES, ",
{
"b": "on your own free Colab quota"
},
" — this page does no computation and has no server. You set up the screen on the site; the computation runs in your Colab. (If you want to open the worker notebook directly: ",
{
"x": 0
},
")"
],
"s.4c15b26d44f39cf1": [
{
"b": "Our own measurements."
},
" Our numbers are not typed by hand; they are read from a published run and kept in a separate box."
],
"s.7c1d83620d66b4b8": [
{
"b": "The ligand library comes from CMNPD: attribution is required, derived data must be shared under the same licence and commercial use is prohibited."
},
" CMNPD data are provided under ",
{
"x": 0
},
". The CMNPD IDs and SMILES on this page are subject to this condition. Citation: Lyu et al., ",
{
"i": "Nucleic Acids Research"
},
" {0}(D1):D509–D515 ({1}), ",
{
"x": 1
},
". This tool's ",
{
"i": "code"
},
" is free under Apache {2}; the code's licence does not change the data's licence."
],
"s.49f7b682291d673c": [
{
"b": "The ligand library comes from CMNPD: attribution is required, derived data must be shared under the same licence and commercial use is prohibited."
},
" CMNPD data are provided under ",
{
"x": 0
},
". The CMNPD IDs and SMILES on this page and its sub-pages are subject to this condition. Citation: Lyu et al., ",
{
"i": "Nucleic Acids Research"
},
" {0}(D1):D509–D515 ({1}), ",
{
"x": 1
},
". This tool's ",
{
"i": "code"
},
" is free under Apache {2}; the code's licence does not change the data's licence."
],
"s.ab20b54cdc968100": [
{
"b": "Absolute comparison."
},
" The positive control ",
{
"b": "{0}"
},
" scored ",
{
"b": "-{1} kcal/mol"
},
" under the same protocol. Ligands scoring better than this: ",
{
"b": "{2}"
},
". Relative scores in the ranking lose their meaning with few ligands; this comparison in kcal/mol holds in every run."
],
"s.33c3f8783cc88698": [
{
"b": "The date of the last review."
},
" You can see how up to date the article is."
],
"s.77f0210f62d20207": [
{
"b": "Stereochemistry."
},
" Of the ",
{
"b": "{0}"
},
" ligands in the input, ",
{
"b": "{1}"
},
" have at least one stereocentre or double-bond geometry left ",
{
"b": "unspecified"
},
". For such a centre the 3D structure generator picks a configuration on its own, so the molecule is docked as an arbitrary stereoisomer. This is ",
{
"b": "not"
},
" a reason for exclusion, it is a label: no ligand was dropped because of it. Each ligand's own count is in the ledger's ",
{
"k": "stereo_notu"
},
" column."
],
"s.c3635d14e8c6fcce": [
{
"b": "NEW — it has worked end to end once."
},
" On {0} December {1} this route ran from start to finish: a job left on the site finished in Colab in {2} minutes and the result came back here. The only run tried was ",
{
"b": "{3} molecules, fast mode"
},
"; runs of hundreds of molecules, runs with GNINA on, and stopping halfway and resuming are ",
{
"b": "still untested"
},
". The page that opens lists one by one what was measured and what was not. Until you say \"leave the job\", your molecule is ",
{
"b": "not uploaded anywhere and not stored anywhere"
},
". You can also open the notebook that will run the job in your Colab directly: ",
{
"x": 0
},
"."
],
"s.7faf1375cf498a49": [
{
"b": "An AI note."
},
" The articles are prepared with the help of AI and checked by Arat."
],
"s.6b8330ba67568d64": [
{
"b": "Structures:"
},
" 2D drawings of the top candidates and the 3D docking pose (two views of the same molecule, in two sub-tabs)."
],
"s.375528ce6cc04894": [
{
"b": "Method and limits:"
},
" what was measured, what was not, what not to trust."
],
"s.a591aabe4bf31a16": [
{
"b": "Summary:"
},
" this box and the run's provenance: target, library, versions, redocking measure."
],
"s.33db91676fcdc007": [
{
"b": "Closed for now."
},
" Running the screen on your own computer is second in the design, but it is ",
{
"i": "not open"
},
" today: it has never been measured, because there was no second machine to test it on. When it opens, it will say so here. No need to wait — the main route above already works in your own Colab."
],
"s.d50a6ea3d67ac91b": [
{
"i": "Not a brain-tumour target — it runs to measure the candidates' neurological side effects."
}
],
"s.06d7262cf8deb44c": "2D drawings",
"s.c9080866aa2d9782": "2WGJ = X-ray structure of crizotinib (PF-{0}) bound to the c-MET kinase domain, {1} A. The co-crystal ligand (VGH) IS the reference drug, so the comparison threshold is at its most reliable for this target. The structure is in a DFG-in / autoinhibited-like conformation; it is not suitable for type-II MET inhibitors. In GBM, MET amplification is rarer than EGFR — it makes more sense as a secondary target in the polypharmacology overlap.",
"s.4fb4d21c5570fde4": "Open the 3D viewer",
"s.56b078d59e1c0d0d": "3D pose",
"s.44b8cfbbb70c50f3": "3D docking pose",
"s.6e0eec39d6f8b555": "ABL1",
"s.3f3ba9de6f0838a0": "AChE",
"s.1b36ba778155b69f": "ADMET LABELS — these numbers ELIMINATED NO MOLECULE. Candidates were ranked without looking at them; a label is a warning, not a verdict. P-gp is the efflux pump in brain blood-vessel cells: even if a molecule crosses the blood-brain barrier, this pump can push it back into the blood, so BBB crossing alone does not mean \"it stays in the brain\". hERG is the potassium channel that regulates heart rhythm, and blocking it is a serious safety problem. CYP enzymes break down drugs in the liver; the number here predicts whether the molecule INHIBITS that enzyme, i.e. it is a drug-drug interaction question. Whether the molecule is BROKEN DOWN by that enzyme was NOT MEASURED: that is a different kind of experiment and is not in this run's data. Mutation risk (Ames) (?) — source TDC 'AMES' compilation (Xu et al. {0} Ames mutagenicity compilation), from the Hugging Face mirror of scikit-fingerprints, UniProt None; trained on {1} molecules ({2} active / {3} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {4} | CYP1A2 inhibition (CYP1A2) — source ChEMBL REST API, target {5} (CYP1A2), UniProt P05177; trained on {6} molecules ({7} active / {8} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {9} | CYP2C19 inhibition (CYP2C19) — source ChEMBL REST API, target {10} (CYP2C19), UniProt P33261; trained on {11} molecules ({12} active / {13} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {14} | CYP2C9 inhibition (CYP2C9) — source ChEMBL REST API, target {15} (CYP2C9), UniProt P11712; trained on {16} molecules ({17} active / {18} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {19} | CYP2D6 inhibition (CYP2D6) — source ChEMBL REST API, target {20} (CYP2D6), UniProt P10635; trained on {21} molecules ({22} active / {23} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {24} | CYP3A4 inhibition (CYP3A4) — source ChEMBL REST API, target {25} (CYP3A4), UniProt P08684; trained on {26} molecules ({27} active / {28} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {29} | Liver injury (DILI) (?) — source TDC 'DILI' compilation (Xu et al. {30}; data from the US FDA National Center for Toxicological Research), from the Hugging Face mirror of scikit-fingerprints, UniProt None; trained on {31} molecules ({32} active / {33} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {34} | hERG (KCNH2, cardiac potassium channel) — source ChEMBL REST API, target {35} (KCNH2), UniProt Q12809; trained on {36} molecules ({37} active / {38} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {39} | P-gp (ABCB1, efflux pump) — source ChEMBL REST API, target {40} (ABCB1), UniProt P08183; trained on {41} molecules ({42} active / {43} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {44}.",
"s.524cdebdc8729af9": "Did not pass the ADMET/BBB rule. This is NOT AN ERROR, it is a result: with its computed properties the molecule does not fit this gate.",
"s.c3fcf4868a4ecc10": "Candidates",
"s.f527d433fcd0329b": "As many Vina runs as the number of candidates × the number of off-targets. There is nothing to download; the receptors are small.",
"s.3e37597cdc3ddabc": "Candidate selection",
"s.984ada8dc5cf4b1d": "Candidates",
"s.870c51c3a726782b": "Activity prediction engine: rf_morgan_fallback. This is NOT a D-MPNN; it is an explicitly labelled Random Forest fallback model. Reason: not in this run's record (the stage {0} summary did not keep the reason).",
"s.baa34f6859ab2388": "Workflow: Random Forest (Morgan fingerprint) pre-screen trained on ChEMBL bioactivity data → BBB/ADMET filter → docking with AutoDock Vina AutoDock Vina v1.{0} (exhaustiveness {1}) → consensus ranking.",
"s.046e5fea55dc5998": "Main targets",
"s.cf66dfd1d16c3d49": "If you want to add off-targets later, once the main run has finished, it runs in a separate CPU session.",
"s.e2d5ee2b0bbbe36b": "Left as a second job after the main run has finished; it carries on from the main run's resume package, so you do not have to upload a file.",
"s.7cb787977d6dd9ef": "It can run in the same session as the main run: both are CPU work. This is the default — there is no need to open a second session.",
"s.ef7af12eb7497e6a": "Docks the main run's candidates one by one into the off-targets you chose with AutoDock Vina, and compares each candidate with that target's OWN control drug.",
"s.cdbfe1c816e58764": "Runs inside the main run; one Colab session, one result file.",
"s.253f3b48e7c4a9c0": "Re-scores the main run's docking poses with GNINA's convolutional neural network. It does NOT REPEAT the docking: the poses come from the main run.",
"s.6a0092e759c3825f": "Home",
"s.c6a441f7c97be19f": "Key residue contact",
"s.0a168c76b3e66196": "A known drug for the same target goes through the same computation. The candidate's score is read next to that drug's score.",
"s.eeb767d401341a32": "In the same run",
"s.0c54a1b8bdbc053e": "In a separate run",
"s.4ba7c615370c15c9": "STAGE {0}",
"s.58e18586c7642e20": "Stage {0} (preparation) runs in every run: it is what installs the programs and folders that are needed. The range does not cover it.",
"s.996b10daf04b0280": "B3DB (theochem/B3DB)",
"s.706bf437034dd81f": "BBB MODEL (the criterion that ELIMINATES in this run) — source B3DB (B3DB_classification.tsv); trained on {0} molecules ({1} training / {2} test), scaffold split (Bemis-Murcko), {3}/{4}, input Morgan count FP (r={5}, {6}) + {7} physicochemical descriptors. Measured performance: test ROC-AUC {8}, balanced accuracy {9}, MCC {10}. The elimination threshold is p ≥ {11}, and this threshold is a CONVENTION, not a measurement: {12} is the coin-toss point, not a boundary found by experiment. If the threshold changes, the set of eliminated molecules changes too.",
"s.d998cbd0ff454e0c": "BBB MODEL COVERAGE — this library is not the same chemistry the model was trained on: {0} / {1} molecules ({2}%) are further than {3} from the most similar molecule in the training set. Median similarity {4}; the library's closest molecule {5}. So only a SMALL part of the library is truly close to this model's chemistry, not most of it; for distant molecules the BBB probability is not a prediction but an EXTRAPOLATION. Each candidate's own similarity is in the 'Similarity to BBB model' column of the table — this distinction must be visible per molecule, because a single general sentence would give them all the same confidence.",
"s.dc9ff3d310d9e80b": "CONFLICT CORRECTED IN THE BBB DATA — the raw data had {0} / {1} molecules ({2}%; {3} groups) that fell on the same input row but carried OPPOSITE labels. Cause: B3DB counts stereoisomers and E/Z isomers as separate rows; the Morgan fingerprint (chirality off) cannot tell them apart. This is not a measurement error but a REPRESENTATION gap: the model's input does not see information the data source considers meaningful. What was done: in the {4} groups with a majority, the {5} minority molecules were set to the majority label; the {6} groups WITHOUT a majority ({7} molecules) were REMOVED from training, because their correct labels are unknown — choosing a label would be inventing one. Training data thus went from {8} molecules to {9}.",
"s.f18b9a0523011549": "BBB rule gate",
"s.f441fb553c82df39": "BBB rule gate",
"s.e7f9504ada89d71a": "Similarity to BBB model",
"s.b4ab54593b89b091": "BBB probability",
"s.1e22a06e04816b64": "BRAF",
"s.de1ea4ce0c1837d6": "Baell J.B., Holloway G.A., J. Med. Chem. {0}, {1}({2}), {3}-{4} (RDKit FilterCatalog PAINS)",
"s.132c3f5d3c5c63a9": "The binding pocket was defined from the position of the AQ4 co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
"s.6ca92944f6f347d6": "The binding pocket was defined from the position of the BAX co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
"s.e5a7d2aa03def454": "The binding pocket was defined from the position of the E20 co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
"s.76a8ae162cdf6294": "The binding pocket was defined from the position of the SAG co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
"s.de135042391d7974": "The binding pocket was defined from the position of the VGH co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
"s.466726d286ec0a7e": "If the start is left on \"automatic\": if this job was left half done before, it is carried on from the furthest stage in the resume package on the server; otherwise it runs from the beginning. That is today's behaviour.",
"s.3543d987128ac85f": "The starting list is CMNPD, an open database of molecules found in sea creatures. You can add your own molecule to the list.",
"s.eeac8b6e5a69ff22": "The documented version wants LogD at pH {0}; LogD cannot be computed reliably with open source (the same limit as for full CNS-MPO). Besides, only {1}% of the library passes: the rule is for starting molecules.",
"s.0bc6f691f9ef6539": "MARKED as a brain target (Arat's decision, {0} December {1}; DUZELTILECEKLER A52), so the pre-screening is done with the blood-brain barrier rule. THE REASON: BRAF is a kinase that works INSIDE the cell, and this target's glioblastoma justification points to a tumour inside the skull; for the molecule to reach its target it MUST get behind the barrier. This is known to be possible: in high-grade glioma carrying BRAF V600E, dabrafenib+trametinib produced a response in {2}% of patients (Wen et al. {3}), so small molecules can reach this target inside the skull. LIMIT: this gate SHRINKS the candidate pool — in the library that was measured about {4}% of molecules pass the barrier gate and about {5}% pass the drug-likeness gate. This target HAS NOT RUN AT ALL yet, so the choice changes no published result.",
"s.df1b4d5529f6ae71": "MARKED as a brain target (Arat's decision, {0} December {1}; DUZELTILECEKLER A52), so the pre-screening is done with the blood-brain barrier rule. THE REASON: PARP1 is a DNA repair enzyme that works in the cell NUCLEUS, and in glioblastoma it repairs the damage temozolomide leaves there; for the molecule to do its job it MUST get behind the barrier. This is not a concern on paper but a MEASURED obstacle: in mouse glioma models sufficient brain penetration is a PRECONDITION of efficacy, but MOST of the PARP inhibitors developed to date reach the brain poorly because of the P-gp and BCRP pumps at the barrier (de Gooijer et al. {2}). That is why PARP1 inhibitors designed SPECIFICALLY to cross the barrier are being made for brain tumours (AZD9574; Staniszewska et al. {3}). The source says 'most', and this project does not measure OLAPARIB, its positive control, one by one: whether olaparib passes this gate WILL BE SEEN when the target runs, and if it does not, that is not a software fault but a known problem of this drug class. LIMIT: this gate SHRINKS the candidate pool — in the library that was measured about {4}% of molecules pass the barrier gate and about {5}% pass the drug-likeness gate. This target HAS NOT RUN AT ALL yet.",
"s.16d1e65dd9c64d61": "For targets in the brain, molecules not expected to cross the blood-brain barrier are set aside; for the other targets, those that do not resemble a drug.",
"s.2b35c024f6896678": "On a target that is NOT brain-related this gate is scientifically wrong: a molecule that does not reach the brain is not defective for that target. Besides, the learned BBB probability is trained only on brain-related targets, so with this choice the gate is nothing but the RULE gate.",
"s.ee4da713378a0ea3": "On a brain-related target this choice means the blood-brain barrier is NOT looked at at all: the result carries no claim of 'can reach the brain'.",
"s.d8d186af8a573faf": "If you switch off the blood-brain barrier gate on a brain-related target, the result CARRIES NO claim of \"can reach the brain\"; the result page writes this at the very top.",
"s.56745be59d659091": "Can it reach the brain? / Drug-likeness",
"s.f539279dfba10975": "Bickerton G.R. et al., Nat. Chem. {0}, {1}({2}), {3}-{4} (RDKit QED)",
"s.67ea0e0e769eb56c": "It is compared with a known drug",
"s.1c4b2f7020c1d61a": "How is a molecule tested on a computer? What does the resulting number tell you, and what does it not? We write about it here topic by topic, with sources.",
"s.0083966fb915fb2f": "The path a molecule takes",
"s.1d48e027c6f062f7": "A machine-learning model predicts, from what it learned from the measured molecules, how likely the remaining molecules are to bind to the target. The most promising slice goes to the next step; this step is cheap, the next one expensive.",
"s.9f5f721babae59eb": "Bioactivity data come from ChEMBL (CC BY-SA {0}; attribution and the same licence apply when republishing derived data).",
"s.c06e0e6492b1a0aa": "The numbers we measured",
"s.bdf9f32340edeabb": "Brenk",
"s.492314ac64d3441e": "Brenk R. et al., ChemMedChem {0}, {1}({2}), {3}-{4} (RDKit FilterCatalog BRENK)",
"s.4894949453ed8196": "This is a computer prediction, not a treatment.",
"s.a0356b054f2d1321": "The settings in this section CHANGE the scientific result",
"s.f0ed4f7b92cec2e3": "This target's known drug area is glaucoma/oedema; it has no sourced glioblastoma justification (an example of the method) and it was not marked as a brain target, so crossing into the brain IS NOT MEASURED. Its proper relative in glioblastoma, CA IX, is in the catalogue and the barrier gate is on there (A28); CA II also stands for the SELECTIVITY comparison of CA IX candidates.",
"s.4ea6a086d5803766": "The actual results for this target",
"s.3d42b716b3fa747a": "This target has no sourced glioblastoma justification (it stands as an example of the method) and it was not marked as a brain target; crossing into the brain IS NOT MEASURED. Its proper relatives in glioblastoma, CDK4 and CDK6, are in the catalogue and the barrier gate is on for both (A28).",
"s.373c7acc537b3e88": "This target has no sourced glioblastoma justification (it stands as an example of the method) and it was not marked as a brain target; the pre-screening is done with the drug-likeness rule, and crossing into the brain IS NOT MEASURED. Its proper relative in glioblastoma, PDGFRA, is in the catalogue and the barrier gate is on there (A28).",
"s.7f4d81511b1244e5": [
{
"i": "No drug was searched for"
},
" on these targets. They were run to measure whether the candidates above also bind here in an unwanted way; the results are a check."
],
"s.cabbc41e56ff82a2": [
{
"i": "No drug was searched for"
},
" on this target. The results below measure whether the main targets' candidates also bind here in an unwanted way."
],
"s.44865748df10a1cc": "The protocol check (redocking) did not pass for this target; stage {0} normally stops. Details: DUZELTILECEKLER.md A50. The metal ion (ZN) is kept in the receptor for this target, but METAL COORDINATION IS NOT MODELLED: Vina's scoring function does not account for binding to a metal, so absolute kcal/mol is misleading for this target; comparison with the reference is more reliable.",
"s.4e5fe73ff1cbc58f": "Why this gate",
"s.e1705cf73afe8fa7": [
"These cards ",
{
"b": "summarise"
},
" the first {0} rows of the table below; every number on a card is also in the table, and the table skips no row. The drawings are the molecule's ",
{
"b": "flat diagram"
},
" — they do not show how it sits in the protein; the docking pose is a separate thing and is not on this page."
],
"s.e41b6ddd35910ce9": "There is a warning about this run; it is on the Results page, just above the target buttons.",
"s.941938ef846a958f": "The poses of this run were not checked for stereochemistry: the check was added after this run, and older runs do not carry it. \"Not checked\" and \"checked, clean\" are different things.",
"s.0d2785478fc6a4c7": "This run's {0} pose files are published ({1} kB): poses, pocket box, receptor, crystal reference ligand and interaction list. They download when you open the viewer; you can keep reading the page without waiting.",
"s.620b210c06033294": "This list is a prediction. None of them counts as a drug until it has been tested in a laboratory.",
"s.a8e485b14daa2459": "Download this pose as SDF",
"s.6e9c4d2f8bbfe417": "This project DOES NOT USE a graph neural network (D-MPNN / Chemprop): stage {0} runs with Random Forest. This is a DECISION taken on {1} December {2} — in runs after that date chemprop is not tried at all, so there is no such thing as \"falling back\" either.",
"s.43a22204877d6704": [
"We did ",
{
"i": "not look for a drug"
},
" for these proteins. We checked whether the candidates also bind here when they should not."
],
"s.3d705977372b52af": "This page is a RESEARCH PROTOTYPE. It is not medical advice and cannot be used for clinical or treatment decisions.",
"s.3c80453f4496759f": "What is on this page",
"s.a720e0036398adc3": [
"The results on this page were produced with ",
{
"b": "the pre-screening gate as it stood before {0} December {1}"
},
". On that day the Veber rule was restored to its original published form: alongside the polar-surface-area condition, the paper's \"or\" branch (the hydrogen-bond donor + acceptor count) was added, so the gate loosened somewhat. Measured: across the whole library that branch brings back ",
{
"b": "{2} molecules"
},
". The numbers below were produced with those {3} molecules ",
{
"b": "eliminated"
},
"; they will be updated when the screen is re-run and republished."
],
"s.ff12a19a2079ccde": "These numbers were not typed by hand; they were read from the published run.",
"s.5bfaef7d5db7c881": "This is article {0} in the series.",
"s.564f50cf8731cd6f": "This article was prepared with the help of AI and checked by Arat.",
"s.d2b4178fd66201b7": "What will you learn in this article?",
"s.07ffdc364604d774": "The placements found are re-scored with a second method, and the points at which the molecule holds on to the protein are extracted. This step needs a graphics card; without one it is skipped and that is written plainly.",
"s.5b437eff5d0ccaaf": "Every choice here changes the run's result; if you leave the defaults, the tool runs as it is today, with the recommended settings.",
"s.ae2501fd5cce78c5": "Every result here is a computer prediction, not a treatment.",
"s.a82298639ccddb03": "All the scores are brought onto a common scale and a single ranking is produced. Several scores are used together, against the chance of one method being wrong.",
"s.4324963d16853dad": "CA II",
"s.5224addacefd5f6a": "CA IX",
"s.8ecb3c7aa93f433a": "CA IX's catalytic domain sits OUTSIDE the cell, so a candidate does not need to cross the cell membrane — but to reach a brain tumour it still has to cross the blood-brain barrier; that is why the barrier gate is on.",
"s.4b50411b4851dedb": "CDK2",
"s.51504a8d6e706915": "CDK4",
"s.7f25fcdb0337d773": "CDK4 is a kinase INSIDE the cell that drives the division cycle; to have an effect a molecule has to get behind the barrier, which is why the barrier gate is on.",
"s.4f504767db3f151f": "CDK6",
"s.1d9cba31a99cbd59": "CDK6 is a kinase INSIDE the cell that drives the division cycle; to have an effect a molecule has to get behind the barrier, which is why the barrier gate is on.",
"s.7d6cd0bd593baac5": "CMNPD (marine natural products)",
"s.d315038ad42df294": "CNN rescoring",
"s.c6445f9e15508414": "CNN re-scoring (GNINA)",
"s.592783d6e966f33c": "CYP1A2 inhibition",
"s.e0208439171355a9": "Similarity to the CYP1A2 inhibition model",
"s.a592463b01fcd57b": "CYP1A2 inhibition: WARNING (probability {0})",
"s.316b23f38c6c456b": "CYP1A2 inhibition: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.82093ae9cd63fd0d": "CYP1A2 inhibition: borderline (probability {0})",
"s.dfadb9ed9e897a9d": "CYP1A2 inhibition: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.2c2b1c58e6707562": "CYP1A2 inhibition: no warning (probability {0})",
"s.22f10ea4f1fe8752": "CYP1A2 inhibition: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.3741a4d91c6cdc8d": "CYP2C19 inhibition",
"s.dce36716c5b714c6": "Similarity to the CYP2C19 inhibition model",
"s.e0e4f16c877979d8": "CYP2C19 inhibition: WARNING (probability {0})",
"s.922064f8087457c8": "CYP2C19 inhibition: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.8edd283a95a47222": "CYP2C19 inhibition: borderline (probability {0})",
"s.ac173092b87f2572": "CYP2C19 inhibition: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.db31de23c3b171fb": "CYP2C19 inhibition: no warning (probability {0})",
"s.7da6552b9c668eab": "CYP2C19 inhibition: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.d5d12608509e67ce": "CYP2C9 inhibition",
"s.2d7ae00f32ae0157": "Similarity to the CYP2C9 inhibition model",
"s.5ad2d08de3be7be5": "CYP2C9 inhibition: WARNING (probability {0})",
"s.32a87f31eecc8615": "CYP2C9 inhibition: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.caf5273be8fea8bb": "CYP2C9 inhibition: borderline (probability {0})",
"s.23ea82f362aab0cb": "CYP2C9 inhibition: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.df966ed272073b18": "CYP2C9 inhibition: no warning (probability {0})",
"s.a075aedad09b5dc8": "CYP2C9 inhibition: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.53ce2c8a601e3818": "CYP2D6 inhibition",
"s.84a249b5b1b74fe1": "Similarity to the CYP2D6 inhibition model",
"s.5acd0927c1cdc047": "CYP2D6 inhibition: WARNING (probability {0})",
"s.ab2489dff1893bb7": "CYP2D6 inhibition: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.00b8488deaa37e15": "CYP2D6 inhibition: borderline (probability {0})",
"s.6b3a3731b41b17e5": "CYP2D6 inhibition: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.87f7617c758cb4ea": "CYP2D6 inhibition: no warning (probability {0})",
"s.a21ed2084ab3691a": "CYP2D6 inhibition: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.c03f4a26f34e7eac": "CYP3A4 inhibition",
"s.755328297a5281d9": "Similarity to the CYP3A4 inhibition model",
"s.4d1b78cb9048fae3": "CYP3A4 inhibition: WARNING (probability {0})",
"s.0579c48353c6a353": "CYP3A4 inhibition: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.bda396d9d4fbb005": "CYP3A4 inhibition: borderline (probability {0})",
"s.67fca99d0985ffd5": "CYP3A4 inhibition: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.ee9ce3681634f332": "CYP3A4 inhibition: no warning (probability {0})",
"s.53c22b747b1a3ba2": "CYP3A4 inhibition: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.aac747a3a1df6a1b": "Pocket surface",
"s.b2fc44524b5401c6": "A Random Forest (Morgan fingerprint) pre-screen trained on ChEMBL bioactivity data",
"s.6fe72eaa3fd00a96": "ChEMBL {0} — ATP-dependent translocase ABCB1 (P-gp)",
"s.5701c2dc33b743f6": "ChEMBL {0} — Cytochrome P450 1A2",
"s.925588f999bcdfed": "ChEMBL {0} — Cytochrome P450 2C19",
"s.4ee80662e1b2a9c0": "ChEMBL {0} — Cytochrome P450 2C9",
"s.bfe069803a882e4e": "ChEMBL {0} — Cytochrome P450 2D6",
"s.bc0c3504f402e71e": "ChEMBL {0} — Cytochrome P450 3A4",
"s.c481be91ae395499": "ChEMBL {0} — Voltage-gated potassium channel KCNH2 (hERG)",
"s.1f55bf6414b13baa": "Unstamped stage summary",
"s.4f7eb6836ea8bacb": "It starts in the sea",
"s.266d54c4b73a4f24": "Testing molecules from the sea on a computer",
"s.19c2f8e3cf5d1723": "The marine molecule library is brought into a single form (salt clean-up, charge correction) and molecules already measured against the target are collected — the model will learn from those.",
"s.8416a2a0a996f1dc": "Donepezil co-crystal. The structure has N-glycan (NAG/FUC) chains; sugar residues are removed during ligand selection.",
"s.d4a04e4619f78064": "Natural-product likeness (NP)",
"s.9eabf91a4661d8f2": "A natural product can already be obtained from nature; a high SA score is NOT a reason to ELIMINATE, only the information that it is 'hard to synthesise, isolation may be needed'.",
"s.ae3b2271d0723655": "If direct docking was not done, the old route is used: the tables of OTHER targets' FINISHED runs are joined by molecule identity. That route is not a measurement — a candidate being there depends on its having passed that target's own screening and its own ranking, that is, on coincidence.",
"s.87016ef1232cad9d": "EGFR",
"s.ae876d6ac547f0e4": "EGFR is a receptor sitting in the glioblastoma cell's OWN membrane; for a molecule to have an effect it has to reach the tumour tissue, that is, get behind the blood-brain barrier. That is why the pre-screening is done with the barrier rule.",
"s.9422bee0d53d308c": "The compensating route that kicks in when EGFR is shut down: amplification or fusion of the MET gene is counted as a targetable glioblastoma subgroup.",
"s.af88da7affb8cfea": "The compensation route that switches on when EGFR is shut down: MET gene amplification or fusion is counted as a targetable glioblastoma subgroup.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
"s.b65e9e33eefe529b": "CANNOT BE USED AS A SCREEN — {0}% is flagged",
"s.4f599c512543c8c5": "ETKDGv3 could not generate a 3D conformer for this molecule. Docking needs a 3D structure, so it could not be docked (common for large/strained ring systems).",
"s.78ed61b9b336b271": "The extra run is a separate job: it is submitted in a Colab session with a GPU AFTER the main run has finished. The main run's results are not recomputed; they are read from the resume package on the server.",
"s.05184a7c1f84b960": "How long the extra run takes on a real GPU Colab HAS NOT BEEN MEASURED YET; that is why we give no figure for the duration.",
"s.fa9fa262e4d27a8c": "It goes through a filter",
"s.54f7d510f5d19ec4": "If you choose a start by hand and that stage's required input is NOT on disk, the run is refused before it starts at all and which file is missing is written. In a run starting from scratch only the first stage can be the start: nobody has produced the earlier stages' output.",
"s.bcda0575dfbde785": "There are NO predictions for absorption (HIA, Caco-{0}, logS), distribution (plasma protein binding, volume of distribution), excretion (clearance, half-life) or toxicity beyond what is listed; each needs its own trained model and its own data set. These DO NOT COME with ChEMBL's target-IC50 query: they are properties of the molecule, not a protein target, and most need a numeric prediction (regression), not yes/no. METABOLISM (CYP450) WAS ADDED on {1} December {2}: there is an inhibition label for five enzymes (CYP3A4, 2D6, 2C9, 2C19, 1A2) — but ONLY inhibition (drug-drug interaction); whether the molecule is BROKEN DOWN by that enzyme (being a substrate) is still not measured. BOTH ENDS OF TOXICITY were also added on {3} December {4}: liver damage (DILI) and mutation risk (Ames). Each has its own limit: DILI was trained on only {5} molecules (below the project's own criterion of {6}) and its label comes from reports in humans, so for a molecule never tried, 'not reported' does not mean 'safe'; Ames measures mutation in bacteria and DOES NOT SAY whether it causes cancer in humans. The rest of toxicity (organ toxicity other than cardiac, reproductive toxicity, long-term exposure) is still MISSING. It can be supplied with an external CSV: --external-admet.",
"s.c5b1f814c06a35e8": "Ertl P. et al., J. Chem. Inf. Model. {0}, {1}({2}), {3}-{4} (RDKit Contrib/NP_Score)",
"s.762600bd62cd1161": "Ertl P., Schuffenhauer A., J. Cheminform. {0}, {1}:{2} (RDKit Contrib/SA_Score)",
"s.de90c962ab21e102": "Interaction analysis",
"s.ec6bcdd92f00f769": "Interaction analysis: {0} poses with plip; key pocket residues (literature (1M17 numbering, erlotinib pocket)): LEU694, VAL702, ALA719, LYS721, LEU764, THR766, GLN767, MET769, LEU820, THR830, ASP831.",
"s.df8a795c6444c954": "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): GLN206, TYR435, ILE199, LEU171, TRP119, LEU164, PRO102, ILE316, CYS172, TYR326, PHE168, PHE343, TYR398, ILE198, PRO104, TYR60, LEU167, GLY205.",
"s.456d05281185dfc6": "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): GLU885, ASP1046, CYS919, ILE1044, GLU917, CYS1045, VAL848, LEU1019, VAL899, HIS1026, PHE1047, LYS868, ALA866, PHE918, VAL916, LEU1035, LEU840, LEU889, GLY922, LYS920, ILE892, ILE888, ILE1025, VAL898.",
"s.18a1bf33a204766b": "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): MET1160, PRO1158, ALA1108, ASP1222, MET1211, TYR1159, TYR1230, ILE1084, ALA1221, ARG1208, GLY1085, LEU1157, GLY1163, VAL1092, ASN1209, LEU1140, LYS1161, HIS1162, ALA1226.",
"s.592c3d663c5aa92e": "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): PHE295, SER293, TYR72, TYR337, TYR124, GLU202, TRP86, TYR341, PHE338, TRP286, HIS447, GLY448, SER203, VAL294, GLY121, PHE297, ASP74, GLY120, ARG296.",
"s.5775d77ed754460e": "Interaction lines",
"s.d7afb390a6dfade6": "Training data (ChEMBL)",
"s.b5d5c30325e603bb": "NO THRESHOLD: the label comes from the experiment itself as a BINARY value, it is not produced with a concentration threshold. THE REAL LIMIT IS ELSEWHERE: this collection holds only {0} molecules — BELOW the project's own criterion of 'at least {1} rows'. That is why a WEAK warning stands on the model card. Besides, the label comes from reports IN HUMANS, so it can only be known for drugs that have reached the market; for a molecule never tried, 'no damage reported' DOES NOT mean 'safe'.",
"s.c55489d964e024f1": "NO THRESHOLD: the label comes from the experiment itself as a BINARY value. SCOPE: the Ames test measures mutation IN BACTERIA; it DOES NOT SAY whether it causes cancer in humans. A molecule that comes out non-mutagenic can be carcinogenic, and the other way round. The test is a first screen, not the last word.",
"s.189f5c8a11e7e0e4": "THRESHOLD — The active/inactive split was made at {0} µM, and this number is a CONVENTION, not a measurement: the field has no single authoritative threshold. For hERG, {1} µM is the most common default, but some studies argue for {2} µM and no regulatory guideline fixes the threshold; for P-gp, the field's original compilation (Broccatelli {3}) uses a GAP instead of a binary threshold (inhibitor ≤ {4} µM, non-inhibitor ≥ {5} µM). If the threshold changes, the meaning of the labels changes too.",
"s.a05ae89b3b54a5a3": "WHAT THE THRESHOLD ACTUALLY MEANS, MEASURED — whether the {0} limit really corresponds to error was measured in this run. Each endpoint's test set was split in two by its similarity to the training set, and performance was computed SEPARATELY on each side. Result (ROC-AUC below the threshold / above it): Mutagenicity risk: {1} / {2}; CYP1A2 inhibition: {3} / {4}; CYP2C19 inhibition: {5} / {6}; CYP2C9 inhibition: {7} / {8}; CYP2D6 inhibition: {9} / {10}; CYP3A4 inhibition: {11} / {12}; Liver injury: {13} / {14}; hERG: {15} / {16}; P-gp: {17} / {18}. In {19} of the {20} endpoints that could be measured, performance below the threshold was LOWER. So the warning is not a guess: on chemistry it has not seen, the model really does discriminate worse. A ROC-AUC of {21} means \"no better than a coin toss\"; a figure approaching that value at an endpoint means the label carries no information for those molecules.",
"s.e84cef77782c03b7": "WHAT THE THRESHOLD ACTUALLY MEANS, MEASURED — whether the {0} limit corresponds to error IS NOT RECORDED for this run: the model cards do not carry performance on the two sides of the threshold separately, because that field was added after this run. The limit itself still holds, but it cannot be verified from this page; the honest word is \"not looked at in this run\".",
"s.4be6582a1471f452": "Past the threshold",
"s.73089c41e2816331": "The FAD cofactor is KEPT in the receptor (part of the catalytic pocket), but Vina treats the cofactor as RIGID. FAD is covalently bound to Cys397; this bond is not modelled.",
"s.463331879d532e3f": "The rankings of two runs made with different settings CANNOT be compared with each other: the consensus score is a relative score, computed against the molecules in the same run.",
"s.3966f29818bf767e": "Sources of the filter thresholds: Lipinski (rule of five) — Lipinski C.A. et al., Adv. Drug Deliv. Rev. {0}, {1}, {2}-{3} (first published {4}, Adv. Drug Deliv. Rev. {5}, {6}-{7}); QED (quantitative estimate of drug-likeness) — Bickerton G.R. et al., Nat. Chem. {8}, {9}({10}), {11}-{12} (RDKit QED); Ghose — Ghose A.K. et al., J. Comb. Chem. {13}, {14}({15}), {16}-{17} (limits taken verbatim from the ChemAxon JChem documentation, version of {18} December {19}); Veber — Veber D.F. et al., J. Med. Chem. {20}, {21}({22}), {23}-{24}; Muegge — Muegge I. et al., J. Med. Chem. {25}, {26}({27}), {28}-{29} (limits taken verbatim from the ChemAxon JChem documentation; that page gives the rule but not the citation, which is still to be verified); PAINS — Baell J.B., Holloway G.A., J. Med. Chem. {30}, {31}({32}), {33}-{34} (RDKit FilterCatalog PAINS); Brenk — Brenk R. et al., ChemMedChem {35}, {36}({37}), {38}-{39} (RDKit FilterCatalog BRENK); NIH alerts — Jadhav A. et al. / NIH MLSMR undesirable-structure list (RDKit FilterCatalog NIH); SA score (synthesis difficulty) — Ertl P., Schuffenhauer A., J. Cheminform. {40}, {41}:{42} (RDKit Contrib/SA_Score); NP score (natural-product likeness) — Ertl P. et al., J. Chem. Inf. Model. {43}, {44}({45}), {46}-{47} (RDKit Contrib/NP_Score).",
"s.974c126faba9d757": "Filters — what ELIMINATES and what only LABELS: in this run molecules were eliminated ONLY by this gate: BBB rule gate. These filters were computed but eliminated NO molecule; they only label: Lipinski (rule of five), QED (quantitative estimate of drug-likeness), Ghose, Veber, Muegge, PAINS, Brenk, NIH alerts, SA score (synthesis difficulty), NP score (natural-product likeness). The reason is a measurement: across the whole marine natural-product library ({0} molecules), the Brenk alert flags {1}% of molecules and NIH {2}%; used as eliminators they would have wiped out almost the entire library. Which labels each candidate carries is in the 'Filter labels' column of the table.",
"s.a858c7600ea9d2d2": "Filters — what ELIMINATES and what only LABELS: in this run molecules were eliminated ONLY by this gate: drug-likeness gate (Lipinski+Veber). These filters were computed but eliminated NO molecule; they only label: Lipinski (rule of five), QED (quantitative estimate of drug-likeness), Ghose, Veber, Muegge, PAINS, Brenk, NIH alerts, SA score (synthesis difficulty), NP score (natural-product likeness). The reason is a measurement: across the whole marine natural-product library ({0} molecules), the Brenk alert flags {1}% of molecules and NIH {2}%; used as eliminators they would have wiped out almost the entire library. Which labels each candidate carries is in the 'Filter labels' column of the table.",
"s.e419d42c31f32398": "A fragment-screening rule; this project is not a fragment screen ({0}% of the library passes).",
"s.561d9da68e15c016": "A GPU (a Colab session with an NVIDIA graphics card)",
"s.c7babf5d2064de29": "A Colab session with a GPU",
"s.1cbf5361919873fd": "A session with a GPU",
"s.0f186037eee903cf": "The programs and data files that are needed are downloaded. On the first run this takes a while; on later runs almost no time at all.",
"s.21e603ea0c9cbe78": "Everything else is a LABEL: PAINS, Brenk, NIH, Ghose, Muegge, QED, the SA/NP scores and the nine ADMET endpoints eliminate no molecule, they are only written beside it.",
"s.528a864e9f76230a": "What remains is a list of candidates",
"s.0efb5dd31582a20b": "Ghose",
"s.cbae6c423b6c3574": "Ghose A.K. et al., J. Comb. Chem. {0}, {1}({2}), {3}-{4} (the limit values were taken verbatim from the ChemAxon JChem document, version of {5} December {6})",
"s.ffe22e9defb7e059": [
"The input had ",
{
"b": "{0}"
},
" ligands (the positive control is not part of the library and is not in the ledger). ",
{
"b": "{1}"
},
" were docked and appear in this page's results table; of these, ",
{
"b": "{2}"
},
" made the top-{3} shortlist. ",
{
"b": "{4}"
},
" ligands were never docked. The table below gives the reason for each group. ",
{
"b": "No ligand dropped out silently:"
},
" each one is listed here with its reason."
],
"s.6d3803f64e265cd4": "Glioblastoma / EGFR marine natural-product screen — OnkoSilico",
"s.89113be2634bbbc0": "Glioblastoma / VEGFR2 marine natural-product screen — OnkoSilico",
"s.03cbffdcd215e874": "Glioblastoma / c-MET marine natural-product screen — OnkoSilico",
"s.36dd87ce83c88804": "Glioblastoma is a densely vascularised tumour; bevacizumab, which cuts the vessel signal, extends progression-free survival in GBM. LIMIT: it does not extend overall survival.",
"s.9868faa40bab4216": "Glioblastoma is a heavily vascularised tumour; bevacizumab, which cuts the vessel signal, prolongs progression-free survival in GBM. LIMIT: it does not prolong overall survival.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
"s.ddfbdc9849938e5a": "The growth signal most often altered in glioblastoma: amplification or mutation of the EGFR gene is common. LIMIT: to date, drugs targeting EGFR have not extended survival in GBM.",
"s.96744b620dadcf90": "The growth signal most often altered in glioblastoma: EGFR gene amplification/mutation is common. LIMIT: drugs targeting EGFR have not prolonged survival in GBM so far.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
"s.6e4b65158d0f8fcd": "The targetable end of the cell-cycle pathway that is often broken in glioblastoma: loss of CDKN2A / amplification of CCND2 and CDK4-CDK6. Designing a brain-penetrant CDK4/{0} inhibitor targets this pair; CDK2 is deliberately kept as an ANTI-TARGET in that design.",
"s.571dee276949f47f": "The other end of the cell-cycle pathway that is often broken in glioblastoma: loss of CDKN2A / amplification of CCND2 and CDK4-CDK6. CDK4 is the member of the pair most often amplified in GBM.",
"s.e720ba43faa66703": "Role in glioblastoma",
"s.5adfa8f7d47e4fff": "Temozolomide, the standard chemotherapy for glioblastoma, leaves damage in DNA; PARP1 repairs that damage. PARP1 inhibitors have been taken into clinical trials in glioblastoma to increase temozolomide's effect.",
"s.153701222ef7375e": "Figures",
"s.340126da21ce2c82": "UNRELIABLE — on its own {0}% of the library passes",
"s.192282b0a809dcd4": "Download the image as PNG",
"s.f937fa9d0552f9e1": "Safety screen (off-targets)",
"s.69e746953202f571": "Preparation",
"s.97db1edd47501cc5": "Target",
"s.75e04189d5307035": "The blood-brain barrier rule gate is applied even if the target is not brain-related.",
"s.59262f9a8acb23c6": "Lipinski + Veber is applied instead of the blood-brain barrier gate even if the target is brain-related.",
"s.2064a9bae087e41a": "Target: human EGFR kinase domain — ChEMBL {0}, PDB 1M17, co-crystal ligand AQ4. Ligand source: CMNPD (marine natural products).",
"s.43689eb8759f472c": "Target: human VEGFR2 (KDR) kinase domain — ChEMBL {0}, PDB 4ASD, co-crystal ligand BAX (ChEMBL name: Vascular endothelial growth factor receptor {1}). Ligand source: CMNPD (marine natural products).",
"s.e47a1fcee6b24c28": "Target: human acetylcholinesterase — ChEMBL {0}, PDB 4EY7, co-crystal ligand E20 (ChEMBL name: Acetylcholinesterase). Ligand source: CMNPD (marine natural products).",
"s.8b83a2a89a8ad502": "Target: human c-MET (HGF receptor) kinase domain — ChEMBL {0}, PDB 2WGJ, co-crystal ligand VGH (ChEMBL name: Hepatocyte growth factor receptor). Ligand source: CMNPD (marine natural products).",
"s.ef5b3923bb11b8fb": "Target: human monoamine oxidase B — ChEMBL {0}, PDB 2V5Z, co-crystal ligand SAG (ChEMBL name: Amine oxidase [flavin-containing] B). Ligand source: CMNPD (marine natural products).",
"s.bf89ac3649c84358": "Predicting which ones fit the target",
"s.1944ab45db0250ed": "Docking to the target",
"s.adf78ce14768f189": "Target-specific limit: 2WGJ = X-ray structure of crizotinib (PF-{0}) bound to the c-MET kinase domain, {1} A. The co-crystal ligand (VGH) IS the reference drug, so the comparison threshold is at its most reliable for this target. The structure is in a DFG-in / autoinhibited-like conformation; it is not suitable for type-II MET inhibitors. In GBM, MET amplification is rarer than EGFR — it makes more sense as a secondary target in the polypharmacology overlap.",
"s.688bf487248516b7": "Target-specific limit: Donepezil co-crystal. The structure has N-glycan (NAG/FUC) chains; sugar residues are removed during ligand selection.",
"s.6bfa7d6e7227a5cc": "Target-specific limit: the FAD cofactor is KEPT in the receptor (part of the catalytic pocket), but Vina treats the cofactor as RIGID. FAD is covalently bound to Cys397; this bond is not modelled.",
"s.e22f09ff70ba267f": "Target-specific limit: the co-crystal ligand is sorafenib (BAX), type-II (DFG-out) binding mode. The type-II pocket is open only in this conformation; results are conditional on this structure. AXITINIB is used as the reference drug (an approved VEGFR2 inhibitor, also type-II); so the reference is NOT the co-crystal ligand ITSELF. Axitinib is docked into this structure and used as the comparison threshold.",
"s.09d3d7e5d46c6eb5": "Target-specific limit: the project's validated default target: redocking RMSD {0} A, {1} receptor atoms / {2} residues.",
"s.2e8fbdb544fd9b39": "Choose a target; the result below changes on the same page. You are not going anywhere else.",
"s.99f85c689a3dc5c6": [
"A marine natural-product virtual screening ",
{
"b": "tool"
},
" with a selectable target. Its first target is glioblastoma."
],
"s.ecd0250eff247b82": "The target's own gate (recommended)",
"s.bc756dea5bb68a1e": "Each candidate molecule is tried in thousands of different poses in the target protein's pocket, and the lowest-energy placement is found. This is the longest step of the run.",
"s.70bd952734d76507": "What happened to each ligand",
"s.e1a4c98822286d64": "A GATE is applied to every molecule. If the target is brain-related, whether the molecule can cross the blood-brain barrier is checked; if not, whether it resembles a drug taken by mouth. A molecule that does not pass the gate goes no further in this run.",
"s.3502c0c68d96d28a": "Every off-target is measured with its own control drug, and the control is docked in the SAME run; if the control does not dock, NO warning is produced for that target and the reason is written (saying 'clean' with an invented threshold is worse than not looking).",
"s.79bde9757e2c3e75": "What will you find in every article?",
"s.5b43b3becefb77dc": "A marker of hypoxia: high CA IX in glioblastoma has been found to be associated with short survival. The enzyme keeps the acid balance in the parts of the tumour left without oxygen.",
"s.3d8040b4fd5b0b88": "Jadhav A. et al. / the NIH MLSMR unwanted-structure list (RDKit FilterCatalog NIH)",
"s.2a799ce96576e1b9": "SWITCHED OFF (the user did not want this test)",
"s.d257031fa8e5942f": "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — ache: {0} / {1}, maob: {2} / {3}. {4} / {5} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. {6} candidates were measured on only some of them. Each candidate's own status is in the 'Off-target screen' column of the table.",
"s.81b1a0467b891a5a": "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — ache: {0} / {1}. {2} / {3} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. Each candidate's own status is in the 'Off-target screen' column of the table.",
"s.08a108c6476f4d2e": "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — maob: {0} / {1}. {2} / {3} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. Each candidate's own status is in the 'Off-target screen' column of the table.",
"s.64cc691170cb1495": "SCOPE: what is measured is INHIBITION (drug-drug interaction), NOT whether the molecule is BROKEN DOWN by this enzyme; being a substrate is a different kind of experiment and is not in this query. THRESHOLD: {0} µM, the established default in binary CYP inhibition classification. NOT an authoritative or regulatory threshold: a convention, not a measurement.",
"s.be329a208f268634": "SCOPE: what is measured is INHIBITION (drug-drug interaction), NOT breakdown. THRESHOLD: {0} µM, the established default in binary CYP inhibition classification; not an authoritative threshold, a convention.",
"s.d39919bb6f079633": "PARTLY — {0}% passes",
"s.001a2b13979dfa0b": "PARTLY — which is why {0} violation is allowed",
"s.e63620b0307da8b6": "PARTLY — macrocycles fail unfairly because of their flexibility",
"s.a5471723c5baeeb3": "Blood-brain barrier gate (chosen by hand)",
"s.5a12e5b46b0989e2": "The blood-brain barrier gate has two parts: first the RULE gate (the limits below), then the probability given by a learned classifier.",
"s.1cdd0fbe5af65914": "A test that is switched off DOES NOT mean \"clean\": that question is simply never asked. The result page writes every switched-off test as \"SWITCHED OFF\", not as \"no warning\".",
"s.556a74869b7e6b5c": "Gate",
"s.2cd842860ed4863e": "NO gate — let no molecule be eliminated",
"s.79675a0b467a63bb": "Liver damage (DILI)",
"s.56675da045335d34": "Liver injury (DILI) label",
"s.cc7ff8b44349ca38": "Similarity to the liver injury (DILI) model",
"s.060e646e8094e116": "Liver injury (DILI): WARNING (probability {0})",
"s.75a92b9645a69906": "Liver injury (DILI): WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.51f77414a14b4714": "Liver injury (DILI): borderline (probability {0})",
"s.fc1f12b0ad92ec64": "Liver injury (DILI): borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.565f480546cf3805": "Liver injury (DILI): no warning (probability {0})",
"s.bc7955d9475db635": "Liver injury (DILI): no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.df594a04ffa713b4": "If a card says \"Off-target screen: not measured\", that does NOT mean the molecule has no side effect; it means that measurement was not made in this run.",
"s.ec7969f456f1a010": "Comparison drug",
"s.ce62b81658b6083c": "Candidates that scored better than the comparison drug",
"s.6003719029bb8956": "Vina score of the comparison drug (kcal/mol)",
"s.33c5e86f41cf1d5f": "The gate written for that target in the catalogue is applied: the blood-brain barrier gate on brain-related targets, the drug-likeness gate (Lipinski + Veber) on the others. Which gate was chosen and why is written in the target's own justification.",
"s.2203e53d2ce27269": "Sources",
"s.9c07883bf4e35ce3": "Try it with your own molecule",
"s.a7b295eb2189f8cb": "Screen your own molecule ▷",
"s.952cbbc7f7a13dff": "The route for screening your own molecule is new; so far it has been tried end to end with only {0} molecules.",
"s.12a834e46528a504": "The co-crystal ligand is sorafenib (BAX), type-II (DFG-out) binding mode. The type-II pocket is open only in this conformation; results are conditional on this structure. AXITINIB is used as the reference drug (an approved VEGFR2 inhibitor, also type-II); so the reference is NOT the co-crystal ligand ITSELF. Axitinib is docked into this structure and used as the comparison threshold.",
"s.a00c6f8bbdaea3f3": "Code working tree",
"s.b6148fdf675dcf3f": "Consensus Z",
"s.c53af3895f105d5d": "The consensus score is the weighted AVERAGE of the component Z-scores (not the sum; a row with a missing component is not penalised). Components used: aktivite_tahmini(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).",
"s.dbbad9fdc630c581": "The consensus score is the weighted AVERAGE of the component Z-scores (not the sum; a row with a missing component is not penalised). Components used: chemprop_pred(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).",
"s.30f00dd3ffc08f5b": "Articles topic by topic, with sources. Articles published so far: {0}.",
"s.26655246f98b9b44": "Articles topic by topic, with sources. The first ones are being written.",
"s.ee4d19143706f93c": "Run platform",
"s.81506d7bb1eee163": "Run date",
"s.8b19bd3988bb5989": "The run's outcome is written as a single page: which molecules, in what order, by what measure — and what could not be done. The structures of the first candidates are also drawn here (a flat diagram; not how they sit in the protein).",
"s.8a4a55f680b7ff82": "The real drug from the crystal",
"s.73219f10300862fc": "Library",
"s.e0e42dd94f8b5b9d": "A sanity check confirming that our library really is natural products. Measured: {0}% is >= {1}.",
"s.1b2d7ce930d9a919": "Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4}; van Tellingen et al. {5}, Drug Resist Updat {6}:{7}-{8}, doi:{9}/j.drup.{10} (both on PubMed)",
"s.6380936ef2ddce18": "Ligand source",
"s.35e16eaba1879513": "Linux-{0}-{1}-Microsoft-x86_64-with-glibc2.{2} — source: stage {3} (docking) summary",
"s.c764559683818218": "Lipinski (the rule of five)",
"s.ba5a9a8a41011ef8": "Lipinski C.A. et al., Adv. Drug Deliv. Rev. {0}, {1}, {2}-{3} (first published {4}, Adv. Drug Deliv. Rev. {5}, {6}-{7})",
"s.f3e773e3ea42139b": "a narrower form of Lipinski: the physicochemical range of known drugs (derived from {0} compounds)",
"s.f463ae1382a2fb63": "MAO-B",
"s.7dd8746f67321cf7": "Not docked because it did not make the top slice of the ML pre-screen. Its predicted score is in the ledger.",
"s.a7b0e85ef20821e2": "OUTSIDE THE MODEL'S TRAINING CHEMISTRY",
"s.7d9f4245c62f6895": "MW<={0}, cLogP<={1}, HBD<={2}, HBA<={3}; at most {4} violation",
"s.f529e9afd9c94587": "The model's measured performance (ROC-AUC, training/test counts, usability) is written in each run's OWN provenance: in the full report on the \"Results\" tab and in the package you download. We write no fixed number here, because that number belongs to the moment the model was trained.",
"s.81b6b80a56536d00": "Can the molecule inhibit CYP1A2?",
"s.521e1dc479567626": "Can the molecule inhibit CYP2C19?",
"s.ac867a0969ccbc59": "Can the molecule inhibit CYP2C9? This enzyme metabolises drugs with a narrow safety margin, so even a small interaction can change the outcome.",
"s.c09b1279d258aa05": "Can the molecule inhibit CYP2D6? This enzyme's activity varies greatly from person to person for genetic reasons, so the same dose can give different results in different patients.",
"s.ec8dc6306c993c18": "Can the molecule slow the breakdown of other drugs by inhibiting CYP3A4? This enzyme metabolises the largest share of human drugs, so it is the isoform with the widest interaction risk.",
"s.f48628b9d9df319d": "Can the molecule cause a mutation in DNA? The Ames test is the standard first screen for this question and is required in regulatory filings.",
"s.df633448a8ea9c14": "Could the molecule be pumped back out of the brain?",
"s.32399f9278324712": "Could the molecule carry a risk for heart rhythm?",
"s.fadb9bb0e5f46036": "Can the molecule damage the liver? This is one of the most common reasons projects stop in drug development, and it matters at the high doses given to reach the brain.",
"s.cb3b6c490fa1d2e5": [
"Molecule data come from CMNPD (CC BY-NC-SA {0}, no commercial use) and ChEMBL (CC BY-SA {1}). The citations are at the bottom of the ",
{
"x": 0
},
" page."
],
"s.93ea5a4b973033b3": "Molecule:",
"s.b325fd1eb56a8c24": "Molecules",
"s.96bf25ee1d8d097a": "Preparing the molecules",
"s.2ee7a6df44299daf": "Screen your molecule",
"s.05ef4e6b9539406b": "Muegge",
"s.dcc61b1faf6835ff": "Muegge I. et al., J. Med. Chem. {0}, {1}({2}), {3}-{4} (the limit values were taken verbatim from the ChemAxon JChem document; that page gives the rule but no source citation, and the citation is still to be verified)",
"s.4ba94118111fab5c": "Mutation risk (Ames)",
"s.aea653bfddd5daaf": "Similarity to the mutation risk (Ames) model",
"s.27761ddd6c009355": "Mutation risk (Ames): WARNING (probability {0})",
"s.9ff28d8146db5be5": "Mutation risk (Ames): WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.80b33bab3cf90853": "Mutation risk (Ames): borderline (probability {0})",
"s.0f6fe1a3193c9ac3": "Mutation risk (Ames): borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.ca1ccca2d4115a86": "Mutation risk (Ames): no warning (probability {0})",
"s.91c744ea45c25a56": "Mutation risk (Ames): no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.97d5667280279c82": "NIH alerts",
"s.d2491f1b14acb60b": "NIH's list of unwanted structures in screening libraries (reactive and interfering groups)",
"s.9b1f47501a05554e": "NP score (natural-product likeness)",
"s.8203a6b39791a19b": "Neurological side-effect check",
"s.20ea45f3b2c60f8b": "OnkoSilico is a research tool. Its results are computer predictions; they are not a treatment and do not replace a doctor's advice.",
"s.fbafae7409ffc762": "OnkoSilico — marine natural-product virtual screening",
"s.c12b4cdbc87ef6f3": "OnkoSilico is a tool that predicts whether molecules found in sea creatures could bind to proteins involved in cancer. Its first focus is glioblastoma, a type of brain cancer.",
"s.a94cab64923d32f0": "OnkoSilico: testing molecules from the sea on a computer",
"s.814b0cf91847732d": "P-gp",
"s.c0b14236f39ed8f8": "Similarity to the P-gp model",
"s.36f7f34cde27772a": "P-gp: WARNING (probability {0})",
"s.361a169875aee93a": "P-gp: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.ec2fc15ae086406c": "P-gp: borderline (probability {0})",
"s.a7af1ef29ade769c": "P-gp: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.84612fc3d62d34ab": "P-gp: no warning (probability {0})",
"s.5a399b0b164bf37b": "P-gp: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.01344ff26089d2d6": "PAINS",
"s.5511357b0e5c69cb": "PARP1",
"s.0c6640812a6bdda5": "PDGFRA",
"s.1546d430cbecb67a": "PDGFRA is a kinase sitting in the tumour cell's own membrane; to have an effect a molecule has to get behind the barrier, which is why the barrier gate is on.",
"s.b1868c03e773841b": "PLIP interaction analysis (+ CNN if a GPU is present)",
"s.2902daefaacf44b7": "THE POSITIVE CONTROL'S BBB NUMBER IS NOT A PREDICTION — this run's control ({0}) is INSIDE the BBB model's training data: its similarity to the most similar training molecule is {1}, i.e. the very same molecule is there. Expected for an approved drug, but the consequence is: the control's BBB probability may come from the model's MEMORY, while the candidates' cannot. So the BBB numbers in the table should not be compared directly between the control and the candidates. The reference comparison on the docking and consensus side is not affected: what is measured there is binding, not BBB.",
"s.546b3ff51ff44191": "Positive control",
"s.ec7c77ccab5a4e6e": "The project's validated default target: redocking RMSD {0} A, {1} receptor atoms / {2} residues.",
"s.4d2662968ae28c44": "It is docked into the protein",
"s.bfc9edf443770bf0": "Protocol validation: redocking of the co-crystal ligand RMSD = {0} Å (threshold {1} Å) → PASSED. This shows the docking setup can reproduce the known pose.",
"s.1814fbedd1848a51": "QED (quantitative estimate of drug-likeness)",
"s.07f7a28d8708f729": "Random Forest (on Morgan fingerprints)",
"s.62017dd44d01593e": "Random seed",
"s.0c6ba585afc563b5": "Redocking RMSD",
"s.d8ad1723defca0ab": "Reference threshold: {0} (clinical reference drug, {1}) = -{2} kcal/mol. {3} / {4} of the marine candidates bind ABOVE this threshold (more negative affinity). The “Difference from reference” column in the table is the candidate's difference from the threshold: negative = better than the reference. Rows above the threshold are marked with ★.",
"s.e712ffb3f5e9f3b3": "Reference drug threshold",
"s.51640bf446b18158": "Download the receptor as PDB",
"s.2caaeba83c38a098": "Residue names",
"s.c064ea09c9bdf26d": "SA score (synthesis difficulty)",
"s.51e6cfb710ae159f": "LIMIT — THIS LIBRARY IS NOT CHEMISTRY THE MODELS KNOW. All models were trained on ChEMBL's mostly SYNTHETIC medicinal chemistry; marine natural products are structurally far from it. Measured in this run — Mutation risk: {0} / {1} molecules ({2}%) are outside the model's training chemistry, median similarity to the most similar training molecule {3}; highest probability in this run {4}, candidates past the warning threshold {5}. CYP1A2 inhibition: {6} / {7} molecules ({8}%) are outside the model's training chemistry, median similarity to the most similar training molecule {9}; highest probability in this run {10}, candidates past the warning threshold {11}. CYP2C19 inhibition: {12} / {13} molecules ({14}%) are outside the model's training chemistry, median similarity to the most similar training molecule {15}; highest probability in this run {16}, candidates past the warning threshold {17}. CYP2C9 inhibition: {18} / {19} molecules ({20}%) are outside the model's training chemistry, median similarity to the most similar training molecule {21}; highest probability in this run {22}, candidates past the warning threshold {23}. CYP2D6 inhibition: {24} / {25} molecules ({26}%) are outside the model's training chemistry, median similarity to the most similar training molecule {27}; highest probability in this run {28}, candidates past the warning threshold {29}. CYP3A4 inhibition: {30} / {31} molecules ({32}%) are outside the model's training chemistry, median similarity to the most similar training molecule {33}; highest probability in this run {34}, candidates past the warning threshold {35}. Liver injury: {36} / {37} molecules ({38}%) are outside the model's training chemistry, median similarity to the most similar training molecule {39}; highest probability in this run {40}, candidates past the warning threshold {41}. hERG: {42} / {43} molecules ({44}%) are outside the model's training chemistry, median similarity to the most similar training molecule {45}; highest probability in this run {46}, candidates past the warning threshold {47}. P-gp: {48} / {49} molecules ({50}%) are outside the model's training chemistry, median similarity to the most similar training molecule {51}; highest probability in this run {52}, candidates past the warning threshold {53}. So for almost all these candidates the models are predicting on terrain they do not know (EXTRAPOLATION). The practical consequence: a low probability or a \"no warning\" label does NOT mean the molecule carries NO risk — it only means the model cannot speak with confidence. The similarity column in the table shows this distance for each candidate; below {54} counts as \"outside the training chemistry\", and this limit was not invented but measured (the median similarity within the training set itself is {55}–{56}). The real decision is made by experiment: patch-clamp for hERG, a cellular transport assay for P-gp.",
"s.e3787e67ca1b43f7": "LIMIT — Filters deliberately NOT ADDED and why: egan: its numerical limit (PSA {0} / logP {1}) could not be verified in an accessible source; Egan's original method is an ellipse, not a box. A threshold whose source cannot be shown is not added. lead_likeness: the documented version needs LogD at pH {2}; LogD cannot be computed reliably with open-source tools (the same limit as full CNS-MPO). Also only {3}% of the library passes: the rule is for starting molecules. rule_of_3: a fragment-screening rule; this project is not a fragment screen ({4}% of the library passes). admet_kalan: there are NO predictions for absorption (HIA, Caco-{5}, logS), distribution (plasma protein binding, volume of distribution), excretion (clearance, half-life) and toxicity (DILI, Ames); each needs its own trained model and its own dataset. These do NOT come with ChEMBL's target-IC50 query: they are molecular properties, not protein targets, and most need a numerical prediction (regression), not yes/no. METABOLISM (CYP450) was ADDED on {6} December {7}: there is an inhibition label for five enzymes (CYP3A4, 2D6, 2C9, 2C19, 1A2) — but ONLY inhibition (drug-drug interaction); whether the molecule is BROKEN DOWN by that enzyme (being a substrate) is still not measured. BOTH ENDS OF TOXICITY were ADDED on {8} December {9}: liver injury (DILI) and mutation risk (Ames). Each has its own limit: DILI was trained on only {10} molecules (below the project's own {11} criterion) and its label comes from reports in humans, so for a never-tested molecule 'not reported' does not mean 'safe'; Ames measures mutation in bacteria and does NOT SAY whether it causes cancer in humans. The rest of toxicity (organ toxicity other than the heart, reproductive toxicity, long-term exposure) is still MISSING. It can be supplied as an external CSV: --external-admet. This list is written to make visible the difference between 'we did not look' and 'we decided not to look, and here is why'.",
"s.3d12b1a4a7138b62": "LIMIT — These are COMPUTATIONAL predictions. No compound has been tested experimentally. Docking scores are not binding free energies and correlate weakly with experimental activity. Suggested next step: MD ({0}-{1} ns) + MM/PBSA and target-appropriate biochemical/cellular assays.",
"s.6f1194f2d5674600": "LIMIT — CNN rescoring was NOT DONE (--skip-gnina). The ranking was built from the Vina score, the Random Forest prediction and the ADMET components; deep-learning pose rescoring is not in this version.",
"s.1a1095723f9f0b9a": "LIMIT — The target's ChEMBL ID could NOT BE VERIFIED online (no network access). The training data were assumed to belong to this protein; the source was not asked.",
"s.a4a6be0d89449ed1": "LIMIT — Off-target binding is a WARNING, not a verdict: selectivity is measured by experiment. Because Vina scores cannot be compared directly across different receptors, the criterion is not absolute kcal/mol but the difference from each target's OWN reference.",
"s.1f5bfc7e24c1019c": "LIMIT — “BINDS better than the reference” does not mean “a better DRUG than the reference”. The Vina score does not measure selectivity, blood-brain barrier crossing, pharmacokinetics or toxicity; it is conditional on a single structure and a rigid-receptor assumption.",
"s.574048bf17a07b0f": [
"The page is split into five tabs; ",
{
"b": "no section was removed"
},
", it was only divided. If the tabs do not work (the script did not load), everything is shown one below the other."
],
"s.16f018c0e760d864": "Machine that produced the page",
"s.fecf764fd0e907ef": "Its numeric limit (PSA {0} / logP {1}) could not be verified in an accessible source; Egan's original method is an ellipse, not a box. A threshold whose source cannot be shown is not added.",
"s.2ee1d357ed944557": "Synthesis difficulty (SA)",
"s.23c65e81377d07c9": "The selected molecules are fitted into the target protein's pocket on a computer, and each one gets a score.",
"s.edc59077ca3fe9f7": "Last reviewed: {0}",
"s.d07d73dd274e36b5": "Latest articles",
"s.8959f20126f8fec1": "Next article",
"s.28e0701d00dba3ad": "Result page",
"s.b1250faf4bd7c05f": "Writing the result page",
"s.7973c18d86f68f79": "Compounds in the results table",
"s.5d49e7d6f7868004": "Results",
"s.229ecdca705b8132": "An ordinary (CPU) Colab session",
"s.3daaae3558128455": "Ranking",
"s.b21ce4992e07fcf5": "It does NOT change the ranking: it only adds a label and a ⚠ mark. No candidate is deleted.",
"s.45346e64c8be5cd6": "SCREENING — the best {1} of {0} molecules",
"s.21ab5823091dc50b": "CEILING — After the correction above there are NO conflicting rows LEFT in the test set, so the highest achievable accuracy is {0}%. NOTE: this rise is NOT an improvement of the model; it happened because labels were harmonised and undecidable rows were removed. Before the correction the ceiling on this test set was lower and there were rows where the model was bound to be wrong. The performance numbers below were measured on the corrected data; they cannot be compared directly with the numbers of runs before the correction.",
"s.93f11678dadaa01c": "The TDC 'AMES' collection (Xu et al. {0} Ames mutagenicity collection), from scikit-fingerprints' Hugging Face mirror",
"s.a76b99c9185a3a31": "The TDC 'DILI' collection (Xu et al. {0}; data from the US FDA's National Center for Toxicological Research), from scikit-fingerprints' Hugging Face mirror",
"s.044eba1efadf71b8": "Prediction",
"s.e9e2d19b9fcadf83": "The screen was run for this target. Everything below is that run's own record; the numbers were not recomputed.",
"s.718f9cc88c87cb92": "The screen was run for these targets.",
"s.abb6e51bca7ea793": "You set up the screen here; the computation runs in your own free Google Colab account.",
"s.79350b383d7762c0": "Molecules screened",
"s.5880f0e12b91cfe5": "Draft preview. This article is not published.",
"s.7638a47d7c45c89d": "Single articles",
"s.95372058b4a0729a": "Reproducibility: the link in the strip above runs the same code and the same protocol with your own molecules in Google Colab (on your own free quota). It is the same workflow that produced the numbers on this page; the only difference is that the ligand library is the molecules you provide.",
"s.7027eb378595346f": "WARNING",
"s.0b2d1a48e507623c": "SUITABLE — it flags {0}% of the library",
"s.5637edcdb98185c1": "VEGFR2",
"s.30a1a6a905f29a91": "VEGFR2 works on the blood-facing surface of the ENDOTHELIAL cell lining the tumour vessel; a molecule does not have to cross into brain tissue to reach its target. Bevacizumab, which cuts the vessel signal in glioblastoma, is an ANTIBODY — antibodies cannot cross an intact barrier effectively (van Tellingen et al. {0}) — and it extends progression-free survival all the same (Le Rhun et al. {1}); so this target is reachable from the blood side. The sentence drawing that conclusion from the two facts is THE PROJECT'S OWN INTERPRETATION; the sources give the facts separately. LIMIT: the barrier leaks at the tumour's core but resembles an intact barrier at the edge where the tumour spreads (van Tellingen et al. {2}); this gate DOES NOT mean the barrier is unimportant, and candidates' crossing into the brain IS NOT MEASURED for this target.",
"s.9bbaa645f9e4b0ed": "Veber",
"s.482162ac7d02b686": "Veber D.F. et al., J. Med. Chem. {0}, {1}({2}), {3}-{4}, doi:{5}/jm020017n (PubMed {6})",
"s.c6db5add8a2a9fa5": "Exceeded the Vina time limit. Common for flexible molecules with many rotatable bonds; to raise the limit: --vina-timeout",
"s.150a3cc11a5ae75d": "WSL2",
"s.5750b3d73d90998f": "Wen et al. {0}, Lancet Oncol {1}({2}):{3}-{4} (ROAR phase {5}), doi:{6}/S1470-{7}({8}){9}-{10} (PubMed)",
"s.46d95000ea727c7c": "A SIDE-EFFECT target: MAO-B works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
"s.749a3499d0b43149": "A SIDE-EFFECT target: acetylcholinesterase works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
"s.e4495fe1a797a1fd": "NOT DONE",
"s.984d9f2f24b8bfcf": "Only those binding better than the reference",
"s.e5242d9eed6313a4": "Only the PRE-SCREENING GATE eliminates: the blood-brain barrier gate if the target is brain-related, the drug-likeness gate (Lipinski + Veber) if not.",
"s.afb6f98307eaf383": "Side-effect check / AChE marine natural-product screen — OnkoSilico",
"s.94574d3ec74aeb40": "Side-effect check / MAO-B marine natural-product screen — OnkoSilico",
"s.a4714642d8ef9ae4": "Off-target screen: ache, maob. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
"s.c7a695f7754eadbf": "Off-target screen: ache. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
"s.2d361f6f81d9c80f": "Off-target screen: maob. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
"s.78208697718a1417": "Off-target screen",
"s.40597d969f7180f0": "The off-target screen docks the candidates DIRECTLY into the off-targets (AutoDock Vina, CPU — no GPU needed) and compares each candidate with that target's own control drug.",
"s.c60302dddadc2545": "Off-target screen: partly measured",
"s.f0603805ded66079": "Off-target screen: measured — clean",
"s.8c77de6de2458d2d": "Off-target screen: not measured",
"s.5b7793910de22645": "Off-target warning",
"s.8c73bd162ef56368": "Direct docking to off-targets",
"s.dd99127b0bf3b543": "Structures",
"s.86a73906d40ddf04": "Published articles will be listed here. Until then, the example results show what a real screen looks like.",
"s.63eccddb5038274b": "Re-score",
"s.c1b94e1c6c4e4654": "Re-scoring the poses",
"s.fb809a002cc809e8": "Docked, but did not make the final ranking table.",
"s.29fdf6f6833cd7d2": "Docked",
"s.31c859e50724e6f1": [
"Among the docked poses, the stereochemistry specified in the input was preserved in ",
{
"b": "{0}"
},
" poses and changed in ",
{
"b": "{1}"
},
". A pose whose stereochemistry changed is not discarded; it is flagged in the ",
{
"k": "poz_stereo"
},
" column."
],
"s.0d74e81a7f5c5f3e": "Docking",
"s.97bc6601b6f6d441": "Docking is the longest step, so the run gets markedly longer. Not being eliminated does not mean 'suitable': the question the gate asks is simply never asked.",
"s.bbfa92fb8860b0bb": "Docking time limit",
"s.65cdeef1ce9d407d": "Method and limits",
"s.673d2cff53928197": "passage through the gut when taken by mouth; penalises the molecule's flexibility and polar surface",
"s.9f6e05bfa3c09237": "absorption in drugs taken by mouth; the most common drug-likeness criterion",
"s.8b6b2f6add68659e": "stage",
"s.093bc1fb684c3a03": "stage {0} (data preparation), {1} (screening) — these files do not carry the pipeline's stamp (_stage/_timestamp); they may have been written by hand or left over from another run, and the numbers taken from them may not describe this run",
"s.99c57129bc38d659": "not stated in this run's record",
"s.1f0056fba4339eeb": "not in this run's record; today's default {0} s — no ligand exceeded it",
"s.c67d9df28e001aac": "not in this run's record; today's default {0} s — {1} ligand exceeded it and was NOT DOCKED (CMNPD15870); it is in the ledger with its reason and did not enter stages {2}-{3}",
"s.19a056f1ca2694d9": "c-MET",
"s.85feeac7d47c11af": "c-MET is a receptor sitting in the glioblastoma cell's OWN membrane; to have an effect a molecule has to get behind the barrier, which is why the barrier gate is on. LIMIT: the reference drug crizotinib's own brain penetration is also limited (see the target's note), so the threshold is affected by that limit too.",
"s.1e4c8f058dc971c1": "there were uncommitted changes",
"s.9099ea7c514ec15e": "de Gooijer et al. {0}, Mol Pharm {1}({2}):{3}-{4}, doi:{5}/acs.molpharmaceut.8b00742; Staniszewska et al. {6}, Clin Cancer Res {7}({8}):{9}-{10}, doi:{11}/{12}-{13}.CCR-{14}-{15} (both on PubMed)",
"s.22d4ece135653b41": "structures that look falsely 'active' in experiments (interfering dyes, chelators, reactives)",
"s.d860109358ae582b": "natural-product likeness: how much the molecule looks like a 'natural product' (roughly between -{0} and +{1})",
"s.3e1069aa9d265286": "NO threshold — used as a score",
"s.445f5f0db7ea5fe5": "safety",
"s.65761c51e0e3ca09": "hERG",
"s.9a25eeae519031d8": "Similarity to the hERG model",
"s.038d9374087ed796": "hERG: WARNING (probability {0})",
"s.f335f1d02e6d5146": "hERG: WARNING (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.9fa62e52811ff84c": "hERG: borderline (probability {0})",
"s.b8714f5a3ecea85c": "hERG: borderline (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.81edc88b207fde3b": "hERG: no warning (probability {0})",
"s.f66aa1c3cd7a99ab": "hERG: no warning (probability {0}) — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour {1}); this prediction is an extrapolation, not a reassurance",
"s.3a6e708e089581ce": "drug-likeness gate (Lipinski+Veber)",
"s.252e8008964649b4": "drug / non-drug separation; unlike Lipinski it also looks at the molecule's scaffold diversity",
"s.be71f7366698fbd6": "drug-likeness",
"s.271cf2527aa169e2": "drug-likeness gate (Lipinski+Veber)",
"s.32e50e0504ce2d75": "human ABL1 tyrosine kinase domain",
"s.77789df022368de2": "human BRAF V600E kinase domain",
"s.9570ec949970e8a2": "human EGFR kinase domain",
"s.9fd9e9fbb2944863": "human EGFR kinase domain — ChEMBL {0}, PDB 1M17, co-crystal ligand AQ4",
"s.0298ba257a20df65": "human PARP1 catalytic domain",
"s.b49f807086a42d0a": "human PDGFRA kinase domain",
"s.5779ff0a51cea9d4": "human VEGFR2 (KDR) kinase domain",
"s.3361aa017e9ffa4d": "human VEGFR2 (KDR) kinase domain — ChEMBL {0}, PDB 4ASD, co-crystal ligand BAX (ChEMBL name: Vascular endothelial growth factor receptor {1})",
"s.7cb791cf2ee5fcaf": "human acetylcholinesterase",
"s.947e8e9fcb6e51c7": "human acetylcholinesterase — ChEMBL {0}, PDB 4EY7, co-crystal ligand E20 (ChEMBL name: Acetylcholinesterase)",
"s.7f425c1714521dd7": "human c-MET (HGF receptor) kinase domain",
"s.d3a39c114da17495": "human c-MET (HGF receptor) kinase domain — ChEMBL {0}, PDB 2WGJ, co-crystal ligand VGH (ChEMBL name: Hepatocyte growth factor receptor)",
"s.b1f3f66c1c6afa4a": "human carbonic anhydrase II",
"s.a4f1cbfef52056b4": "human carbonic anhydrase IX catalytic domain",
"s.ca3ffbf5540fcd2d": "human monoamine oxidase B",
"s.9d4a385661a750cc": "human monoamine oxidase B — ChEMBL {0}, PDB 2V5Z, co-crystal ligand SAG (ChEMBL name: Amine oxidase [flavin-containing] B)",
"s.07503c586412e776": "human cyclin-dependent kinase {0}",
"s.af6c0f7051a38f64": "human cyclin-dependent kinase {0} (in complex with cyclin D3)",
"s.dac91fbeed7a1a56": "scaffold (Bemis-Murcko) split — molecules carrying the same scaffold are NOT split across the training and test sets; otherwise we would take the model's memorisation for success",
"s.0454f594cefdc492": "worker notebook",
"s.db707584ea6b57fe": "consensus ranking",
"s.2489eb69b340f7cd": "setup (packages, AutoDock Vina)",
"s.791c9e2d8c3337f9": "partly measured",
"s.842514c6e79e111e": "machine-learning ranking (Random Forest)",
"s.1d339ae1af344659": "pre-screening gate and ADMET descriptors",
"s.b9b6af80136268fe": "plip",
"s.dc2a43d9389d068d": "random_seed={0}",
"s.bca3369adc46951a": "random_seed={0} · vina_seed={1}",
"s.9f8a6175a81c0865": "unwanted chemical groups that are reactive, unstable or linked to toxicity ({0} patterns)",
"s.f0ad66d6c906a108": "redocking check + docking (THE LONGEST STEP)",
"s.ee135b1db6863329": "reference drug (not a candidate)",
"s.270668fbb3b41e7b": "page generated {0}-{1}-{2} {3}:{4} UTC",
"s.74df049694fdb58a": "squeezes eight properties into a single {0}-{1} score",
"s.9b26e5cd8648e819": "synthetic accessibility: how hard the molecule is to make in the lab ({0} = easy, {1} = very hard)",
"s.540ecbfde3825e45": "suitable as a score, not as a threshold (with a threshold of {0}, {1}% of the library would remain)",
"s.2ac29a218df55a69": "result page",
"s.2f326051cc86e921": "borderline",
"s.b98a67c197c50c69": "was clean",
"s.8307dad6dd25cb3e": "no warning",
"s.0d4dca970b3e55b7": "data preparation (ChEMBL training data + the molecules)",
"s.f004fd24205c7bd4": "vina_seed={0}",
"s.46b8c0de6bfc36d2": "none",
"s.378a23d9a3d21549": "{0}",
"s.e14f3764450da214": "{0} / {1} compounds",
"s.e7bcb369fc54286d": "{0} December {1}, i7-5500U / {2} logical cores, WSL1, exhaustiveness {3}, {4} parallel jobs. NOT MEASURED on Colab.",
"s.86e3e176fd495d0e": "{0} compounds",
"s.238232d55b4b942d": "on {0} endpoints the molecule is OUTSIDE the model's training chemistry (the prediction is an extrapolation)",
"s.f5a9785af445dc04": "no warning on {0} endpoints",
"s.4cadf2740a5f61a4": "{0} µM is the most common default in binary classification, but there is NO single authoritative threshold: some groups argue for {1} µM, there are papers working with several thresholds, and no regulatory guideline fixes a threshold.",
"s.4a02f7ce485a95a0": "{0} Å — PASSED (threshold {1} Å)",
"s.5e821637c62c3257": "{0}-{1}-{2} {3}:{4}:{5} (local time of the run machine, source: stage {6} (docking) summary)",
"s.093011d63621de22": "Pre-filter gate",
"s.f3c87a1c37871e0e": "The pre-filter gate was applied as drug-likeness (Lipinski + Veber); because this target is NOT MARKED as a CNS target, NO BLOOD-BRAIN BARRIER filtering was done. Exposure of the target tissue was not assessed in this screen. WHY THIS GATE WAS CHOSEN: VEGFR2 works on the blood-side surface of the ENDOTHELIAL cells lining tumour vessels; a molecule does not have to enter brain tissue to reach it. In glioblastoma, bevacizumab, which cuts the vessel signal, is an ANTIBODY — antibodies cannot cross an intact barrier effectively (van Tellingen et al. {0}) — yet it prolongs progression-free survival (Le Rhun et al. {1}); so this target is reachable from the blood side. The sentence drawing this conclusion from the two facts is THE PROJECT'S OWN INTERPRETATION; the sources give the facts separately. LIMIT: the barrier leaks in the tumour core but resembles an intact barrier at the edge where the tumour spreads (van Tellingen et al. {2}); this gate does NOT mean the barrier is unimportant — brain entry of the candidates is NOT MEASURED for this target. Sources: Le Rhun et al. {3}, Cancer Treat Rev {4}:{5}, doi:{6}/j.ctrv.{7}; van Tellingen et al. {8}, Drug Resist Updat {9}:{10}-{11}, doi:{12}/j.drup.{13} (both PubMed) The numbers on this page did NOT go through the SAME filter as the numbers of targets that passed the barrier gate; do not set them side by side and compare them directly.",
"s.be2e8759cf07a059": "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: EGFR is a receptor sitting in the glioblastoma cell's OWN membrane; for a molecule to act it has to reach the tumour tissue, i.e. get behind the blood-brain barrier. That is why pre-filtering uses the barrier rule.",
"s.c318fae1d61a6b31": "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: A SIDE-EFFECT target: MAO-B works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
"s.520299928b9b0b2e": "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: A SIDE-EFFECT target: acetylcholinesterase works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
"s.a6dd9e148185012c": "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: c-MET is a receptor sitting in the glioblastoma cell's OWN membrane; to act, a molecule has to get behind the barrier, which is why the barrier gate is on. LIMIT: the reference drug crizotinib's own brain entry is also limited (see the target's note), so the threshold is affected by this limit too.",
"s.92a29d7e7c70d1d6": "No molecule drops out in the pre-screening; all the molecules you bring go into docking.",
"s.7da120046756fb18": "Previous article",
"s.022eac11075686f9": "See the example results",
"s.5c4d42978d7e01f7": "The example screens were run for these proteins. Pick one to open its results.",
"s.486ae3b01be0d20a": "Summary",
"s.8b75f100d32d46a6": "The original Broccatelli ({0}) collection uses not a binary threshold but a GAP (inhibitor <= {1} µM, non-inhibitor >= {2} µM). The {3} µM binary threshold here is the criterion of the multi-target ABCB1/ABCC1/ABCG2 collection dated {4}.",
"s.d500fbd335eee0db": "Learn",
"s.eded36bfe8a9ac87": "Learn | OnkoSilico",
"s.b3f1063a30609964": [
"Generated by: ",
{
"k": "python src/kapak.py"
},
" — {0}. Method, limits and raw tables are above, in the chosen target's own section."
],
"s.6e03e3bb2796f553": [
"Generated: {0}-{1}-{2} {3}:{4} UTC · Data: ",
{
"x": 0
},
" · Computational prediction, no experimental validation."
],
"s.da33231590c28065": "measured — clean",
"s.3a3f4a3dfb5c53f1": "not measured",
"s.262da54c009441e4": "Second option: run it on your own computer",
"s.4dc535eaac4f4f2e": "Drug-likeness gate: Lipinski + Veber (chosen by hand)",
"s.46771c80f9b602f8": "Top candidates",
"s.12e9a42cb68930e2": "First published: {0}",
"s.da677864954d06ea": "The first articles are being written",
"s.cd60856500461d91": "The REAL reason imatinib was tried in malignant glioma: the drug hits both ABL1 and PDGFR, and the target on the glioma side is PDGFR. Amplification of the PDGFRA gene is seen in one of glioblastoma's defined subgroups.",
"s.ce15775d48a56cf9": "Scaffold",
"s.83554fc1397b9901": "A CPU (NO GPU NEEDED — an ordinary Colab session is enough)",
"s.20f154e5fbdc3699": "CPU (no GPU needed)",
"s.5151a453de469b03": "Full list of ligands that could not be processed ({0})",
"s.e8ad2cf24ea35ff2": "⚠ CYP2C19 inhibition: borderline (probability {0})",
"s.85b7729cee5f5334": "⚠ Liver injury (DILI): borderline (probability {0})",
"s.0458a2a373417b0b": "⚠ Mutation risk (Ames): borderline (probability {0})"
};
// Isci mesajlarinin kaliplari (src/isci_dili.py, isci_ingilizce.py).
window.OnkoDilENIsci = [
[
"^'ozel_hedef' bir JSON nesnesi degil\\.$",
"'ozel_hedef' is not a JSON object."
],
[
"^Girdi bir JSON nesnesi degil\\.$",
"The input is not a JSON object."
],
[
"^Girdide 'hedef' yok ya da metin degil\\.$",
"The input has no 'hedef' (target), or it is not text."
],
[
"^Girdide molekul listesi \\('ligandlar'\\) yok ya da bos\\.$",
"The input has no molecule list ('ligandlar'), or it is empty."
],
[
"^Yuklenen zip ne SONUC paketine ne DEVAM paketine benziyor \\(icinde results\\/ figures\\/ site\\/ logs\\/ docking\\/ klasorlerinden hicbiri yok\\)\\. Sayfadaki 'Sonuc paketini indir' dugmesinin verdigi dosyayi yukle\\.$",
"The uploaded zip looks like neither a RESULT package nor a RESUME package (it contains none of the folders results/ figures/ site/ logs/ docking/). Upload the file given by the page's 'Download the result package' button."
],
[
"^Yuklenen sonuc paketinden hicbir asama surulemiyor: icinde yerlestirme sonuclari \\(results\\/docking_results\\.csv\\) yok\\. Bu, bitmemis bir kosumun paketi olabilir\\.$",
"No stage can be continued from the uploaded result package: it has no docking results (results/docking_results.csv). It may be the package of an unfinished run."
],
[
"^Sonuc paketi$",
"Result package"
],
[
"^sonuc paketi hazirlaniyor \\(zip\\)$",
"preparing the result package (zip)"
],
[
"^Bitti$",
"Done"
],
[
"^Referans ilacin SMILES'i bicim olarak gecersiz \\(karakter ya da uzunluk\\)\\.$",
"The reference drug's SMILES has an invalid format (characters or length)."
],
[
"^Referans ilacin SMILES'ini RDKit molekul olarak OKUYAMADI\\.$",
"RDKit COULD NOT READ the reference drug's SMILES as a molecule."
],
[
"^Bu hedefin glioblastomadaki rolu icin kaynakli bir gerekce girilmedi; rapor bunu boyle yaziyor\\.$",
"No referenced rationale was given for this target's role in glioblastoma; the report says so."
],
[
"^Ana kosumun devam paketi COZULEMEDI: anahtar bu ise ait degil ya da veri bozulmus\\.$",
"The main run's resume package COULD NOT BE DECRYPTED: the key does not belong to this job, or the data is corrupted."
],
[
"^Sonuc tablosu uretilemedi \\(results\\/consensus_ranking\\.csv yok\\)\\. Asama gunluklerine bak: sonuc paketinde `logs\\/` klasoru var\\.$",
"The result table could not be produced (results/consensus_ranking.csv is missing). Look at the stage logs: the result package has a `logs/` folder."
],
[
"^SMILES denetimi$",
"SMILES check"
],
[
"^RDKit kuruldu; molekuller simdi gercekten okunuyor$",
"RDKit installed; the molecules are now really being read"
],
[
"^RDKit denetiminden sonra gecerli molekul kalmadi; kosturulacak bir sey yok\\.$",
"No valid molecules left after the RDKit check; nothing to run."
],
[
"^Baslangic$",
"Start"
],
[
"^'cns' yalnizca true\\/false olabilir \\(kan\\-beyin bariyeri kapisi uygulansin mi\\)\\.$",
"'cns' can only be true/false (whether the blood-brain barrier gate applies)."
],
[
"^Kaldigi yerden devam$",
"Resuming where it stopped"
],
[
"^Yan hedef yerlestirmesi BU KOSUMDA YAPILMADI: 'Ek analizler' sekmesinde 'Ayri kosumda' secildi\\. Bu kosumun sonucunda yan hedefler 'hic olculmedi' cikacak; olcum icin bu is bitince ek kosum birak\\.$",
"Off-target docking WAS NOT DONE IN THIS RUN: 'In a separate run' was chosen on the 'Extra analyses' tab. This run's result will show the off-targets as 'never measured'; to measure them, leave an extra run when this job finishes."
],
[
"^Is 'calisiyor' durumundayken alindi: ya onceki isci \\(Colab oturumu\\) kapandi ya da ayni is iki yerde kosuyor\\. Bu isci bastan kosturuyor\\.$",
"The job was taken while in the 'running' state: either the previous worker (Colab session) closed, or the same job is running in two places. This worker is running it from the start."
],
[
"^Girdi denetimi$",
"Input check"
],
[
"^YAN HEDEF TARAMASI KAPALI \\(kullanici istemedi\\)\\. Bu 'yan etkisi yok' DEMEK DEGILDIR: yan etkilere hic BAKILMADI\\.$",
"OFF-TARGET SCREEN IS OFF (the user did not ask for it). This DOES NOT MEAN 'no side effects': side effects were NOT LOOKED AT at all."
],
[
"^Yan hedef ek kosumu istendi ama HICBIR yan hedef gelmedi; yerlestirme yapilmadi\\.$",
"An off-target extra run was requested but NO off-target came; no docking was done."
],
[
"^Istenen yan hedeflerin hicbiri alinamadi; yan hedef taramasi YAPILMAYACAK\\. Bu 'yan etkisi yok' demek degildir\\.$",
"None of the requested off-targets could be taken; the off-target screen WILL NOT BE DONE. This does not mean 'no side effects'."
],
[
"^Girdi surumu ([\\s\\S]*?); bu isci yalnizca surum 1 okuyor\\. Depoyu guncelle \\(defteri yeniden calistir\\)\\.$",
"Input version {0}; this worker reads only version 1. Update the repository (run the notebook again)."
],
[
"^Gecerli molekul kalmadi; kosturulacak bir sey yok\\. ([\\s\\S]*?)$",
"No valid molecules left; nothing to run. {0}"
],
[
"^Elle yuklenen paket bulunamadi: ([\\s\\S]*?)\\. Defterdeki dosya seciciye zip'i yukledin mi\\?$",
"Manually uploaded package not found: {0}. Did you upload the zip with the notebook's file picker?"
],
[
"^Ana kosumun paketi ELLE YUKLENEN dosyadan acildi \\(sunucudan degil\\)\\. Sonuc paketinde ara dosyalar \\(interim\\/, docking\\/ un buyuk kismi\\) YOKTUR; bu dosyadan surulebilen asamalar: ([\\s\\S]*?)\\.$",
"The main run's package was opened from a MANUALLY UPLOADED file (not from the server). A result package has NO intermediate files (interim/, most of docking/); stages that can be continued from this file: {0}."
],
[
"^Ozel hedef taniminda taninmayan alan\\(lar\\) yok sayildi: ([\\s\\S]*?)\\.$",
"Unrecognised field(s) in the custom target definition were ignored: {0}."
],
[
"^Ozel hedefte '([\\s\\S]*?)' metin olmali\\.$",
"In the custom target, '{0}' must be text."
],
[
"^Ozel hedef tanimi gecersiz: ([\\s\\S]*?)$",
"The custom target definition is invalid: {0}"
],
[
"^Hem katalog hedefi \\(([\\s\\S]*?)\\) hem de 'ozel_hedef' gonderildi\\. Ikisinden yalnizca biri olmali\\.$",
"Both a catalogue target ({0}) and an 'ozel_hedef' were sent. There must be only one of them."
],
[
"^Yan hedef taramasi icin secim yapilmadi; projenin varsayilani \\(([\\s\\S]*?)\\) isliyor\\. Isaret ancak o hedeflerin TAMAMLANMIS bir kosumu varsa cikar; bu Colab'da yoksa yan hedef kolonu HIC olusmaz \\(uydurma bir 'temiz' raporu uretilmez\\)\\.$",
"No choice was made for the off-target screen; the project default ({0}) applies. A flag appears only if those targets have a COMPLETED run; if not in this Colab, the off-target column is NOT created at all (no made-up 'clean' report is produced)."
],
[
"^'yan_hedefler' ya yok \\(null\\), ya bos liste, ya da katalog anahtarlarindan olusan bir liste olmali; ([\\s\\S]*?) geldi\\.$",
"'yan_hedefler' must be absent (null), an empty list, or a list of catalogue keys; got {0}."
],
[
"^basliyor \\(([\\s\\S]*?)\\)$",
"starting ({0})"
],
[
"^Ek kosumun tasidigi ANA KOSUM anahtari okunamadi \\(([\\s\\S]*?)\\)\\. Ek kosum ana kosumun paketinden suruyor; anahtarsiz o paket acilamaz\\.$",
"The MAIN RUN key carried by the extra run could not be read ({0}). The extra run continues from the main run's package; that package cannot be opened without the key."
],
[
"^Yuklenen dosya zip olarak acilamadi \\(([\\s\\S]*?)\\)\\. Sayfadan indirdigin sonuc paketini \\(\\.zip\\) yukle\\.$",
"The uploaded file could not be opened as a zip ({0}). Upload the result package (.zip) you downloaded from the page."
],
[
"^'hizli_mod' alani ([\\s\\S]*?) geldi; yalnizca true\\/false kabul ediliyor\\. Yok sayildi: derinlik defterdeki kutudan okunacak\\.$",
"The 'hizli_mod' field came as {0}; only true/false is accepted. Ignored: the depth will be read from the notebook's box."
],
[
"^'adim_araligi' alani okunamadi \\(([\\s\\S]*?)\\) ve YOK SAYILDI: kosum bastan sona yapildi\\.$",
"The 'adim_araligi' field could not be read ({0}) and was IGNORED: the run was done from start to finish."
],
[
"^'testler' alani okunamadi \\(([\\s\\S]*?)\\) ve YOK SAYILDI: kosum varsayilan ayarlarla yapildi \\(kapi katalogtan, butun ADMET uc noktalari ve ilac benzerligi etiketleri acik\\)\\.$",
"The 'testler' field could not be read ({0}) and was IGNORED: the run used the default settings (gate from the catalogue, all ADMET endpoints and drug-likeness labels on)."
],
[
"^Sunucudaki devam paketi baska bir hedefe ait \\('([\\s\\S]*?)'\\), kullanilmadi; tarama bastan kosuyor\\.$",
"The resume package on the server belongs to another target ('{0}') and was not used; the screen is running from the start."
],
[
"^Asama ([\\s\\S]*?) basarisiz$",
"Stage {0} failed"
],
[
"^Ek kosum kaydi yazilamadi \\(([\\s\\S]*?)\\); kunyedeki \"kac kosumda uretildi\" satiri bu sonucta eksik kalacak\\.$",
"The extra-run record could not be written ({0}); the provenance line \"produced in how many runs\" will be missing from this result."
],
[
"^Yan hedeflere dogrudan yerlestirme KOSAMADI \\(cikis ([\\s\\S]*?)\\); yan hedef isaretlemesi eski yola duser ve buyuk olasilikla 'hic olculmedi' cikar\\.$",
"Direct docking into the off-targets COULD NOT RUN (exit {0}); off-target flagging falls back to the old route and will most likely show 'never measured'."
],
[
"^Yerlestirme pozlari pakete TAM girmedi; bulunamayan dosya\\(lar\\): ([\\s\\S]*?)\\. Pozlar olmadan 3B goruntuleyici o kosumu gosteremez\\.$",
"The docking poses did NOT fully go into the package; missing file(s): {0}. Without the poses the 3D viewer cannot show that run."
],
[
"^Poz dosyalari denetlenemedi \\(([\\s\\S]*?)\\)\\.$",
"The pose files could not be checked ({0})."
],
[
"^Yan hedef ([\\s\\S]*?) alinmadi: katalogda yok ya da ana hedefin kendisi \\(molekulun kendi hedefine baglanmasi 'yan etki' degildir\\)\\.$",
"Off-target {0} was not taken: it is not in the catalogue, or it is the main target itself (a molecule binding its own target is not a 'side effect')."
],
[
"^Ana kosumun siralamasi saklanamadi \\(([\\s\\S]*?)\\); sonuc sayfasinda CNN'siz siralama gorunmeyecek\\.$",
"The main run's ranking could not be saved ({0}); the result page will not show the ranking without CNN."
],
[
"^Ek kosumun yan hedef yerlestirmesi KOSAMADI \\(cikis ([\\s\\S]*?)\\); isaretleme eski yola duser\\.$",
"The extra run's off-target docking COULD NOT RUN (exit {0}); flagging falls back to the old route."
],
[
"^Yan hedef taramasinin sinirlari yazilamadi \\(([\\s\\S]*?)\\); DUZELTILECEKLER\\.md A71'e bak\\.$",
"The limits of the off-target screen could not be written ({0}); see DUZELTILECEKLER.md A71."
],
[
"^([\\s\\S]*?) molekul geldi; ust sinir ([\\s\\S]*?)\\.$",
"{0} molecules received; the upper limit is {1}."
],
[
"^([\\s\\S]*?) molekul, ([\\s\\S]*?) dakika$",
"{0} molecules, {1} minutes"
],
[
"^Hedef ([\\s\\S]*?) katalogda yok\\. Isci yalnizca katalogdaki anahtarlari ya da dogrulanmis bir 'ozel_hedef' tanimini kabul eder \\(dosya yolu ya da CHEMBL\\/PDB kisa bicimi KABUL EDILMEZ: isle kod degil veri gelir\\)\\. Katalog: ([\\s\\S]*?)$",
"Target {0} is not in the catalogue. The worker accepts only catalogue keys or a validated 'ozel_hedef' definition (a file path or the CHEMBL/PDB short form is NOT ACCEPTED: a job brings data, not code). Catalogue: {1}"
],
[
"^'([\\s\\S]*?)' alinmadi: ([\\s\\S]*?)\\.$",
"'{0}' was not taken: {1}."
],
[
"^Yalnizca ([\\s\\S]*?) gecerli molekul var\\. Konsensus skoru bir Z\\-skorudur, yani molekullerin BIRBIRINE gore durumunu olcer; ([\\s\\S]*?)'ten az molekulle hesaplanan Z\\-skoru sayi uretir ama bir sey anlatmaz\\. Sirlamayi buna gore oku\\.$",
"There are only {0} valid molecules. The consensus score is a Z-score, i.e. it measures the molecules relative to EACH OTHER; a Z-score computed from fewer than {1} molecules produces numbers but says nothing. Read the ranking with that in mind."
],
[
"^Ana kosumun paketi baska bir hedefe ait \\('([\\s\\S]*?)'\\), bu is ise '([\\s\\S]*?)'\\. Baska bir hedefin sonuclarini bu klasore dokmek hatasiz ama YANLIS bir kosum uretirdi\\.$",
"The main run's package belongs to another target ('{0}'), while this job is '{1}'. Pouring another target's results into this folder would produce an error-free but WRONG run."
],
[
"^([\\s\\S]*?) molekul, hedef ([\\s\\S]*?)$",
"{0} molecules, target {1}"
],
[
"^Tabloda ([\\s\\S]*?) satirdan ilk ([\\s\\S]*?) tanesi var \\(sunucudaki ozet tavani\\)\\. Tamami sonuc paketinin icinde\\.$",
"The table shows the first {1} of {0} rows (the server's summary cap). All of them are inside the result package."
],
[
"^Bu bir EK KOSUM: adim araligini ek kosumun kendisi belirliyor \\(asama ([\\s\\S]*?)\\-([\\s\\S]*?)\\), gonderilen aralik yok sayildi\\.$",
"This is an EXTRA RUN: the extra run itself sets the stage range (stages {0}-{1}); the range sent was ignored."
],
[
"^Bu is daha once yarim kalmis\\. Asama ([\\s\\S]*?) zaten bitmis, asama ([\\s\\S]*?)'ten suruluyor\\.$",
"This job was left unfinished before. Stage(s) {0} already finished; continuing from stage {1}."
],
[
"^Bu kosum sifirdan baslamadi: sunucudaki devam paketinden suruldu, asama ([\\s\\S]*?)\\-([\\s\\S]*?) yeniden kosturulmadi\\.$",
"This run did not start from scratch: it continued from the resume package on the server; stages {0}-{1} were not run again."
],
[
"^Derinlik SAYFADAN geldi ve defterdeki kutudan farkliydi: sayfa '([\\s\\S]*?)' dedi, defter '([\\s\\S]*?)' diyordu\\. Sayfanin dedigi uygulandi\\.$",
"The depth came FROM THE PAGE and differed from the notebook's box: the page said '{0}', the notebook said '{1}'. The page's choice was applied."
],
[
"^Sonuc paketi yuklenemedi: ([\\s\\S]*?)\\. Colab'da duruyor: ([\\s\\S]*?)$",
"The result package could not be uploaded: {0}. It stays in Colab: {1}"
],
[
"^SECTIGIN YAN HEDEFLER \\(([\\s\\S]*?)\\) icin: ([\\s\\S]*?)$",
"For THE OFF-TARGETS YOU CHOSE ({0}): {1}"
],
[
"^Bu kosum KATALOGDA OLMAYAN bir hedefte yapiliyor: ([\\s\\S]*?) \\(([\\s\\S]*?), PDB ([\\s\\S]*?)\\)\\. Katalogdaki hedeflerin yerlestirme protokolu redocking ile dogrulanmistir; bu hedefinki DOGRULANMADI\\. Asama 4 redocking denetimini gecemezse kosum DURUR \\-\\- dogrulanmamis bir protokolden skor uretilmez\\.$",
"This run is on a target that is NOT IN THE CATALOGUE: {0} ({1}, PDB {2}). The catalogue targets' docking protocols were validated by redocking; this target's was NOT. If stage 4 fails the redocking check the run STOPS -- no scores are produced from an unvalidated protocol."
],
[
"^Ozel hedefte '([\\s\\S]*?)' cok uzun \\(([\\s\\S]*?) karakter; ust sinir ([\\s\\S]*?)\\)\\.$",
"In the custom target, '{0}' is too long ({1} characters; upper limit {2})."
],
[
"^Ana kosumun \\(([\\s\\S]*?)\\) devam paketi okunamadi: ([\\s\\S]*?) \\(HTTP ([\\s\\S]*?)\\)\\. Ek kosum YERLESTIRMEYI TEKRARLAMAZ; pozlar o paketten geliyor\\. Ana kosum bitmis olmali ve 7 gunluk suresi dolmamis olmali\\.\nELLE YOL: ana kosumun 7 gunu dolduysa ya da sonucu baska bir bilgisayarda indirdiysen, indirdigin sonuc zip'ini defterdeki dosya seciciye yukle; dosya SUNUCUYA GITMEZ\\. Defterde 'ana kosumun sonuc zip'i' kutusu bunun icin\\.$",
"The main run's ({0}) resume package could not be read: {1} (HTTP {2}). The extra run DOES NOT REPEAT THE DOCKING; the poses come from that package. The main run must be finished and its 7 days must not have expired.\nMANUAL ROUTE: if the main run's 7 days have passed, or you downloaded the result on another computer, upload the result zip you downloaded with the notebook's file picker; the file DOES NOT GO TO THE SERVER. The notebook's 'main run's result zip' box is for this."
],
[
"^Asama ([\\s\\S]*?)'ten baslatilamaz: bu asamanin zorunlu girdisi bu calisma agacinda YOK \\-\\- ([\\s\\S]*?)\\. ([\\s\\S]*?) \\(TARAMA HIC BASLAMADI: yalnizca kurulum asamasi kostu \\-\\- o da devam paketini acabilmek icin gerekiyordu\\. Molekullerin de, varsa onceki sonuclarin da kaybolmadi\\.\\)$",
"Cannot start from stage {0}: this stage's required input is NOT in this working tree -- {1}. {2} (THE SCREEN NEVER STARTED: only the setup stage ran -- it was needed to open the resume package. Your molecules, and any earlier results, are not lost.)"
],
[
"^KISA PROVA \\(hizli kip\\): yerlestirme kaba yapildi \\(exhaustiveness ([\\s\\S]*?)\\), model ([\\s\\S]*?) tur egitildi ve ogrenme kutuphanesi ([\\s\\S]*?) molekule kirpildi\\. Cikan siralama BILIMSEL BIR SIRALAMA DEGILDIR; amaci boru hattinin calistigini gostermektir\\. Gercek sonuc icin sayfada 'Tam kosum' sec\\.$",
"SHORT REHEARSAL (fast mode): docking was coarse (exhaustiveness {0}), the model was trained for {1} rounds and the learning library was cut to {2} molecules. The resulting ranking IS NOT A SCIENTIFIC RANKING; its purpose is to show the pipeline works. For a real result choose 'Full run' on the page."
],
[
"^([\\s\\S]*?) molekul gonderildi; bir kosumda en fazla ([\\s\\S]*?) ligand isleniyor \\(donanim siniri\\)\\. Bu is ILK PARTIYI kapsar, kalan ([\\s\\S]*?) molekul kuyruga yazilir ve bu iste KOSMAZ\\. Tamami icin kalan partileri Colab'da `\\-\\-parti 2`, `\\-\\-parti 3` \\.\\.\\. ile elle kosturman gerekir\\.$",
"{0} molecules were sent; at most {1} ligands are processed in one run (hardware limit). This job covers the FIRST BATCH; the remaining {2} molecules are written to the queue and DO NOT RUN in this job. For all of them you have to run the remaining batches by hand in Colab with `--parti 2`, `--parti 3` ..."
],
[
"^Asama ([\\s\\S]*?) \\(([\\s\\S]*?)\\) hata verdi \\(kod ([\\s\\S]*?)\\) ama zorunlu olmadigi icin kosum surdu\\.$",
"Stage {0} ({1}) failed (code {2}), but since it is not required the run continued."
],
[
"^Asama ([\\s\\S]*?) kosacak ama SONUC FARKLI olacak: ([\\s\\S]*?) yok \\-\\- ([\\s\\S]*?)\\. Kosum durdurulmadi; bunu bilerek yapiyorsan sorun yok\\.$",
"Stage {0} will run but the RESULT WILL DIFFER: {1} is missing -- {2}. The run was not stopped; if you are doing this on purpose, that is fine."
],
[
"^([\\s\\S]*?) cikis kodu ([\\s\\S]*?)\\.\nSon satirlar:\n([\\s\\S]*?)$",
"{0} exit code {1}.\nLast lines:\n{2}"
],
[
"^Sonuc paketi ([\\s\\S]*?) MB; sunucu sinirinin \\(([\\s\\S]*?) MiB\\) ustunde oldugu icin YUKLENMEDI\\. Colab'da duruyor: ([\\s\\S]*?)$",
"The result package is {0} MB; it was NOT UPLOADED because it exceeds the server limit ({1} MiB). It stays in Colab: {2}"
],
[
"^Sonuc paketi hazirlanamadi \\(([\\s\\S]*?): ([\\s\\S]*?)\\)\\. Sonuclar Colab'da duruyor: ([\\s\\S]*?)$",
"The result package could not be prepared ({0}: {1}). The results stay in Colab: {2}"
]
];
