# -*- coding: utf-8 -*-
"""Üretilen sayfaların (kapak + sonuç sayfası) İngilizcesi (A72).

Anahtar: sayfadaki Türkçe metin, sayıları `{0}`, `{1}`… yapılmış hâliyle.
Biçim işaretleri: `**kalın**`, `*eğik*`, `` `kod` ``. İngilizce de aynı
işaretlerle yazılır; `src/sayfa_dili.py --yaz` onları sayfanın parça
biçimine çevirir.

Katalogdan gelen cümleler (hedefin rolü, kapı gerekçesi…) BURADA YOK:
`src/katalog_ingilizce.py`den kendiliğinden alınıyor.

Eksikleri görmek için:
    py -3 -X utf8 src/sayfa_dili.py --eksik docs/sonuclar.html docs/index.html docs/*/sonuc.html
"""

CEVIRI = {
    "**ADMET/BBB kapısı.** **{0}** ligandın hepsi kuralı geçti, güvenlik ağı hiç çalışmadı. Güvenlik ağı eşiği bu koşumda **{1}** ligandtı: kapıdan bu sayıdan az ligand geçerse, kalanlar birleşik skora göre buraya tamamlanır.":
        "**ADMET/BBB gate.** All **{0}** ligands passed the rule; the safety net never ran. The safety-net threshold in this run was **{1}** ligands: if fewer ligands than this pass the gate, the rest are filled in here by composite score.",
    "**Adaylar nasıl seçildi?** Bu koşum **tarama kipinde** çalıştı: skorlanan **{0}** molekülün yalnızca en iyi **{1}** tanesi yerleştirildi. Kip, yerleştirilebilir havuz (**{2}** ligand) **{3}** sınırının üstünde olduğu için böyle seçildi; hepsini yerleştirmek günler sürerdi. Yerleştirilmeyen moleküller **atılmadı** ve skorları tabloda duruyor — yalnızca üç boyutlu yerleştirme yapılmadı.":
        "**How were the candidates chosen?** This run worked in **screening mode**: of the **{0}** scored molecules, only the best **{1}** were docked. The mode was chosen because the dockable pool (**{2}** ligands) was above the **{3}** limit; docking all of them would have taken days. Molecules that were not docked were **not thrown away** and their scores stay in the table — only the three-dimensional docking was skipped.",
    "**Adaylar:** bütün adayların tablosu (her sütun, gizlenen satır yok) ve “Her ligandın akıbeti”: hiçbir ligand sessizce düşmez.":
        "**Candidates:** the table of all candidates (every column, no hidden rows) and “What happened to each ligand”: no ligand drops out silently.",
    "**Ana yol:** taramayı *bu sitede* kurarsın; hesaplama senin **kendi Google Colab hesabında**, kendi ücretsiz kotanla koşar. Molekülün **senin tarayıcında şifrelenir** ve şifre anahtarı sunucuya hiç gitmez — yani sunucuyu işleten kişi molekülünü okuyamaz. Kurulum gerekmez. **Sıra yok, bekleme yeri yok, takip kodu yok.**":
        "**Main route:** you set up the screen *on this site*; the computation runs in **your own Google Colab account**, on your own free quota. Your molecule is **encrypted in your browser** and the key never reaches the server — so the person running the server cannot read your molecule. Nothing to install. **No queue, no waiting room, no tracking code.**",
    "**Aşağıdakiler bu araçla yapılmış örnek koşumlardır.** Bir keşif iddiası, bir bulgu duyurusu ya da bitmiş bir çalışma değildir; aracın ne ürettiğini göstermek için buradalar. Aynı koşumu kendi molekülünüzle siz de yapabilirsiniz — yukarıdaki *Kendi molekülünle dene* kutusundan.":
        "**The runs below are examples made with this tool.** They are not a discovery claim, a findings announcement or a finished study; they are here to show what the tool produces. You can run the same screen with your own molecules — from the *Try it with your own molecule* box above.",
    "**Bu bir TAHMİNDİR.** Aşağıda gördüğün duruş, bilgisayarın hesapladığı bir *yerleştirme tahminidir*; deneyle ölçülmüş bir yapı değildir. Doğru molekülün yanlış duruşla iyi puan alması olağandır.":
        "**This is a PREDICTION.** The pose you see below is a *docking prediction* computed by the computer; it is not a structure measured by experiment. It is common for the right molecule to score well in the wrong pose.",
    "**Bu sayılar ne demek değil.** \"Eşiği geçen\", adayın o hedefte klinik referans ilaçtan daha iyi bir Vina skoru aldığı anlamına gelir — *ilaç olacağı* anlamına gelmez. Docking skoru bir sıralama aracıdır, bağlanma serbest enerjisinin ölçümü değildir. Vina skorları farklı reseptörler arasında doğrudan kıyaslanamaz; her hedef yalnızca *kendi* referansıyla karşılaştırılır. Hiçbir sonuç deneysel doğrulama yerine geçmez.":
        "**What these numbers do not mean.** \"Past the threshold\" means the candidate got a better Vina score on that target than the clinical reference drug — it does *not* mean it will become a drug. A docking score is a ranking tool, not a measurement of binding free energy. Vina scores cannot be compared directly across different receptors; each target is compared only with *its own* reference. No result replaces experimental validation.",
    "**Grafikler:** aşamaların ürettiği grafikler.":
        "**Figures:** the plots produced by the stages.",
    "**Hedefler aynı kapıdan geçmedi.** Beyin hedefi işaretli olanlarda ön eleme *kan-beyin bariyeri* kuralıyla, ötekilerde *ilaç-benzerliği* (Lipinski+Veber) kuralıyla yapıldı. Yani VEGFR2 adaylarının beyne geçip geçemeyeceği **hiç ölçülmedi**. Bu hedeflerin \"eşiği geçen\" sayıları, beyin hedefleriyle aynı elemeden geçmiş sayılar değildir; yan yana koyup doğrudan kıyaslamayın.**Bu kapı neden böyle seçildi:** **VEGFR2:** VEGFR2 tümör damarını döşeyen ENDOTEL hücresinin kan tarafındaki yüzeyinde çalışır; molekülün hedefine ulaşması için beyin dokusuna geçmesi şart değildir. Glioblastomada damar sinyalini kesen bevasizumab bir ANTİKORDUR — antikorlar sağlam bariyerden etkili biçimde geçemez (van Tellingen ve ark. {0}) — buna rağmen progresyonsuz sağkalımı uzatır (Le Rhun ve ark. {1}); yani bu hedef kan tarafından erişilebiliyor. İki olgudan bu sonucu çıkaran cümle PROJENİN KENDİ YORUMUDUR, kaynaklar olguları ayrı ayrı veriyor. SINIR: bariyer tümörün çekirdeğinde sızdırır ama tümörün yayıldığı kenarda sağlam bariyere benzer (van Tellingen ve ark. {2}); bu kapı bariyerin önemsiz olduğu anlamına GELMEZ, adayların beyne geçişi bu hedefte ÖLÇÜLMÜYOR.":
        "**The targets did not pass the same gate.** For targets marked as brain targets, pre-filtering used the *blood-brain barrier* rule; for the others, the *drug-likeness* (Lipinski+Veber) rule. So whether VEGFR2 candidates can reach the brain was **never measured**. The \"past the threshold\" counts of these targets did not go through the same filter as the brain targets; do not set them side by side and compare them directly.**Why this gate was chosen:** **VEGFR2:** VEGFR2 works on the blood-side surface of the ENDOTHELIAL cells lining tumour vessels; a molecule does not have to enter brain tissue to reach it. In glioblastoma, bevacizumab, which cuts the vessel signal, is an ANTIBODY — antibodies cannot cross an intact barrier effectively (van Tellingen et al. {0}) — yet it prolongs progression-free survival (Le Rhun et al. {1}); so this target is reachable from the blood side. The sentence drawing this conclusion from the two facts is THE PROJECT'S OWN INTERPRETATION; the sources give the facts separately. LIMIT: the barrier leaks in the tumour core but resembles an intact barrier at the edge where the tumour spreads (van Tellingen et al. {2}); this gate does NOT mean the barrier is unimportant — brain entry of the candidates is NOT MEASURED for this target.",
    "**Mutlak kıyas.** Pozitif kontrol **{0}** aynı protokolde **-{1} kcal/mol** aldı. Bundan daha iyi skorlayan ligand: **{2}**. Sıralamadaki göreli skorlar az sayıda ligandda anlamını yitirir; kcal/mol cinsinden bu kıyas her koşumda geçerlidir.":
        "**Absolute comparison.** The positive control **{0}** scored **-{1} kcal/mol** under the same protocol. Ligands scoring better than this: **{2}**. Relative scores in the ranking lose their meaning with few ligands; this comparison in kcal/mol holds in every run.",
    "**Yapılar:** ilk adayların 2B çizimleri ve 3B yerleştirme pozu (aynı molekülün iki görünümü, iki alt sekmede).":
        "**Structures:** 2D drawings of the top candidates and the 3D docking pose (two views of the same molecule, in two sub-tabs).",
    "**Yöntem ve sınırlar:** ne ölçüldü, ne ölçülmedi, neye güvenilmez.":
        "**Method and limits:** what was measured, what was not, what not to trust.",
    "**Özet:** bu kutu ve koşumun künyesi: hedef, kütüphane, sürümler, redocking ölçüsü.":
        "**Summary:** this box and the run's provenance: target, library, versions, redocking measure.",
    "**Şimdilik kapalı.** Taramayı kendi bilgisayarında koşturmak tasarımda ikinci sırada duruyor, ama bugün *açık değil*: denenebilecek ikinci bir makine olmadığı için hiç ölçülmedi. Açıldığında burada yazacak. Beklemene gerek yok — yukarıdaki ana yol kendi Colab'ında zaten çalışıyor.":
        "**Closed for now.** Running the screen on your own computer is second in the design, but it is *not open* today: it has never been measured, because there was no second machine to test it on. When it opens, it will say so here. No need to wait — the main route above already works in your own Colab.",
    "*Beyin tümörü hedefi değil — adayların nörolojik yan etkisini ölçmek için koşuyor.*":
        "*Not a brain-tumour target — it runs to measure the candidates' neurological side effects.*",
    "3B görüntüleyiciyi aç":
        "Open the 3D viewer",
    "3B yerleştirme pozu":
        "3D docking pose",
    "ADMET ETİKETLERİ — bu sayılar HİÇBİR MOLEKÜLÜ ELEMEDİ. Adaylar bu sayılara bakılmadan sıralandı; etiket bir uyarıdır, bir hüküm değil. P-gp beyin damarı hücrelerindeki dışarı atma pompasıdır: bir molekül kan-beyin bariyerini geçse bile bu pompa onu kana geri atabilir, yani BBB geçişi tek başına \"beyinde kalıyor\" demek değildir. hERG kalp ritmini düzenleyen potasyum kanalıdır ve tıkanması ciddi bir güvenlik sorunudur. CYP enzimleri ise karaciğerde ilaçları parçalar; buradaki sayı molekülün o enzimi BASKILAYIP baskılamadığının tahminidir, yani bir ilaç-ilaç etkileşimi sorusudur. Molekülün o enzimde YIKILIP yıkılmadığı ÖLÇÜLMEDİ: o ayrı bir deney türüdür ve bu koşumun verisinde yoktur. Mutasyon riski (Ames) (?) — kaynak TDC 'AMES' derlemesi (Xu ve ark. {0} Ames mutajenisite derlemesi), scikit-fingerprints'in Hugging Face aynasından, UniProt None; {1} molekülle eğitildi ({2} aktif / {3} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {4} | CYP1A2 inhibisyonu (CYP1A2) — kaynak ChEMBL REST API, hedef {5} (CYP1A2), UniProt P05177; {6} molekülle eğitildi ({7} aktif / {8} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {9} | CYP2C19 inhibisyonu (CYP2C19) — kaynak ChEMBL REST API, hedef {10} (CYP2C19), UniProt P33261; {11} molekülle eğitildi ({12} aktif / {13} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {14} | CYP2C9 inhibisyonu (CYP2C9) — kaynak ChEMBL REST API, hedef {15} (CYP2C9), UniProt P11712; {16} molekülle eğitildi ({17} aktif / {18} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {19} | CYP2D6 inhibisyonu (CYP2D6) — kaynak ChEMBL REST API, hedef {20} (CYP2D6), UniProt P10635; {21} molekülle eğitildi ({22} aktif / {23} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {24} | CYP3A4 inhibisyonu (CYP3A4) — kaynak ChEMBL REST API, hedef {25} (CYP3A4), UniProt P08684; {26} molekülle eğitildi ({27} aktif / {28} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {29} | Karaciğer hasarı (DILI) (?) — kaynak TDC 'DILI' derlemesi (Xu ve ark. {30}; ABD FDA Ulusal Toksikolojik Araştırma Merkezi verisi), scikit-fingerprints'in Hugging Face aynasından, UniProt None; {31} molekülle eğitildi ({32} aktif / {33} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {34} | hERG (KCNH2, kalp potasyum kanalı) — kaynak ChEMBL REST API, hedef {35} (KCNH2), UniProt Q12809; {36} molekülle eğitildi ({37} aktif / {38} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {39} | P-gp (ABCB1, dışarı atma pompası) — kaynak ChEMBL REST API, hedef {40} (ABCB1), UniProt P08183; {41} molekülle eğitildi ({42} aktif / {43} inaktif), iskelet (Bemis-Murcko) bölmesinde test ROC-AUC {44}.":
        "ADMET LABELS — these numbers ELIMINATED NO MOLECULE. Candidates were ranked without looking at them; a label is a warning, not a verdict. P-gp is the efflux pump in brain blood-vessel cells: even if a molecule crosses the blood-brain barrier, this pump can push it back into the blood, so BBB crossing alone does not mean \"it stays in the brain\". hERG is the potassium channel that regulates heart rhythm, and blocking it is a serious safety problem. CYP enzymes break down drugs in the liver; the number here predicts whether the molecule INHIBITS that enzyme, i.e. it is a drug-drug interaction question. Whether the molecule is BROKEN DOWN by that enzyme was NOT MEASURED: that is a different kind of experiment and is not in this run's data. Mutation risk (Ames) (?) — source TDC 'AMES' compilation (Xu et al. {0} Ames mutagenicity compilation), from the Hugging Face mirror of scikit-fingerprints, UniProt None; trained on {1} molecules ({2} active / {3} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {4} | CYP1A2 inhibition (CYP1A2) — source ChEMBL REST API, target {5} (CYP1A2), UniProt P05177; trained on {6} molecules ({7} active / {8} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {9} | CYP2C19 inhibition (CYP2C19) — source ChEMBL REST API, target {10} (CYP2C19), UniProt P33261; trained on {11} molecules ({12} active / {13} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {14} | CYP2C9 inhibition (CYP2C9) — source ChEMBL REST API, target {15} (CYP2C9), UniProt P11712; trained on {16} molecules ({17} active / {18} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {19} | CYP2D6 inhibition (CYP2D6) — source ChEMBL REST API, target {20} (CYP2D6), UniProt P10635; trained on {21} molecules ({22} active / {23} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {24} | CYP3A4 inhibition (CYP3A4) — source ChEMBL REST API, target {25} (CYP3A4), UniProt P08684; trained on {26} molecules ({27} active / {28} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {29} | Liver injury (DILI) (?) — source TDC 'DILI' compilation (Xu et al. {30}; data from the US FDA National Center for Toxicological Research), from the Hugging Face mirror of scikit-fingerprints, UniProt None; trained on {31} molecules ({32} active / {33} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {34} | hERG (KCNH2, cardiac potassium channel) — source ChEMBL REST API, target {35} (KCNH2), UniProt Q12809; trained on {36} molecules ({37} active / {38} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {39} | P-gp (ABCB1, efflux pump) — source ChEMBL REST API, target {40} (ABCB1), UniProt P08183; trained on {41} molecules ({42} active / {43} inactive), test ROC-AUC on a scaffold (Bemis-Murcko) split {44}.",
    "ADMET/BBB kuralını geçmedi. Bu bir HATA DEĞİL, bir sonuçtur: molekül hesaplanan özellikleriyle bu kapıya uymuyor.":
        "Did not pass the ADMET/BBB rule. This is NOT AN ERROR, it is a result: with its computed properties the molecule does not fit this gate.",
    "Aday seçimi":
        "Candidate selection",
    "Aktivite tahmini motoru: rf_morgan_fallback. Bu bir D-MPNN DEĞİL, açıkça etiketlenmiş Random Forest yedek modelidir. Sebep: bu koşumun kaydında yazmıyor (aşama {0} özeti sebebi tutmuyordu).":
        "Activity prediction engine: rf_morgan_fallback. This is NOT a D-MPNN; it is an explicitly labelled Random Forest fallback model. Reason: not in this run's record (the stage {0} summary did not keep the reason).",
    "Akış: ChEMBL biyoaktivite verisiyle eğitilmiş Random Forest (Morgan parmak izi) ön taraması → BBB/ADMET süzgeci → AutoDock Vina AutoDock Vina v1.{0} (exhaustiveness {1}) ile yerleştirme → konsensüs sıralama.":
        "Workflow: Random Forest (Morgan fingerprint) pre-screen trained on ChEMBL bioactivity data → BBB/ADMET filter → docking with AutoDock Vina AutoDock Vina v1.{0} (exhaustiveness {1}) → consensus ranking.",
    "Anahtar kalıntı teması":
        "Key residue contact",
    "AŞAMA {0}":
        "STAGE {0}",
    "BBB MODELİ (bu koşumda ELEME YAPAN ölçüt) — kaynak B3DB (B3DB_classification.tsv); {0} molekülle eğitildi ({1} eğitim / {2} test), bölme scaffold (Bemis-Murcko), {3}/{4}, girdi Morgan count FP (r={5}, {6}) + {7} fizikokimyasal tanimlayici. Ölçülen başarı: test ROC-AUC {8}, dengeli doğruluk {9}, MCC {10}. Eleme eşiği p ≥ {11} ve bu eşik bir SÖZLEŞMEDİR, bir ölçüm değil: {12} yazı-tura noktasıdır, deneyle bulunmuş bir sınır değil. Eşik değişirse elenen molekül kümesi de değişir.":
        "BBB MODEL (the criterion that ELIMINATES in this run) — source B3DB (B3DB_classification.tsv); trained on {0} molecules ({1} training / {2} test), scaffold split (Bemis-Murcko), {3}/{4}, input Morgan count FP (r={5}, {6}) + {7} physicochemical descriptors. Measured performance: test ROC-AUC {8}, balanced accuracy {9}, MCC {10}. The elimination threshold is p ≥ {11}, and this threshold is a CONVENTION, not a measurement: {12} is the coin-toss point, not a boundary found by experiment. If the threshold changes, the set of eliminated molecules changes too.",
    "BBB MODELİNİN KAPSAMI — bu kütüphane modelin eğitim kimyasıyla aynı şey değil: {0} / {1} molekül (%{2}) eğitim setindeki en benzer moleküle {3}'den uzak. Yakınlık ortancası {4}; kütüphanenin en yakın molekülü {5}. Yani kütüphanenin KÜÇÜK bir kısmı gerçekten bu modelin kimyasına yakın, çoğu değil; uzak moleküller için BBB olasılığı bir tahmin değil bir EKSTRAPOLASYONDUR. Her adayın kendi yakınlığı tabloda 'BBB modeline yakınlık' kolonunda yazıyor — bu ayrım molekül başına görünmeli, çünkü tek bir genel cümle hepsine aynı güveni verirdi.":
        "BBB MODEL COVERAGE — this library is not the same chemistry the model was trained on: {0} / {1} molecules ({2}%) are further than {3} from the most similar molecule in the training set. Median similarity {4}; the library's closest molecule {5}. So only a SMALL part of the library is truly close to this model's chemistry, not most of it; for distant molecules the BBB probability is not a prediction but an EXTRAPOLATION. Each candidate's own similarity is in the 'Similarity to BBB model' column of the table — this distinction must be visible per molecule, because a single general sentence would give them all the same confidence.",
    "BBB VERİSİNDE DÜZELTİLEN ÇELİŞKİ — ham veride aynı girdi satırına düşüp ZIT etiket taşıyan {0} / {1} molekül vardı (%{2}; {3} grup). Sebebi: B3DB stereoizomerleri ve E/Z izomerlerini ayri satir sayiyor; Morgan parmak izi (kiralite kapali) onlari ayirt edemiyor. Bu bir ölçüm hatası değil, bir TEMSİL eksikliğidir: modelin girdisi, veri kaynağının anlamlı saydığı bir bilgiyi görmüyor. Yapılan: çoğunluğu olan {4} grupta azınlıktaki {5} molekül çoğunluk etiketine çekildi; çoğunluğu OLMAYAN {6} grup ({7} molekül) eğitimden ÇIKARILDI, çünkü doğru etiketleri bilinmiyor — bir etiket seçmek etiket uydurmak olurdu. Eğitim verisi böylece {8} molekülden {9} moleküle indi.":
        "CONFLICT CORRECTED IN THE BBB DATA — the raw data had {0} / {1} molecules ({2}%; {3} groups) that fell on the same input row but carried OPPOSITE labels. Cause: B3DB counts stereoisomers and E/Z isomers as separate rows; the Morgan fingerprint (chirality off) cannot tell them apart. This is not a measurement error but a REPRESENTATION gap: the model's input does not see information the data source considers meaningful. What was done: in the {4} groups with a majority, the {5} minority molecules were set to the majority label; the {6} groups WITHOUT a majority ({7} molecules) were REMOVED from training, because their correct labels are unknown — choosing a label would be inventing one. Training data thus went from {8} molecules to {9}.",
    "BBB kural kapisi":
        "BBB rule gate",
    "BBB modeline yakınlık":
        "Similarity to BBB model",
    "BBB olasılık":
        "BBB probability",
    "Bağlanma cebi, AQ4 ko-kristal ligandının konumundan tanımlandı (ligand seçimi: hedef taniminda verildi; reseptör zinciri A).":
        "The binding pocket was defined from the position of the AQ4 co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
    "Bağlanma cebi, BAX ko-kristal ligandının konumundan tanımlandı (ligand seçimi: hedef taniminda verildi; reseptör zinciri A).":
        "The binding pocket was defined from the position of the BAX co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
    "Bağlanma cebi, E20 ko-kristal ligandının konumundan tanımlandı (ligand seçimi: hedef taniminda verildi; reseptör zinciri A).":
        "The binding pocket was defined from the position of the E20 co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
    "Bağlanma cebi, SAG ko-kristal ligandının konumundan tanımlandı (ligand seçimi: hedef taniminda verildi; reseptör zinciri A).":
        "The binding pocket was defined from the position of the SAG co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
    "Bağlanma cebi, VGH ko-kristal ligandının konumundan tanımlandı (ligand seçimi: hedef taniminda verildi; reseptör zinciri A).":
        "The binding pocket was defined from the position of the VGH co-crystal ligand (ligand choice: given in the target definition; receptor chain A).",
    "Biyoaktivite verisi ChEMBL'den alınmıştır (CC BY-SA {0}; türetilmiş veriyi yeniden yayınlarken atıf ve aynı lisans koşulu geçerlidir).":
        "Bioactivity data come from ChEMBL (CC BY-SA {0}; attribution and the same licence apply when republishing derived data).",
    "Bu hedeflerde *ilaç aranmadı*. Yukarıdaki adayların istenmeyen bir şekilde buralara da bağlanıp bağlanmadığını ölçmek için koşuldu; sonuçlar kontrol amaçlıdır.":
        "*No drug was searched for* on these targets. They were run to measure whether the candidates above also bind here in an unwanted way; the results are a check.",
    "Bu hedefte *ilaç aranmadı*. Aşağıdaki sonuçlar, ana hedeflerin adaylarının istenmeyen biçimde buraya da bağlanıp bağlanmadığını ölçmek içindir.":
        "*No drug was searched for* on this target. The results below measure whether the main targets' candidates also bind here in an unwanted way.",
    "Bu kapı neden":
        "Why this gate",
    "Bu kartlar aşağıdaki tablonun ilk {0} satırının **özetidir**; kartta yazan her sayı tabloda da var, tablo hiçbir satırı atlamıyor. Çizimler molekülün **düz şemasıdır** — proteine nasıl oturduğunu göstermez; yerleştirme pozu ayrı bir şeydir ve bu sayfada yoktur.":
        "These cards **summarise** the first {0} rows of the table below; every number on a card is also in the table, and the table skips no row. The drawings are the molecule's **flat diagram** — they do not show how it sits in the protein; the docking pose is a separate thing and is not on this page.",
    "Bu pozu SDF indir":
        "Download this pose as SDF",
    "Bu sayfa bir ARAŞTIRMA PROTOTİPİDİR. Tıbbi tavsiye değildir; klinik ya da tedavi kararlarında kullanılamaz.":
        "This page is a RESEARCH PROTOTYPE. It is not medical advice and cannot be used for clinical or treatment decisions.",
    "Bu sayfada ne var":
        "What is on this page",
    "CMNPD (denizel doğal ürünler)":
        "CMNPD (marine natural products)",
    "CYP1A2 inhibisyonu modeline yakınlık":
        "Similarity to the CYP1A2 inhibition model",
    "CYP1A2 inhibisyonu: UYARI (olasılık {0})":
        "CYP1A2 inhibition: WARNING (probability {0})",
    "CYP1A2 inhibisyonu: sınırda (olasılık {0})":
        "CYP1A2 inhibition: borderline (probability {0})",
    "CYP2C19 inhibisyonu modeline yakınlık":
        "Similarity to the CYP2C19 inhibition model",
    "CYP2C19 inhibisyonu: sınırda (olasılık {0})":
        "CYP2C19 inhibition: borderline (probability {0})",
    "CYP2C9 inhibisyonu modeline yakınlık":
        "Similarity to the CYP2C9 inhibition model",
    "CYP2C9 inhibisyonu: UYARI (olasılık {0})":
        "CYP2C9 inhibition: WARNING (probability {0})",
    "CYP2C9 inhibisyonu: sınırda (olasılık {0})":
        "CYP2C9 inhibition: borderline (probability {0})",
    "CYP2D6 inhibisyonu modeline yakınlık":
        "Similarity to the CYP2D6 inhibition model",
    "CYP2D6 inhibisyonu: sınırda (olasılık {0})":
        "CYP2D6 inhibition: borderline (probability {0})",
    "CYP3A4 inhibisyonu modeline yakınlık":
        "Similarity to the CYP3A4 inhibition model",
    "CYP3A4 inhibisyonu: sınırda (olasılık {0})":
        "CYP3A4 inhibition: borderline (probability {0})",
    "Damgasız aşama özeti":
        "Unstamped stage summary",
    "Doğal ürün benzerliği (NP)":
        "Natural-product likeness (NP)",
    "EGFR kapatılınca devreye giren telafi yolu: MET geni çoğalması ya da füzyonu, hedeflenebilir bir glioblastoma alt grubu olarak sayılıyor.Le Rhun ve ark. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)":
        "The compensation route that switches on when EGFR is shut down: MET gene amplification or fusion is counted as a targetable glioblastoma subgroup.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
    "ETKDGv3 bu molekül için 3B konformer üretemedi. Yerleştirme 3B yapı gerektirdiği için yerleştirilemedi (büyük/gergin halkalı yapılarda olağan).":
        "ETKDGv3 could not generate a 3D conformer for this molecule. Docking needs a 3D structure, so it could not be docked (common for large/strained ring systems).",
    "Etkileşim analizi":
        "Interaction analysis",
    "Etkileşim analizi: plip ile {0} poz; anahtar cep kalıntıları (literatur (1M17 numaralandirmasi, Erlotinib cebi)): LEU694, VAL702, ALA719, LYS721, LEU764, THR766, GLN767, MET769, LEU820, THR830, ASP831.":
        "Interaction analysis: {0} poses with plip; key pocket residues (literature (1M17 numbering, erlotinib pocket)): LEU694, VAL702, ALA719, LYS721, LEU764, THR766, GLN767, MET769, LEU820, THR830, ASP831.",
    "Etkileşim analizi: plip ile {0} poz; anahtar cep kalıntıları (otomatik: ko-kristal ligandin {1} A temas kabugu): GLN206, TYR435, ILE199, LEU171, TRP119, LEU164, PRO102, ILE316, CYS172, TYR326, PHE168, PHE343, TYR398, ILE198, PRO104, TYR60, LEU167, GLY205.":
        "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): GLN206, TYR435, ILE199, LEU171, TRP119, LEU164, PRO102, ILE316, CYS172, TYR326, PHE168, PHE343, TYR398, ILE198, PRO104, TYR60, LEU167, GLY205.",
    "Etkileşim analizi: plip ile {0} poz; anahtar cep kalıntıları (otomatik: ko-kristal ligandin {1} A temas kabugu): GLU885, ASP1046, CYS919, ILE1044, GLU917, CYS1045, VAL848, LEU1019, VAL899, HIS1026, PHE1047, LYS868, ALA866, PHE918, VAL916, LEU1035, LEU840, LEU889, GLY922, LYS920, ILE892, ILE888, ILE1025, VAL898.":
        "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): GLU885, ASP1046, CYS919, ILE1044, GLU917, CYS1045, VAL848, LEU1019, VAL899, HIS1026, PHE1047, LYS868, ALA866, PHE918, VAL916, LEU1035, LEU840, LEU889, GLY922, LYS920, ILE892, ILE888, ILE1025, VAL898.",
    "Etkileşim analizi: plip ile {0} poz; anahtar cep kalıntıları (otomatik: ko-kristal ligandin {1} A temas kabugu): MET1160, PRO1158, ALA1108, ASP1222, MET1211, TYR1159, TYR1230, ILE1084, ALA1221, ARG1208, GLY1085, LEU1157, GLY1163, VAL1092, ASN1209, LEU1140, LYS1161, HIS1162, ALA1226.":
        "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): MET1160, PRO1158, ALA1108, ASP1222, MET1211, TYR1159, TYR1230, ILE1084, ALA1221, ARG1208, GLY1085, LEU1157, GLY1163, VAL1092, ASN1209, LEU1140, LYS1161, HIS1162, ALA1226.",
    "Etkileşim analizi: plip ile {0} poz; anahtar cep kalıntıları (otomatik: ko-kristal ligandin {1} A temas kabugu): PHE295, SER293, TYR72, TYR337, TYR124, GLU202, TRP86, TYR341, PHE338, TRP286, HIS447, GLY448, SER203, VAL294, GLY121, PHE297, ASP74, GLY120, ARG296.":
        "Interaction analysis: {0} poses with plip; key pocket residues (automatic: {1} A contact shell of the co-crystal ligand): PHE295, SER293, TYR72, TYR337, TYR124, GLU202, TRP86, TYR341, PHE338, TRP286, HIS447, GLY448, SER203, VAL294, GLY121, PHE297, ASP74, GLY120, ARG296.",
    "Eğitim verisi (ChEMBL)":
        "Training data (ChEMBL)",
    "EŞİK — Aktif/inaktif ayrımı {0} µM'de yapıldı ve bu sayı bir SÖZLEŞMEDİR, bir ölçüm değil: alanda tek bir yetkili eşik yoktur. hERG için {1} µM en yaygın varsayılandır ama bazı çalışmalar {2} µM'yi savunur ve hiçbir düzenleyici kılavuz eşiği sabitlemez; P-gp için alanın özgün derlemesi (Broccatelli {3}) ikili eşik yerine bir BOŞLUK kullanır (inhibitör ≤ {4} µM, inhibitör olmayan ≥ {5} µM). Eşik değişirse etiketlerin anlamı da değişir.":
        "THRESHOLD — The active/inactive split was made at {0} µM, and this number is a CONVENTION, not a measurement: the field has no single authoritative threshold. For hERG, {1} µM is the most common default, but some studies argue for {2} µM and no regulatory guideline fixes the threshold; for P-gp, the field's original compilation (Broccatelli {3}) uses a GAP instead of a binary threshold (inhibitor ≤ {4} µM, non-inhibitor ≥ {5} µM). If the threshold changes, the meaning of the labels changes too.",
    "Eşiği geçen":
        "Past the threshold",
    "Filtre eşiklerinin kaynakları: Lipinski (beşler kuralı) — Lipinski C.A. ve ark., Adv. Drug Deliv. Rev. {0}, {1}, {2}-{3} (ilk yayın {4}, Adv. Drug Deliv. Rev. {5}, {6}-{7}); QED (nicel ilaç benzerliği) — Bickerton G.R. ve ark., Nat. Chem. {8}, {9}({10}), {11}-{12} (RDKit QED); Ghose — Ghose A.K. ve ark., J. Comb. Chem. {13}, {14}({15}), {16}-{17} (sınır değerleri ChemAxon JChem belgesinden birebir alındı, {18} Aralık {19} sürümü); Veber — Veber D.F. ve ark., J. Med. Chem. {20}, {21}({22}), {23}-{24}; Muegge — Muegge I. ve ark., J. Med. Chem. {25}, {26}({27}), {28}-{29} (sınır değerleri ChemAxon JChem belgesinden birebir alındı; o sayfa kuralı veriyor ama kaynak künyesi vermiyor, künye ayrıca doğrulanacak); PAINS — Baell J.B., Holloway G.A., J. Med. Chem. {30}, {31}({32}), {33}-{34} (RDKit FilterCatalog PAINS); Brenk — Brenk R. ve ark., ChemMedChem {35}, {36}({37}), {38}-{39} (RDKit FilterCatalog BRENK); NIH uyarıları — Jadhav A. ve ark. / NIH MLSMR istenmeyen yapı listesi (RDKit FilterCatalog NIH); SA skoru (sentez zorluğu) — Ertl P., Schuffenhauer A., J. Cheminform. {40}, {41}:{42} (RDKit Contrib/SA_Score); NP skoru (doğal ürün benzerliği) — Ertl P. ve ark., J. Chem. Inf. Model. {43}, {44}({45}), {46}-{47} (RDKit Contrib/NP_Score).":
        "Sources of the filter thresholds: Lipinski (rule of five) — Lipinski C.A. et al., Adv. Drug Deliv. Rev. {0}, {1}, {2}-{3} (first published {4}, Adv. Drug Deliv. Rev. {5}, {6}-{7}); QED (quantitative estimate of drug-likeness) — Bickerton G.R. et al., Nat. Chem. {8}, {9}({10}), {11}-{12} (RDKit QED); Ghose — Ghose A.K. et al., J. Comb. Chem. {13}, {14}({15}), {16}-{17} (limits taken verbatim from the ChemAxon JChem documentation, version of {18} December {19}); Veber — Veber D.F. et al., J. Med. Chem. {20}, {21}({22}), {23}-{24}; Muegge — Muegge I. et al., J. Med. Chem. {25}, {26}({27}), {28}-{29} (limits taken verbatim from the ChemAxon JChem documentation; that page gives the rule but not the citation, which is still to be verified); PAINS — Baell J.B., Holloway G.A., J. Med. Chem. {30}, {31}({32}), {33}-{34} (RDKit FilterCatalog PAINS); Brenk — Brenk R. et al., ChemMedChem {35}, {36}({37}), {38}-{39} (RDKit FilterCatalog BRENK); NIH alerts — Jadhav A. et al. / NIH MLSMR undesirable-structure list (RDKit FilterCatalog NIH); SA score (synthesis difficulty) — Ertl P., Schuffenhauer A., J. Cheminform. {40}, {41}:{42} (RDKit Contrib/SA_Score); NP score (natural-product likeness) — Ertl P. et al., J. Chem. Inf. Model. {43}, {44}({45}), {46}-{47} (RDKit Contrib/NP_Score).",
    "Filtreler — ELEYEN ve ETİKETLEYEN ayrımı: bu koşumda molekül elemesi YALNIZCA şu kapıdan geçti: BBB kural kapisi. Şu filtreler hesaplandı ama HİÇBİR molekülü elemedi, yalnızca etiketlendi: Lipinski (beşler kuralı), QED (nicel ilaç benzerliği), Ghose, Veber, Muegge, PAINS, Brenk, NIH uyarıları, SA skoru (sentez zorluğu), NP skoru (doğal ürün benzerliği). Sebep ölçümdür: denizel doğal ürün kütüphanesinin tamamında ({0} molekül) Brenk uyarısı molekullerin %{1}'ünü, NIH %{2}'ünü işaretliyor; bunlar eleme olarak kullanılsaydı kütüphanenin neredeyse tamamı kaybolurdu. Her adayın hangi etiketi taşıdığı tabloda 'Filtre etiketleri' kolonunda yazıyor.":
        "Filters — what ELIMINATES and what only LABELS: in this run molecules were eliminated ONLY by this gate: BBB rule gate. These filters were computed but eliminated NO molecule; they only label: Lipinski (rule of five), QED (quantitative estimate of drug-likeness), Ghose, Veber, Muegge, PAINS, Brenk, NIH alerts, SA score (synthesis difficulty), NP score (natural-product likeness). The reason is a measurement: across the whole marine natural-product library ({0} molecules), the Brenk alert flags {1}% of molecules and NIH {2}%; used as eliminators they would have wiped out almost the entire library. Which labels each candidate carries is in the 'Filter labels' column of the table.",
    "Filtreler — ELEYEN ve ETİKETLEYEN ayrımı: bu koşumda molekül elemesi YALNIZCA şu kapıdan geçti: ilac-benzerligi kapisi (Lipinski+Veber). Şu filtreler hesaplandı ama HİÇBİR molekülü elemedi, yalnızca etiketlendi: Lipinski (beşler kuralı), QED (nicel ilaç benzerliği), Ghose, Veber, Muegge, PAINS, Brenk, NIH uyarıları, SA skoru (sentez zorluğu), NP skoru (doğal ürün benzerliği). Sebep ölçümdür: denizel doğal ürün kütüphanesinin tamamında ({0} molekül) Brenk uyarısı molekullerin %{1}'ünü, NIH %{2}'ünü işaretliyor; bunlar eleme olarak kullanılsaydı kütüphanenin neredeyse tamamı kaybolurdu. Her adayın hangi etiketi taşıdığı tabloda 'Filtre etiketleri' kolonunda yazıyor.":
        "Filters — what ELIMINATES and what only LABELS: in this run molecules were eliminated ONLY by this gate: drug-likeness gate (Lipinski+Veber). These filters were computed but eliminated NO molecule; they only label: Lipinski (rule of five), QED (quantitative estimate of drug-likeness), Ghose, Veber, Muegge, PAINS, Brenk, NIH alerts, SA score (synthesis difficulty), NP score (natural-product likeness). The reason is a measurement: across the whole marine natural-product library ({0} molecules), the Brenk alert flags {1}% of molecules and NIH {2}%; used as eliminators they would have wiped out almost the entire library. Which labels each candidate carries is in the 'Filter labels' column of the table.",
    "Girdide **{0}** ligand vardı (pozitif kontrol kütüphaneye dahil değildir, defterde yer almaz). **{1}** tanesi yerleştirildi ve bu sayfanın sonuç tablosunda yer alıyor; bunlardan **{2}** tanesi ilk-{3} kısa listesine girdi. **{4}** ligand hiç yerleştirilmedi. Aşağıdaki tablo her grubun sebebini yazıyor. **Hiçbir ligand sessizce düşmedi:** her biri burada sebebiyle listelidir.":
        "The input had **{0}** ligands (the positive control is not part of the library and is not in the ledger). **{1}** were docked and appear in this page's results table; of these, **{2}** made the top-{3} shortlist. **{4}** ligands were never docked. The table below gives the reason for each group. **No ligand dropped out silently:** each one is listed here with its reason.",
    "Glioblastoma / EGFR denizel doğal ürün taraması — OnkoSilico":
        "Glioblastoma / EGFR marine natural-product screen — OnkoSilico",
    "Glioblastoma / VEGFR2 denizel doğal ürün taraması — OnkoSilico":
        "Glioblastoma / VEGFR2 marine natural-product screen — OnkoSilico",
    "Glioblastoma / c-MET denizel doğal ürün taraması — OnkoSilico":
        "Glioblastoma / c-MET marine natural-product screen — OnkoSilico",
    "Glioblastoma yoğun damarlanan bir tümördür; damar sinyalini kesen bevasizumab GBM'de progresyonsuz sağkalımı uzatıyor. SINIR: genel sağkalımı uzatmıyor.Le Rhun ve ark. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)":
        "Glioblastoma is a heavily vascularised tumour; bevacizumab, which cuts the vessel signal, prolongs progression-free survival in GBM. LIMIT: it does not prolong overall survival.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
    "Glioblastomada en sık değişen büyüme sinyali: EGFR geni çoğalması/mutasyonu sık görülür. SINIR: bugüne kadar EGFR'yi hedefleyen ilaçlar GBM'de sağkalımı uzatmadı.Le Rhun ve ark. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)":
        "The growth signal most often altered in glioblastoma: EGFR gene amplification/mutation is common. LIMIT: drugs targeting EGFR have not prolonged survival in GBM so far.Le Rhun et al. {0}, Cancer Treat Rev {1}:{2}, doi:{3}/j.ctrv.{4} (PubMed)",
    "Glioblastomadaki rolü":
        "Role in glioblastoma",
    "Görüntüyü PNG indir":
        "Download the image as PNG",
    "Güvenlik taraması (yan hedefler)":
        "Safety screen (off-targets)",
    "Hedef":
        "Target",
    "Hedef: insan EGFR kinaz alanı — ChEMBL {0}, PDB 1M17, ko-kristal ligand AQ4. Ligand kaynağı: CMNPD (denizel doğal ürünler).":
        "Target: human EGFR kinase domain — ChEMBL {0}, PDB 1M17, co-crystal ligand AQ4. Ligand source: CMNPD (marine natural products).",
    "Hedef: insan VEGFR2 (KDR) kinaz alanı — ChEMBL {0}, PDB 4ASD, ko-kristal ligand BAX (ChEMBL adı: Vascular endothelial growth factor receptor {1}). Ligand kaynağı: CMNPD (denizel doğal ürünler).":
        "Target: human VEGFR2 (KDR) kinase domain — ChEMBL {0}, PDB 4ASD, co-crystal ligand BAX (ChEMBL name: Vascular endothelial growth factor receptor {1}). Ligand source: CMNPD (marine natural products).",
    "Hedef: insan asetilkolinesteraz — ChEMBL {0}, PDB 4EY7, ko-kristal ligand E20 (ChEMBL adı: Acetylcholinesterase). Ligand kaynağı: CMNPD (denizel doğal ürünler).":
        "Target: human acetylcholinesterase — ChEMBL {0}, PDB 4EY7, co-crystal ligand E20 (ChEMBL name: Acetylcholinesterase). Ligand source: CMNPD (marine natural products).",
    "Hedef: insan c-MET (HGF reseptörü) kinaz alanı — ChEMBL {0}, PDB 2WGJ, ko-kristal ligand VGH (ChEMBL adı: Hepatocyte growth factor receptor). Ligand kaynağı: CMNPD (denizel doğal ürünler).":
        "Target: human c-MET (HGF receptor) kinase domain — ChEMBL {0}, PDB 2WGJ, co-crystal ligand VGH (ChEMBL name: Hepatocyte growth factor receptor). Ligand source: CMNPD (marine natural products).",
    "Hedef: insan monoamin oksidaz B — ChEMBL {0}, PDB 2V5Z, ko-kristal ligand SAG (ChEMBL adı: Amine oxidase [flavin-containing] B). Ligand kaynağı: CMNPD (denizel doğal ürünler).":
        "Target: human monoamine oxidase B — ChEMBL {0}, PDB 2V5Z, co-crystal ligand SAG (ChEMBL name: Amine oxidase [flavin-containing] B). Ligand source: CMNPD (marine natural products).",
    "Hedefe özgü sınır: 2WGJ = krizotinibin (PF-{0}) c-MET kinaz alanına bağlı X-ışını yapısı, {1} A. Ko-kristal ligand (VGH) referans ilacın KENDİSİ, yani kıyas eşiği bu hedefte en güvenilir halinde. Yapı DFG-in / otoinhibe benzeri konformasyondadır; tip-II MET inhibitörleri için uygun değildir. GBM'de MET amplifikasyonu EGFR'ye kıyasla daha seyrektir — polifarmakoloji kesişiminde ikincil hedef olarak daha anlamlı.":
        "Target-specific limit: 2WGJ = X-ray structure of crizotinib (PF-{0}) bound to the c-MET kinase domain, {1} A. The co-crystal ligand (VGH) IS the reference drug, so the comparison threshold is at its most reliable for this target. The structure is in a DFG-in / autoinhibited-like conformation; it is not suitable for type-II MET inhibitors. In GBM, MET amplification is rarer than EGFR — it makes more sense as a secondary target in the polypharmacology overlap.",
    "Hedefe özgü sınır: Donepezil ko-kristali. Yapıda N-glikan (NAG/FUC) zincirleri vardır; ligand seçiminde şeker kalıntıları ayıklanır.":
        "Target-specific limit: Donepezil co-crystal. The structure has N-glycan (NAG/FUC) chains; sugar residues are removed during ligand selection.",
    "Hedefe özgü sınır: FAD kofaktörü reseptörde KORUNUR (katalitik cebin parçası) ama Vina kofaktörü RİJİT kabul eder. FAD, Cys397'ye kovalent bağlıdır; bu bağ modellenmez.":
        "Target-specific limit: the FAD cofactor is KEPT in the receptor (part of the catalytic pocket), but Vina treats the cofactor as RIGID. FAD is covalently bound to Cys397; this bond is not modelled.",
    "Hedefe özgü sınır: Ko-kristal ligand sorafenib (BAX), tip-II (DFG-out) bağlanma kipi. Tip-II cep yalnızca bu konformasyonda açıktır; sonuçlar bu yapıya koşulludur. Referans ilaç olarak AKSITINIB alınıyor (onaylı VEGFR2 inhibitörü, o da tip-II); yani referans, yapıdaki ko-kristal ligandın KENDİSİ DEĞİL. Aksitinib bu yapıya yerleştirilip kıyas eşiği olarak kullanılıyor.":
        "Target-specific limit: the co-crystal ligand is sorafenib (BAX), type-II (DFG-out) binding mode. The type-II pocket is open only in this conformation; results are conditional on this structure. AXITINIB is used as the reference drug (an approved VEGFR2 inhibitor, also type-II); so the reference is NOT the co-crystal ligand ITSELF. Axitinib is docked into this structure and used as the comparison threshold.",
    "Hedefe özgü sınır: Projenin doğrulanmış varsayılan hedefi: redocking RMSD {0} A, {1} reseptör atomu / {2} rezidü.":
        "Target-specific limit: the project's validated default target: redocking RMSD {0} A, {1} receptor atoms / {2} residues.",
    "Hedefi seç; sonuç aşağıda, aynı sayfada değişir. Başka bir yere gitmiyorsun.":
        "Choose a target; the result below changes on the same page. You are not going anywhere else.",
    "Hedefi seçilebilir denizel doğal ürün sanal tarama **aracı**. İlk hedefi glioblastoma.":
        "A marine natural-product virtual screening **tool** with a selectable target. Its first target is glioblastoma.",
    "Her ligandın akıbeti":
        "What happened to each ligand",
    "KAPSAM — Yan hedef taraması her adayı ölçmez: bir aday, yan hedefin KENDİ elemesinden ve kendi sıralamasından geçip o hedefe de yerleştirilmişse ölçülebilir. Bu koşumda ölçülen aday sayısı — ache: {0} / {1}, maob: {2} / {3}. Adayların {4} / {5} tanesi hiçbir yan hedefte ölçülmedi; bu adaylar için 'temiz' DENEMEZ, doğru söz 'bilinmiyor'. {6} aday yalnızca bir kısmında ölçüldü. Her adayın kendi durumu tabloda 'Yan hedef taraması' kolonunda yazıyor.":
        "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — ache: {0} / {1}, maob: {2} / {3}. {4} / {5} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. {6} candidates were measured on only some of them. Each candidate's own status is in the 'Off-target screen' column of the table.",
    "KAPSAM — Yan hedef taraması her adayı ölçmez: bir aday, yan hedefin KENDİ elemesinden ve kendi sıralamasından geçip o hedefe de yerleştirilmişse ölçülebilir. Bu koşumda ölçülen aday sayısı — ache: {0} / {1}. Adayların {2} / {3} tanesi hiçbir yan hedefte ölçülmedi; bu adaylar için 'temiz' DENEMEZ, doğru söz 'bilinmiyor'. Her adayın kendi durumu tabloda 'Yan hedef taraması' kolonunda yazıyor.":
        "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — ache: {0} / {1}. {2} / {3} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. Each candidate's own status is in the 'Off-target screen' column of the table.",
    "KAPSAM — Yan hedef taraması her adayı ölçmez: bir aday, yan hedefin KENDİ elemesinden ve kendi sıralamasından geçip o hedefe de yerleştirilmişse ölçülebilir. Bu koşumda ölçülen aday sayısı — maob: {0} / {1}. Adayların {2} / {3} tanesi hiçbir yan hedefte ölçülmedi; bu adaylar için 'temiz' DENEMEZ, doğru söz 'bilinmiyor'. Her adayın kendi durumu tabloda 'Yan hedef taraması' kolonunda yazıyor.":
        "COVERAGE — The off-target screen does not measure every candidate: a candidate can be measured only if it passed the off-target's OWN filter and its own ranking and was docked to that target too. Candidates measured in this run — maob: {0} / {1}. {2} / {3} of the candidates were not measured on any off-target; for them you CANNOT say 'clean', the right word is 'unknown'. Each candidate's own status is in the 'Off-target screen' column of the table.",
    "Karaciğer hasarı (DILI) etiketi":
        "Liver injury (DILI) label",
    "Karaciğer hasarı (DILI) modeline yakınlık":
        "Similarity to the liver injury (DILI) model",
    "Karaciğer hasarı (DILI): UYARI (olasılık {0})":
        "Liver injury (DILI): WARNING (probability {0})",
    "Karaciğer hasarı (DILI): sınırda (olasılık {0})":
        "Liver injury (DILI): borderline (probability {0})",
    "Kartlarda \"Yan hedef taraması: ölçülmedi\" yazıyorsa bu, o molekülün yan etkisi olmadığı anlamına GELMEZ; o ölçüm bu koşumda yapılmadı demektir.":
        "If a card says \"Off-target screen: not measured\", that does NOT mean the molecule has no side effect; it means that measurement was not made in this run.",
    # A64 NOTU (26 Aralik 2026). Bu cumle SABLONDA (src/07_yayinla.py) YOK:
    # yalnizca YAYINDAKI, eski Veber kapisiyla kosmus bes sayfada duruyor
    # ve sayfa yeniden yayinlaninca kaybolur. Cevirisi yine de burada
    # olmak ZORUNDA, yoksa o sayfalarda Ingilizce dugmesine basan
    # kullanici cevirisiz Turkce bir paragraf gorur.
    "Bu sayfadaki sonuçlar **{0} Aralık {1}'dan önceki eleme kapısıyla** koştu. O gün Veber kuralı özgün makaledeki hâline getirildi: kutupsal yüzey şartının yanına makalenin \"ya da\" dalı (hidrojen bağı verici + alıcı sayısı) eklendi, yani kapı bir miktar gevşedi. Ölçüldü: kütüphanenin tamamında bu dal **{2} molekülü** geri getiriyor. Aşağıdaki sayılar o {3} molekül **elenmişken** üretildi; tarama yeniden koşulup yayınlandığında güncellenecek.":
        "The results on this page were produced with **the pre-screening gate as it stood before {0} December {1}**. On that day the Veber rule was restored to its original published form: alongside the polar-surface-area condition, the paper's \"or\" branch (the hydrogen-bond donor + acceptor count) was added, so the gate loosened somewhat. Measured: across the whole library that branch brings back **{2} molecules**. The numbers below were produced with those {3} molecules **eliminated**; they will be updated when the screen is re-run and republished.",
    "Kendi molekülünle dene":
        "Try it with your own molecule",
    "Konsensüs Z":
        "Consensus Z",
    "Konsensüs skoru, bileşen Z-skorlarının ağırlıklı ORTALAMASI (toplamı değil; eksik bileşeni olan satır cezalandırılmaz). Kullanılan bileşenler: aktivite_tahmini(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).":
        "The consensus score is the weighted AVERAGE of the component Z-scores (not the sum; a row with a missing component is not penalised). Components used: aktivite_tahmini(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).",
    # A75 (26 Aralik 2026): sutunun adi `aktivite_tahmini` oldu. AMA
    # yayindaki bes sayfa ve daha once indirilmis paketler ESKI adi
    # tasiyan cumleyi yaziyor; bu satir silinirse o sayfalarda Ingilizce
    # dugmesine basan kullanici cevirisiz Turkce metin gorur (26 Aralik
    # 2026'da tam bu oldu, `test_sayfa_dili.py` yakaladi). Iki cumle de
    # sozlukte duruyor; yeni kosumlar yukaridakini kullanir.
    "Konsensüs skoru, bileşen Z-skorlarının ağırlıklı ORTALAMASI (toplamı değil; eksik bileşeni olan satır cezalandırılmaz). Kullanılan bileşenler: chemprop_pred(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).":
        "The consensus score is the weighted AVERAGE of the component Z-scores (not the sum; a row with a missing component is not penalised). Components used: chemprop_pred(+, w={0}), vina_affinity(-, w={1}), bbb_composite(+, w={2}).",
    "Koşum platformu":
        "Run platform",
    "Koşum tarihi":
        "Run date",
    "Kütüphane":
        "Library",
    "Ligand kaynağı":
        "Ligand source",
    "Linux-{0}-{1}-Microsoft-x86_64-with-glibc2.{2} — kaynak: aşama {3} (yerleştirme) özeti":
        "Linux-{0}-{1}-Microsoft-x86_64-with-glibc2.{2} — source: stage {3} (docking) summary",
    "ML ön elemesinde üst dilime girmediği için yerleştirilmedi. Tahmin skoru defterde yazılı.":
        "Not docked because it did not make the top slice of the ML pre-screen. Its predicted score is in the ledger.",
    "Molekül:":
        "Molecule:",
    "Mutasyon riski (Ames) modeline yakınlık":
        "Similarity to the mutation risk (Ames) model",
    "Mutasyon riski (Ames): sınırda (olasılık {0})":
        "Mutation risk (Ames): borderline (probability {0})",
    "Nörolojik yan etki kontrolü":
        "Neurological side-effect check",
    "OnkoSilico — denizel doğal ürün sanal taraması":
        "OnkoSilico — marine natural-product virtual screening",
    "P-gp modeline yakınlık":
        "Similarity to the P-gp model",
    "P-gp: sınırda (olasılık {0})":
        "P-gp: borderline (probability {0})",
    "POZİTİF KONTROLÜN BBB SAYISI BİR TAHMİN DEĞİL — bu koşumun kontrolü ({0}) BBB modelinin eğitim verisinin İÇİNDE: eğitim setindeki en benzer moleküle yakınlığı {1}, yani birebir aynısı orada duruyor. Onaylı bir ilaç olduğu için beklenen bir durum, ama sonucu şu: kontrolün BBB olasılığı modelin EZBERİNDEN gelebilir, adaylarınki ise ezberden gelemez. Tablodaki BBB sayıları bu yüzden kontrol ile adaylar arasında doğrudan kıyaslanmamalıdır. Docking ve konsensüs tarafındaki referans karşılaştırması bundan etkilenmez: orada ölçülen şey bağlanma, BBB değil.":
        "THE POSITIVE CONTROL'S BBB NUMBER IS NOT A PREDICTION — this run's control ({0}) is INSIDE the BBB model's training data: its similarity to the most similar training molecule is {1}, i.e. the very same molecule is there. Expected for an approved drug, but the consequence is: the control's BBB probability may come from the model's MEMORY, while the candidates' cannot. So the BBB numbers in the table should not be compared directly between the control and the candidates. The reference comparison on the docking and consensus side is not affected: what is measured there is binding, not BBB.",
    "Protokol doğrulaması: ko-kristal ligandın yeniden yerleştirilmesi (redocking) RMSD = {0} Å (eşik {1} Å) → GEÇTİ. Bu, yerleştirme kurgusunun bilinen pozu yeniden üretebildiğini gösterir.":
        "Protocol validation: redocking of the co-crystal ligand RMSD = {0} Å (threshold {1} Å) → PASSED. This shows the docking setup can reproduce the known pose.",
    "Redocking RMSD":
        "Redocking RMSD",
    "Referans eşiği: {0} (klinik referans ilaç, {1}) = -{2} kcal/mol. Denizel adayların {3} / {4} tanesi bu eşiğin ÜSTÜNDE bağlanıyor (daha negatif afinite). Tablodaki “Referanstan fark” kolonu adayın eşikten farkıdır: negatif = referanstan iyi. Eşiğin üstündeki satırlar ★ ile işaretlidir.":
        "Reference threshold: {0} (clinical reference drug, {1}) = -{2} kcal/mol. {3} / {4} of the marine candidates bind ABOVE this threshold (more negative affinity). The “Difference from reference” column in the table is the candidate's difference from the threshold: negative = better than the reference. Rows above the threshold are marked with ★.",
    "Referans ilaç eşiği":
        "Reference drug threshold",
    "Reseptörü PDB indir":
        "Download the receptor as PDB",
    "SINIR — BU KÜTÜPHANE MODELLERİN TANIDIĞI KİMYA DEĞİL. Modellerin hepsi ChEMBL'deki ağırlıklı olarak SENTETİK ilaç kimyasıyla eğitildi; deniz doğal ürünleri bu kimyadan yapısal olarak uzaktır. Bu koşumda ölçüldü — Mutasyon riski: {0} / {1} molekül (%{2}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {3}; bu koşumdaki en yüksek olasılık {4}, uyarı eşiğini geçen aday {5}. CYP1A2 inhibisyonu: {6} / {7} molekül (%{8}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {9}; bu koşumdaki en yüksek olasılık {10}, uyarı eşiğini geçen aday {11}. CYP2C19 inhibisyonu: {12} / {13} molekül (%{14}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {15}; bu koşumdaki en yüksek olasılık {16}, uyarı eşiğini geçen aday {17}. CYP2C9 inhibisyonu: {18} / {19} molekül (%{20}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {21}; bu koşumdaki en yüksek olasılık {22}, uyarı eşiğini geçen aday {23}. CYP2D6 inhibisyonu: {24} / {25} molekül (%{26}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {27}; bu koşumdaki en yüksek olasılık {28}, uyarı eşiğini geçen aday {29}. CYP3A4 inhibisyonu: {30} / {31} molekül (%{32}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {33}; bu koşumdaki en yüksek olasılık {34}, uyarı eşiğini geçen aday {35}. Karaciğer hasarı: {36} / {37} molekül (%{38}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {39}; bu koşumdaki en yüksek olasılık {40}, uyarı eşiğini geçen aday {41}. hERG: {42} / {43} molekül (%{44}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {45}; bu koşumdaki en yüksek olasılık {46}, uyarı eşiğini geçen aday {47}. P-gp: {48} / {49} molekül (%{50}) modelin eğitim kimyasının dışında, eğitim setindeki en benzer moleküle yakınlık ortancası {51}; bu koşumdaki en yüksek olasılık {52}, uyarı eşiğini geçen aday {53}. Yani modeller bu adayların neredeyse hepsi için tanımadıkları bir araziye tahmin yapıyor (EKSTRAPOLASYON). Bunun pratik sonucu şudur: düşük bir olasılık ya da \"uyarı yok\" etiketi, o molekülde risk OLMADIĞI anlamına GELMEZ — yalnızca modelin güvenle konuşamadığı anlamına gelir. Tablodaki yakınlık kolonu her aday için bu uzaklığı tek tek gösteriyor; {54}'un altı \"eğitim kimyasının dışında\" sayılıyor ve bu sınır uydurulmadı, ölçüldü (eğitim setinin kendi içinde yakınlık ortancası {55}–{56}'tür). Gerçek karar deneyle verilir: hERG için patch-clamp, P-gp için hücresel taşıma testi.":
        "LIMIT — THIS LIBRARY IS NOT CHEMISTRY THE MODELS KNOW. All models were trained on ChEMBL's mostly SYNTHETIC medicinal chemistry; marine natural products are structurally far from it. Measured in this run — Mutation risk: {0} / {1} molecules ({2}%) are outside the model's training chemistry, median similarity to the most similar training molecule {3}; highest probability in this run {4}, candidates past the warning threshold {5}. CYP1A2 inhibition: {6} / {7} molecules ({8}%) are outside the model's training chemistry, median similarity to the most similar training molecule {9}; highest probability in this run {10}, candidates past the warning threshold {11}. CYP2C19 inhibition: {12} / {13} molecules ({14}%) are outside the model's training chemistry, median similarity to the most similar training molecule {15}; highest probability in this run {16}, candidates past the warning threshold {17}. CYP2C9 inhibition: {18} / {19} molecules ({20}%) are outside the model's training chemistry, median similarity to the most similar training molecule {21}; highest probability in this run {22}, candidates past the warning threshold {23}. CYP2D6 inhibition: {24} / {25} molecules ({26}%) are outside the model's training chemistry, median similarity to the most similar training molecule {27}; highest probability in this run {28}, candidates past the warning threshold {29}. CYP3A4 inhibition: {30} / {31} molecules ({32}%) are outside the model's training chemistry, median similarity to the most similar training molecule {33}; highest probability in this run {34}, candidates past the warning threshold {35}. Liver injury: {36} / {37} molecules ({38}%) are outside the model's training chemistry, median similarity to the most similar training molecule {39}; highest probability in this run {40}, candidates past the warning threshold {41}. hERG: {42} / {43} molecules ({44}%) are outside the model's training chemistry, median similarity to the most similar training molecule {45}; highest probability in this run {46}, candidates past the warning threshold {47}. P-gp: {48} / {49} molecules ({50}%) are outside the model's training chemistry, median similarity to the most similar training molecule {51}; highest probability in this run {52}, candidates past the warning threshold {53}. So for almost all these candidates the models are predicting on terrain they do not know (EXTRAPOLATION). The practical consequence: a low probability or a \"no warning\" label does NOT mean the molecule carries NO risk — it only means the model cannot speak with confidence. The similarity column in the table shows this distance for each candidate; below {54} counts as \"outside the training chemistry\", and this limit was not invented but measured (the median similarity within the training set itself is {55}–{56}). The real decision is made by experiment: patch-clamp for hERG, a cellular transport assay for P-gp.",
    "SINIR — Bilerek EKLENMEYEN filtreler ve sebepleri: egan: Sayısal sınırı (PSA {0} / logP {1}) erişilebilir kaynakta doğrulanamadı; Egan'ın özgün yöntemi kutu değil elips. Kaynağı gösterilemeyen eşik eklenmiyor. lead_likeness: Belgelenen sürümü pH {2}'te LogD istiyor; LogD açık kaynakla güvenilir hesaplanamıyor (tam CNS-MPO ile aynı sınır). Ayrıca kütüphanenin yalnızca %{3}'sı geçiyor: kural başlangıç molekülleri için. rule_of_3: Fragman taraması kuralı; bu proje fragman taraması değil (kütüphanenin %{4}'i geçiyor). admet_kalan: Emilim (HIA, Caco-{5}, logS), dağılım (plazma proteinine bağlanma, dağılım hacmi), atılım (klerens, yarı ömür) ve toksisite (DILI, Ames) tahminleri YOK; her biri ayrı bir eğitilmiş model ve ayrı bir veri kümesi gerektiriyor. Bunlar ChEMBL'in hedef-IC50 sorgusuyla GELMEZ: protein hedefi değil, molekül özelliğidirler ve çoğu sayı tahmini (regresyon) ister, evet/hayır değil. METABOLİZMA (CYP450) {6} Aralık {7}'da EKLENDİ: beş enzim (CYP3A4, 2D6, 2C9, 2C19, 1A2) için inhibisyon etiketi var — ama YALNIZCA inhibisyon (ilaç-ilaç etkileşimi); molekülün o enzimde YIKILIP yıkılmadığı (substrat olması) hâlâ ölçülmüyor. TOKSİSİTENİN İKİ UCU da {8} Aralık {9}'da EKLENDİ: karaciğer hasarı (DILI) ve mutasyon riski (Ames). İkisinin de kendi sınırı var: DILI yalnızca {10} molekülle eğitildi (projenin kendi {11} ölçütünün altında) ve etiketi insandaki bildirimlerden geliyor, yani hiç denenmemiş bir molekülde 'bildirilmemiş' demek 'güvenli' demek değildir; Ames ise bakteride mutasyon ölçer, insanda kanser yapıp yapmadığını SÖYLEMEZ. Toksisitenin kalanı (kalp dışı organ toksisitesi, üreme toksisitesi, uzun süreli maruziyet) hâlâ YOK. Harici CSV ile verilebilir: --external-admet. Bu liste, 'bakmadık' ile 'bakmamaya karar verdik, sebebi şu' ayrımını görünür kılmak için yazılıyor.":
        "LIMIT — Filters deliberately NOT ADDED and why: egan: its numerical limit (PSA {0} / logP {1}) could not be verified in an accessible source; Egan's original method is an ellipse, not a box. A threshold whose source cannot be shown is not added. lead_likeness: the documented version needs LogD at pH {2}; LogD cannot be computed reliably with open-source tools (the same limit as full CNS-MPO). Also only {3}% of the library passes: the rule is for starting molecules. rule_of_3: a fragment-screening rule; this project is not a fragment screen ({4}% of the library passes). admet_kalan: there are NO predictions for absorption (HIA, Caco-{5}, logS), distribution (plasma protein binding, volume of distribution), excretion (clearance, half-life) and toxicity (DILI, Ames); each needs its own trained model and its own dataset. These do NOT come with ChEMBL's target-IC50 query: they are molecular properties, not protein targets, and most need a numerical prediction (regression), not yes/no. METABOLISM (CYP450) was ADDED on {6} December {7}: there is an inhibition label for five enzymes (CYP3A4, 2D6, 2C9, 2C19, 1A2) — but ONLY inhibition (drug-drug interaction); whether the molecule is BROKEN DOWN by that enzyme (being a substrate) is still not measured. BOTH ENDS OF TOXICITY were ADDED on {8} December {9}: liver injury (DILI) and mutation risk (Ames). Each has its own limit: DILI was trained on only {10} molecules (below the project's own {11} criterion) and its label comes from reports in humans, so for a never-tested molecule 'not reported' does not mean 'safe'; Ames measures mutation in bacteria and does NOT SAY whether it causes cancer in humans. The rest of toxicity (organ toxicity other than the heart, reproductive toxicity, long-term exposure) is still MISSING. It can be supplied as an external CSV: --external-admet. This list is written to make visible the difference between 'we did not look' and 'we decided not to look, and here is why'.",
    "SINIR — Bunlar HESAPLAMALI tahminlerdir. Hiçbir bileşik deneysel olarak test edilmemiştir. Yerleştirme skorları bağlanma serbest enerjisi değildir ve deneysel aktiviteyle ilişkisi zayıftır. Önerilen sonraki adım: MD ({0}-{1} ns) + MM/PBSA ve hedefe uygun biyokimyasal/hücresel deneyler.":
        "LIMIT — These are COMPUTATIONAL predictions. No compound has been tested experimentally. Docking scores are not binding free energies and correlate weakly with experimental activity. Suggested next step: MD ({0}-{1} ns) + MM/PBSA and target-appropriate biochemical/cellular assays.",
    "SINIR — CNN yeniden skorlama YAPILMADI (--skip-gnina). Sıralama Vina skoru, Random Forest tahmini ve ADMET bileşenleriyle kuruldu; derin öğrenme tabanlı poz yeniden skorlaması bu sürümde yoktur.":
        "LIMIT — CNN rescoring was NOT DONE (--skip-gnina). The ranking was built from the Vina score, the Random Forest prediction and the ADMET components; deep-learning pose rescoring is not in this version.",
    "SINIR — Hedefin ChEMBL kimliği çevrimiçi DOĞRULANAMADI (ağ erişimi yoktu). Eğitim verisinin bu proteine ait olduğu varsayılmıştır, kaynağa sorulmamıştır.":
        "LIMIT — The target's ChEMBL ID could NOT BE VERIFIED online (no network access). The training data were assumed to belong to this protein; the source was not asked.",
    "SINIR — Yan hedef bağlanması bir UYARIDIR, bir hüküm değil: seçicilik deneyle ölçülür. Vina skorları farklı reseptörler arasında doğrudan kıyaslanamadığı için ölçüt mutlak kcal/mol değil, her hedefin KENDİ referansına göre farktır.":
        "LIMIT — Off-target binding is a WARNING, not a verdict: selectivity is measured by experiment. Because Vina scores cannot be compared directly across different receptors, the criterion is not absolute kcal/mol but the difference from each target's OWN reference.",
    "SINIR — “Referanstan iyi BAĞLANIYOR”, “referanstan iyi İLAÇ” demek değildir. Vina skoru seçicilik, kan-beyin bariyeri geçişi, farmakokinetik ve toksisite ölçmez; tek bir yapıya ve rijit reseptör varsayımına koşulludur.":
        "LIMIT — “BINDS better than the reference” does not mean “a better DRUG than the reference”. The Vina score does not measure selectivity, blood-brain barrier crossing, pharmacokinetics or toxicity; it is conditional on a single structure and a rigid-receptor assumption.",
    "Sayfa beş sekmeye ayrıldı; **hiçbir bölüm kaldırılmadı**, yalnızca bölündü. Sekmeler çalışmazsa (betik inmediyse) hepsi alt alta görünür.":
        "The page is split into five tabs; **no section was removed**, it was only divided. If the tabs do not work (the script did not load), everything is shown one below the other.",
    "Sayfayı üreten makine":
        "Machine that produced the page",
    "Sentez zorluğu (SA)":
        "Synthesis difficulty (SA)",
    "Sonuçlar":
        "Results",
    "TARAMA — {0} molekülün en iyi {1} tanesi":
        "SCREENING — the best {1} of {0} molecules",
    "TAVAN — Yukarıdaki düzeltmeden sonra test setinde çelişkili satır KALMADI, yani ulaşılabilir en yüksek doğruluk %{0}. DİKKAT: bu yükseliş modelin iyileşmesi DEĞİLDİR; etiketler uyumlulaştırıldığı ve kararsız satırlar çıkarıldığı için oldu. Düzeltmeden önce bu test setinde tavan daha düşüktü ve modelin kaçınılmaz olarak yanıldığı satırlar vardı. Aşağıdaki başarı sayıları düzeltilmiş veri üzerinde ölçülmüştür; düzeltmeden önceki koşumların sayılarıyla doğrudan kıyaslanamaz.":
        "CEILING — After the correction above there are NO conflicting rows LEFT in the test set, so the highest achievable accuracy is {0}%. NOTE: this rise is NOT an improvement of the model; it happened because labels were harmonised and undecidable rows were removed. Before the correction the ceiling on this test set was lower and there were rows where the model was bound to be wrong. The performance numbers below were measured on the corrected data; they cannot be compared directly with the numbers of runs before the correction.",
    "Tarama bu hedef için yapıldı. Aşağıdaki her şey o koşumun kendi kaydıdır; sayılar yeniden hesaplanmadı.":
        "The screen was run for this target. Everything below is that run's own record; the numbers were not recomputed.",
    "Tarama bu hedefler için yapıldı.":
        "The screen was run for these targets.",
    "Taranan molekül":
        "Molecules screened",
    "Tekrarlanabilirlik: yukarıdaki şeritteki bağlantı, aynı kodu ve aynı protokolü kendi molekülünle Google Colab'da koşturur (kendi ücretsiz kotanla). Bu sayfadaki sayıları üreten akışın aynısıdır; tek fark ligand kütüphanesinin senin verdiğin moleküller olmasıdır.":
        "Reproducibility: the link in the strip above runs the same code and the same protocol with your own molecules in Google Colab (on your own free quota). It is the same workflow that produced the numbers on this page; the only difference is that the ligand library is the molecules you provide.",
    "Vina süre sınırını aştı. Dönebilen bağı çok olan esnek moleküllerde olağan; süreyi artırmak için: --vina-timeout":
        "Exceeded the Vina time limit. Common for flexible molecules with many rotatable bonds; to raise the limit: --vina-timeout",
    "WSL2":
        "WSL2",
    "Yan etki kontrolü / AChE denizel doğal ürün taraması — OnkoSilico":
        "Side-effect check / AChE marine natural-product screen — OnkoSilico",
    "Yan etki kontrolü / MAO-B denizel doğal ürün taraması — OnkoSilico":
        "Side-effect check / MAO-B marine natural-product screen — OnkoSilico",
    "Yan hedef (off-target) taraması: ache, maob. Ölçülebilen {0} / {1} adayın hiçbiri bu yan hedeflerde kendi referans ilacı kadar iyi bağlanmadı, yani uyarı işareti alan aday yok. Ölçülenler için bu, bakılmadığı anlamına GELMEZ: tarama koştu ve sonucu temiz çıktı. Kalan {2} aday ölçülmedi; onlar için sonuç 'temiz' değil 'bilinmiyor'.":
        "Off-target screen: ache, maob. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
    "Yan hedef (off-target) taraması: ache. Ölçülebilen {0} / {1} adayın hiçbiri bu yan hedeflerde kendi referans ilacı kadar iyi bağlanmadı, yani uyarı işareti alan aday yok. Ölçülenler için bu, bakılmadığı anlamına GELMEZ: tarama koştu ve sonucu temiz çıktı. Kalan {2} aday ölçülmedi; onlar için sonuç 'temiz' değil 'bilinmiyor'.":
        "Off-target screen: ache. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
    "Yan hedef (off-target) taraması: maob. Ölçülebilen {0} / {1} adayın hiçbiri bu yan hedeflerde kendi referans ilacı kadar iyi bağlanmadı, yani uyarı işareti alan aday yok. Ölçülenler için bu, bakılmadığı anlamına GELMEZ: tarama koştu ve sonucu temiz çıktı. Kalan {2} aday ölçülmedi; onlar için sonuç 'temiz' değil 'bilinmiyor'.":
        "Off-target screen: maob. None of the {0} / {1} measurable candidates bound to these off-targets as well as the off-target's own reference drug, so no candidate got a warning flag. For the measured ones this does NOT mean nobody looked: the screen ran and came out clean. The remaining {2} candidates were not measured; for them the result is not 'clean' but 'unknown'.",
    "Yan hedef taraması":
        "Off-target screen",
    "Yan hedef taraması: kısmen ölçüldü":
        "Off-target screen: partly measured",
    "Yan hedef taraması: ölçüldü — temiz":
        "Off-target screen: measured — clean",
    "Yan hedef taraması: ölçülmedi":
        "Off-target screen: not measured",
    "Yan hedef uyarısı":
        "Off-target warning",
    "Yerleştirildi ama nihai sıralama tablosuna girmedi.":
        "Docked, but did not make the final ranking table.",
    "Yerleştirilen":
        "Docked",
    "Yerleştirme zaman sınırı":
        "Docking time limit",
    "Yöntem ve sınırlar":
        "Method and limits",
    "aşama":
        "stage",
    "aşama {0} (veri hazırlığı), {1} (tarama) — bu dosyalar boru hattının damgasını (_stage/_timestamp) taşımıyor; elle yazılmış ya da başka bir koşumdan kalmış olabilir, oradan gelen sayılar bu koşumu anlatmayabilir":
        "stage {0} (data preparation), {1} (screening) — these files do not carry the pipeline's stamp (_stage/_timestamp); they may have been written by hand or left over from another run, and the numbers taken from them may not describe this run",
    "bu koşumun kaydında yazmıyor; bugünkü varsayılan {0} s — aşan ligand yok":
        "not in this run's record; today's default {0} s — no ligand exceeded it",
    "bu koşumun kaydında yazmıyor; bugünkü varsayılan {0} s — {1} ligand aştı ve YERLEŞTİRİLMEDİ (CMNPD15870); defterde sebebiyle duruyor, aşama {2}-{3}'ya girmedi":
        "not in this run's record; today's default {0} s — {1} ligand exceeded it and was NOT DOCKED (CMNPD15870); it is in the ledger with its reason and did not enter stages {2}-{3}",
    "hERG modeline yakınlık":
        "Similarity to the hERG model",
    "hERG: UYARI (olasılık {0})":
        "hERG: WARNING (probability {0})",
    "hERG: sınırda (olasılık {0})":
        "hERG: borderline (probability {0})",
    "ilac-benzerligi kapisi (Lipinski+Veber)":
        "drug-likeness gate (Lipinski+Veber)",
    "ilaç-benzerliği":
        "drug-likeness",
    "insan EGFR kinaz alanı — ChEMBL {0}, PDB 1M17, ko-kristal ligand AQ4":
        "human EGFR kinase domain — ChEMBL {0}, PDB 1M17, co-crystal ligand AQ4",
    "insan VEGFR2 (KDR) kinaz alanı — ChEMBL {0}, PDB 4ASD, ko-kristal ligand BAX (ChEMBL adı: Vascular endothelial growth factor receptor {1})":
        "human VEGFR2 (KDR) kinase domain — ChEMBL {0}, PDB 4ASD, co-crystal ligand BAX (ChEMBL name: Vascular endothelial growth factor receptor {1})",
    "insan asetilkolinesteraz — ChEMBL {0}, PDB 4EY7, ko-kristal ligand E20 (ChEMBL adı: Acetylcholinesterase)":
        "human acetylcholinesterase — ChEMBL {0}, PDB 4EY7, co-crystal ligand E20 (ChEMBL name: Acetylcholinesterase)",
    "insan c-MET (HGF reseptörü) kinaz alanı — ChEMBL {0}, PDB 2WGJ, ko-kristal ligand VGH (ChEMBL adı: Hepatocyte growth factor receptor)":
        "human c-MET (HGF receptor) kinase domain — ChEMBL {0}, PDB 2WGJ, co-crystal ligand VGH (ChEMBL name: Hepatocyte growth factor receptor)",
    "insan monoamin oksidaz B — ChEMBL {0}, PDB 2V5Z, ko-kristal ligand SAG (ChEMBL adı: Amine oxidase [flavin-containing] B)":
        "human monoamine oxidase B — ChEMBL {0}, PDB 2V5Z, co-crystal ligand SAG (ChEMBL name: Amine oxidase [flavin-containing] B)",
    "plip":
        "plip",
    "sayfa üretimi {0}-{1}-{2} {3}:{4} UTC":
        "page generated {0}-{1}-{2} {3}:{4} UTC",
    "yok":
        "none",
    "{0}":
        "{0}",
    "{0} bileşik":
        "{0} compounds",
    "{0} uç noktada molekül modelin eğitim kimyasının DIŞINDA (tahmin ekstrapolasyondur)":
        "on {0} endpoints the molecule is OUTSIDE the model's training chemistry (the prediction is an extrapolation)",
    "{0} uç noktada uyarı yok":
        "no warning on {0} endpoints",
    "{0} Å — GEÇTİ (eşik {1} Å)":
        "{0} Å — PASSED (threshold {1} Å)",
    "{0}-{1}-{2} {3}:{4}:{5} (koşum makinesinin yerel saati, kaynak: aşama {6} (yerleştirme) özeti)":
        "{0}-{1}-{2} {3}:{4}:{5} (local time of the run machine, source: stage {6} (docking) summary)",
    "Ön eleme kapısı":
        "Pre-filter gate",
    "Ön eleme kapısı ilaç-benzerliği (Lipinski + Veber) olarak uygulandı; bu hedef CNS hedefi olarak İŞARETLENMEDİĞİ için KAN-BEYİN BARİYERİ elemesi YAPILMADI. Hedef dokuya maruziyet bu taramada değerlendirilmemiştir. BU KAPI NEDEN SEÇİLDİ: VEGFR2 tümör damarını döşeyen ENDOTEL hücresinin kan tarafındaki yüzeyinde çalışır; molekülün hedefine ulaşması için beyin dokusuna geçmesi şart değildir. Glioblastomada damar sinyalini kesen bevasizumab bir ANTİKORDUR — antikorlar sağlam bariyerden etkili biçimde geçemez (van Tellingen ve ark. {0}) — buna rağmen progresyonsuz sağkalımı uzatır (Le Rhun ve ark. {1}); yani bu hedef kan tarafından erişilebiliyor. İki olgudan bu sonucu çıkaran cümle PROJENİN KENDİ YORUMUDUR, kaynaklar olguları ayrı ayrı veriyor. SINIR: bariyer tümörün çekirdeğinde sızdırır ama tümörün yayıldığı kenarda sağlam bariyere benzer (van Tellingen ve ark. {2}); bu kapı bariyerin önemsiz olduğu anlamına GELMEZ, adayların beyne geçişi bu hedefte ÖLÇÜLMÜYOR. Kaynak: Le Rhun ve ark. {3}, Cancer Treat Rev {4}:{5}, doi:{6}/j.ctrv.{7}; van Tellingen ve ark. {8}, Drug Resist Updat {9}:{10}-{11}, doi:{12}/j.drup.{13} (ikisi de PubMed) Bu sayfadaki sayılar, bariyer kapısından geçmiş hedeflerin sayılarıyla AYNI elemeden geçmiş sayılar değildir; yan yana koyup doğrudan kıyaslamayın.":
        "The pre-filter gate was applied as drug-likeness (Lipinski + Veber); because this target is NOT MARKED as a CNS target, NO BLOOD-BRAIN BARRIER filtering was done. Exposure of the target tissue was not assessed in this screen. WHY THIS GATE WAS CHOSEN: VEGFR2 works on the blood-side surface of the ENDOTHELIAL cells lining tumour vessels; a molecule does not have to enter brain tissue to reach it. In glioblastoma, bevacizumab, which cuts the vessel signal, is an ANTIBODY — antibodies cannot cross an intact barrier effectively (van Tellingen et al. {0}) — yet it prolongs progression-free survival (Le Rhun et al. {1}); so this target is reachable from the blood side. The sentence drawing this conclusion from the two facts is THE PROJECT'S OWN INTERPRETATION; the sources give the facts separately. LIMIT: the barrier leaks in the tumour core but resembles an intact barrier at the edge where the tumour spreads (van Tellingen et al. {2}); this gate does NOT mean the barrier is unimportant — brain entry of the candidates is NOT MEASURED for this target. Sources: Le Rhun et al. {3}, Cancer Treat Rev {4}:{5}, doi:{6}/j.ctrv.{7}; van Tellingen et al. {8}, Drug Resist Updat {9}:{10}-{11}, doi:{12}/j.drup.{13} (both PubMed) The numbers on this page did NOT go through the SAME filter as the numbers of targets that passed the barrier gate; do not set them side by side and compare them directly.",
    "Ön eleme kapısı kan-beyin bariyeri kuralıyla uygulandı. BU KAPI NEDEN SEÇİLDİ: EGFR glioblastoma hücresinin KENDİ zarında duran bir reseptör; molekülün etki edebilmesi için tümör dokusuna, yani kan-beyin bariyerinin arkasına geçmesi gerekir. Bu yüzden ön eleme bariyer kuralıyla yapılıyor.":
        "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: EGFR is a receptor sitting in the glioblastoma cell's OWN membrane; for a molecule to act it has to reach the tumour tissue, i.e. get behind the blood-brain barrier. That is why pre-filtering uses the barrier rule.",
    "Ön eleme kapısı kan-beyin bariyeri kuralıyla uygulandı. BU KAPI NEDEN SEÇİLDİ: YAN ETKİ hedefi: MAO-B beyin dokusunda çalışır, bir adayın buradaki istenmeyen etkisi ancak molekül bariyeri geçerse ortaya çıkar. Bu yüzden bariyer kapısı açık — burada bariyeri geçebiliyor olmak İYİ haber değildir, kontrol edilmesi gereken şeydir.":
        "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: A SIDE-EFFECT target: MAO-B works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
    "Ön eleme kapısı kan-beyin bariyeri kuralıyla uygulandı. BU KAPI NEDEN SEÇİLDİ: YAN ETKİ hedefi: asetilkolinesteraz beyin dokusunda çalışır, bir adayın buradaki istenmeyen etkisi ancak molekül bariyeri geçerse ortaya çıkar. Bu yüzden bariyer kapısı açık — burada bariyeri geçebiliyor olmak İYİ haber değildir, kontrol edilmesi gereken şeydir.":
        "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: A SIDE-EFFECT target: acetylcholinesterase works in brain tissue, and an unwanted effect of a candidate here only appears if the molecule crosses the barrier. That is why the barrier gate is on — being able to cross the barrier here is NOT good news, it is the thing that has to be checked.",
    "Ön eleme kapısı kan-beyin bariyeri kuralıyla uygulandı. BU KAPI NEDEN SEÇİLDİ: c-MET glioblastoma hücresinin KENDİ zarında duran bir reseptör; etki için bariyerin arkasına geçmek gerekir, bu yüzden bariyer kapısı açık. SINIR: referans ilaç krizotinibin kendi beyin geçişi de sınırlıdır (hedefin notuna bak), yani eşik de bu sınırdan etkilenir.":
        "The pre-filter gate was applied with the blood-brain barrier rule. WHY THIS GATE WAS CHOSEN: c-MET is a receptor sitting in the glioblastoma cell's OWN membrane; to act, a molecule has to get behind the barrier, which is why the barrier gate is on. LIMIT: the reference drug crizotinib's own brain entry is also limited (see the target's note), so the threshold is affected by this limit too.",
    "Üretim: `python src/kapak.py` — {0}. Yöntem, sınırlar ve ham tablolar yukarıda, seçilen hedefin kendi bölümünde.":
        "Generated by: `python src/kapak.py` — {0}. Method, limits and raw tables are above, in the chosen target's own section.",
    "İkinci seçenek: kendi bilgisayarında çalıştır":
        "Second option: run it on your own computer",
    "İlk adaylar":
        "Top candidates",
    "İskelet":
        "Scaffold",
    "İşlenemeyen ligandların tam listesi ({0})":
        "Full list of ligands that could not be processed ({0})",
    "⚠ CYP2C19 inhibisyonu: sınırda (olasılık {0})":
        "⚠ CYP2C19 inhibition: borderline (probability {0})",
    "⚠ Karaciğer hasarı (DILI): sınırda (olasılık {0})":
        "⚠ Liver injury (DILI): borderline (probability {0})",
    "⚠ Mutasyon riski (Ames): sınırda (olasılık {0})":
        "⚠ Mutation risk (Ames): borderline (probability {0})",
    "**Ligand kütüphanesi CMNPD'dendir: atıf zorunlu, türetilen veri aynı lisansla verilmeli ve ticari kullanım yasaktır.** CMNPD verisi [[0]] ile verilmektedir. Bu sayfadaki CMNPD kimlikleri ve SMILES'lar bu koşula tabidir. Atıf: Lyu ve ark., *Nucleic Acids Research* {0}(D1):D509–D515 ({1}), [[1]]. Bu aracın *kodu* Apache {2} ile serbesttir; kodun lisansı verinin lisansını değiştirmez.":
        "**The ligand library comes from CMNPD: attribution is required, derived data must be shared under the same licence and commercial use is prohibited.** CMNPD data are provided under [[0]]. The CMNPD IDs and SMILES on this page are subject to this condition. Citation: Lyu et al., *Nucleic Acids Research* {0}(D1):D509–D515 ({1}), [[1]]. This tool's *code* is free under Apache {2}; the code's licence does not change the data's licence.",
    "**Ligand kütüphanesi CMNPD'dendir: atıf zorunlu, türetilen veri aynı lisansla verilmeli ve ticari kullanım yasaktır.** CMNPD verisi [[0]] ile verilmektedir. Bu sayfadaki ve alt sayfalardaki CMNPD kimlikleri ve SMILES'lar bu koşula tabidir. Atıf: Lyu ve ark., *Nucleic Acids Research* {0}(D1):D509–D515 ({1}), [[1]]. Bu aracın *kodu* Apache {2} ile serbesttir; kodun lisansı verinin lisansını değiştirmez.":
        "**The ligand library comes from CMNPD: attribution is required, derived data must be shared under the same licence and commercial use is prohibited.** CMNPD data are provided under [[0]]. The CMNPD IDs and SMILES on this page and its sub-pages are subject to this condition. Citation: Lyu et al., *Nucleic Acids Research* {0}(D1):D509–D515 ({1}), [[1]]. This tool's *code* is free under Apache {2}; the code's licence does not change the data's licence.",
    "**YENİ — uçtan uca bir kez çalıştı.** {0} Aralık {1}'da bu yol baştan sona koştu: siteden bırakılan iş Colab'da {2} dakikada bitti ve sonuç buraya döndü. Denenen tek koşum **{3} molekül, hızlı kip**; yüzlerce moleküllük koşum, GNINA açık koşum ve yarıda kesilip devam etme **hâlâ denenmedi**. Açılan sayfa neyin ölçülüp neyin ölçülmediğini tek tek yazıyor. Sen \"işi bırak\" demeden önce molekülün **hiçbir yere yüklenmez ve hiçbir yerde saklanmaz**. İşi senin Colab'ında koşturacak defteri doğrudan da açabilirsin: [[0]].":
        "**NEW — it has worked end to end once.** On {0} December {1} this route ran from start to finish: a job left on the site finished in Colab in {2} minutes and the result came back here. The only run tried was **{3} molecules, fast mode**; runs of hundreds of molecules, runs with GNINA on, and stopping halfway and resuming are **still untested**. The page that opens lists one by one what was measured and what was not. Until you say \"leave the job\", your molecule is **not uploaded anywhere and not stored anywhere**. You can also open the notebook that will run the job in your Colab directly: [[0]].",
    "Cep yüzeyi":
        "Pocket surface",
    "Etkileşim çizgileri":
        "Interaction lines",
    "Kendi molekülünü tara ▷":
        "Screen your own molecule ▷",
    "Kristaldeki gerçek ilaç":
        "The real drug from the crystal",
    "Pozitif kontrol":
        "Positive control",
    "Rezidü adları":
        "Residue names",
    "Yalnızca referanstan iyi bağlananlar":
        "Only those binding better than the reference",
    "güvenlik":
        "safety",
    "işçi defteri":
        "worker notebook",
    "referans ilaç (aday değil)":
        "reference drug (not a candidate)",
    "Üretim: {0}-{1}-{2} {3}:{4} UTC · Veri: [[0]] · Hesaplamalı tahmin, deneysel doğrulama yoktur.":
        "Generated: {0}-{1}-{2} {3}:{4} UTC · Data: [[0]] · Computational prediction, no experimental validation.",
    "**Kendi molekülünü dene.** Bu tarama senin SMILES'inle, **senin kendi ücretsiz Colab kotanla** koşar — bu sayfa hiçbir hesaplama yapmaz, sunucusu yoktur. Taramayı sitede kurarsın, hesap senin Colab'ında döner. (İşçi defterini doğrudan açmak istersen: [[0]])":
        "**Try it with your own molecule.** This screen runs with your SMILES, **on your own free Colab quota** — this page does no computation and has no server. You set up the screen on the site; the computation runs in your Colab. (If you want to open the worker notebook directly: [[0]])",
    "CNN yeniden skorlama":
        "CNN rescoring",
    "YAPILMADI":
        "NOT DONE",
    # Hedef tablosunun sütun başlığı (aday sayısı).
    "Aday":
        "Candidates",
    # --- A83 (26 Aralık 2026): künyenin yeni satırları ---------------------
    # Bu etiketler `src/07_yayinla.py`deki künye tablosunda üretiliyor.
    # "Rastgelelik tohumu" ve "Kodun sürümü" gibi etiketler burada YAZILI
    # OLMAK ZORUNDA: `sayfa_dili._turkce` bir metni ya sözlükte bulduğu
    # için ya da Türkçeye özgü harf taşıdığı için Türkçe sayıyor;
    # "Rastgelelik tohumu" ikisini de sağlamıyordu, yani sözlüğe
    # yazılmasaydı İngilizce sayfada Türkçe kalırdı.
    "Rastgelelik tohumu":
        "Random seed",
    # Satirin DEGERI de anahtar aliyor. Burada degisken olan yalnizca
    # SAYILAR, onlar da yer tutucuya dondugu icin anahtar her kosumda ayni
    # kaliyor; karsilik Ingilizcede de aynidir (degisken adlari cevrilmez).
    "random_seed={0} · vina_seed={1}":
        "random_seed={0} · vina_seed={1}",
    "random_seed={0}":
        "random_seed={0}",
    "vina_seed={0}":
        "vina_seed={0}",
    "Kodun çalışma ağacı":
        "Code working tree",
    "commit'lenmemiş değişiklik vardı":
        "there were uncommitted changes",
    "temizdi":
        "was clean",
    # --- A81 (26 Aralık 2026): stereo etiketi ------------------------------
    # Bu üç cümle "Her ligandın akıbeti" bölümünde, `src/07_yayinla.py`
    # içindeki `stereo_blok`ta üretiliyor. Çevirileri BURADA olmak
    # zorunda: yoksa İngilizce düğmesine basan kişi çevrilmemiş bir
    # Türkçe paragraf görür (A75'te tam bu olmuştu).
    "**Stereo.** Girdideki **{0}** ligandın **{1}** tanesinde en az bir stereo merkezi ya da çift bağ geometrisi **belirtilmemiş**. Böyle bir merkez için 3B yapı üretilirken yön kendiliğinden seçilir, yani molekül keyfî bir stereoizomer olarak yerleştirilmiş olur. Bu bir eleme sebebi **değildir**, bir etikettir: hiçbir ligand bu yüzden atılmadı. Her ligandın kendi sayısı defterin `stereo_notu` sütununda yazılıdır.":
        "**Stereochemistry.** Of the **{0}** ligands in the input, **{1}** "
        "have at least one stereocentre or double-bond geometry left "
        "**unspecified**. For such a centre the 3D structure generator picks "
        "a configuration on its own, so the molecule is docked as an "
        "arbitrary stereoisomer. This is **not** a reason for exclusion, it "
        "is a label: no ligand was dropped because of it. Each ligand's own "
        "count is in the ledger's `stereo_notu` column.",
    "Yerleştirilen pozlarda girdinin belirtilmiş stereosu **{0}** pozda korundu, **{1}** pozda değişti. Stereosu değişen poz atılmaz, `poz_stereo` sütununda işaretlenir.":
        "Among the docked poses, the stereochemistry specified in the input "
        "was preserved in **{0}** poses and changed in **{1}**. A pose whose "
        "stereochemistry changed is not discarded; it is flagged in the "
        "`poz_stereo` column.",
    "Bu koşumun pozlarında stereo denetimi yapılmadı: denetim bu koşumdan sonra eklendi, daha eski koşumlar onu taşımıyor. \"Bakılmadı\" ile \"bakıldı, temiz\" ayrı şeylerdir.":
        "The poses of this run were not checked for stereochemistry: the "
        "check was added after this run, and older runs do not carry it. "
        "\"Not checked\" and \"checked, clean\" are different things.",

    # ---------------------------------------------------------------
    # A67 (27 Aralik 2026): yakinlik esiginin OLCULMUS karsiligi.
    # NOT: anahtarin icinde uc nokta ADLARI duz metin olarak geciyor;
    # yer tutucu olan yalnizca SAYILAR. Bu, hemen yukarisindaki
    # "SINIR -- BU KUTUPHANE..." cumlesinin de calisma bicimi: anahtar
    # on uc noktanin hepsi kosunca bu. Kullanici bir kismini kapatirsa
    # (A69) anahtar baska olur ve cumle Ingilizce sayfada Turkce kalir.
    # Bu, bu cumleye ozgu bir kusur degil, mekanizmanin kendi siniri;
    # duzeltmesi `sayfa_dili.SAYI`yi degil, uc nokta adlarini da yer
    # tutucu yapmayi gerektirir ve `docs/dil.js`i de ilgilendirir.
    "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — {0} sınırının gerçekten hataya karşılık geldiği bu koşumda ölçüldü. Her uç noktanın sınav kümesi, eğitim setine yakınlığına göre ikiye ayrıldı ve başarı iki yanda AYRI hesaplandı. Sonuç (eşiğin altındaki ROC-AUC / üstündeki): Mutasyon riski: {1} / {2}; CYP1A2 inhibisyonu: {3} / {4}; CYP2C19 inhibisyonu: {5} / {6}; CYP2C9 inhibisyonu: {7} / {8}; CYP2D6 inhibisyonu: {9} / {10}; CYP3A4 inhibisyonu: {11} / {12}; Karaciğer hasarı: {13} / {14}; hERG: {15} / {16}; P-gp: {17} / {18}. Ölçülebilen uç noktaların {19} / {20} kadarında eşiğin altında başarı DAHA DÜŞÜK çıktı. Yani uyarı bir tahmin değil: model, tanımadığı kimyada gerçekten daha kötü ayırt ediyor. {21}'lik bir ROC-AUC \"yazı tura kadar\" demektir; bir uç noktada o değere yaklaşan sayı, o moleküller için etiketin bilgi taşımadığı anlamına gelir.":
        "WHAT THE THRESHOLD ACTUALLY MEANS, MEASURED — whether the {0} limit really corresponds to error was measured in this run. Each endpoint's test set was split in two by its similarity to the training set, and performance was computed SEPARATELY on each side. Result (ROC-AUC below the threshold / above it): Mutagenicity risk: {1} / {2}; CYP1A2 inhibition: {3} / {4}; CYP2C19 inhibition: {5} / {6}; CYP2C9 inhibition: {7} / {8}; CYP2D6 inhibition: {9} / {10}; CYP3A4 inhibition: {11} / {12}; Liver injury: {13} / {14}; hERG: {15} / {16}; P-gp: {17} / {18}. In {19} of the {20} endpoints that could be measured, performance below the threshold was LOWER. So the warning is not a guess: on chemistry it has not seen, the model really does discriminate worse. A ROC-AUC of {21} means \"no better than a coin toss\"; a figure approaching that value at an endpoint means the label carries no information for those molecules.",
    "EŞİĞİN ÖLÇÜLMÜŞ KARŞILIĞI — {0} sınırının hataya karşılık gelip gelmediği bu koşumun kaydında YAZMIYOR: model kartları eşiğin iki yanındaki başarıyı ayrı taşımıyor: bu alan bu koşumdan sonra eklendi. Sınırın kendisi geçerli, ama bu sayfadan doğrulanamıyor; doğru söz \"bu koşumda bakılmadı\"dır.":
        "WHAT THE THRESHOLD ACTUALLY MEANS, MEASURED — whether the {0} limit corresponds to error IS NOT RECORDED for this run: the model cards do not carry performance on the two sides of the threshold separately, because that field was added after this run. The limit itself still holds, but it cannot be verified from this page; the honest word is \"not looked at in this run\".",

    # ---------------------------------------------------------------
    # A84 (27 Aralik 2026): giris sayfasi, "Ogren" ve ortak serit.
    # Yazi GOVDELERI burada yok: onlar yalnizca Turkce yayinlaniyor
    # (`sayfa_dili.DIL_YOK_BAS`).
    "OnkoSilico: denizden gelen molekülleri bilgisayarda deniyoruz":
        "OnkoSilico: testing molecules from the sea on a computer",
    "Denizden gelen molekülleri bilgisayarda deniyoruz":
        "Testing molecules from the sea on a computer",
    "OnkoSilico, deniz canlılarından elde edilmiş moleküllerin kanserle ilgili proteinlere tutunup tutunamayacağını tahmin eden bir araç. İlk hedefi, bir beyin kanseri türü olan glioblastoma.":
        "OnkoSilico is a tool that predicts whether molecules found in sea creatures could bind to proteins involved in cancer. Its first focus is glioblastoma, a type of brain cancer.",
    "Molekülünü tara":
        "Screen your molecule",
    "Taramayı burada kurarsın; hesap senin ücretsiz Google Colab hesabında koşar.":
        "You set up the screen here; the computation runs in your own free Google Colab account.",
    "Öğren":
        "Learn",
    "Konu konu, kaynaklı yazılar. İlk yazılar hazırlanıyor.":
        "Articles topic by topic, with sources. The first ones are being written.",
    "Konu konu, kaynaklı yazılar. Yayındaki yazı sayısı: {0}.":
        "Articles topic by topic, with sources. Articles published so far: {0}.",
    "Molekül verisi CMNPD'den (CC BY-NC-SA {0}, ticari kullanım yasak) ve ChEMBL'den (CC BY-SA {1}) gelir. Atıflar [[0]] sayfasının altındadır.":
        "Molecule data come from CMNPD (CC BY-NC-SA {0}, no commercial use) and ChEMBL (CC BY-SA {1}). The citations are at the bottom of the [[0]] page.",
    "Buradaki her sonuç bir bilgisayar tahminidir, tedavi değildir.":
        "Every result here is a computer prediction, not a treatment.",
    "Kendi molekülünü tarama yolu yeni; baştan sona şimdiye kadar yalnızca {0} molekülle denendi.":
        "The route for screening your own molecule is new; so far it has been tried end to end with only {0} molecules.",
    "Bir molekülün izlediği yol":
        "The path a molecule takes",
    "Denizden başlar":
        "It starts in the sea",
    "Başlangıç listesi, deniz canlılarından elde edilmiş moleküllerin açık veri tabanı CMNPD'dir. Listeye kendi molekülünü de koyabilirsin.":
        "The starting list is CMNPD, an open database of molecules found in sea creatures. You can add your own molecule to the list.",
    "Elemeden geçer":
        "It goes through a filter",
    "Beyindeki hedefler için kan-beyin bariyerini aşması beklenmeyen moleküller, öteki hedefler için ilaca benzemeyenler ayrılır.":
        "For targets in the brain, molecules not expected to cross the blood-brain barrier are set aside; for the other targets, those that do not resemble a drug.",
    "Proteine yerleştirilir":
        "It is docked into the protein",
    "Seçilen moleküller hedef proteinin cebine bilgisayarda oturtulur ve her biri bir skor alır.":
        "The selected molecules are fitted into the target protein's pocket on a computer, and each one gets a score.",
    "Bilinen bir ilaçla karşılaştırılır":
        "It is compared with a known drug",
    "Aynı hedefin bilinen bir ilacı da aynı hesaptan geçer. Adayın skoru onun skorunun yanında okunur.":
        "A known drug for the same target goes through the same computation. The candidate's score is read next to that drug's score.",
    "Geriye bir aday listesi kalır":
        "What remains is a list of candidates",
    "Bu liste bir tahmindir. Laboratuvarda denenmeden hiçbiri ilaç sayılmaz.":
        "This list is a prediction. None of them counts as a drug until it has been tested in a laboratory.",
    "Ana hedefler":
        "Main targets",
    "Ana sayfa":
        "Home",
    "Örnek taramalar bu proteinler için yapıldı. Birini seç, sonuçları açılsın.":
        "The example screens were run for these proteins. Pick one to open its results.",
    "Karşılaştırma ilacı":
        "Comparison drug",
    "Bu proteinler için *ilaç aranmadı*. Adayların istenmeyen biçimde buralara da tutunup tutunmadığına bakıldı.":
        "We did *not look for a drug* for these proteins. We checked whether the candidates also bind here when they should not.",
    "OnkoSilico bir araştırma aracıdır. Sonuçları bilgisayar tahminidir; tedavi değildir ve doktor önerisinin yerine geçmez.":
        "OnkoSilico is a research tool. Its results are computer predictions; they are not a treatment and do not replace a doctor's advice.",
    "Son yazılar":
        "Latest articles",
    "Tek yazılar":
        "Single articles",
    "Öğren | OnkoSilico":
        "Learn | OnkoSilico",
    "Bir molekül bilgisayarda nasıl denenir, çıkan sayı ne anlatır, ne anlatmaz? Burada konu konu, kaynaklarıyla yazıyoruz.":
        "How is a molecule tested on a computer? What does the resulting number tell you, and what does it not? We write about it here topic by topic, with sources.",
    "İlk yazılar hazırlanıyor":
        "The first articles are being written",
    "Yayınlanan yazılar burada sıralanacak. O zamana kadar gerçek bir taramanın neye benzediğini örnek sonuçlarda görebilirsin.":
        "Published articles will be listed here. Until then, the example results show what a real screen looks like.",
    "Örnek sonuçlara bak":
        "See the example results",
    "Her yazıda ne bulacaksın?":
        "What will you find in every article?",
    "**Kaynak listesi.** Kaynağı olmayan yazı burada yayınlanmaz.":
        "**A source list.** An article without sources is not published here.",
    "**Son gözden geçirme tarihi.** Yazının ne kadar güncel olduğunu görürsün.":
        "**The date of the last review.** You can see how up to date the article is.",
    "**Kendi ölçümlerimiz.** Bizim sayılarımız elle yazılmaz, yayınlanmış koşumdan okunur ve ayrı bir kutuda durur.":
        "**Our own measurements.** Our numbers are not typed by hand; they are read from a published run and kept in a separate box.",
    "**Yapay zekâ notu.** Yazılar yapay zekâ yardımıyla hazırlanır, Arat kontrol eder.":
        "**An AI note.** The articles are prepared with the help of AI and checked by Arat.",
    "Taslak önizlemesi. Bu yazı yayında değil.":
        "Draft preview. This article is not published.",
    "Bu yazı serinin {0}. yazısıdır.":
        "This is article {0} in the series.",
    "Bu yazıda neler öğreneceksin?":
        "What will you learn in this article?",
    "Kaynaklar":
        "Sources",
    "Önceki yazı":
        "Previous article",
    "Sonraki yazı":
        "Next article",
    "Bizim ölçtüğümüz sayılar":
        "The numbers we measured",
    "Sonuç tablosundaki bileşik sayısı":
        "Compounds in the results table",
    "Karşılaştırma ilacının Vina skoru (kcal/mol)":
        "Vina score of the comparison drug (kcal/mol)",
    "Karşılaştırma ilacından iyi skor alan aday":
        "Candidates that scored better than the comparison drug",
    "Bu sayılar elle yazılmadı; yayınlanmış koşumdan okundu.":
        "These numbers were not typed by hand; they were read from the published run.",
    "Bu koşum için bir uyarı var; Sonuçlar sayfasında hedef düğmelerinin hemen üstünde yazıyor.":
        "There is a warning about this run; it is on the Results page, just above the target buttons.",
    "Bu hedefin gerçek sonuçları":
        "The actual results for this target",
    "İlk yayın: {0}":
        "First published: {0}",
    "Son gözden geçirme: {0}":
        "Last reviewed: {0}",
    "Bu yazı yapay zekâ yardımıyla hazırlandı, Arat kontrol etti.":
        "This article was prepared with the help of AI and checked by Arat.",
    "Bu bir bilgisayar tahminidir, tedavi değildir.":
        "This is a computer prediction, not a treatment.",
}


