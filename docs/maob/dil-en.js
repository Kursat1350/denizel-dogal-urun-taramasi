/* OnkoSilico — İNGİLİZCE SÖZLÜK (A72). YALNIZCA VERİ, kod yok.
 *
 * Mekanizma `dil.js` içinde; bu dosya ondan AYRI çünkü sözlük büyüyecek
 * ve mekanizma değişmeyecek. Klasik betik: sayfa `file://` ile de
 * açılıyor (indirilen sonuç zip'i), modül ithali orada engellenir.
 *
 * ANAHTARLAR `src/dil_anahtarlari.py` ile üretildi; Türkçe karşılıkları
 * `docs/dil-kaynak.json` içinde durur. Buradaki bir anahtar oradakiyle
 * eşleşmezse `tests/test_dil.py` başarısız olur — eksik çeviri sayfada
 * sessizce Türkçe görünmesin diye.
 *
 * ÇEVİRİ KURALLARI (A72 tasarım notu 4):
 *   - Bilimsel terimler çevrilmez: ADMET, Lipinski, Veber, hERG, RDKit,
 *     ChEMBL, PDB, SMILES, SDF, Vina, exhaustiveness, GNINA, CMNPD,
 *     redocking, ROC-AUC, AES-256-GCM, Å.
 *   - Sayılar, eşikler ve tarihler AYNEN kalır.
 *   - "ölçülmedi" ile "ölçüldü, temiz" ayrımı korunur: İngilizcede de
 *     "was not measured" ile "was measured" ayrı durur. Bu, aracın en
 *     temel dürüstlük kuralı.
 *   - HTML varlığı (`&nbsp;` gibi) YAZILMAZ, gerçek karakter yazılır:
 *     metin `textContent` ile giriyor, varlık harfi harfine görünürdü.
 *
 * PARÇALI DEĞER: ["düz", {"b": "kalın"}, {"x": 0}, ...]
 *   b = <strong>, i = <em>, k = <code>, x = sayfadaki form kutusunun
 *   KENDİSİ (kopyası değil; `dil.js` açıklıyor).
 */
/* A72 IKINCI TUR -- `hesapla.js`in URETTIGI metinler de burada.
 * Onlar sayfanin HTML'inde durmuyor, betik yaziyor; anahtarlar
 * `hesapla.js` icindeki `T(...)` cagrilariyla ayni. `{ad}` ile yazilan
 * yerlere sayi/isim giriyor: Ingilizcede kelime sirasi degisebilsin diye
 * cumle TEK PARCA duruyor.
 *
 * BU DOSYA YALNIZCA VERIDIR: icinde yorum DISINDA kod yok ve nesnenin
 * ICINDE yorum yok -- `tests/test_dil.py` sozlugu JSON olarak okuyor,
 * nesne icine konan bir yorum o okumayi bozar (olculdu).
 */
