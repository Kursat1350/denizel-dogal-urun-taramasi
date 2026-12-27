# -*- coding: utf-8 -*-
"""Hedef katalogunun INGILIZCESI (A72/3).

Turkcesi `hesapla_hedef_listesi.py` icinde. Burasi onun karsiligi ve
ANAHTARI METNIN JSON ICINDEKI YOLUDUR: "hedefler.egfr.gbm_rolu". Sayfa
da ayni yolu uretiyor (`docs/hesapla.js` icindeki `katalogu_cevir`),
yani ikisi elle eslestirilmiyor.

NICIN AYRI DOSYA: Turkcesiyle yan yana dursaydi uretici dosya iki katina
cikardi ve her hedefin yaninda iki dilde ayni cumle dururdu; bir tanesi
degisince otekinin degismedigi gozden kacardi. Ayri durunca denetim
kolay: `--denetle` her Turkce metnin karsiligi var mi diye bakiyor.

EKSIK CEVIRI SESSIZ KALMIYOR: karsiligi olmayan bir metin sayfada
Turkcesiyle ve " (Türkçe)" isaretiyle gorunur. Uretici de eksikleri
sayar ve yazar.

TEKRAR EDEN METINLER ORTAK DEGISKENDEN geliyor. Katalogda ayni cumle
birkac yolda duruyor (ornegin `ek_kosum` ile `ek_analizler` ayni ekleri
anlatiyor, CYP esik notlari dort enzimde ayni). Elle iki kez yazsaydik
biri duzeltilince oteki eski kalirdi.
"""

# ===========================================================================
# Tekrar eden metinler
# ===========================================================================
KAPI_BBB = "BBB rule gate"
KAPI_ILAC = "drug-likeness gate (Lipinski+Veber)"

METAL_UYARISI = (
    "The protocol check (redocking) did not pass for this target; stage 4 "
    "normally stops. Details: DUZELTILECEKLER.md A50. The metal ion (ZN) is "
    "kept in the receptor for this target, but METAL COORDINATION IS NOT "
    "MODELLED: Vina's scoring function does not account for binding to a "
    "metal, so absolute kcal/mol is misleading for this target; comparison "
    "with the reference is more reliable."
)

# Yan etki hedefleri (AChE, MAO-B) ayni gerekceyi tasiyor, yalnizca
# enzimin adi degisiyor.
def _yan_etki(enzim):
    return (
        "A SIDE-EFFECT target: " + enzim + " works in brain tissue, and an "
        "unwanted effect of a candidate here only appears if the molecule "
        "crosses the barrier. That is why the barrier gate is on — being able "
        "to cross the barrier here is NOT good news, it is the thing that has "
        "to be checked."
    )

# Hucre ICINDEKI kinazlar (CDK4, CDK6) ayni cumle.
def _hucre_ici_kinaz(ad):
    return (
        ad + " is a kinase INSIDE the cell that drives the division cycle; to "
        "have an effect a molecule has to get behind the barrier, which is why "
        "the barrier gate is on."
    )

# A52 kararinin ortak kismi (BRAF ve PARP1).
A52_BASI = (
    "MARKED as a brain target (Arat's decision, 23 December 2026; "
    "DUZELTILECEKLER A52), so the pre-screening is done with the blood-brain "
    "barrier rule. "
)
A52_SINIR = (
    "LIMIT: this gate SHRINKS the candidate pool — in the library that was "
    "measured about 63% of molecules pass the barrier gate and about 80% pass "
    "the drug-likeness gate."
)

CYP_ESIK = (
    "SCOPE: what is measured is INHIBITION (drug-drug interaction), NOT "
    "breakdown. THRESHOLD: 10 µM, the established default in binary CYP "
    "inhibition classification; not an authoritative threshold, a convention."
)

SORU_AMES = (
    "Can the molecule cause a mutation in DNA? The Ames test is the standard "
    "first screen for this question and is required in regulatory filings."
)
SORU_CYP1A2 = "Can the molecule inhibit CYP1A2?"
SORU_CYP2C19 = "Can the molecule inhibit CYP2C19?"
SORU_CYP2C9 = (
    "Can the molecule inhibit CYP2C9? This enzyme metabolises drugs with a "
    "narrow safety margin, so even a small interaction can change the outcome."
)
SORU_CYP2D6 = (
    "Can the molecule inhibit CYP2D6? This enzyme's activity varies greatly "
    "from person to person for genetic reasons, so the same dose can give "
    "different results in different patients."
)
SORU_CYP3A4 = (
    "Can the molecule slow the breakdown of other drugs by inhibiting CYP3A4? "
    "This enzyme metabolises the largest share of human drugs, so it is the "
    "isoform with the widest interaction risk."
)
SORU_DILI = (
    "Can the molecule damage the liver? This is one of the most common reasons "
    "projects stop in drug development, and it matters at the high doses given "
    "to reach the brain."
)
SORU_HERG = "Could the molecule carry a risk for heart rhythm?"
SORU_PGP = "Could the molecule be pumped back out of the brain?"
KISA_DILI = "Liver damage (DILI)"

NE_BRENK = (
    "unwanted chemical groups that are reactive, unstable or linked to "
    "toxicity (105 patterns)"
)
NE_GHOSE = (
    "a narrower form of Lipinski: the physicochemical range of known drugs "
    "(derived from 6304 compounds)"
)
NE_MUEGGE = (
    "drug / non-drug separation; unlike Lipinski it also looks at the "
    "molecule's scaffold diversity"
)
NE_NIH = (
    "NIH's list of unwanted structures in screening libraries (reactive and "
    "interfering groups)"
)
NE_PAINS = (
    "structures that look falsely 'active' in experiments (interfering dyes, "
    "chelators, reactives)"
)
NE_NP = (
    "natural-product likeness: how much the molecule looks like a 'natural "
    "product' (roughly between -5 and +5)"
)
NE_SA = (
    "synthetic accessibility: how hard the molecule is to make in the lab "
    "(1 = easy, 10 = very hard)"
)
AD_NIH = "NIH alerts"
AD_NP = "NP score (natural-product likeness)"
AD_SA = "SA score (synthesis difficulty)"