# ===========================================================================
# BETİĞİN YAZDIĞI DEĞERLER (A72/4): aday tablosunun hücreleri ve 3B
# bölümünün özet cümlesi. Bunlar sayfada `data-dil` taşımıyor; `dil.js`
# (`OnkoDil.deger`) metinden anahtarı hesaplayıp burayı buluyor.
#
# ADMET hücresi bir KALIP: "<uç nokta>: <düzey> (olasılık 0.30)" ve
# isteğe bağlı "— MODELİN EĞİTİM KİMYASININ DIŞINDA …" eki. Dokuz uç
# nokta × üç düzey × iki biçim = 54 hücre; elle 54 satır yazmak yerine
# kalıptan üretiliyor (biri düzeltilince ötekiler eski kalmasın).
# ===========================================================================
UC_NOKTA = {
    "Mutasyon riski (Ames)": "Mutation risk (Ames)",
    "CYP1A2 inhibisyonu": "CYP1A2 inhibition",
    "CYP2C19 inhibisyonu": "CYP2C19 inhibition",
    "CYP2C9 inhibisyonu": "CYP2C9 inhibition",
    "CYP2D6 inhibisyonu": "CYP2D6 inhibition",
    "CYP3A4 inhibisyonu": "CYP3A4 inhibition",
    "Karaciğer hasarı (DILI)": "Liver injury (DILI)",
    "hERG": "hERG",
    "P-gp": "P-gp",
}
DUZEY = {"uyarı yok": "no warning", "sınırda": "borderline",
         "UYARI": "WARNING"}
