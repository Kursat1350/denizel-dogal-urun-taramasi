---
baslik: What is docking, and what does its score not tell you?
ozet: Docking tries on a computer how a molecule might sit in a protein's pocket and gives it a score. We explain what the score is good for and why it is not a result on its own.
ilk_yayin: 2026-12-27
son_gozden_gecirme: 2026-12-28
# TASLAK: ceviri Arat'in gozden gecirmesini bekliyor (28 Aralik 2026).
taslak: evet
kaynaklar:
  - Trott and Olson, AutoDock Vina: improving the speed and accuracy of docking, Journal of Computational Chemistry (2010) | https://doi.org/10.1002/jcc.21334
  - Bender et al., A practical guide to large-scale docking, Nature Protocols (2021) | https://doi.org/10.1038/s41596-021-00597-z
  - Warren et al., A critical assessment of docking programs and scoring functions, Journal of Medicinal Chemistry (2006) | https://doi.org/10.1021/jm050362n
  - Su et al., Comparative assessment of scoring functions: the CASF-2016 update, Journal of Chemical Information and Modeling (2019) | https://doi.org/10.1021/acs.jcim.8b00545
ogreneceksin:
  - How the program places a molecule in the pocket
  - The unit of the score and how wrong it can be
  - How we check the method
  - Why scoring better than a drug does not mean being better than the drug
seri: A candidate's journey
sira: 5
canli_ornek_hedef: egfr
olculen_sayilar:
  - egfr.ilac
  - egfr.ilac_skoru
  - egfr.ilaci_gecen
---

You have a lock and thousands of keys. You do not have time to try them one by one. If you know the three-dimensional shapes of the keys and the lock, you can ask the computer: which ones look like they fit the hole?

Docking does roughly this. The lock is the target protein and the key is a small molecule.

## What does the program do?

The program we use is called AutoDock Vina. It tries the molecule in many different poses in the pocket of the protein. It rotates the molecule, turns its bendable bonds, and calculates a score for each pose. In the end it returns the best-scoring poses. In this calculation the protein is treated as largely motionless [1]. In reality proteins move, so the lock in the key analogy is actually a bit soft.

The unit of the score is kcal/mol, a unit of energy. The more negative the number, the better the attachment the program predicts. So minus nine is a better score than minus seven.

## How much can we trust the score?

There are two separate questions, and their answers are different.

**How does the molecule sit in the pocket?** Docking is not bad at this. The authors of Vina tested the program on examples where the correct pose is known from experiments. In 80% of 116 examples that were not used to tune the program, Vina found a result close to the correct pose [1].

**How strongly does the molecule attach?** Here docking is weak. In the same paper the error of Vina's prediction of binding strength is given as 2.85 kcal/mol [1]. If you calculate this for room temperature, it means a more than hundredfold swing in binding strength.

Independent tests point the same way. In a study that tried 10 docking programs and 37 scoring methods, none could predict binding strength in a useful way [3]. A newer comparison published in 2019 also found that scoring methods were more successful at choosing the correct pose than at ranking by strength [4].

## Then why do we use it?

Because it helps shrink a very large pile. A practical guide published in 2021 says this openly: docking cannot reliably rank a list from top to bottom, but it can separate a small group that is likely to bind from the large crowd that is not expected to [2]. According to the guide, the real test of the method is the experiment [2].

Read our lists this way. The molecule in first place may not be better than the one in third. The group at the top of the list is worth looking at earlier than those that did not make the list.

## How do we check the method?

Before starting a screening we run a small exam. In the experimentally solved structure of the protein, there is already a molecule sitting inside the pocket. We take it out, ask the program to place it again, and compare the place it finds with the real place. If the difference is less than 2 Å, the exam counts as passed; this is a measure commonly used in the field [1]. Å (angstrom) is one ten-billionth of a meter. On a target that does not pass the exam, the screening stops.

This exam shows only one thing: the program can put a known molecule in the right place in this pocket. It does not show that new molecules really attach.

## Comparing with a known drug

In every screening we also include a known drug for that target. For EGFR this drug is erlotinib. In the box below you will see the score the drug got and how many candidates scored better than it.

Be careful when you read that row. The sentence "scored better than the drug" does not mean "more effective than the drug". There are two reasons. The error in the score can be larger than the difference between molecules. And erlotinib is a drug that has been tested in the laboratory and in patients; for our candidates we have only a computer score.

To take a candidate seriously, the next step is a real binding experiment in the laboratory. We have not taken that step for any molecule on this site.