# Adim adlari: hem `adimlar` hem `adim_araligi.adimlar` kullaniyor.
ADIM_AD = {
    0: "Preparation",
    1: "Preparing the molecules",
    2: "Can it reach the brain? / Drug-likeness",
    4: "Docking to the target",
    5: "Re-scoring the poses",
    6: "Ranking",
    7: "Writing the result page",
}
ADIM_KISA = {
    0: "Preparation",
    1: "Molecules",
    2: "Gate",
    4: "Docking",
    6: "Ranking",
    7: "Result page",
}

# Ek kosum / ek analizler: AYNI eklerin anlatimi.
EK = {
    "cnn.ayri_sebebi":
        "The main run does not need a GPU; a separate GPU session is opened "
        "for the CNN. Done in the same run, people running without a GPU "
        "would have had to download 1.9 GB as well.",
    "cnn.bedel":
        "The GNINA binary is a 1.9 GB download. That is why the extra run "
        "stops in a session without a GPU BEFORE IT STARTS DOWNLOADING, and "
        "writes the reason.",
    "cnn.gerekli": "A GPU (a Colab session with an NVIDIA graphics card)",
    "cnn.ne_yapar":
        "Re-scores the main run's docking poses with GNINA's convolutional "
        "neural network. It does NOT REPEAT the docking: the poses come from "
        "the main run.",
    "cnn.neyi_degistirir":
        "It CHANGES the ranking, it does not merely add a column: the total "
        "weight in the consensus is 2.5 without the CNN and 4.5 in a run with "
        "it, where the CNN's share is about 44%. The main run's ranking is not "
        "deleted; it sits collapsed under \"Advanced\".",
    "cnn.olculmedi":
        "How long the extra run takes on a real GPU Colab HAS NOT BEEN "
        "MEASURED YET; that is why we give no figure for the duration.",
    "yan_hedef.ad": "Direct docking to off-targets",
    "yan_hedef.ayni_sebebi":
        "It can run in the same session as the main run: both are CPU work. "
        "This is the default — there is no need to open a second session.",
    "yan_hedef.ayri_sebebi":
        "If you want to add off-targets later, once the main run has "
        "finished, it runs in a separate CPU session.",
    "yan_hedef.bedel":
        "As many Vina runs as the number of candidates × the number of "
        "off-targets. There is nothing to download; the receptors are small.",
    "yan_hedef.gerekli":
        "A CPU (NO GPU NEEDED — an ordinary Colab session is enough)",
    "yan_hedef.ne_yapar":
        "Docks the main run's candidates one by one into the off-targets you "
        "chose with AutoDock Vina, and compares each candidate with that "
        "target's OWN control drug.",
    "yan_hedef.neyi_degistirir":
        "It does NOT change the ranking: it only adds a label and a ⚠ mark. "
        "No candidate is deleted.",
    "yan_hedef.olculmedi":
        "NOT MEASURED on Colab. The only figure measured locally is about "
        "87.5 s/ligand (on a different machine, 4 parallel jobs), so the page "
        "PROMISES no duration from this.",
    "yan_hedef.ortam_adi": "An ordinary (CPU) Colab session",
}

YAN_HEDEF_KISA = (
    "The off-target screen docks the candidates DIRECTLY into the off-targets "
    "(AutoDock Vina, CPU — no GPU needed) and compares each candidate with "
    "that target's own control drug."
)