window.OnkoDilEN = {
 "ek-analiz.p-1": [
  "The most commonly used options are in the ",
  {
   "b": "“Screen” tab"
  },
  " (side-target selection is there). What is here is ",
  {
   "b": "how each extra analysis runs"
  },
  ": in the same run or in a separate one; which Colab session it needs; whether it changes the ranking."
 ],
 "gelismis.button-1": "Back to the “Screen” tab",
 "gelismis.button-2": "Select all",
 "gelismis.button-3": "Select none",
 "gelismis.h2-1": "Advanced settings",
 "gelismis.label-1": [
  {
   "x": 0
  },
  " Compute it"
 ],
 "gelismis.label-2": "Start:",
 "gelismis.label-3": "End:",
 "gelismis.p-1": "Every setting you change here is listed one by one in the “What will happen?” box on the “Screen” tab, so that no hidden setting changes the result silently. The target, the molecules, the side targets and the depth stay on the “Screen” tab.",
 "gelismis.p-2": "If you touch nothing, the tool runs as it is today, with the recommended settings. This section is for users who want to decide for themselves which pre-filter, which ADMET measurements and which steps are done.",
 "gelismis.p-3": "Turning them off does not change the ranking (these labels do not enter the consensus score); it only saves time, and that information is missing from the table. On the first run these models' data is downloaded from ChEMBL.",
 "gelismis.summary-1": "Which tests and which steps should run?",
 "genel.h1-1": "Screen in your own Colab",
 "genel.p-1": "OnkoSilico — the computation runs in your own Colab account; your content stays encrypted on the server.",
 "gizlilik.h2-1": "Privacy — an honest summary",
 "gizlilik.h2-2": "Frequently asked",
 "gizlilik.h3-1": "Who gets hold of my molecules?",
 "gizlilik.h3-2": "Do I need a Google account? Am I paying anything?",
 "gizlilik.h3-3": "How long does it take?",
 "gizlilik.h3-4": "What is the maximum number of molecules I can send?",
 "gizlilik.h3-5": "If I close the tab, does the job stop?",
 "gizlilik.h3-6": "If my Colab session closes, does it run from the start?",
 "gizlilik.h3-7": "What if I lose the pairing string?",
 "gizlilik.h3-8": "Is the ranking that comes out a discovery?",
 "gizlilik.h3-9": "Can I run it on my own computer?",
 "gizlilik.li-1": [
  {
   "b": "What the server sees:"
  },
  " the job code, its status (waiting/running/finished), the time the worker last reported, the size of the encrypted bytes. ",
  {
   "b": "What it does not see:"
  },
  " the target name, the molecules, the settings, the progress text, the results."
 ],
 "gizlilik.li-2": [
  {
   "b": "The person who operates the server"
  },
  " (Arat) cannot read the content, because the key never reaches the server."
 ],
 "gizlilik.li-3": [
  {
   "b": "A target you add yourself:"
  },
  " the name you write, the ChEMBL and PDB IDs, the role text and the reference drug also ",
  {
   "b": "go into the same package as your molecules and are encrypted with the same key"
  },
  ". The server cannot see these either. But ",
  {
   "i": "your own worker"
  },
  " will download data from ChEMBL and RCSB with those IDs: the request to those two sites leaves from your Colab and ",
  {
   "b": "shows those sites which target you are looking at"
  },
  ". This is also true for the targets in the catalogue; the only thing different about your own target is that you made the choice."
 ],
 "gizlilik.li-4": [
  {
   "b": "Retention:"
  },
  " every job is deleted after 7 days. No account, e-mail address or IP address is stored."
 ],
 "gizlilik.li-5": [
  {
   "b": "Your theme choice"
  },
  " (colours) is stored only in this browser, on this device — it is not sent to the server. If you clear your browser data the setting goes too; the page then returns to your device's light/dark setting."
 ],
 "gizlilik.li-6": [
  {
   "b": "The resume package:"
  },
  " so that the job does not run from the start if your Colab session closes, the worker leaves a small ",
  {
   "i": "resume package"
  },
  " on the server after every step (intermediate files and docking outputs). This package is ",
  {
   "b": "also encrypted with your key"
  },
  " and is deleted together with the rest of the job after 7 days; the server cannot see inside it. There is no separate “resume code”: a new Colab you open with the same pairing string continues ",
  {
   "b": "from where it stopped"
  },
  "."
 ],
 "gizlilik.li-7": [
  {
   "b": "The limit:"
  },
  " on the user's own screen and in their Colab the content is in the clear. Anyone who obtains the pairing string can open the content."
 ],
 "gizlilik.li-8": [
  {
   "b": "What has been measured:"
  },
  " the server was deployed to the real Cloudflare and tried against the live server; this page was run in a real browser; the tool ran end to end ",
  {
   "b": "once"
  },
  " on 24 December 2026 (10 molecules, quick mode, GNINA off, 32 minutes). ",
  {
   "b": "What has not been measured yet:"
  },
  " a run with hundreds of molecules, a run with GNINA on, being interrupted and resuming, and how long Colab will keep such a worker alive (the A43 experiment)."
 ],
 "gizlilik.li-9": [
  {
   "b": "What the worker sees:"
  },
  " everything — your molecules, settings and results are ",
  {
   "i": "in the clear"
  },
  " in your own Colab. The encryption is against the server, not against your own computer."
 ],
 "gizlilik.p-1": [
  "Your molecule list is encrypted ",
  {
   "b": "in your own browser"
  },
  ". The server only carries the encrypted bytes; the key never goes to it. The computation runs in your own Colab account; there — on your own screen — the content is in the clear."
 ],
 "gizlilik.p-2": [
  "Because the computation runs on Google Colab, a Google account is needed. ",
  {
   "b": "You are not paying:"
  },
  " Colab's free quota is used. Colab may close free sessions without warning; that is not in our hands."
 ],
 "gizlilik.p-3": [
  "The only run that was measured: ",
  {
   "b": "10 molecules, quick mode, GNINA off → 32 minutes"
  },
  " (24 December 2026). A run with hundreds of molecules ",
  {
   "b": "was not measured"
  },
  "; we do not know its duration and we are not inventing a number. The “What will happen?” box on the “Screen” tab gives an estimate based on the number of molecules you chose, and also says ",
  {
   "i": "where"
  },
  " that estimate was measured."
 ],
 "gizlilik.p-4": [
  "The page allows ",
  {
   "b": "1000"
  },
  " molecules. But at most ",
  {
   "b": "200"
  },
  " ligands are processed in one run (a hardware limit): if you send more, this job covers the ",
  {
   "b": "first batch"
  },
  ", the rest is written to the queue, and the summary says so plainly."
 ],
 "gizlilik.p-5": [
  "No. The job runs in your own Colab; this page only watches it. When you add the pairing string to the end of the address with ",
  {
   "k": "#"
  },
  " and reopen the page, you are back at the same job."
 ],
 "gizlilik.p-6": [
  "So that it does not, the worker leaves an encrypted ",
  {
   "i": "resume package"
  },
  " on the server after every step, and a new Colab opened with the same string continues from where it stopped. ",
  {
   "b": "This recovery has never been tried in a real Colab"
  },
  " — the package is left, but it has not been used even once."
 ],
 "gizlilik.p-7": "Nobody can open the job — not me, not the server. The key exists only in that string; there is no copy of it on the server. The job deletes itself after 7 days.",
 "gizlilik.p-8": [
  "No. All of it is computer prediction and none of it is verified by experiment. The ranking produced in “Quick” mode ",
  {
   "b": "does not even count as a scientific ranking"
  },
  "; that mode exists to show that the tool works."
 ],
 "gizlilik.p-9": [
  "It has second place in the design but it is ",
  {
   "b": "not open today"
  },
  ": it was never measured because there was no second machine to try it on."
 ],
 "nasil.h2-1": "What does this tool do?",
 "nasil.h2-2": "Eight steps",
 "nasil.h2-3": "Which molecule is eliminated, and which is only labelled?",
 "nasil.h2-4": "Filters, their thresholds and their sources",
 "nasil.h3-1": "The pre-filter gate, chosen by the target",
 "nasil.p-1": [
  "The tables in this tab are drawn by the page's own script, and right now they ",
  {
   "b": "were not drawn"
  },
  ". Most likely your browser is showing an old copy of this page: reload it (Ctrl+F5). No data has been lost."
 ],
 "nasil.p-10": [
  "None of these endpoints ",
  {
   "b": "eliminates anything"
  },
  "; they write a warning beside each molecule. Their measured performance (ROC-AUC and confidence interval) appears in the run's own credits."
 ],
 "nasil.p-2": [
  "It screens your molecule list against the receptor you chose, ",
  {
   "b": "on a computer"
  },
  ": first it passes them through a pre-filter gate, then it predicts with a learned model which ones are likely to bind, then it ",
  {
   "b": "docks"
  },
  " the most promising ones into the protein's pocket and combines all the scores into a single ranking."
 ],
 "nasil.p-3": [
  {
   "b": "What it is not:"
  },
  " this is not a laboratory result. Both the docking score and the model's prediction are ",
  {
   "i": "predictions"
  },
  "; only an experiment can show that a molecule really has an effect. The list it produces is a “look at these first” list."
 ],
 "nasil.p-4": [
  "For all 14 receptors in the target catalogue the docking method has been verified by ",
  {
   "b": "redocking"
  },
  ": the ligand from the crystal structure is put back into its own pocket and is expected to come out closer than 2 Å. For a target that does not pass, the run stops."
 ],
 "nasil.p-5": [
  "The list below is the pipeline's ",
  {
   "b": "real"
  },
  " steps — during a run the same list also shows which one it is on, in the “Results” tab."
 ],
 "nasil.p-6": [
  "An eliminated molecule is ",
  {
   "b": "not deleted"
  },
  " from the report either: it stays in the table with its reason. This tool's rule is that no molecule ever disappears silently."
 ],
 "nasil.p-7": [
  "The gate is determined by the target itself: the blood-brain barrier for a target that must act in the brain, drug-likeness for those outside the brain. Every target's justification is written ",
  {
   "b": "with its source"
  },
  "; if no source could be shown, that is written too."
 ],
 "nasil.p-8": [
  "This project's rule: ",
  {
   "b": "a threshold whose source cannot be shown does not count as a threshold."
  },
  " The table below is the very same table that stages 2, 6 and 7 read."
 ],
 "nasil.p-9": "“We did not look” and “we decided not to look, and here is why” are not the same thing.",
 "nasil.summary-1": "The gate and justification for all 14 targets",
 "sonuc.button-1": "Open the example result — without leaving a job",
 "sonuc.button-10": "Download the image as PNG",
 "sonuc.button-11": "Download this pose as SDF",
 "sonuc.button-12": "Download the receptor as PDB",
 "sonuc.button-2": "Open Colab — copies the string",
 "sonuc.button-3": "Just copy",
 "sonuc.button-4": "Refresh now",
 "sonuc.button-5": "Cancel",
 "sonuc.button-6": "Delete and close",
 "sonuc.button-7": "Download the result package (it gets decrypted)",
 "sonuc.button-8": "Open the full report here (credits, figures, tables)",
 "sonuc.button-9": "Open the 3D viewer",
 "sonuc.h2-1": "No job yet",
 "sonuc.h2-2": "Pairing string",
 "sonuc.h2-3": "Result",
 "sonuc.h3-1": "How this run was done",
 "sonuc.h3-2": "First candidates",
 "sonuc.h3-3": "3D docking pose",
 "sonuc.label-1": [
  {
   "x": 0
  },
  " Only those binding better than the reference drug"
 ],
 "sonuc.label-2": [
  {
   "x": 0
  },
  " Hide those with a side-effect warning"
 ],
 "sonuc.label-3": "Molecule:",
 "sonuc.label-4": [
  {
   "x": 0
  },
  " The real drug in the crystal"
 ],
 "sonuc.label-5": [
  {
   "x": 0
  },
  " Interaction lines"
 ],
 "sonuc.label-6": [
  {
   "x": 0
  },
  " Residue names"
 ],
 "sonuc.label-7": [
  {
   "x": 0
  },
  " Pocket surface"
 ],
 "sonuc.li-1": [
  {
   "b": "Open Colab."
  },
  " The button above copies the string to the clipboard ",
  {
   "i": "and"
  },
  " opens the worker notebook in a new tab — you do not need to look for the notebook's name. (If the button does not work: open the notebook.)"
 ],
 "sonuc.li-2": [
  {
   "b": "Press the ▶ button."
  },
  " It is the only cell on the page that opens."
 ],
 "sonuc.li-3": [
  {
   "b": "Paste with Ctrl+V."
  },
  " The cell asks for the string in a hidden box; nothing appears while you paste, which is normal."
 ],
 "sonuc.p-1": "When you leave a job from the “Screen” tab this tab opens by itself: the pairing string, the status, the step list and the full report of the finished run appear here.",
 "sonuc.p-2": [
  "To reopen a job you left earlier, add the pairing string to the end of the address with ",
  {
   "k": "#"
  },
  " and open the page — the same string you pasted into Colab. Jobs are deleted from the server after ",
  {
   "b": "7 days"
  },
  "."
 ],
 "sonuc.p-3": [
  "The worker (Colab) finds its job with this string and decrypts the content. ",
  {
   "b": "This string contains the key:"
  },
  " anyone who sees it can open the content. Do not share it with anyone; if you lose it nobody can get the content back (not me, not the server)."
 ],
 "sonuc.p-4": [
  "Why the paste step is there: the notebook does ",
  {
   "b": "not write"
  },
  " the string into the form (so that no key ends up in a saved notebook). Even if you paste spaces, a line break, quotes or the whole address, the notebook will find the string. The computation comes out of your own Colab quota."
 ],
 "sonuc.p-5": "The link in the address bar carries the same key (what follows the # is not sent to the server but it is written into browser history). If you are on a shared computer, close the job with “Delete” when it finishes.",
 "sonuc.p-6": [
  "This list is the pipeline's ",
  {
   "b": "real"
  },
  " steps; their numbers and technical names are in the “Technical detail” lines, and were not removed."
 ],
 "sonuc.p-7": [
  "No row is ever deleted: an eliminated molecule, and a molecule dropped along the way, both stay in the table ",
  {
   "b": "with the reason"
  },
  ". ⚠ side-effect warning, ★ better than the reference drug."
 ],
 "sonuc.p-8": [
  {
   "b": "THIS IS A PREDICTION."
  },
  " The pose you see on screen is a ",
  {
   "i": "docking prediction"
  },
  " computed by the machine; it is not a structure measured by experiment. It is common for the right molecule to score well in the wrong pose."
 ],
 "sonuc.p-9": "All of the tables the stages left behind. Pick one and it appears below.",
 "tara.button-1": "Verify and add",
 "tara.button-2": "Remove the target I added",
 "tara.button-3": "More: the “Extra analyses” tab",
 "tara.button-4": "Go to the “Advanced” tab",
 "tara.button-5": "Create the job and send it encrypted",
 "tara.h2-1": "This page is NEW — it has run end to end once",
 "tara.h2-2": "1. Target (receptor)",
 "tara.h2-3": "2. Molecules",
 "tara.h2-4": "3. Side-target screening (optional)",
 "tara.h2-5": "4. Depth: a rehearsal or a full run?",
 "tara.h2-6": "5. Advanced settings",
 "tara.h2-7": "6. What will happen? — read before you press",
 "tara.h2-8": "7. Send encrypted",
 "tara.label-1": "Which receptor should be screened against?",
 "tara.label-10": "SMILES of the reference drug",
 "tara.label-11": "ChEMBL ID of the reference drug",
 "tara.label-12": "Load from a file",
 "tara.label-13": "Or use a ready test library",
 "tara.label-14": "One molecule per line: SMILES, optionally a name beside it",
 "tara.label-15": [
  {
   "x": 0
  },
  " Use the default"
 ],
 "tara.label-16": [
  {
   "x": 0
  },
  " I do not want it"
 ],
 "tara.label-17": [
  {
   "x": 0
  },
  " The ones I pick:"
 ],
 "tara.label-18": [
  {
   "x": 0
  },
  " Quick (a short rehearsal)"
 ],
 "tara.label-19": [
  {
   "x": 0
  },
  " Full run"
 ],
 "tara.label-2": "Short name (required)",
 "tara.label-3": "ChEMBL target ID (required)",
 "tara.label-4": "PDB ID (required)",
 "tara.label-5": [
  {
   "x": 0
  },
  " This target is ",
  {
   "b": "brain-related"
  }
 ],
 "tara.label-6": "Its role in glioblastoma",
 "tara.label-7": "The source for this role",
 "tara.label-8": "PDB code of the co-crystal ligand",
 "tara.label-9": "Name of the reference drug",
 "tara.li-1": [
  {
   "b": "The run that was measured: 10 molecules, quick mode, GNINA off."
  },
  " In quick mode docking is done coarsely; the ranking it produces is not a scientific ranking. ",
  {
   "b": "A run with hundreds of molecules has never been tried"
  },
  " — its time and memory are unknown."
 ],
 "tara.li-2": [
  {
   "b": "Being interrupted and resuming was never tried."
  },
  " The worker leaves a “resume package” on the server after every stage, and its growth was measured in a real run; but that package was ",
  {
   "i": "never used"
  },
  ". If your Colab session closes, it is expected to continue from where it stopped — ",
  {
   "b": "expected"
  },
  ", not measured."
 ],
 "tara.li-3": [
  {
   "b": "A run with GNINA on has never been tried"
  },
  " (it needs a GPU)."
 ],
 "tara.li-4": [
  {
   "b": "How long Colab keeps such a worker alive was not measured."
  }
 ],
 "tara.option-1": "— choose —",
 "tara.option-2": "10 molecules — is the pipeline working?",
 "tara.option-3": "50 molecules — small but a real run",
 "tara.option-4": "250 molecules — enough to measure stage 4's duration",
 "tara.option-5": "1000 molecules — half a real screen",
 "tara.p-1": [
  {
   "b": "On 24 December 2026 this path ran from start to finish."
  },
  " A job left from the site passed through the server, reached the Colab worker, ran eight stages, and the result came back to this screen in ",
  {
   "b": "32 minutes"
  },
  ". So we no longer say “never tried”. But it was tried ",
  {
   "b": "once"
  },
  ", and here are the limits of what was tried:"
 ],
 "tara.p-10": "If you leave them empty, both are chosen from the structure automatically.",
 "tara.p-11": [
  "Candidate molecules are compared against this drug (the “better than reference” column). If you leave it empty the comparison is made against the ",
  {
   "b": "co-crystal ligand"
  },
  ". If you write an ID, SMILES is required too: an ID without a structure does not produce a comparison threshold on its own."
 ],
 "tara.p-12": [
  "Formats that are read: ",
  {
   "k": ".smi"
  },
  " and ",
  {
   "k": ".txt"
  },
  " (SMILES per line, optionally a name beside it), ",
  {
   "k": ".csv"
  },
  " and ",
  {
   "k": ".tsv"
  },
  " (one column must be SMILES), ",
  {
   "k": ".sdf"
  },
  ", and their ",
  {
   "k": ".gz"
  },
  " / ",
  {
   "k": ".zip"
  },
  " compressed forms. ",
  {
   "b": "The file does not leave your computer:"
  },
  " it is read in the browser and written into the box below; it goes nowhere until you press “Create job”."
 ],
 "tara.p-13": [
  {
   "b": "There is a limit in SDF, and we are not hiding it:"
  },
  " this page cannot read an SDF's ",
  {
   "i": "atom block"
  },
  " (that needs RDKit, which is not in the browser). It only reads ready SMILES from the SDF's ",
  {
   "i": "data fields"
  },
  ". If your file has no SMILES field the page says so plainly; you will need to convert that file to CSV."
 ],
 "tara.p-14": [
  "These subsets are ",
  {
   "b": "nested"
  },
  " (the molecules in 10 are inside 50, those in 50 are inside 250) and they are not random but chosen in a fixed order: the same file always yields the same set. ",
  {
   "b": "They are not a result or a scientific claim;"
  },
  " their only purpose is to show that the tool works."
 ],
 "tara.p-15": [
  {
   "b": "Source and licence:"
  },
  " the molecules come from the CMNPD database (Lyu et al.), under ",
  {
   "b": "CC BY-NC-SA 4.0"
  },
  " — that is, ",
  {
   "b": "commercial use is forbidden"
  },
  " and derived data must be given under the same licence. Full credit: KAYNAK.json. OnkoSilico's ",
  {
   "i": "code"
  },
  " is not subject to this licence (Apache 2.0); these ",
  {
   "i": "files"
  },
  " are."
 ],
 "tara.p-16": "0 molecules. At most 1000. Lines starting with # are skipped.",
 "tara.p-17": [
  "This page only checks the format. Whether a SMILES is really a valid molecule is checked by the worker (RDKit); invalid ones ",
  {
   "b": "are not dropped silently"
  },
  ", they are reported with the reason."
 ],
 "tara.p-18": "Looks at whether your molecules also bind to a receptor you do not want them to.",
 "tara.p-19": [
  {
   "b": "Saying “I do not want it” does not mean “there are no side effects”:"
  },
  " in that case side effects are not looked at at all, and the result page says so."
 ],
 "tara.p-2": "The server side is now deployed and was measured against the real Cloudflare; this is not a mock-up. If something goes wrong your molecules are not lost — it stops, both in Colab and on this screen.",
 "tara.p-20": [
  {
   "b": "Quick"
  },
  " is a scaled-down rehearsal of a real run: docking is done more coarsely (Vina “exhaustiveness” 4 instead of 16), the prediction model is trained for ",
  {
   "b": "5 rounds"
  },
  " instead of 16, and the library the model learns from is trimmed to 300 molecules. ",
  {
   "b": "Your molecule count does not change"
  },
  " — everything that passes the gate is still docked. Its purpose is not to produce results but to see that the pipeline works: the ranking it produces ",
  {
   "b": "does not count as a scientific ranking"
  },
  " and the result page says so."
 ],
 "tara.p-21": [
  {
   "b": "A full run"
  },
  " runs with the real settings and takes markedly longer. ",
  {
   "b": "How much longer was not measured:"
  },
  " the only measurement we have is of the full settings; the rehearsal settings were never measured, so we are not inventing a number."
 ],
 "tara.p-22": [
  "Note: in the Gradio interface “Quick/Full” was about the ",
  {
   "i": "server queue"
  },
  " (dock as much as the budget allows / wait your turn). Here there is no shared server — the computation runs in your own Colab — so the same two names mean ",
  {
   "i": "rehearsal / full run"
  },
  "."
 ],
 "tara.p-23": [
  "If you touch nothing, the tool runs as it is today, with the recommended settings. If you want to choose which pre-filter, which ADMET measurements and which steps run, go to the ",
  {
   "b": "“Advanced”"
  },
  " tab. Every setting you change there is listed one by one in the “What will happen?” box below."
 ],
 "tara.p-24": [
  "Your molecules and settings are encrypted in your browser with ",
  {
   "b": "AES-256-GCM"
  },
  "; only encrypted bytes go to the server. The encryption key never goes to the server."
 ],
 "tara.p-3": [
  {
   "b": "The second option — running on your own computer — is off for now."
  },
  " It has second place in the design, but it is not open today: it was never measured because there was no second machine to try it on. You do not need to wait; the path on this page already runs the computation in your own Colab."
 ],
 "tara.p-4": [
  "The docking method for all 14 targets in the catalogue was ",
  {
   "b": "verified by redocking"
  },
  ": the ligand from the crystal structure was placed back into its own pocket and came out closer than 2 Å. For a target you add yourself this verification was ",
  {
   "b": "not done"
  },
  ". If the run cannot pass the redocking check it ",
  {
   "b": "stops"
  },
  " — no ranking is produced from an unverified method. This is the tool's most important rule, and it is not relaxed for you either."
 ],
 "tara.p-5": "The name shown on screen and in reports.",
 "tara.p-6": [
  "Activity data (IC50/Ki) is downloaded from here; the active/inactive threshold and the ADMET training set are built from it. In the form ",
  {
   "k": "CHEMBL"
  },
  " + digits."
 ],
 "tara.p-7": [
  "The receptor's three-dimensional structure. 4 characters, starts with a digit. Pick a structure that ",
  {
   "b": "has a co-crystal ligand"
  },
  ": both the pocket and the redocking check are derived from it. In a structure without a ligand no pocket can be found and the run stops."
 ],
 "tara.p-8": [
  "If you tick this, the ",
  {
   "b": "blood-brain barrier gate"
  },
  " runs: molecules predicted not to cross into the brain are eliminated. If you leave it unticked, the drug-likeness gate (Lipinski + Veber) runs instead. A wrong choice is not a silent error, it means ",
  {
   "i": "the wrong molecules are eliminated"
  },
  " — choose according to whether the target is targeted inside a brain tumour or outside the brain."
 ],
 "tara.p-9": [
  "If you write a role, its source is also ",
  {
   "b": "required"
  },
  ". A sentence with no source shown looks like literature in the report. You may leave both empty; the report then says “added by the user, no sourced justification entered”."
 ],
 "tara.summary-1": "Add a receptor that is not on the list",
 "tara.summary-2": "More (determined automatically if left empty)",
 "sure.olcum-yok": "**Estimated time:** not measured, so we do not state one.",
 "sure.aralik-disi": "**Estimated time:** the range you chose does not cover step **{no}. {ad}**. That step is the only one we have a measurement for; the other steps have never been timed, so we give no number. The run will be shorter than a run with docking, but we do not know how much shorter.",
 "sure.prova-olculmedi": "**Estimated time:** how long docking takes on the rehearsal (fast) setting has **never been measured**, so we give no number. The only measurement we have is for the full setting. A rehearsal is shorter than a full run, but we do not know how much shorter.",
 "sure.tahmin": "**Estimated time:** the docking step may take {metin} ({gecen} molecules × {sn} s per ligand). The other steps come on top of that. **This number was measured on a different machine** — {olcum} The machine Colab gives you may be faster or slower.",
 "neolacak.molekul-yok": "**You have not entered any molecules yet.** Once you do, this box will say how many molecules the run uses, which gate applies and roughly how long it will take.",
 "neolacak.kapi-elle": "**You changed the pre-screening gate BY HAND:** {ad} (the catalogue's gate for this target will not be applied).{ek} The rankings of two runs made with different gates **cannot be compared with each other**.",
 "neolacak.sinir": "**Limit:** {s}",
 "neolacak.basla-elle": "**The run will start BY HAND from step {adim}:** {atlanan}If the output of those steps is not in this working tree, the run is rejected **before it starts** and you are told which file is missing.",
 "neolacak.atlanan": "{liste} will NOT RUN in this run. ",
 "neolacak.bitir-elle": "**The run will stop after step {adim}:** {kalan} will not run at all. **No result page will be produced** (the last step writes it); the package you get carries the raw tables.",
 "neolacak.admet-kapali": "**ADMET measurements you switched off:** {liste}. At these endpoints the result does **not say “no warning”, it says “not looked at”**; the ranking does not change, this information is simply absent from the table.",
 "neolacak.ilac-benzerligi-kapali": "**Drug-likeness labels are off:** Ghose, Muegge, PAINS, Brenk, NIH, SA and NP will not be computed. None of them eliminated anything anyway; in the table these labels will read **“SWITCHED OFF”**.",
 "neolacak.kapi-yok": "**Which gate will run:** NONE — you switched the gate off. {ne}{sinir}",
 "neolacak.kapi-yok-varsayilan": "No molecule is eliminated in pre-screening; not having been eliminated does not mean “suitable”.",
 "neolacak.kapi-bbb": "**Which gate will run:** the blood-brain barrier gate. Because **{hedef}** is a brain-related target, molecules will be checked for whether they can cross the blood-brain barrier; those that cannot are eliminated. In the measured library roughly **{oran}%** of molecules pass this gate.",
 "neolacak.kapi-ilac": "**Which gate will run:** the drug-likeness gate (Lipinski + Veber). For **{hedef}** the blood-brain barrier filter is NOT APPLIED — a molecule that does not reach the brain is not faulty for this target. Instead, similarity to orally taken drugs is sought; in the measured library **{lip}%** pass Lipinski and **{veb}%** pass Veber.",
 "neolacak.kapi-neden": "**Why this gate:** {g}",
 "neolacak.kapi-kaynak": "**Source:** {k}",
 "neolacak.sayim-kapisiz": "**How many molecules you start with:** {n}. Because the gate is off, **all {n} molecules** go into docking; none are dropped in pre-screening.",
 "neolacak.sayim": "**How many molecules you start with:** {n}. Going by the measured rate, roughly **{gecen}** pass the gate and **{elenen}** are eliminated here. This is an **estimate**: your molecules may behave differently from the measured library. **All** molecules that pass the gate are docked — no top slice is taken on this path, because what is wanted here is a check, not elimination.",
 "neolacak.kayipsiz-kapali": "**Measurements that lose no molecule:** **SWITCHED OFF** in this run — the labels listed above will not be computed. Their being off eliminates no molecule; those columns in the result table will simply read **“SWITCHED OFF”**.",
 "neolacak.kayipsiz": "**Measurements that lose no molecule:** {liste} are computed for every molecule but **eliminate nothing**: they appear only as labels in the result table, and the decision is yours.",
 "neolacak.kayipsiz-liste": "{e} and QED",
 "neolacak.kayipsiz-varsayilan": "PAINS, Brenk, QED, synthetic accessibility and natural-product likeness",
 "neolacak.ilk-indirme": "**Download on the first run:** the programs and data files needed are downloaded to Colab for the first time as **several gigabytes**, which can take a long time depending on your connection. If the Colab session closes, this download is done **from the start** again: the session is not permanent.",
 "neolacak.colab-garanti": "**What free Colab does not guarantee:** session length, the machine you get and the graphics card are not guaranteed; Google can close the session at any moment. If it closes, the job is **left unfinished**, and running the notebook again runs the job **from the start** — there is no resuming where it left off. Do not close the tab, do not let your computer sleep.",
 "neolacak.yan-hedef": "**Side-target screening:** you selected {n} extra targets. {kisa} The details are in the “3. Side-target screening” box above.",
 "neolacak.yan-hedef-kisa": "The candidates will be docked directly into these targets.",
 "neolacak.yan-hedef-kapali": "**Side-target screening is OFF.** This **does not mean “no side effects”**: side effects will not be looked at at all, and the result page will say so.",
 "neolacak.ek-analiz-degisen": "**{n} settings on the “Extra analyses” tab differ from the defaults:** {liste}.",
 "neolacak.gelismis-degisen": "**{n} settings on the “Advanced” tab differ from the defaults:** {liste}.",
 "adim.ters-aralik": "The end cannot be lower than the start. If you leave it like this the range is ignored and the run is done from start to finish.",
 "adim.kendiliginden-erken-bitis": "You left the start on “automatic”: if this job was left unfinished before, the run continues where it stopped. If that point is past the end you chose (step {bitir}), NO step runs at all and the worker tells you why. This page cannot see the resume package (it is on the server, encrypted), so we cannot tell from here which it will be.",
 "adim.kosmayacaklar": "These steps will NOT run at all in this run: {liste}. If the last step does not run, no result page is produced either: the package you get carries the raw tables.",
 "adim.teknik-ayrinti": "Technical detail: stage {no} — {teknik}",
 "ayar.ilac-benzerligi-kapsam": "What they cover: {liste}. None of them eliminates anything; the only gain from switching them off is a simpler table.",
 "ayar.kendiliginden": "Automatic (recommended)",
 "ek.kayit-yok": "This page's record did not load, so the list of extra analyses cannot be shown. (It stays empty rather than showing a made-up list.)",
 "ek.oturum": "Session: {ad}{defter} — {etki}",
 "ek.siralamayi-degistirir": "CHANGES THE RANKING",
 "ek.siralamayi-degistirmez": "does not change the ranking, only adds labels",
 "ek.nasil-kossun": "How should it run?",
 "ek.tek-bicim": "How it runs: {ad} — no other option. {sebep}",
 "ek.birlesme-notu": "In a separate run, extra analyses that want the same session are merged into one run. A CPU job does not run in a GPU session, so the free GPU quota is not wasted.",
 "rozet.ayar-degisti": "settings changed: {n}",
 "rozet.ayar-degistirildi": "{n} settings changed",
 "rozet.bir-ayar-degistirildi": "1 setting changed",
 "ozet.kapi": "pre-screening gate: {ad}",
 "ozet.admet": "ADMET measurements: {n} switched on (default: all)",
 "ozet.ilac-benzerligi": "drug-likeness labels: {durum}",
 "ozet.acik": "on",
 "ozet.kapali": "OFF",
 "ozet.baslangic-adimi": "start step: {ad}",
 "ozet.kaldigi-yerden": "where it left off",
 "ozet.bitis-adimi": "end step: {ad}",
 "hedef.gbm-rolu": "Role in glioblastoma: {rol}",
 "hedef.ozel-gerekcesiz": "You added this target yourself; no sourced justification was entered for its role in glioblastoma. The report says so.",
 "hedef.yontem-ornegi": "This target's role in glioblastoma could not be shown with a source; it is in the catalogue as a method example.",
 "hedef.yontem-ornegi-kisa": "(method example)",
 "hedef.liste-yuklenemedi": "The target list could not be loaded.",
 "hata.sunucu-eski": "{m} — The server may not have moved to this feature yet (not deployed) or may be unreachable.",
 "ozelhedef.eklenmedi": "Not added. {hatalar}",
 "ozelhedef.cakisma": "Not added: the name “{ad}” clashes with a target in the catalogue. A verified catalogue definition is not overwritten; choose another short name.",
 "ozelhedef.secenek": "{ad} — target you added yourself (unverified)",
 "ozelhedef.eklendi": "“{ad}” was added and selected ({chembl}, PDB {pdb}, {kapi}). It passed the format check; whether the identifiers REALLY exist and whether the docking method is verified is for the worker to check — those steps happen when the run starts, not here.",
 "ozelhedef.kapi-bbb": "blood-brain barrier gate",
 "ozelhedef.kapi-ilac": "drug-likeness gate",
 "ozelhedef.kaldirildi": "The target you added was removed; back to the catalogue target.",
 "molekul.gecersiz-satir": "Line {no}: the SMILES format looks invalid.",
 "molekul.sayac": "Molecules: {n}. At most {ust}. Lines starting with # are skipped.",
 "molekul.sinir-asildi": "LIMIT EXCEEDED.",
 "molekul.hatali-satir": "Lines with a format error: {n} — each one is listed below.",
 "molekul.atlanan-baslik": "Lines skipped: {n} — why? (open)",
 "molekul.atlanan-devami": "… and {n} more (the first 200 lines are shown).",
 "dosya.okunuyor": "Reading \"{ad}\"…",
 "dosya.molekul-yok": "\"{ad}\" was read but no molecule came out of it. {not}",
 "dosya.okundu": "\"{ad}\": {sayi} molecules were read and written into the box below. {not} The file itself went nowhere.",
 "dosya.sinir-uyarisi": "NOTE: the upper limit is {ust}; you need to delete the excess from the box.",
 "dosya.okunamadi": "\"{ad}\" could not be read: {hata}",
 "kutuphane.buyukluk-sec": "First pick a size from the list.",
 "kutuphane.indiriliyor": "Downloading a trial library of {n} molecules…",
 "kutuphane.alinamadi": "The file could not be fetched (HTTP {kod}).",
 "kutuphane.yuklendi": "Ready-made library loaded: {n} molecules (CMNPD, CC BY-NC-SA 4.0 — commercial use prohibited). These are not a result, they are trial data.",
 "kutuphane.yuklenemedi": "The ready-made library could not be loaded: {hata}",
 "is.olusturulamadi": "The job could not be created: {hata}",
 "kilit.ikinci-is": "A job is being followed right now (the “Results” tab). If you open a second job on the same page, the first one's matching string is deleted from the address bar and nobody can bring it back. For a new screening, save the string first, then close the job with “Delete and close” — or open this page in a new tab.",
 "durum.bekliyor": "Waiting for a worker — nobody has taken the job yet.",
 "durum.calisiyor": "Running.",
 "durum.bitti": "Done.",
 "durum.hata": "The worker reported an error.",
 "durum.iptal": "Cancelled.",
 "durum.alinamadi": "The status could not be fetched: {hata}",
 "rozet.bekliyor": "waiting",
 "rozet.calisiyor": "running",
 "rozet.bitti": "done",
 "rozet.hata": "error",
 "rozet.iptal": "cancelled",
 "isci.baglanmadi": "No worker has connected yet.",
 "isci.bagli": "Worker connected (last heard from {sn} s ago).",
 "isci.haber-yok": "No news from the worker for {dk} minutes — the Colab session may have closed.",
 "ilerleme.asama-onek": "Stage {no}: ",
 "ilerleme.cozulemedi": "The progress could not be read: {hata}",
 "sema.asama": "Stage {no}",
 "sema.asama-no": "stage {no}",
 "sema.bildirmedi": "The worker has not yet reported which stage it is on; the run consists of {n} stages.",
 "sema.suruyor": "Stage {sira} of {n} is under way: {ad}. A green mark shows that the worker PASSED that stage; not that the result is correct.",
 "yan.olcum-yapmiyor": "⚠ This screening DOES NOT MEASURE on the Colab path today",
 "ekkosum.ve": " and ",
 "ekkosum.hepsi-kostu": "All extra analyses have run",
 "ekkosum.baska-yok": "This result already includes the {liste} extra run; there is no other extra run left to start.",
 "ekkosum.zincir-basligi": "⚠ Next in the chain: there is an extra run you can start",
 "ekkosum.baslik": "⚠ You can start an extra run",
 "ekkosum.zincirde-neredeyiz": "This result already includes the {liste} extra run. The next extra run continues from THIS job's package (the newest one), its result is again a SINGLE file, and it carries everything from the main run.",
 "ekkosum.oturum": "Session: {ad} — {etki}",
 "ekkosum.degistirir": "CHANGES the ranking",
 "ekkosum.degistirmez": "does not change the ranking, adds labels",
 "ekkosum.dugme": "Start this extra run",
 "ekkosum.birakiliyor": "Starting the extra run...",
 "ekkosum.birakilamadi": "The extra run could not be started: {hata}",
 "ekkosum.birakildi": "The extra run has been started. This is a SECOND job and is run with {ortam}. DO NOT DELETE the main run's string: the extra run continues from its package.",
 "defter.gpu": "Open the GPU notebook (BASLA_GPU.ipynb)",
 "defter.siradan": "Open the ordinary notebook (BASLA.ipynb — no GPU needed)",
 "yerine.baslik": "A new run has replaced this result: {ad}.",
 "yerine.dogru-dosya": "When the extra run finishes, THE RIGHT FILE TO DOWNLOAD is that run's package: all of the main run's tables, figures and page are inside it too, with the extra analysis's output added on top. The result you see below is the MAIN run's; it stays until the extra run finishes, because the extra run may not finish at all.",
 "yerine.yeni-dize": "The new job's matching string: ",
 "yerine.silme-uyarisi": "DO NOT DELETE the main run's string: the extra run continues from its package, and that package is deleted from the server after 7 days.",
 "rozet.yerine-yenisi": "replaced by a new run",
 "sonuc.isci-uyarilari": "Worker's warnings: {liste}",
 "sonuc.ozet-yok": "The worker left no summary.",
 "sonuc.cozulemedi": "The result could not be read: {hata}",
 "kunye.hedef": "Target",
 "kunye.uretim-tarihi": "Date the result page was produced",
 "kunye.kapi": "Pre-screening gate",
 "kunye.kapi-neden": "Why this gate",
 "kunye.kapi-kaynak": "Source of the gate",
 "kunye.kapali-olanlar": "Switched off in this run",
 "kunye.hicbiri-kapali-degil": "none — the gate is the catalogue's gate, and every ADMET endpoint and drug-likeness label was computed",
 "kunye.aday-secimi": "Candidate selection",
 "kunye.aday-secimi-deger": "{kip} mode — dockable pool {havuz}, limit {sinir}",
 "kunye.kutuphane": "Library",
 "kunye.kutuphane-deger": "{okunan} molecules read, {taranan} screened, {yerlesen} docked",
 "kunye.redocking": "Redocking (protocol validation)",
 "kunye.redock-atlandi": "SKIPPED — the protocol was not validated",
 "kunye.redock-deger": "{rmsd} Å — {sonuc} (threshold {esik} Å)",
 "kunye.gecti": "PASSED",
 "kunye.gecmedi": "DID NOT PASS",
 "kunye.referans-ilac": "Reference drug",
 "kunye.esigi-gecen": "; candidates above its threshold: {n}",
 "kunye.referans-yok": "none — no absolute point of comparison was given in this run",
 "kunye.ml-modeli": "ML model",
 "kunye.cnn": "CNN rescoring",
 "kunye.yapildi": "done",
 "kunye.yapilmadi": "NOT DONE",
 "kunye.siralama-olcutu": "Ranking criterion",
 "kunye.konsensus": "Consensus",
 "kunye.konsensus-hesaplanamaz": "CANNOT BE COMPUTED — there are not enough molecules for a relative score",
 "kunye.yan-etki": "Side-effect screening",
 "kunye.yan-etki-bakilmadi": "not looked at — this does NOT mean there are no side effects",
 "kunye.bbb-modeli": "BBB model",
 "kunye.bbb-deger": "{kaynak}, {n} molecules, split: {bolme}, ROC-AUC {roc}, threshold p ≥ {esik} (the threshold is a CONVENTION, not a measurement)",
 "kunye.bbb-yok": "no provenance — the honest word is 'unknown'",
 "kunye.esik-basarisi": "What the similarity threshold actually means, measured (ROC-AUC OUTSIDE / inside the training chemistry)",
 "kunye.esik-basarisi-deger": "{metin} — in {dusen} of the {toplam} endpoints that could be measured, performance BELOW the threshold is LOWER (a ROC-AUC of 0.5 means “no better than a coin toss”)",
 "kunye.esik-basarisi-yok": "not recorded for this run — the model cards do not carry performance on the two sides of the threshold separately (this field was added on 27 December 2026)",
 "kunye.ligand-kaynagi": "Ligand source",
 "kunye.platform": "Run platform",
 "kunye.platform-kaynak": " — source: {k}",
 "kunye.platform-bilinmiyor": "unknown — this run's stage summaries do not say",
 "kunye.kosum-tarihi": "Run date",
 "kunye.kosum-tarihi-deger": "{tarih} (local time of the run's machine)",
 "kunye.yayin-platformu": "Machine that produced the page",
 "aday.3b-pozu": "Show the 3D pose",
 "aday.kesik": "(the first {n} are drawn; all of them are in the downloaded package)",
 "aday.sayi": "{a} / {b} molecules{kesik}",
 "aday.referans-ilac": " · reference drug (not a candidate)",
 "aday.cizim-alt": "Structure drawing of molecule {ad}",
 "admet.temiz": "{soz} at {n} endpoints",
 "admet.kapatilan": "{n} endpoints were SWITCHED OFF (the user did not want them) — here it is NOT “{soz}”, it is “not looked at at all”",
 "admet.olculmedi": "{n} endpoints were not measured",
 "admet.ekstrapolasyon": "at {n} endpoints the molecule is OUTSIDE the model's training chemistry (the prediction is an extrapolation)",
 "kart.filtreler": "Filters: {liste}",
 "kart.yan-hedef": "⚠ Side target: {liste}",
 "kart.yan-hedef-durum": "Side-target screening: {durum}",
 "kart.ozet-notu": "These cards are a SUMMARY of the first rows of the table below; every number on a card is also in the table. The drawings are the molecule's FLAT DIAGRAM: they do not show how it sits in the protein — the docking pose is a separate thing and is not on this page. Your own Colab produced the drawing; no chemistry library was downloaded to the browser.",
 "kart.eski-paket": "This package was produced before the card view: the cards carry no numbers, they are all in the table below.",
 "kart.yan-olculmedi": "\"Side-target screening: not measured\" does NOT mean that molecule has no side effects; it means that measurement was not done in this run.",
 "kart.cizim-yok": "There is no structure drawing in this package. The reason is written in the 'Not in the package' row above.",
 "ornek.serit-basligi": "EXAMPLE RESULT — this is not your run.",
 "ornek.serit-metni": " Every number below belongs to a screening that really ran for {hedef}{tarih}. When you run it with your own molecule, you see this same screen with your own numbers.",
 "ornek.hedef-yazmiyor": "a target (the package does not say its name)",
 "ornek.tarihinde": " on {t}",
 "ornek.tarih-yazmiyor": " (the package does not say the date)",
 "ornek.serit-notu": "This example package is public ({kb} kB downloaded), it is not encrypted and it never went near the server. Your own package is encrypted; the key stays only with you. Exactly one thing was changed in the example: the file paths in the raw tables and logs (the folder names of the machine that ran it) were replaced with \"<path-hidden>\"; no number was touched. Refresh the page to close the example.",
 "ornek.indiriliyor": "Downloading the example package…",
 "ornek.getirilemedi": "the example package could not be fetched (HTTP {kod})",
 "ornek.acildi": "Example opened: {dosya} files, {grafik} figures, {cizim} structure drawings, {tablo} raw tables, {poz} docking files. The package was opened in your own browser.",
 "ornek.acilamadi": "The example could not be opened: {hata} — this does not affect your own run.",
 "rapor.eksikler": "Not in the package: {liste}",
 "rapor.tablo-sec": "— pick a table —",
 "rapor.indiriliyor": "Downloading and opening the result package…",
 "rapor.acildi": "Package opened: {dosya} files, {grafik} figures, {cizim} structure drawings, {tablo} raw tables, {poz} docking files (poses, the pocket box, the receptor, the crystal reference ligand and the interaction list — there is no 3D viewer on this page yet, the files are in the downloaded package and can be opened with programs such as PyMOL/ChimeraX). Nothing went to the server; the package was opened in your own browser.",
 "rapor.acilamadi": "The report could not be opened: {hata}",
 "ham.kesik": "The first {gosterilen} of {toplam} rows are shown; all of them are in the downloaded package.",
 "ham.satir": "{n} rows.",
 "ham.okunamadi": "The table could not be read: {hata}",
 "indir.olmadi": "The result could not be downloaded: {hata}",
 "iptal.olmadi": "It could not be cancelled: {hata}",
 "sil.onay": "The job and its results will be deleted from the server. The matching string becomes invalid. Continue?",
 "gonder.molekul-yok": "Enter at least one molecule.",
 "gonder.sinir": "At most {ust} molecules can be sent.",
 "gonder.bicim-hatasi": "There are format errors; nothing is sent until they are fixed: {liste}",
 "gonder.yan-hedef-secilmedi": "You chose 'The ones I pick' but did not tick any side target.",
 "pano.kopyalandi": "The string was copied to the clipboard. Colab opened in a new tab: press ▶, then Ctrl+V.",
 "pano.reddetti": "Colab opened but the browser refused to write to the clipboard: select and copy the string above by hand (Ctrl+C), then press Ctrl+V in Colab.",
 "pano.dugme-tamam": "Copied",
 "pano.dugme-olmadi": "Could not copy — select it by hand",
 "adres.dize-gecersiz": "The matching string in the address is invalid: {hata}",
 "nasil.bas-hedef": "Target",
 "nasil.bas-kapi": "Gate",
 "nasil.bas-kapi-neden": "Why this gate",
 "nasil.bas-kaynak": "Source",
 "nasil.yan-hedef-eki": " (side target)",
 "nasil.veri-yok": "This section's data is not in the catalogue file (the file may be old).",
 "nasil.cizilemedi": "The \"How it works\" section could not be drawn: {hata}",
 "bbb.kural-sinirlari": "Limits of the rule gate",
 "bbb.egitim-verisi": "Training data",
 "bbb.veri-adresi": "Address of the data",
 "bbb.yedek-veri": "Fallback data",
 "bbb.bolme": "Split",
 "bbb.esik": "Threshold",
 "bbb.esik-deger": "p ≥ {e} (a CONVENTION, not a measurement)",
 "bbb.en-az-satir": "Minimum training rows",
 "bbb.en-az-satir-deger": "{n} (below this, a WARNING is written into the provenance)",
 "bbb.kodu-nerede": "Where the code is",
 "filtre.bas-filtre": "Filter",
 "filtre.bas-ne-ise-yarar": "What it is for",
 "filtre.bas-esik": "Threshold",
 "filtre.bas-eler-mi": "Does it eliminate?",
 "filtre.bas-dogal-urunde": "In natural products",
 "filtre.bas-kaynak": "Source",
 "filtre.eler": "ELIMINATES — part of the gate",
 "filtre.elemez": "no, only a label",
 "filtre.hedefe-gore": "depends on the target: part of the gate for non-brain targets",
 "eklenmeyen.bas-ad": "Not included",
 "eklenmeyen.bas-neden": "Why",
 "uc.bas-nokta": "Endpoint",
 "uc.bas-soru": "What it asks",
 "uc.bas-veri": "Data source",
 "uc.bas-esik": "Threshold",
 "uc.esik-yok": "NO threshold — the label comes from the experiment as a yes/no",
 "poz.acinca-iner": "Opening it downloads the 3D library (579 kB) and this run's pose files; the computation is done on your own computer.",
 "poz.yalnizca-en-iyi": "This run carries only the BEST pose (the three-pose file is produced from A61/3a onwards): you cannot switch between poses.",
 "poz.eksik-poz-dosyasi": "the pose file ({ad})",
 "poz.eksik-reseptor": "the receptor file ({ad})",
 "poz.ve": " and ",
 "poz.gereken-yok": "The {liste} needed for 3D is not in this run; the reason is written in the missing-items row on this page.",
 "poz.kac-molekul": "{n} molecules have a pose.",
 "poz.yerlestirilmedi": "{n} molecules in the table were NOT DOCKED (because docking is expensive, only the first molecules that pass the gate are docked); they have no pose, and this is not an error.",
 "poz.kristal-yok": "The real drug from the crystal is not here: no superposition is possible.",
 "poz.etkilesim-dosyasi-yok": "The interaction file is not here: the lines cannot be drawn.",
 "poz.kutuphane-bir-kez": "The 3D library (579 kB) is downloaded once; the computation is done on your own computer.",
 "poz.vina-tahmin": "Vina computed the pose; the score is an ESTIMATE and is for comparing molecules only roughly.",
 "poz.etkilesim-hangi-poz": "The interaction lines were extracted for pose {no} only (stage 5 examined that one).",
 "poz.hidrojen": "The hydrogens are in the files; on screen they are hidden by default.",
 "poz.dosyalar-iniyor": "Downloading the pose files…",
 "poz.hazirlaniyor": "Preparing 3D…",
 "poz.kutuphane-iniyor": "Downloading the 3D library (579 kB)…",
 "poz.yenile": "Refresh the 3D viewer",
 "poz.acilamadi": "3D could not be opened: {hata} — the pose files are still there and can be opened with another program.",
 "poz.molekul-pozu-yok": "There is no pose for {ad}.",
 "poz.mavi": "Blue: the candidate's pose.",
 "poz.turuncu": "Orange: the real drug from the crystal ({ad}) — a structure measured by experiment, not a prediction.",
 "poz.kristal-bindirilemedi": "The real drug from the crystal is not here; it could not be superposed.",
 "poz.en-iyi-poz": "This is this molecule's BEST pose.",
 "poz.etkilesim-yok": "There is no interaction file.",
 "poz.etkilesim-kaydi-yok": "There is no interaction record for this molecule (the PLIP report may not have been produced).",
 "poz.etkilesim-baska-poz": "The interactions were extracted for pose {hangi}, and pose {simdiki} is on screen: the lines are NOT SHOWN, because they do not belong to this pose.",
 "poz.cizilen": "{n} interactions were drawn.",
 "poz.koordinatsiz": "{n} interactions have no coordinates in the file, so those lines could not be drawn.",
 "poz.etiketlenen": "{n} residues were labelled by name.",
 "poz.bulunamayan": "{n} residues were not found in the receptor file.",
 "poz.cep-hesaplaniyor": "Computing the pocket surface…",
 "poz.cep-yuzeyi": "Pocket surface: receptor atoms within 8 Å of the ligand (took {sn} s; the computation was done on your own computer).",
 "poz.cep-cizilemedi": "The pocket surface could not be drawn: {hata}",
 "poz.tam-ekran": "Full screen",
 "poz.tam-ekrandan-cik": "Leave full screen",
 "poz.tam-ekran-notu": "Full screen: press Esc to leave, or click the same button again.",
 "poz.vina-skoru-yok": "Vina score: none (the file does not say)",
 "oh.bos": "(empty)",
 "oh.ad-bos": "The short name is empty. This name appears on screen and in reports.",
 "oh.chembl-gecersiz": "The ChEMBL identifier is invalid: “{deger}”. It must be CHEMBL and digits (for example: CHEMBL2147).",
 "oh.pdb-gecersiz": "The PDB identifier is invalid: “{deger}”. It must be 4 characters and start with a digit (for example: 2O3P).",
 "oh.resname-gecersiz": "The co-crystal ligand code is invalid: “{deger}” (1-3 characters; leave it empty for automatic selection).",
 "oh.zincir-gecersiz": "The chain is invalid: “{deger}” (one character; leave it empty for automatic selection).",
 "oh.rol-kaynaksiz": "You wrote a role description but no source for it. A sentence with no source shown looks like literature in the report. Either write the source or leave the role box empty.",
 "oh.ref-chembl-gecersiz": "The reference drug's ChEMBL identifier is invalid: “{deger}”.",
 "oh.ref-smiles-yok": "You wrote the reference drug's identifier but not its SMILES. Without its structure, the identifier alone produces no comparison threshold.",
 "oh.ref-smiles-gecersiz": "The reference drug's SMILES contains an invalid character. (Whether it reads as a molecule is for the worker to check with RDKit.)",
 "oh.klasor-adi-yok": "No folder name could be produced from the short name; use letters or digits.",
 "csv.bos": "The file is empty.",
 "csv.smiles-sutunu-yok": "No SMILES column was found in this file. Columns found: {bulunan}. The column heading must be one of: {olmali}.",
 "csv.sutun-okundu": "The {ad} column was read",
 "csv.ad-sutunu": ", names were taken from the {ad} column.",
 "csv.ad-sutunu-yok": ", there was no name column.",
 "sdf.alan-var-smiles-yok": "This SDF has data fields but none of them holds a SMILES. This page cannot read an SDF's atom block (that needs RDKit, which is not in the browser); it only reads a ready-made SMILES field. Convert the file to CSV and load it with a SMILES column.",
 "sdf.alan-yok": "This SDF has no data fields at all — only atom blocks. This page cannot read the atom block (that needs RDKit, which is not in the browser). Convert the file to CSV.",
 "sdf.bulundu": "A SMILES field was found in {n} records.",
 "smi.ilk-sutun": "The first column of each line was taken as the SMILES.",
 "zip.tarayici-acamiyor": "This browser cannot open compressed files (no DecompressionStream). Unpack the file yourself and load it.",
 "zip.sonu-yok": "The end of the ZIP file was not found; the file may be corrupt.",
 "zip.bilinmeyen-yontem": "\"{ad}\" in the ZIP is compressed with an unknown method ({yontem}).",
 "zip.molekul-dosyasi-yok": "There is no readable molecule file inside the ZIP. Contents: {liste}",
 "zip.icinden-okundu": "\"{ad}\" was read from inside the ZIP",
 "zip.ilki": " (the first of {n} suitable files). ",
 "gz.acildi": "Decompressed. ",
 "dosya.cok-buyuk": "The file is {mb} MB; the upper limit is {ust} MB.",
 "dosya.uzanti-taninmadi": "The extension was not recognised, so the contents were inspected. ",
 "anahtar.yarim": "the paste may have been cut short",
 "anahtar.fazla": "an extra character may have got in next to it",
 "anahtar.uzunluk": "The key must be {olmali} characters; {gelen} arrived ({ipucu}).",
 "dize.bos": "The string arrived empty: the paste may not have worked. The \"Open Colab\" button on the page copies the string to the clipboard.",
 "dize.nokta-yok": "There is NO DOT in the string. A string looks like this: CODE.KEY — a 12-character job code, a dot, then the long key.",
 "dize.cok-nokta": "The string has {n} dots; there must be exactly one. Either the string was pasted twice or some other text got in next to it.",
 "dize.kod-uzunluk": "The job code must be 12 characters; {gelen} characters arrived. The part BEFORE the dot is the job code; {ipucu}",
 "dize.kod-yarim": "the paste may have been cut short.",
 "dize.kod-fazla": "extra text may have got in next to it.",
 "paket.veri-yok": "{yol} is not in the package: the candidate table and the provenance cannot be shown. (Stage 7 may not have run; the stage logs are in the package's logs/ folder.)",
 "paket.veri-okunamadi": "{yol} could not be read ({hata}); there is no candidate table.",
 "paket.satirlar-yok": "{yol} has no \"satırlar\" list; the table cannot be drawn."
};