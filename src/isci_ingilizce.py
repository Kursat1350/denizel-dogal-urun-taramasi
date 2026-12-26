# -*- coding: utf-8 -*-
"""İşçi mesajlarının İngilizcesi (A72/4). Anahtar: `isci_dili.py`nin işçinin
kaynak kodundan çıkardığı Türkçe kalıp. `{0}`, `{1}`… değişken parçalar;
İngilizcede aynı numarayla yerine konur (sıra değişebilir).

İşçideki bir cümle değişirse kalıp tutmaz; `py -3 -X utf8 src/isci_dili.py
--eksik` hem çevirisi olmayanı hem de artık işçide olmayan çeviriyi
gösterir (testler de bunu denetler).
"""

ISCI_EN = {
    "'ozel_hedef' bir JSON nesnesi degil.":
        "'ozel_hedef' is not a JSON object.",
    "Bu kosum KATALOGDA OLMAYAN bir hedefte yapiliyor: {0} ({1}, PDB {2}). Katalogdaki hedeflerin yerlestirme protokolu redocking ile dogrulanmistir; bu hedefinki DOGRULANMADI. Asama 4 redocking denetimini gecemezse kosum DURUR -- dogrulanmamis bir protokolden skor uretilmez.":
        "This run is on a target that is NOT IN THE CATALOGUE: {0} ({1}, PDB {2}). The catalogue targets' docking protocols were validated by redocking; this target's was NOT. If stage 4 fails the redocking check the run STOPS -- no scores are produced from an unvalidated protocol.",
    "Girdi bir JSON nesnesi degil.":
        "The input is not a JSON object.",
    "Girdi surumu {0}; bu isci yalnizca surum 1 okuyor. Depoyu guncelle (defteri yeniden calistir).":
        "Input version {0}; this worker reads only version 1. Update the repository (run the notebook again).",
    "Girdide 'hedef' yok ya da metin degil.":
        "The input has no 'hedef' (target), or it is not text.",
    "Girdide molekul listesi ('ligandlar') yok ya da bos.":
        "The input has no molecule list ('ligandlar'), or it is empty.",
    "{0} molekul geldi; ust sinir {1}.":
        "{0} molecules received; the upper limit is {1}.",
    "Gecerli molekul kalmadi; kosturulacak bir sey yok. {0}":
        "No valid molecules left; nothing to run. {0}",
    "Elle yuklenen paket bulunamadi: {0}. Defterdeki dosya seciciye zip'i yukledin mi?":
        "Manually uploaded package not found: {0}. Did you upload the zip with the notebook's file picker?",
    "Yuklenen zip ne SONUC paketine ne DEVAM paketine benziyor (icinde results/ figures/ site/ logs/ docking/ klasorlerinden hicbiri yok). Sayfadaki 'Sonuc paketini indir' dugmesinin verdigi dosyayi yukle.":
        "The uploaded zip looks like neither a RESULT package nor a RESUME package (it contains none of the folders results/ figures/ site/ logs/ docking/). Upload the file given by the page's 'Download the result package' button.",
    "Yuklenen sonuc paketinden hicbir asama surulemiyor: icinde yerlestirme sonuclari (results/docking_results.csv) yok. Bu, bitmemis bir kosumun paketi olabilir.":
        "No stage can be continued from the uploaded result package: it has no docking results (results/docking_results.csv). It may be the package of an unfinished run.",
    "Ana kosumun paketi ELLE YUKLENEN dosyadan acildi (sunucudan degil). Sonuc paketinde ara dosyalar (interim/, docking/ un buyuk kismi) YOKTUR; bu dosyadan surulebilen asamalar: {0}.":
        "The main run's package was opened from a MANUALLY UPLOADED file (not from the server). A result package has NO intermediate files (interim/, most of docking/); stages that can be continued from this file: {0}.",
    "Sonuc paketi":
        "Result package",
    "sonuc paketi hazirlaniyor (zip)":
        "preparing the result package (zip)",
    "Bitti":
        "Done",
    "{0} molekul, {1} dakika":
        "{0} molecules, {1} minutes",
    "Ozel hedef taniminda taninmayan alan(lar) yok sayildi: {0}.":
        "Unrecognised field(s) in the custom target definition were ignored: {0}.",
    "Ozel hedefte '{0}' metin olmali.":
        "In the custom target, '{0}' must be text.",
    "Ozel hedefte '{0}' cok uzun ({1} karakter; ust sinir {2}).":
        "In the custom target, '{0}' is too long ({1} characters; upper limit {2}).",
    "Referans ilacin SMILES'i bicim olarak gecersiz (karakter ya da uzunluk).":
        "The reference drug's SMILES has an invalid format (characters or length).",
    "Referans ilacin SMILES'ini RDKit molekul olarak OKUYAMADI.":
        "RDKit COULD NOT READ the reference drug's SMILES as a molecule.",
    "Ozel hedef tanimi gecersiz: {0}":
        "The custom target definition is invalid: {0}",
    "Bu hedefin glioblastomadaki rolu icin kaynakli bir gerekce girilmedi; rapor bunu boyle yaziyor.":
        "No referenced rationale was given for this target's role in glioblastoma; the report says so.",
    "Hedef {0} katalogda yok. Isci yalnizca katalogdaki anahtarlari ya da dogrulanmis bir 'ozel_hedef' tanimini kabul eder (dosya yolu ya da CHEMBL/PDB kisa bicimi KABUL EDILMEZ: isle kod degil veri gelir). Katalog: {1}":
        "Target {0} is not in the catalogue. The worker accepts only catalogue keys or a validated 'ozel_hedef' definition (a file path or the CHEMBL/PDB short form is NOT ACCEPTED: a job brings data, not code). Catalogue: {1}",
    "Hem katalog hedefi ({0}) hem de 'ozel_hedef' gonderildi. Ikisinden yalnizca biri olmali.":
        "Both a catalogue target ({0}) and an 'ozel_hedef' were sent. There must be only one of them.",
    "'{0}' alinmadi: {1}.":
        "'{0}' was not taken: {1}.",
    "Yalnizca {0} gecerli molekul var. Konsensus skoru bir Z-skorudur, yani molekullerin BIRBIRINE gore durumunu olcer; {1}'ten az molekulle hesaplanan Z-skoru sayi uretir ama bir sey anlatmaz. Sirlamayi buna gore oku.":
        "There are only {0} valid molecules. The consensus score is a Z-score, i.e. it measures the molecules relative to EACH OTHER; a Z-score computed from fewer than {1} molecules produces numbers but says nothing. Read the ranking with that in mind.",
    "Yan hedef taramasi icin secim yapilmadi; projenin varsayilani ({0}) isliyor. Isaret ancak o hedeflerin TAMAMLANMIS bir kosumu varsa cikar; bu Colab'da yoksa yan hedef kolonu HIC olusmaz (uydurma bir 'temiz' raporu uretilmez).":
        "No choice was made for the off-target screen; the project default ({0}) applies. A flag appears only if those targets have a COMPLETED run; if not in this Colab, the off-target column is NOT created at all (no made-up 'clean' report is produced).",
    "'yan_hedefler' ya yok (null), ya bos liste, ya da katalog anahtarlarindan olusan bir liste olmali; {0} geldi.":
        "'yan_hedefler' must be absent (null), an empty list, or a list of catalogue keys; got {0}.",
    "basliyor ({0})":
        "starting ({0})",
    "Ek kosumun tasidigi ANA KOSUM anahtari okunamadi ({0}). Ek kosum ana kosumun paketinden suruyor; anahtarsiz o paket acilamaz.":
        "The MAIN RUN key carried by the extra run could not be read ({0}). The extra run continues from the main run's package; that package cannot be opened without the key.",
    "Ana kosumun ({0}) devam paketi okunamadi: {1} (HTTP {2}). Ek kosum YERLESTIRMEYI TEKRARLAMAZ; pozlar o paketten geliyor. Ana kosum bitmis olmali ve 7 gunluk suresi dolmamis olmali.\nELLE YOL: ana kosumun 7 gunu dolduysa ya da sonucu baska bir bilgisayarda indirdiysen, indirdigin sonuc zip'ini defterdeki dosya seciciye yukle; dosya SUNUCUYA GITMEZ. Defterde 'ana kosumun sonuc zip'i' kutusu bunun icin.":
        "The main run's ({0}) resume package could not be read: {1} (HTTP {2}). The extra run DOES NOT REPEAT THE DOCKING; the poses come from that package. The main run must be finished and its 7 days must not have expired.\nMANUAL ROUTE: if the main run's 7 days have passed, or you downloaded the result on another computer, upload the result zip you downloaded with the notebook's file picker; the file DOES NOT GO TO THE SERVER. The notebook's 'main run's result zip' box is for this.",
    "Ana kosumun devam paketi COZULEMEDI: anahtar bu ise ait degil ya da veri bozulmus.":
        "The main run's resume package COULD NOT BE DECRYPTED: the key does not belong to this job, or the data is corrupted.",
    "Ana kosumun paketi baska bir hedefe ait ('{0}'), bu is ise '{1}'. Baska bir hedefin sonuclarini bu klasore dokmek hatasiz ama YANLIS bir kosum uretirdi.":
        "The main run's package belongs to another target ('{0}'), while this job is '{1}'. Pouring another target's results into this folder would produce an error-free but WRONG run.",
    "Yuklenen dosya zip olarak acilamadi ({0}). Sayfadan indirdigin sonuc paketini (.zip) yukle.":
        "The uploaded file could not be opened as a zip ({0}). Upload the result package (.zip) you downloaded from the page.",
    "Sonuc tablosu uretilemedi (results/consensus_ranking.csv yok). Asama gunluklerine bak: sonuc paketinde `logs/` klasoru var.":
        "The result table could not be produced (results/consensus_ranking.csv is missing). Look at the stage logs: the result package has a `logs/` folder.",
    "Asama {0}'ten baslatilamaz: bu asamanin zorunlu girdisi bu calisma agacinda YOK -- {1}. {2} (TARAMA HIC BASLAMADI: yalnizca kurulum asamasi kostu -- o da devam paketini acabilmek icin gerekiyordu. Molekullerin de, varsa onceki sonuclarin da kaybolmadi.)":
        "Cannot start from stage {0}: this stage's required input is NOT in this working tree -- {1}. {2} (THE SCREEN NEVER STARTED: only the setup stage ran -- it was needed to open the resume package. Your molecules, and any earlier results, are not lost.)",
    "SMILES denetimi":
        "SMILES check",
    "RDKit kuruldu; molekuller simdi gercekten okunuyor":
        "RDKit installed; the molecules are now really being read",
    "RDKit denetiminden sonra gecerli molekul kalmadi; kosturulacak bir sey yok.":
        "No valid molecules left after the RDKit check; nothing to run.",
    "KISA PROVA (hizli kip): yerlestirme kaba yapildi (exhaustiveness {0}), model {1} tur egitildi ve ogrenme kutuphanesi {2} molekule kirpildi. Cikan siralama BILIMSEL BIR SIRALAMA DEGILDIR; amaci boru hattinin calistigini gostermektir. Gercek sonuc icin sayfada 'Tam kosum' sec.":
        "SHORT REHEARSAL (fast mode): docking was coarse (exhaustiveness {0}), the model was trained for {1} rounds and the learning library was cut to {2} molecules. The resulting ranking IS NOT A SCIENTIFIC RANKING; its purpose is to show the pipeline works. For a real result choose 'Full run' on the page.",
    "{0} molekul gonderildi; bir kosumda en fazla {1} ligand isleniyor (donanim siniri). Bu is ILK PARTIYI kapsar, kalan {2} molekul kuyruga yazilir ve bu iste KOSMAZ. Tamami icin kalan partileri Colab'da `--parti 2`, `--parti 3` ... ile elle kosturman gerekir.":
        "{0} molecules were sent; at most {1} ligands are processed in one run (hardware limit). This job covers the FIRST BATCH; the remaining {2} molecules are written to the queue and DO NOT RUN in this job. For all of them you have to run the remaining batches by hand in Colab with `--parti 2`, `--parti 3` ...",
    "Baslangic":
        "Start",
    "{0} molekul, hedef {1}":
        "{0} molecules, target {1}",
    "'cns' yalnizca true/false olabilir (kan-beyin bariyeri kapisi uygulansin mi).":
        "'cns' can only be true/false (whether the blood-brain barrier gate applies).",
    "'hizli_mod' alani {0} geldi; yalnizca true/false kabul ediliyor. Yok sayildi: derinlik defterdeki kutudan okunacak.":
        "The 'hizli_mod' field came as {0}; only true/false is accepted. Ignored: the depth will be read from the notebook's box.",
    "'adim_araligi' alani okunamadi ({0}) ve YOK SAYILDI: kosum bastan sona yapildi.":
        "The 'adim_araligi' field could not be read ({0}) and was IGNORED: the run was done from start to finish.",
    "'testler' alani okunamadi ({0}) ve YOK SAYILDI: kosum varsayilan ayarlarla yapildi (kapi katalogtan, butun ADMET uc noktalari ve ilac benzerligi etiketleri acik).":
        "The 'testler' field could not be read ({0}) and was IGNORED: the run used the default settings (gate from the catalogue, all ADMET endpoints and drug-likeness labels on).",
    "Asama {0} ({1}) hata verdi (kod {2}) ama zorunlu olmadigi icin kosum surdu.":
        "Stage {0} ({1}) failed (code {2}), but since it is not required the run continued.",
    "Sunucudaki devam paketi baska bir hedefe ait ('{0}'), kullanilmadi; tarama bastan kosuyor.":
        "The resume package on the server belongs to another target ('{0}') and was not used; the screen is running from the start.",
    "Tabloda {0} satirdan ilk {1} tanesi var (sunucudaki ozet tavani). Tamami sonuc paketinin icinde.":
        "The table shows the first {1} of {0} rows (the server's summary cap). All of them are inside the result package.",
    "Bu bir EK KOSUM: adim araligini ek kosumun kendisi belirliyor (asama {0}-{1}), gonderilen aralik yok sayildi.":
        "This is an EXTRA RUN: the extra run itself sets the stage range (stages {0}-{1}); the range sent was ignored.",
    "Asama {0} kosacak ama SONUC FARKLI olacak: {1} yok -- {2}. Kosum durdurulmadi; bunu bilerek yapiyorsan sorun yok.":
        "Stage {0} will run but the RESULT WILL DIFFER: {1} is missing -- {2}. The run was not stopped; if you are doing this on purpose, that is fine.",
    "Kaldigi yerden devam":
        "Resuming where it stopped",
    "Bu is daha once yarim kalmis. Asama {0} zaten bitmis, asama {1}'ten suruluyor.":
        "This job was left unfinished before. Stage(s) {0} already finished; continuing from stage {1}.",
    "Bu kosum sifirdan baslamadi: sunucudaki devam paketinden suruldu, asama {0}-{1} yeniden kosturulmadi.":
        "This run did not start from scratch: it continued from the resume package on the server; stages {0}-{1} were not run again.",
    "Yan hedef yerlestirmesi BU KOSUMDA YAPILMADI: 'Ek analizler' sekmesinde 'Ayri kosumda' secildi. Bu kosumun sonucunda yan hedefler 'hic olculmedi' cikacak; olcum icin bu is bitince ek kosum birak.":
        "Off-target docking WAS NOT DONE IN THIS RUN: 'In a separate run' was chosen on the 'Extra analyses' tab. This run's result will show the off-targets as 'never measured'; to measure them, leave an extra run when this job finishes.",
    "Is 'calisiyor' durumundayken alindi: ya onceki isci (Colab oturumu) kapandi ya da ayni is iki yerde kosuyor. Bu isci bastan kosturuyor.":
        "The job was taken while in the 'running' state: either the previous worker (Colab session) closed, or the same job is running in two places. This worker is running it from the start.",
    "Girdi denetimi":
        "Input check",
    "Derinlik SAYFADAN geldi ve defterdeki kutudan farkliydi: sayfa '{0}' dedi, defter '{1}' diyordu. Sayfanin dedigi uygulandi.":
        "The depth came FROM THE PAGE and differed from the notebook's box: the page said '{0}', the notebook said '{1}'. The page's choice was applied.",
    "Asama {0} basarisiz":
        "Stage {0} failed",
    "{0} cikis kodu {1}.\nSon satirlar:\n{2}":
        "{0} exit code {1}.\nLast lines:\n{2}",
    "Sonuc paketi {0} MB; sunucu sinirinin ({1} MiB) ustunde oldugu icin YUKLENMEDI. Colab'da duruyor: {2}":
        "The result package is {0} MB; it was NOT UPLOADED because it exceeds the server limit ({1} MiB). It stays in Colab: {2}",
    "Sonuc paketi yuklenemedi: {0}. Colab'da duruyor: {1}":
        "The result package could not be uploaded: {0}. It stays in Colab: {1}",
    "Sonuc paketi hazirlanamadi ({0}: {1}). Sonuclar Colab'da duruyor: {2}":
        "The result package could not be prepared ({0}: {1}). The results stay in Colab: {2}",
    "YAN HEDEF TARAMASI KAPALI (kullanici istemedi). Bu 'yan etkisi yok' DEMEK DEGILDIR: yan etkilere hic BAKILMADI.":
        "OFF-TARGET SCREEN IS OFF (the user did not ask for it). This DOES NOT MEAN 'no side effects': side effects were NOT LOOKED AT at all.",
    "Ek kosum kaydi yazilamadi ({0}); kunyedeki \"kac kosumda uretildi\" satiri bu sonucta eksik kalacak.":
        "The extra-run record could not be written ({0}); the provenance line \"produced in how many runs\" will be missing from this result.",
    "Yan hedef ek kosumu istendi ama HICBIR yan hedef gelmedi; yerlestirme yapilmadi.":
        "An off-target extra run was requested but NO off-target came; no docking was done.",
    "Yan hedeflere dogrudan yerlestirme KOSAMADI (cikis {0}); yan hedef isaretlemesi eski yola duser ve buyuk olasilikla 'hic olculmedi' cikar.":
        "Direct docking into the off-targets COULD NOT RUN (exit {0}); off-target flagging falls back to the old route and will most likely show 'never measured'.",
    "Yerlestirme pozlari pakete TAM girmedi; bulunamayan dosya(lar): {0}. Pozlar olmadan 3B goruntuleyici o kosumu gosteremez.":
        "The docking poses did NOT fully go into the package; missing file(s): {0}. Without the poses the 3D viewer cannot show that run.",
    "Poz dosyalari denetlenemedi ({0}).":
        "The pose files could not be checked ({0}).",
    "Yan hedef {0} alinmadi: katalogda yok ya da ana hedefin kendisi (molekulun kendi hedefine baglanmasi 'yan etki' degildir).":
        "Off-target {0} was not taken: it is not in the catalogue, or it is the main target itself (a molecule binding its own target is not a 'side effect').",
    "SECTIGIN YAN HEDEFLER ({0}) icin: {1}":
        "For THE OFF-TARGETS YOU CHOSE ({0}): {1}",
    "Istenen yan hedeflerin hicbiri alinamadi; yan hedef taramasi YAPILMAYACAK. Bu 'yan etkisi yok' demek degildir.":
        "None of the requested off-targets could be taken; the off-target screen WILL NOT BE DONE. This does not mean 'no side effects'.",
    "Ana kosumun siralamasi saklanamadi ({0}); sonuc sayfasinda CNN'siz siralama gorunmeyecek.":
        "The main run's ranking could not be saved ({0}); the result page will not show the ranking without CNN.",
    "Ek kosumun yan hedef yerlestirmesi KOSAMADI (cikis {0}); isaretleme eski yola duser.":
        "The extra run's off-target docking COULD NOT RUN (exit {0}); flagging falls back to the old route.",
    "Yan hedef taramasinin sinirlari yazilamadi ({0}); DUZELTILECEKLER.md A71'e bak.":
        "The limits of the off-target screen could not be written ({0}); see DUZELTILECEKLER.md A71.",
}