# ===========================================================================
# HEDEFLER
# ===========================================================================
HEDEFLER = {
    "abl1.tam_ad": "human ABL1 tyrosine kinase domain",
    "abl1.kapi_adi": KAPI_ILAC,
    "abl1.kapi_gerekcesi":
        "This target has no sourced glioblastoma justification (it stands as "
        "an example of the method) and it was not marked as a brain target; "
        "the pre-screening is done with the drug-likeness rule, and crossing "
        "into the brain IS NOT MEASURED. Its proper relative in glioblastoma, "
        "PDGFRA, is in the catalogue and the barrier gate is on there (A28).",

    "ache.kapi_adi": KAPI_BBB,
    "ache.kapi_gerekcesi": _yan_etki("acetylcholinesterase"),

    "braf.tam_ad": "human BRAF V600E kinase domain",
    "braf.kapi_adi": KAPI_BBB,
    "braf.gbm_rolu":
        "A RARE glioblastoma subgroup: in high-grade glioma carrying BRAF "
        "V600E, dabrafenib+trametinib produced a response in 33% of patients "
        "(31 of 45 patients had glioblastoma). Only for those carrying the "
        "mutation.",
    "braf.kapi_gerekcesi":
        A52_BASI
        + "THE REASON: BRAF is a kinase that works INSIDE the cell, and this "
        "target's glioblastoma justification points to a tumour inside the "
        "skull; for the molecule to reach its target it MUST get behind the "
        "barrier. This is known to be possible: in high-grade glioma carrying "
        "BRAF V600E, dabrafenib+trametinib produced a response in 33% of "
        "patients (Wen et al. 2022), so small molecules can reach this target "
        "inside the skull. " + A52_SINIR + " This target HAS NOT RUN AT ALL "
        "yet, so the choice changes no published result.",

    "ca2.kapi_adi": KAPI_ILAC,
    "ca2.kapi_gerekcesi":
        "This target's known drug area is glaucoma/oedema; it has no sourced "
        "glioblastoma justification (an example of the method) and it was not "
        "marked as a brain target, so crossing into the brain IS NOT "
        "MEASURED. Its proper relative in glioblastoma, CA IX, is in the "
        "catalogue and the barrier gate is on there (A28); CA II also stands "
        "for the SELECTIVITY comparison of CA IX candidates.",
    "ca2.uyari": METAL_UYARISI,

    "ca9.tam_ad": "human carbonic anhydrase IX catalytic domain",
    "ca9.kapi_adi": KAPI_BBB,
    "ca9.gbm_rolu":
        "A marker of hypoxia: high CA IX in glioblastoma has been found to be "
        "associated with short survival. The enzyme keeps the acid balance in "
        "the parts of the tumour left without oxygen.",
    "ca9.kapi_gerekcesi":
        "CA IX's catalytic domain sits OUTSIDE the cell, so a candidate does "
        "not need to cross the cell membrane — but to reach a brain tumour it "
        "still has to cross the blood-brain barrier; that is why the barrier "
        "gate is on.",
    "ca9.uyari": METAL_UYARISI,

    "cdk2.tam_ad": "human cyclin-dependent kinase 2",
    "cdk2.kapi_adi": KAPI_ILAC,
    "cdk2.kapi_gerekcesi":
        "This target has no sourced glioblastoma justification (it stands as "
        "an example of the method) and it was not marked as a brain target; "
        "crossing into the brain IS NOT MEASURED. Its proper relatives in "
        "glioblastoma, CDK4 and CDK6, are in the catalogue and the barrier "
        "gate is on for both (A28).",

    "cdk4.tam_ad": "human cyclin-dependent kinase 4 (in complex with cyclin D3)",
    "cdk4.kapi_adi": KAPI_BBB,
    "cdk4.gbm_rolu":
        "The other end of the cell-cycle pathway that is often broken in "
        "glioblastoma: loss of CDKN2A / amplification of CCND2 and CDK4-CDK6. "
        "CDK4 is the member of the pair most often amplified in GBM.",
    "cdk4.kapi_gerekcesi": _hucre_ici_kinaz("CDK4"),

    "cdk6.tam_ad": "human cyclin-dependent kinase 6",
    "cdk6.kapi_adi": KAPI_BBB,
    "cdk6.gbm_rolu":
        "The targetable end of the cell-cycle pathway that is often broken in "
        "glioblastoma: loss of CDKN2A / amplification of CCND2 and CDK4-CDK6. "
        "Designing a brain-penetrant CDK4/6 inhibitor targets this pair; CDK2 "
        "is deliberately kept as an ANTI-TARGET in that design.",
    "cdk6.kapi_gerekcesi": _hucre_ici_kinaz("CDK6"),

    "egfr.tam_ad": "human EGFR kinase domain",
    "egfr.kapi_adi": KAPI_BBB,
    "egfr.gbm_rolu":
        "The growth signal most often altered in glioblastoma: amplification "
        "or mutation of the EGFR gene is common. LIMIT: to date, drugs "
        "targeting EGFR have not extended survival in GBM.",
    "egfr.kapi_gerekcesi":
        "EGFR is a receptor sitting in the glioblastoma cell's OWN membrane; "
        "for a molecule to have an effect it has to reach the tumour tissue, "
        "that is, get behind the blood-brain barrier. That is why the "
        "pre-screening is done with the barrier rule.",

    "maob.kapi_adi": KAPI_BBB,
    "maob.kapi_gerekcesi": _yan_etki("MAO-B"),

    "met.tam_ad": "human c-MET (HGF receptor) kinase domain",
    "met.kapi_adi": KAPI_BBB,
    "met.gbm_rolu":
        "The compensating route that kicks in when EGFR is shut down: "
        "amplification or fusion of the MET gene is counted as a targetable "
        "glioblastoma subgroup.",
    "met.kapi_gerekcesi":
        "c-MET is a receptor sitting in the glioblastoma cell's OWN membrane; "
        "to have an effect a molecule has to get behind the barrier, which is "
        "why the barrier gate is on. LIMIT: the reference drug crizotinib's "
        "own brain penetration is also limited (see the target's note), so the "
        "threshold is affected by that limit too.",

    "parp1.tam_ad": "human PARP1 catalytic domain",
    "parp1.kapi_adi": KAPI_BBB,
    "parp1.gbm_rolu":
        "Temozolomide, the standard chemotherapy for glioblastoma, leaves "
        "damage in DNA; PARP1 repairs that damage. PARP1 inhibitors have been "
        "taken into clinical trials in glioblastoma to increase "
        "temozolomide's effect.",
    "parp1.kapi_gerekcesi":
        A52_BASI
        + "THE REASON: PARP1 is a DNA repair enzyme that works in the cell "
        "NUCLEUS, and in glioblastoma it repairs the damage temozolomide "
        "leaves there; for the molecule to do its job it MUST get behind the "
        "barrier. This is not a concern on paper but a MEASURED obstacle: in "
        "mouse glioma models sufficient brain penetration is a PRECONDITION of "
        "efficacy, but MOST of the PARP inhibitors developed to date reach the "
        "brain poorly because of the P-gp and BCRP pumps at the barrier (de "
        "Gooijer et al. 2018). That is why PARP1 inhibitors designed "
        "SPECIFICALLY to cross the barrier are being made for brain tumours "
        "(AZD9574; Staniszewska et al. 2024). The source says 'most', and this "
        "project does not measure OLAPARIB, its positive control, one by one: "
        "whether olaparib passes this gate WILL BE SEEN when the target runs, "
        "and if it does not, that is not a software fault but a known problem "
        "of this drug class. " + A52_SINIR + " This target HAS NOT RUN AT ALL "
        "yet.",

    "pdgfra.tam_ad": "human PDGFRA kinase domain",
    "pdgfra.kapi_adi": KAPI_BBB,
    "pdgfra.gbm_rolu":
        "The REAL reason imatinib was tried in malignant glioma: the drug hits "
        "both ABL1 and PDGFR, and the target on the glioma side is PDGFR. "
        "Amplification of the PDGFRA gene is seen in one of glioblastoma's "
        "defined subgroups.",
    "pdgfra.kapi_gerekcesi":
        "PDGFRA is a kinase sitting in the tumour cell's own membrane; to have "
        "an effect a molecule has to get behind the barrier, which is why the "
        "barrier gate is on.",

    "vegfr2.tam_ad": "human VEGFR2 (KDR) kinase domain",
    "vegfr2.kapi_adi": KAPI_ILAC,
    "vegfr2.gbm_rolu":
        "Glioblastoma is a densely vascularised tumour; bevacizumab, which "
        "cuts the vessel signal, extends progression-free survival in GBM. "
        "LIMIT: it does not extend overall survival.",
    "vegfr2.kapi_gerekcesi":
        "VEGFR2 works on the blood-facing surface of the ENDOTHELIAL cell "
        "lining the tumour vessel; a molecule does not have to cross into "
        "brain tissue to reach its target. Bevacizumab, which cuts the vessel "
        "signal in glioblastoma, is an ANTIBODY — antibodies cannot cross an "
        "intact barrier effectively (van Tellingen et al. 2015) — and it "
        "extends progression-free survival all the same (Le Rhun et al. 2019); "
        "so this target is reachable from the blood side. The sentence drawing "
        "that conclusion from the two facts is THE PROJECT'S OWN "
        "INTERPRETATION; the sources give the facts separately. LIMIT: the "
        "barrier leaks at the tumour's core but resembles an intact barrier at "
        "the edge where the tumour spreads (van Tellingen et al. 2015); this "
        "gate DOES NOT mean the barrier is unimportant, and candidates' "
        "crossing into the brain IS NOT MEASURED for this target.",
}


