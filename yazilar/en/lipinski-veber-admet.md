---
baslik: How drug-like is a molecule? Lipinski, Veber and ADMET
ozet: A molecule that attaches well to a protein cannot become a drug if it is not absorbed from the gut or if it harms the heart. We explain the rules used to anticipate this and where those rules go wrong.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-28
# TASLAK: ceviri Arat'in gozden gecirmesini bekliyor (28 Aralik 2026).
taslak: evet
kaynaklar:
  - Lipinski et al., Experimental and computational approaches to estimate solubility and permeability in drug discovery and development settings, Advanced Drug Delivery Reviews (2001) | https://doi.org/10.1016/s0169-409x(00)00129-0
  - Veber et al., Molecular properties that influence the oral bioavailability of drug candidates, Journal of Medicinal Chemistry (2002) | https://doi.org/10.1021/jm020017n
  - Ganesan, The impact of natural products upon modern drug discovery, Current Opinion in Chemical Biology (2008) | https://doi.org/10.1016/j.cbpa.2008.03.016
  - Doak et al., Oral druggable space beyond the rule of 5, Chemistry & Biology (2014) | https://doi.org/10.1016/j.chembiol.2014.08.013
  - Sanguinetti and Tristani-Firouzi, hERG potassium channels and cardiac arrhythmia, Nature (2006) | https://doi.org/10.1038/nature04710
  - Zanger and Schwab, Cytochrome P450 enzymes in drug metabolism, Pharmacology & Therapeutics (2013) | https://doi.org/10.1016/j.pharmthera.2012.12.007
  - Mortelmans and Zeiger, The Ames Salmonella/microsome mutagenicity assay, Mutation Research (2000) | https://doi.org/10.1016/s0027-5107(00)00064-6
ogreneceksin:
  - The four items of Lipinski's rule of five and what they ask
  - That natural products that break the rule can still become drugs
  - What the five letters of ADMET stand for
  - The difference between eliminating and writing a warning
seri: A candidate's journey
sira: 4
---

Imagine a molecule that attaches very well to the target protein. You swallow the pill, but the molecule does not pass from the gut into the blood. Or it does, and the liver breaks it down within minutes. In both cases, that good attachment is of no use.

So people searching for drugs ask a second question besides attaching to the protein: can this molecule behave like a drug in the body?

## Lipinski's rule of five

Christopher Lipinski and colleagues identified four properties that increase the chance that a molecule taken by mouth will be poorly absorbed. All of the limits are five or a multiple of five, which is where the rule gets its name [1].

| Property | Limit | In plain words |
| --- | --- | --- |
| Molecular weight | at most 500 [1] | A large molecule has trouble crossing a membrane |
| Fat-solubility measure (logP) | at most 5 [1] | A molecule that loves fat too much dissolves poorly in water |
| Groups that donate hydrogen bonds | at most 5 [1] | A molecule that clings tightly to water has trouble entering the membrane |
| Groups that accept hydrogen bonds | at most 10 [1] | For the same reason |

Note what the rule asks. Its only subject is absorption. It says nothing about whether the molecule will help the disease or whether it is safe.

## What Veber added

In 2002, Daniel Veber and colleagues looked at more than 1,100 candidate molecules tested in rats. They found that the flexibility of the molecule and its polar surface were important. Molecules with no more than 10 rotatable bonds and a polar surface area not above 140 Å² passed into the blood better when taken by mouth [2].

The same study also showed that the 500 weight limit alone does not separate good molecules from bad ones [2].

## Do marine molecules follow these rules?

Most do, and some do not. Some of the molecules in nature are larger and more complex than drug companies are used to.

Those that do not follow the rules are not lost from the start either. A study of 24 natural products that led to an approved drug between 1970 and 2006 found that half of them followed Lipinski's rule and half did not. The rate of becoming an orally taken drug was the same in both groups [3]. A broader review also showed that there are orally taken drugs well outside the limits of the rule, and that natural products are an important source of them [4].

For this reason our tool lets one item of Lipinski's rule be exceeded. And we use the rule as a gate only for targets outside the brain. For targets in the brain like EGFR, the gate is the [blood-brain barrier](kan-beyin-bariyeri.html) gate.

## ADMET: five letters, five questions

ADMET is made up of the initial letters of five English words. Each letter asks a question about the molecule's journey through the body.

| Letter | Question | What our tool has today |
| --- | --- | --- |
| A (absorption) | Does it pass into the blood? | No separate prediction; Lipinski and Veber give a rough idea |
| D (distribution) | Where does it go in the body? | There are predictions for crossing into the brain and for interaction with P-gp, nothing else |
| M (metabolism) | Which enzymes does it interact with? | There are warnings for inhibition of five CYP enzymes |
| E (excretion) | How long does it take to leave the body? | None |
| T (toxicity) | Does it cause harm? | There are warnings for heart rhythm, liver and mutation, nothing else |

The rows that say "none" are information too. If we have not looked at something, we cannot say there is no problem there.

## What the warnings mean

**Heart rhythm (hERG).** hERG is a channel that works in the electrical system of the heart. Many drugs that do not resemble each other at all can block this channel and cause a dangerous rhythm disturbance. This is one of the common reasons drug candidates are eliminated in safety trials [5].

**CYP enzymes.** About a dozen enzymes in this family are responsible for transforming 70 to 80% of the drugs we use in the body [6]. If a molecule inhibits these enzymes, another drug taken together with it can build up in the blood.

**Mutation (Ames test).** This is a first screen that looks at whether a molecule causes DNA changes in bacteria [7]. The absence of a problem in bacteria does not prove that it will not cause cancer in humans.

**Liver.** Our data are weakest here. The model learns from reports made for drugs on the market. For a molecule that has never been tested, "no report" does not mean "safe".

## Eliminating versus writing a warning

In our tool, the only place that eliminates a molecule is the pre-screening gate. None of the ADMET warnings eliminates anything; they put a note next to the molecule.

The reason is simple: these warnings are predictions too. Rather than silently losing a good molecule because of a wrong warning, we write the note and leave the decision to the reader. And for a molecule with no warning, we do not say "safe" either.