DISARIDA_TR = (" — MODELİN EĞİTİM KİMYASININ DIŞINDA (en yakın komşu {1}); "
               "bu tahmin ekstrapolasyondur, güvence değildir")
DISARIDA_EN = (" — OUTSIDE THE MODEL'S TRAINING CHEMISTRY (nearest neighbour "
               "{1}); this prediction is an extrapolation, not a reassurance")

DEGERLER = {
    "ölçülmedi": "not measured",
    "ölçüldü — temiz": "measured — clean",
    "kısmen ölçüldü": "partly measured",
    "{0} / {1} bileşik": "{0} / {1} compounds",
    # Sekme adları (`data-sekme-en`, `src/sayfa_dili.py: _sekme_adlari`).
    "Özet": "Summary",
    "Yapılar": "Structures",
    "Adaylar": "Candidates",
    "Grafikler": "Figures",
    "2B çizimler": "2D drawings",
    "3B poz": "3D pose",
    "Bu koşumun {0} poz dosyası yayında ({1} kB): pozlar, cep kutusu, "
    "reseptör, kristal referans ligandı ve etkileşim listesi. Açınca "
    "inerler; beklemeden sayfayı okumaya devam edebilirsin.":
        "This run's {0} pose files are published ({1} kB): poses, pocket "
        "box, receptor, crystal reference ligand and interaction list. They "
        "download when you open the viewer; you can keep reading the page "
        "without waiting.",
}
for _tr, _en in UC_NOKTA.items():
    for _dtr, _den in DUZEY.items():
        DEGERLER["%s: %s (olasılık {0})" % (_tr, _dtr)] = \
            "%s: %s (probability {0})" % (_en, _den)
        DEGERLER["%s: %s (olasılık {0})%s" % (_tr, _dtr, DISARIDA_TR)] = \
            "%s: %s (probability {0})%s" % (_en, _den, DISARIDA_EN)

# 3B bölümünün dürüstlük kutusu hedefin notunu ÖN EKSİZ yazıyor (sonuç
# sayfası "Hedefe özgü sınır: …" diye). Ön ekli çevirilerden türetiliyor.
for _tr, _en in list(CEVIRI.items()):
    if (_tr.startswith("Hedefe özgü sınır: ")
            and _en.startswith("Target-specific limit: ")):
        _not = _en[len("Target-specific limit: "):]
        DEGERLER[_tr[len("Hedefe özgü sınır: "):]] = _not[:1].upper() + _not[1:]