# ===========================================================================
# ADIMLAR, ADIM ARALIGI
# ===========================================================================
ADIM_NICIN = {
    0: "The programs and data files that are needed are downloaded. On the "
       "first run this takes a while; on later runs almost no time at all.",
    1: "The marine molecule library is brought into a single form (salt "
       "clean-up, charge correction) and molecules already measured against "
       "the target are collected — the model will learn from those.",
    2: "A GATE is applied to every molecule. If the target is brain-related, "
       "whether the molecule can cross the blood-brain barrier is checked; if "
       "not, whether it resembles a drug taken by mouth. A molecule that does "
       "not pass the gate goes no further in this run.",
    3: "A machine-learning model predicts, from what it learned from the "
       "measured molecules, how likely the remaining molecules are to bind to "
       "the target. The most promising slice goes to the next step; this step "
       "is cheap, the next one expensive.",
    4: "Each candidate molecule is tried in thousands of different poses in "
       "the target protein's pocket, and the lowest-energy placement is "
       "found. This is the longest step of the run.",
    5: "The placements found are re-scored with a second method, and the "
       "points at which the molecule holds on to the protein are extracted. "
       "This step needs a graphics card; without one it is skipped and that "
       "is written plainly.",
    6: "All the scores are brought onto a common scale and a single ranking "
       "is produced. Several scores are used together, against the chance of "
       "one method being wrong.",
    7: "The run's outcome is written as a single page: which molecules, in "
       "what order, by what measure — and what could not be done. The "
       "structures of the first candidates are also drawn here (a flat "
       "diagram; not how they sit in the protein).",
}

ADIM_ARALIGI = {
    "kurulum_notu":
        "Stage 0 (preparation) runs in every run: it is what installs the "
        "programs and folders that are needed. The range does not cover it.",
    "kendiliginden_notu":
        "If the start is left on \"automatic\": if this job was left half "
        "done before, it is carried on from the furthest stage in the resume "
        "package on the server; otherwise it runs from the beginning. That is "
        "today's behaviour.",
    "elle_notu":
        "If you choose a start by hand and that stage's required input is NOT "
        "on disk, the run is refused before it starts at all and which file is "
        "missing is written. In a run starting from scratch only the first "
        "stage can be the start: nobody has produced the earlier stages' "
        "output.",
}

# ===========================================================================
# MODEL MOTORU, TAHMIN, YAN HEDEF NOTLARI
# ===========================================================================
MODEL_MOTORU = {
    "ad": "Random Forest (on Morgan fingerprints)",
    "ne_yapar":
        "A Random Forest (Morgan fingerprint) pre-screen trained on ChEMBL "
        "bioactivity data",
    "karar_notu":
        "This project DOES NOT USE a graph neural network (D-MPNN / "
        "Chemprop): stage 3 runs with Random Forest. This is a DECISION taken "
        "on 25 December 2026 — in runs after that date chemprop is not tried "
        "at all, so there is no such thing as \"falling back\" either.",
    "kayit_yok": "not stated in this run's record",
}

TAHMIN = {
    "yerlestirme_olcum_notu":
        "10 December 2026, i7-5500U / 4 logical cores, WSL1, exhaustiveness "
        "16, 4 parallel jobs. NOT MEASURED on Colab.",
}

YAN_HEDEF_NOTLARI = [
    YAN_HEDEF_KISA,
    "Direct docking ADDS TIME to the run: as many Vina runs as the number of "
    "candidates × the number of off-targets. Not measured on Colab; the only "
    "figure measured locally is about 87.5 s/ligand (on a different machine, "
    "4 parallel jobs).",
    "Every off-target is measured with its own control drug, and the control "
    "is docked in the SAME run; if the control does not dock, NO warning is "
    "produced for that target and the reason is written (saying 'clean' with "
    "an invented threshold is worse than not looking).",
    "If direct docking was not done, the old route is used: the tables of "
    "OTHER targets' FINISHED runs are joined by molecule identity. That route "
    "is not a measurement — a candidate being there depends on its having "
    "passed that target's own screening and its own ranking, that is, on "
    "coincidence.",
]

