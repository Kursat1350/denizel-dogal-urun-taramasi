---
baslik: The blood-brain barrier: why is it so hard to reach the brain?
ozet: The wall of the brain's blood vessels does not let most drugs through. In glioblastoma, a molecule attaching to a protein is therefore not enough; it must first reach the tumor.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-28
# TASLAK: ceviri Arat'in gozden gecirmesini bekliyor (28 Aralik 2026).
taslak: evet
kaynaklar:
  - Abbott et al., Structure and function of the blood-brain barrier, Neurobiology of Disease (2010) | https://doi.org/10.1016/j.nbd.2009.07.030
  - Pardridge, The blood-brain barrier: bottleneck in brain drug development, NeuroRx (2005) | https://doi.org/10.1602/neurorx.2.1.3
  - Sarkaria et al., Is the blood-brain barrier really disrupted in all glioblastomas?, Neuro-Oncology (2018) | https://doi.org/10.1093/neuonc/nox175
  - van Tellingen et al., Overcoming the blood-brain tumor barrier for effective glioblastoma treatment, Drug Resistance Updates (2015) | https://doi.org/10.1016/j.drup.2015.02.002
  - Wager et al., Moving beyond rules: the development of a central nervous system multiparameter optimization (CNS MPO) approach, ACS Chemical Neuroscience (2010) | https://doi.org/10.1021/cn100008c
  - de Gooijer et al., ABCB1 attenuates the brain penetration of the PARP inhibitor AZD2461, Molecular Pharmaceutics (2018) | https://doi.org/10.1021/acs.molpharmaceut.8b00742
  - Meng et al., A curated diverse molecular database of blood-brain barrier permeability with chemical descriptors, Scientific Data (2021) | https://doi.org/10.1038/s41597-021-01069-5
ogreneceksin:
  - Why the barrier exists and how it works
  - Why leakage in the tumor is misleading
  - Which properties of a molecule make crossing harder
  - What the barrier gate in our tool knows and does not know
seri: A candidate's journey
sira: 3
canli_ornek_hedef: egfr
---

The nerve cells in the brain are very sensitive to the composition of the fluid around them. Blood, on the other hand, changes after a meal, during illness, or when a drug is taken. The brain protects itself from these changes with the wall of its blood vessels [1].

## How is the wall built?

The cells lining the inside of the capillaries in the brain are bound to each other very tightly, and it is hard for substances to leak between them. The cell membranes also contain transporter proteins. Some of these bring in substances the brain needs; others throw unwanted ones back into the blood [1]. This whole structure is called the **blood-brain barrier**.

The barrier treats drugs as foreign too. According to a 2005 review, more than 98% of small-molecule drugs cannot cross into the brain. For large molecules such as antibodies, the figure is close to 100% [2].

## But doesn't the tumor break the barrier?

It breaks part of it, and the misunderstanding comes from here.

A glioblastoma patient is given a contrast agent during imaging. Normally this agent cannot enter the brain, but it accumulates inside the tumor. From this it is easy to think that the barrier has collapsed completely in the tumor and that drugs will enter freely. A 2018 review that brings together clinical data argues that this is not true: in every patient the tumor also has regions where the barrier stays intact, and drugs that cross the barrier poorly do not reach the cells there in sufficient amounts [3].

The leakage is mostly in the center of the tumor. Glioblastoma cells also spread away from the center, into brain tissue that looks healthy, and the vessels there look more like a normal barrier [4].

## What makes it harder for a molecule to cross?

There is no exact formula, but some properties come up again and again. The scoring proposed by Pfizer researchers in 2010 looks at six properties [5]:

- the weight of the molecule
- how well it dissolves in fat
- the same measure at the acidity of blood
- how much of its surface is electrically polar
- the number of hydrogens it can donate to hydrogen bonds
- its basicity, that is, how prone it is to carry a positive charge in blood

The researchers applied this score to 119 drugs on the market for the brain. 74% of the drugs received a high score [5]. So roughly a quarter of them became drugs even though they did not look very suitable on paper. Rules like this describe probabilities; they do not have the last word.

## Crossing may not be enough

Some pumps in the barrier throw the molecule back out after it enters. The best known is a protein called P-gp.

An experimental molecule called AZD2461 is a good example. In the laboratory it passed easily through cell membranes. In an animal experiment, however, P-gp pumped it out, so little of it reached the brain, and the researchers did not support developing it for glioblastoma [6].

## What does our tool do?

When a target found in the tumor cell itself, like EGFR, is chosen, molecules first pass through the blood-brain barrier gate. The gate has two parts. The first is limits set on properties similar to those above. The second is a machine-learning model. The model is trained on an open dataset that collects 7,807 molecules previously reported as crossing into the brain or not [7].

We do not use this gate for VEGFR2, which is related to tumor vessels, because that target works on the blood-facing surface of the cell in the vessel wall. A molecule does not have to enter brain tissue to reach it. This is our interpretation, and it does not mean that the barrier is unimportant for that target: we simply do not predict brain crossing at all for VEGFR2 candidates.

It is important to know the limits of the gate:

- "Passed the gate" does not mean "crosses into the brain". It is a prediction, not an experiment.
- We also predict separately the chance that a molecule interacts with P-gp and write it next to the molecule, but this warning does not eliminate any molecule.
- A molecule that fails the gate is not deleted from the report. The table says why it was eliminated.

For AChE and MAO-B, which we look at for side effects, things are the other way round. There, being able to cross the barrier is not good news, because the unwanted effect only appears if the molecule enters the brain.

You can find all the limits and their reasons in the "How it works" tab on the [tool page](../hesapla.html).
