# Kalici bir sunucuda (VPS / kurum sunucusu / Hugging Face Space) arayuzu
# yayina almak icin. Imaj yalnizca ARAYUZU kurar; pipeline'in agir paketlerini
# ve binary'lerini konteyner ilk kez AŞAMA 0 kostugunda kendisi indirir, boylece
# surum kaynagi tek yerde (src/00_setup.py) kalir.
#
#   docker build -t gbm-arayuz -f app/Dockerfile .
#   docker run --rm -p 7860:7860 \
#       -v /veri/GBM_Marine_Screening:/veri \
#       -e GBM_ROOT=/veri gbm-arayuz
#
# GPU (AŞAMA 5 / GNINA) icin:  --gpus all  ve nvidia-container-toolkit
# Bunlar olmadan AŞAMA 0-4 ve 6 calisir, AŞAMA 5 atlanir.

FROM python:3.11-slim

# openbabel: meeko'nun yedegi (ligand PDBQT).  git/build-essential: pip'in
# kaynaktan derlemesi gerekebilen paketleri icin.
RUN apt-get update && apt-get install -y --no-install-recommends \
        git curl ca-certificates build-essential openbabel \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /uygulama
COPY app/requirements.txt /uygulama/app/requirements.txt
RUN pip install --no-cache-dir -r /uygulama/app/requirements.txt

COPY src/ /uygulama/src/
COPY app/ /uygulama/app/

# Veri klasoru disaridan baglanir; baglanmazsa imaj icinde kalir ve
# konteyner silinince kaybolur (uyari: kalici depolama bagla).
ENV GBM_ROOT=/veri \
    PYTHONUNBUFFERED=1 \
    GRADIO_SERVER_NAME=0.0.0.0
EXPOSE 7860

# --acik: kimlik dogrulama konteynerin onundeki ters vekil sunucuya (nginx /
# Cloudflare Access / HF Spaces) birakilir. VARSAYILAN ARTIK ZATEN SIFRESIZ
# (sifre kaynaktan cikarildi, DUZELTILECEKLER A37); bu bayrak yalniz niyeti
# yazili kilar. Dogrudan internete aciyorsan --acik'i KALDIR ve calistirirken
# -e ONKO_KULLANICI=... -e ONKO_SIFRE=... ver (ikisi birden).
CMD ["python", "app/arayuz.py", "--adres", "0.0.0.0", "--port", "7860", "--acik"]