# ===========================================================================
# TESTLER
# ===========================================================================
TESTLER = {
    "uyari.baslik":
        "The settings in this section CHANGE the scientific result",
    "uyari.maddeler.0":
        "Every choice here changes the run's result; if you leave the "
        "defaults, the tool runs as it is today, with the recommended "
        "settings.",
    "uyari.maddeler.1":
        "A test that is switched off DOES NOT mean \"clean\": that question "
        "is simply never asked. The result page writes every switched-off "
        "test as \"SWITCHED OFF\", not as \"no warning\".",
    "uyari.maddeler.2":
        "The rankings of two runs made with different settings CANNOT be "
        "compared with each other: the consensus score is a relative score, "
        "computed against the molecules in the same run.",
    "uyari.maddeler.3":
        "If you switch off the blood-brain barrier gate on a brain-related "
        "target, the result CARRIES NO claim of \"can reach the brain\"; the "
        "result page writes this at the very top.",
    "kapatildi_sozu": "SWITCHED OFF (the user did not want this test)",

    "kapi_secenekleri.katalog.ad": "The target's own gate (recommended)",
    "kapi_secenekleri.katalog.ne_yapar":
        "The gate written for that target in the catalogue is applied: the "
        "blood-brain barrier gate on brain-related targets, the drug-likeness "
        "gate (Lipinski + Veber) on the others. Which gate was chosen and why "
        "is written in the target's own justification.",
    "kapi_secenekleri.bbb.ad":
        "Blood-brain barrier gate (chosen by hand)",
    "kapi_secenekleri.bbb.ne_yapar":
        "The blood-brain barrier rule gate is applied even if the target is "
        "not brain-related.",
    "kapi_secenekleri.bbb.sinir":
        "On a target that is NOT brain-related this gate is scientifically "
        "wrong: a molecule that does not reach the brain is not defective for "
        "that target. Besides, the learned BBB probability is trained only on "
        "brain-related targets, so with this choice the gate is nothing but "
        "the RULE gate.",
    "kapi_secenekleri.ilac_benzeri.ad":
        "Drug-likeness gate: Lipinski + Veber (chosen by hand)",
    "kapi_secenekleri.ilac_benzeri.ne_yapar":
        "Lipinski + Veber is applied instead of the blood-brain barrier gate "
        "even if the target is brain-related.",
    "kapi_secenekleri.ilac_benzeri.sinir":
        "On a brain-related target this choice means the blood-brain barrier "
        "is NOT looked at at all: the result carries no claim of 'can reach "
        "the brain'.",
    "kapi_secenekleri.yok.ad": "NO gate — let no molecule be eliminated",
    "kapi_secenekleri.yok.ne_yapar":
        "No molecule drops out in the pre-screening; all the molecules you "
        "bring go into docking.",
    "kapi_secenekleri.yok.sinir":
        "Docking is the longest step, so the run gets markedly longer. Not "
        "being eliminated does not mean 'suitable': the question the gate asks "
        "is simply never asked.",

    "admet_uclari.ames.soru": SORU_AMES,
    "admet_uclari.cyp1a2.soru": SORU_CYP1A2,
    "admet_uclari.cyp2c19.soru": SORU_CYP2C19,
    "admet_uclari.cyp2c9.soru": SORU_CYP2C9,
    "admet_uclari.cyp2d6.soru": SORU_CYP2D6,
    "admet_uclari.cyp3a4.soru": SORU_CYP3A4,
    "admet_uclari.dili.soru": SORU_DILI,
    "admet_uclari.dili.kisa": KISA_DILI,
    "admet_uclari.herg.soru": SORU_HERG,
    "admet_uclari.pgp.soru": SORU_PGP,

    "ilac_benzerligi_etiketleri.brenk.ne_ise_yarar": NE_BRENK,
    "ilac_benzerligi_etiketleri.ghose.ne_ise_yarar": NE_GHOSE,
    "ilac_benzerligi_etiketleri.muegge.ne_ise_yarar": NE_MUEGGE,
    "ilac_benzerligi_etiketleri.nih.ad": AD_NIH,
    "ilac_benzerligi_etiketleri.nih.ne_ise_yarar": NE_NIH,
    "ilac_benzerligi_etiketleri.pains.ne_ise_yarar": NE_PAINS,
    "ilac_benzerligi_etiketleri.np_skoru.ad": AD_NP,
    "ilac_benzerligi_etiketleri.np_skoru.ne_ise_yarar": NE_NP,
    "ilac_benzerligi_etiketleri.sa_skoru.ad": AD_SA,
    "ilac_benzerligi_etiketleri.sa_skoru.ne_ise_yarar": NE_SA,
}


# ===========================================================================
# NASIL CALISIYOR
# ===========================================================================
NASIL_CALISIYOR = {
    "eleme_ve_etiket.eleyen":
        "Only the PRE-SCREENING GATE eliminates: the blood-brain barrier gate "
        "if the target is brain-related, the drug-likeness gate (Lipinski + "
        "Veber) if not.",
    "eleme_ve_etiket.etiketleyen":
        "Everything else is a LABEL: PAINS, Brenk, NIH, Ghose, Muegge, QED, "
        "the SA/NP scores and the nine ADMET endpoints eliminate no molecule, "
        "they are only written beside it.",

    "bbb_modeli.ne":
        "The blood-brain barrier gate has two parts: first the RULE gate (the "
        "limits below), then the probability given by a learned classifier.",
    "bbb_modeli.bolme":
        "scaffold (Bemis-Murcko) split — molecules carrying the same scaffold "
        "are NOT split across the training and test sets; otherwise we would "
        "take the model's memorisation for success",
    "bbb_modeli.olculen_basari_nerede":
        "The model's measured performance (ROC-AUC, training/test counts, "
        "usability) is written in each run's OWN provenance: in the full "
        "report on the \"Results\" tab and in the package you download. We "
        "write no fixed number here, because that number belongs to the "
        "moment the model was trained.",

    "kademeler.uyari_yok": "no warning",
    "kademeler.sinirda": "borderline",
    "kademeler.ekstrapolasyon": "OUTSIDE THE MODEL'S TRAINING CHEMISTRY",

    "eklenmeyenler.egan":
        "Its numeric limit (PSA 131.6 / logP 5.88) could not be verified in an "
        "accessible source; Egan's original method is an ellipse, not a box. A "
        "threshold whose source cannot be shown is not added.",
    "eklenmeyenler.lead_likeness":
        "The documented version wants LogD at pH 7.4; LogD cannot be computed "
        "reliably with open source (the same limit as for full CNS-MPO). "
        "Besides, only 8.6% of the library passes: the rule is for starting "
        "molecules.",
    "eklenmeyenler.rule_of_3":
        "A fragment-screening rule; this project is not a fragment screen "
        "(3.1% of the library passes).",
    "eklenmeyenler.admet_kalan":
        "There are NO predictions for absorption (HIA, Caco-2, logS), "
        "distribution (plasma protein binding, volume of distribution), "
        "excretion (clearance, half-life) or toxicity beyond what is listed; "
        "each needs its own trained model and its own data set. These DO NOT "
        "COME with ChEMBL's target-IC50 query: they are properties of the "
        "molecule, not a protein target, and most need a numeric prediction "
        "(regression), not yes/no. METABOLISM (CYP450) WAS ADDED on 23 "
        "December 2026: there is an inhibition label for five enzymes "
        "(CYP3A4, 2D6, 2C9, 2C19, 1A2) — but ONLY inhibition (drug-drug "
        "interaction); whether the molecule is BROKEN DOWN by that enzyme "
        "(being a substrate) is still not measured. BOTH ENDS OF TOXICITY "
        "were also added on 23 December 2026: liver damage (DILI) and "
        "mutation risk (Ames). Each has its own limit: DILI was trained on "
        "only 475 molecules (below the project's own criterion of 500) and "
        "its label comes from reports in humans, so for a molecule never "
        "tried, 'not reported' does not mean 'safe'; Ames measures mutation "
        "in bacteria and DOES NOT SAY whether it causes cancer in humans. The "
        "rest of toxicity (organ toxicity other than cardiac, reproductive "
        "toxicity, long-term exposure) is still MISSING. It can be supplied "
        "with an external CSV: --external-admet.",

    # --- Etiket uc noktalari ---
    "etiket_uclari.ames.soru": SORU_AMES,
    "etiket_uclari.ames.esik_notu":
        "NO THRESHOLD: the label comes from the experiment itself as a BINARY "
        "value. SCOPE: the Ames test measures mutation IN BACTERIA; it DOES "
        "NOT SAY whether it causes cancer in humans. A molecule that comes out "
        "non-mutagenic can be carcinogenic, and the other way round. The test "
        "is a first screen, not the last word.",
    "etiket_uclari.ames.veri_kaynagi":
        "The TDC 'AMES' collection (Xu et al. 2012 Ames mutagenicity "
        "collection), from scikit-fingerprints' Hugging Face mirror",

    "etiket_uclari.cyp1a2.soru": SORU_CYP1A2,
    "etiket_uclari.cyp1a2.esik_notu": CYP_ESIK,
    "etiket_uclari.cyp2c19.soru": SORU_CYP2C19,
    "etiket_uclari.cyp2c19.esik_notu": CYP_ESIK,
    "etiket_uclari.cyp2c9.soru": SORU_CYP2C9,
    "etiket_uclari.cyp2c9.esik_notu": CYP_ESIK,
    "etiket_uclari.cyp2d6.soru": SORU_CYP2D6,
    "etiket_uclari.cyp2d6.esik_notu": CYP_ESIK,
    "etiket_uclari.cyp3a4.soru": SORU_CYP3A4,
    "etiket_uclari.cyp3a4.esik_notu":
        "SCOPE: what is measured is INHIBITION (drug-drug interaction), NOT "
        "whether the molecule is BROKEN DOWN by this enzyme; being a substrate "
        "is a different kind of experiment and is not in this query. "
        "THRESHOLD: 10 µM, the established default in binary CYP inhibition "
        "classification. NOT an authoritative or regulatory threshold: a "
        "convention, not a measurement.",

    "etiket_uclari.dili.soru": SORU_DILI,
    "etiket_uclari.dili.kisa": KISA_DILI,
    "etiket_uclari.dili.esik_notu":
        "NO THRESHOLD: the label comes from the experiment itself as a BINARY "
        "value, it is not produced with a concentration threshold. THE REAL "
        "LIMIT IS ELSEWHERE: this collection holds only 475 molecules — BELOW "
        "the project's own criterion of 'at least 500 rows'. That is why a "
        "WEAK warning stands on the model card. Besides, the label comes from "
        "reports IN HUMANS, so it can only be known for drugs that have "
        "reached the market; for a molecule never tried, 'no damage reported' "
        "DOES NOT mean 'safe'.",
    "etiket_uclari.dili.veri_kaynagi":
        "The TDC 'DILI' collection (Xu et al. 2015; data from the US FDA's "
        "National Center for Toxicological Research), from "
        "scikit-fingerprints' Hugging Face mirror",

    "etiket_uclari.herg.soru": SORU_HERG,
    "etiket_uclari.herg.esik_notu":
        "10 µM is the most common default in binary classification, but there "
        "is NO single authoritative threshold: some groups argue for 1 µM, "
        "there are papers working with several thresholds, and no regulatory "
        "guideline fixes a threshold.",
    "etiket_uclari.pgp.soru": SORU_PGP,
    "etiket_uclari.pgp.esik_notu":
        "The original Broccatelli (2011) collection uses not a binary "
        "threshold but a GAP (inhibitor <= 15 µM, non-inhibitor >= 100 µM). "
        "The 10 µM binary threshold here is the criterion of the "
        "multi-target ABCB1/ABCC1/ABCG2 collection dated 2021.",

    # --- Filtreler ---
    "filtreler.lipinski.ad": "Lipinski (the rule of five)",
    "filtreler.lipinski.ne_ise_yarar":
        "absorption in drugs taken by mouth; the most common drug-likeness "
        "criterion",
    "filtreler.lipinski.dogal_urunde":
        "PARTLY — which is why 1 violation is allowed",
    "filtreler.lipinski.kaynak":
        "Lipinski C.A. et al., Adv. Drug Deliv. Rev. 2001, 46, 3-26 (first "
        "published 1997, Adv. Drug Deliv. Rev. 23, 3-25)",
    "filtreler.veber.ne_ise_yarar":
        "passage through the gut when taken by mouth; penalises the molecule's "
        "flexibility and polar surface",
    "filtreler.veber.dogal_urunde":
        "PARTLY — macrocycles fail unfairly because of their flexibility",
    "filtreler.ghose.ne_ise_yarar": NE_GHOSE,
    "filtreler.ghose.dogal_urunde":
        "UNRELIABLE — on its own 30.1% of the library passes",
    "filtreler.ghose.kaynak":
        "Ghose A.K. et al., J. Comb. Chem. 1999, 1(1), 55-68 (the limit values "
        "were taken verbatim from the ChemAxon JChem document, version of 21 "
        "December 2022)",
    "filtreler.muegge.ne_ise_yarar": NE_MUEGGE,
    "filtreler.muegge.dogal_urunde": "PARTLY — 52.2% passes",
    "filtreler.muegge.kaynak":
        "Muegge I. et al., J. Med. Chem. 2001, 44(12), 1841-1846 (the limit "
        "values were taken verbatim from the ChemAxon JChem document; that "
        "page gives the rule but no source citation, and the citation is still "
        "to be verified)",
    "filtreler.pains.ne_ise_yarar": NE_PAINS,
    "filtreler.pains.dogal_urunde":
        "SUITABLE — it flags 5.4% of the library",
    "filtreler.brenk.ne_ise_yarar": NE_BRENK,
    "filtreler.brenk.dogal_urunde":
        "CANNOT BE USED AS A SCREEN — 89.4% is flagged",
    "filtreler.nih.ad": AD_NIH,
    "filtreler.nih.ne_ise_yarar": NE_NIH,
    "filtreler.nih.dogal_urunde":
        "CANNOT BE USED AS A SCREEN — 44% is flagged",
    "filtreler.nih.kaynak":
        "Jadhav A. et al. / the NIH MLSMR unwanted-structure list (RDKit "
        "FilterCatalog NIH)",
    "filtreler.qed.ad": "QED (quantitative estimate of drug-likeness)",
    "filtreler.qed.ne_ise_yarar":
        "squeezes eight properties into a single 0-1 score",
    "filtreler.qed.esik": "NO threshold — used as a score",
    "filtreler.qed.dogal_urunde":
        "suitable as a score, not as a threshold (with a threshold of 0.5, "
        "38.8% of the library would remain)",
    "filtreler.sa_skoru.ad": AD_SA,
    "filtreler.sa_skoru.ne_ise_yarar": NE_SA,
    "filtreler.sa_skoru.dogal_urunde":
        "A natural product can already be obtained from nature; a high SA "
        "score is NOT a reason to ELIMINATE, only the information that it is "
        "'hard to synthesise, isolation may be needed'.",
    "filtreler.np_skoru.ad": AD_NP,
    "filtreler.np_skoru.ne_ise_yarar": NE_NP,
    "filtreler.np_skoru.dogal_urunde":
        "A sanity check confirming that our library really is natural "
        "products. Measured: 88.5% is >= 1.",
}


# ===========================================================================
# HEPSINI TEK SOZLUKTE TOPLA
# ===========================================================================
def tumu():
    """Yol -> Ingilizce. Anahtarlar katalogdaki yollarla BIREBIR ayni."""
    d = {}
    for yol, metin in HEDEFLER.items():
        d["hedefler." + yol] = metin
    for yol, metin in TESTLER.items():
        d["testler." + yol] = metin
    for yol, metin in NASIL_CALISIYOR.items():
        d["nasil_calisiyor." + yol] = metin
    for yol, metin in MODEL_MOTORU.items():
        d["model_motoru." + yol] = metin
    for yol, metin in TAHMIN.items():
        d["tahmin." + yol] = metin
    for yol, metin in ADIM_ARALIGI.items():
        d["adim_araligi." + yol] = metin
    # Adim adlari IKI yerde geciyor: `adimlar` ve `adim_araligi.adimlar`.
    # Ikisi de ayni sozlukten geliyor, yani ayrisamazlar.
    # Asama 0 (hazirlik) ARALIGIN DISINDA: her kosumda kosuyor, kullanici
    # oradan baslatamiyor. Bu yuzden aralik listesinde yok ve anahtari da
    # uretilmiyor -- uretseydik karsiligi olmayan bir ceviri dururdu.
    for no, ad in ADIM_AD.items():
        d["adimlar.%d.ad" % no] = ad
        if no != 0:
            d["adim_araligi.adimlar.%d.ad" % no] = ad
    for no, kisa in ADIM_KISA.items():
        d["adimlar.%d.kisa" % no] = kisa
        if no != 0:
            d["adim_araligi.adimlar.%d.kisa" % no] = kisa
    for no, nicin in ADIM_NICIN.items():
        d["adimlar.%d.nicin" % no] = nicin
    # Ek kosum ile ek analizler AYNI ekleri anlatiyor.
    for yol, metin in EK.items():
        d["ek_kosum.ekler." + yol] = metin
        d["ek_analizler.ekler." + yol] = metin
    d["ek_kosum.gpu_yok_sebebi"] = (
        "This extra run wants a GPU but there is NO graphics card in this "
        "Colab session. The GNINA binary is 1.9 GB; downloading it without a "
        "GPU would eat into the quota for nothing and the CNN still could not "
        "run. In Colab, choose Runtime → Change runtime type → T4 GPU and "
        "submit the job again.")
    d["ek_kosum.nasil"] = (
        "The extra run is a separate job: it is submitted in a Colab session "
        "with a GPU AFTER the main run has finished. The main run's results "
        "are not recomputed; they are read from the resume package on the "
        "server.")
    d["ek_analizler.bicimler.ayni.ad"] = "In the same run"
    d["ek_analizler.bicimler.ayni.aciklama"] = (
        "Runs inside the main run; one Colab session, one result file.")
    d["ek_analizler.bicimler.ayri.ad"] = "In a separate run"
    d["ek_analizler.bicimler.ayri.aciklama"] = (
        "Left as a second job after the main run has finished; it carries on "
        "from the main run's resume package, so you do not have to upload a "
        "file.")
    d["ek_analizler.ortamlar.islemci.ad"] = "CPU (no GPU needed)"
    # --- Kisa adlar, ozel adlar, kaynak kunyeleri ---
    for anahtar, ad in HEDEF_ADLARI.items():
        d["hedefler.%s.ad" % anahtar] = ad
    for anahtar, tam in HEDEF_TAM_AD_EK.items():
        d["hedefler.%s.tam_ad" % anahtar] = tam
    d.update(KAYNAKLAR)
    for uc, kisa in UC_KISA.items():
        d["nasil_calisiyor.etiket_uclari.%s.kisa" % uc] = kisa
        d["testler.admet_uclari.%s.kisa" % uc] = kisa
    for uc, kaynak in UC_VERI_KAYNAGI.items():
        d["nasil_calisiyor.etiket_uclari.%s.veri_kaynagi" % uc] = kaynak
    for f, ad in FILTRE_ADLARI.items():
        d["nasil_calisiyor.filtreler.%s.ad" % f] = ad
        # Veber `filtreler`de var ama ilac-benzerligi ETIKET listesinde
        # yok (o liste yalnizca etiketleri sayiyor, kapiyi degil).
        if f != "veber":
            d["testler.ilac_benzerligi_etiketleri.%s.ad" % f] = ad
    d["nasil_calisiyor.filtreler.lipinski.esik"] = (
        "MW<=500, cLogP<=5, HBD<=5, HBA<=10; at most 1 violation")
    d["nasil_calisiyor.filtreler.veber.esik"] = (
        "rotatable bonds<=10 and (TPSA<=140 Å² or HBD+HBA<=12)")
    d["nasil_calisiyor.kademeler.uyari"] = "WARNING"
    # Adim 3 ve 5'in adlari (ADIM_AD'da yoklar: 3 kapinin ardindaki
    # tahmin adimi, 5 yeniden puanlama).
    d["adimlar.3.ad"] = "Predicting which ones fit the target"
    d["adim_araligi.adimlar.3.ad"] = d["adimlar.3.ad"]
    d["adimlar.3.kisa"] = "Prediction"
    d["adim_araligi.adimlar.3.kisa"] = d["adimlar.3.kisa"]
    d["adimlar.5.kisa"] = "Re-score"
    d["adim_araligi.adimlar.5.kisa"] = d["adimlar.5.kisa"]
    # Adimlarin `teknik` etiketi: ekranda kucuk puntoyla duran teknik ad.
    for no, teknik in {
        0: "setup (packages, AutoDock Vina)",
        1: "data preparation (ChEMBL training data + the molecules)",
        2: "pre-screening gate and ADMET descriptors",
        3: "machine-learning ranking (Random Forest)",
        4: "redocking check + docking (THE LONGEST STEP)",
        5: "PLIP interaction analysis (+ CNN if a GPU is present)",
        6: "consensus ranking",
        7: "result page",
    }.items():
        d["adimlar.%d.teknik" % no] = teknik
    # Ek kosumun CNN eki.
    for on in ("ek_kosum", "ek_analizler"):
        d[on + ".ekler.cnn.ad"] = "CNN re-scoring (GNINA)"
        d[on + ".ekler.cnn.ortam_adi"] = "A Colab session with a GPU"
    d["ek_analizler.ortamlar.gpu.ad"] = "A session with a GPU"
    d["yan_hedef_kisa"] = YAN_HEDEF_KISA
    for i, metin in enumerate(YAN_HEDEF_NOTLARI):
        d["yan_hedef_notlari.%d" % i] = metin
    return d


# ===========================================================================
# KISA ADLAR, OZEL ADLAR VE KAYNAK KUNYELERI
# ===========================================================================
# Burada cogu metin INGILIZCEDE DE AYNI: "PAINS", "hERG", "EGFR" ozel ad.
# Yine de tek tek yaziliyor, cunku "cevirisi ayni" ile "cevirisi unutuldu"
# ayni sey degil: yazilmasaydi sayfada " (Türkçe)" isaretiyle gorunur ve
# eksik ceviri sanilirdi.
HEDEF_ADLARI = {
    "abl1": "ABL1", "ache": "AChE", "braf": "BRAF", "ca2": "CA II",
    "ca9": "CA IX", "cdk2": "CDK2", "cdk4": "CDK4", "cdk6": "CDK6",
    "egfr": "EGFR", "maob": "MAO-B", "met": "c-MET", "parp1": "PARP1",
    "pdgfra": "PDGFRA", "vegfr2": "VEGFR2",
}
HEDEF_TAM_AD_EK = {
    "ache": "human acetylcholinesterase",
    "maob": "human monoamine oxidase B",
    "ca2": "human carbonic anhydrase II",
}
# Kaynak kunyeleri CEVRILMIYOR, yalnizca "ve ark." -> "et al." oluyor ve
# parantez ici Turkce aciklamalar Ingilizceye donuyor. Dergi adi, cilt,
# sayfa ve doi oldugu gibi kaliyor: onlar ad, cumle degil.
KAYNAKLAR = {
    "hedefler.braf.kapi_kaynagi":
        "Wen et al. 2022, Lancet Oncol 23(1):53-64 (ROAR phase 2), "
        "doi:10.1016/S1470-2045(21)00578-7 (PubMed)",
    "hedefler.parp1.kapi_kaynagi":
        "de Gooijer et al. 2018, Mol Pharm 15(11):5236-5243, "
        "doi:10.1021/acs.molpharmaceut.8b00742; Staniszewska et al. 2024, "
        "Clin Cancer Res 30(7):1338-1351, doi:10.1158/1078-0432.CCR-23-2094 "
        "(both on PubMed)",
    "hedefler.vegfr2.kapi_kaynagi":
        "Le Rhun et al. 2019, Cancer Treat Rev 80:101896, "
        "doi:10.1016/j.ctrv.2019.101896; van Tellingen et al. 2015, Drug "
        "Resist Updat 19:1-12, doi:10.1016/j.drup.2015.02.002 (both on "
        "PubMed)",
    "nasil_calisiyor.bbb_modeli.veri_kaynagi": "B3DB (theochem/B3DB)",
    "nasil_calisiyor.filtreler.brenk.kaynak":
        "Brenk R. et al., ChemMedChem 2008, 3(3), 435-444 (RDKit "
        "FilterCatalog BRENK)",
    "nasil_calisiyor.filtreler.pains.kaynak":
        "Baell J.B., Holloway G.A., J. Med. Chem. 2010, 53(7), 2719-2740 "
        "(RDKit FilterCatalog PAINS)",
    "nasil_calisiyor.filtreler.qed.kaynak":
        "Bickerton G.R. et al., Nat. Chem. 2012, 4(2), 90-98 (RDKit QED)",
    "nasil_calisiyor.filtreler.veber.kaynak":
        "Veber D.F. et al., J. Med. Chem. 2002, 45(12), 2615-2623, "
        "doi:10.1021/jm020017n (PubMed 12036371)",
    "nasil_calisiyor.filtreler.sa_skoru.kaynak":
        "Ertl P., Schuffenhauer A., J. Cheminform. 2009, 1:8 (RDKit "
        "Contrib/SA_Score)",
    "nasil_calisiyor.filtreler.np_skoru.kaynak":
        "Ertl P. et al., J. Chem. Inf. Model. 2008, 48(1), 68-74 (RDKit "
        "Contrib/NP_Score)",
}
# ADMET uc noktalarinin KISA adlari: iki yolda birden geciyor
# (`nasil_calisiyor.etiket_uclari` ve `testler.admet_uclari`).
UC_KISA = {
    "ames": "Mutation risk (Ames)",
    "cyp1a2": "CYP1A2 inhibition",
    "cyp2c19": "CYP2C19 inhibition",
    "cyp2c9": "CYP2C9 inhibition",
    "cyp2d6": "CYP2D6 inhibition",
    "cyp3a4": "CYP3A4 inhibition",
    "dili": KISA_DILI,
    "herg": "hERG",
    "pgp": "P-gp",
}
UC_VERI_KAYNAGI = {
    "cyp1a2": "ChEMBL CHEMBL3356 — Cytochrome P450 1A2",
    "cyp2c19": "ChEMBL CHEMBL3622 — Cytochrome P450 2C19",
    "cyp2c9": "ChEMBL CHEMBL3397 — Cytochrome P450 2C9",
    "cyp2d6": "ChEMBL CHEMBL289 — Cytochrome P450 2D6",
    "cyp3a4": "ChEMBL CHEMBL340 — Cytochrome P450 3A4",
    "herg": "ChEMBL CHEMBL240 — Voltage-gated potassium channel KCNH2 (hERG)",
    "pgp": "ChEMBL CHEMBL4302 — ATP-dependent translocase ABCB1 (P-gp)",
}
# Filtrelerin ADI: cogu kisinin soyadi, Ingilizcede de ayni.
FILTRE_ADLARI = {
    "brenk": "Brenk", "ghose": "Ghose", "muegge": "Muegge", "pains": "PAINS",
    "veber": "Veber",
}
