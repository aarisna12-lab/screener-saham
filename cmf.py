import yfinance as yf
import pandas as pd
import numpy as np
import requests
import logging
import warnings
import time
import os
from datetime import datetime, timezone, timedelta
warnings.filterwarnings("ignore")
from concurrent.futures import ThreadPoolExecutor
logging.getLogger("yfinance").setLevel(logging.CRITICAL)

MODE = os.getenv("MODE", "PAGI")
HARGA_MIN = 50   # <-- Harga minimal, sebelahan sama MAX
HARGA_MAX = 1000 # <-- Harga maksimal, sebelahan sama MIN
VALUE_MIN_M = 1
CONFIRM_CANDLES = 3
CMF_PERIOD = 20
VALUE_MA_PERIOD = 10
MIN_DATA_DAILY = 21
MIN_DATA_15M = 25
MAX_TAMPIL_TELE = 20

TOKEN = os.getenv("TELE_TOKEN", "")
CHAT_ID = os.getenv("TELE_CHAT_ID", "")
N8N_WEBHOOK = os.getenv("N8N_WEBHOOK", "")

WIB = timezone(timedelta(hours=7))
now = datetime.now(WIB)
print(f"Sekarang: {now.strftime('%d %b %Y %H:%M')} WIB | MODE: {MODE}")

def hitung_cmf(df):
    c = df["Close"]; h = df["High"]; l = df["Low"]; v = df["Volume"]
    m = ((c - l) - (h - c)) / (h - l)
    m = m.fillna(0)
    return (m * v).rolling(CMF_PERIOD).sum() / v.rolling(CMF_PERIOD).sum()

daftar = "AADI AALI ABBA ABDA ABMM ACES ACRO ACST ADCP ADES ADHI ADMF ADMG ADMR ADRO AGAR AGII AGRO AGRS AHAP AIMS AISA AKKU AKPI AKRA AKSI ALDO ALII ALKA ALMI ALTO AMAG AMAN AMAR AMFG AMIN AMMN AMOR AMRT ANDI ANJT ANTM APEX APIC APII APLI APLN ARCI AREA ARGO ARII ARKA ARKO ARMY ARNA ARTA ARTI ARTO ASBI ASDM ASGR ASHA ASII ASJT ASLC ASLI ASMI ASPI ASPR ASRI ASRM ASSA ATAP ATIC ATLA AUTO AVIA AWAN AXIO AYAM AYLS BABP BABY BACA BACH BAIK BAJA BALI BANK BAPA BAPI BATA BATR BAUT BAYU BBCA BBHI BBKP BBLD BBMD BBNI BBRI BBRM BBSI BBSS BBTN BBYB BCAP BCIC BCIP BDKR BDMN BEBS BEEF BEER BEKS BELI BELL BESS BEST BFIN BGTG BHAT BHIT BIKA BIKE BIMA BINA BINO BIPI BIPP BIRD BISI BJBR BJTM BKDP BKSL BKSW BLES BLOG BLTA BLTZ BLUE BMAS BMHS BMRI BMSR BMTR BNBA BNBR BNGA BNII BNLI BOAT BOBA BOGA BOLA BOLT BOSS BPFI BPII BPTR BRAM BREN BRIS BRMS BRNA BRPT BRRC BSBK BSDE BSIM BSML BSSR BSWD BTEK BTEL BTON BTPN BTPS BUAH BUDI BUKA BUKK BULL BUMI BUVA BVIC BWPT BYAN CAKK CAMP CANI CARE CARS CASA CASH CASS CBDK CBMF CBPE CBRE CBUT CCSI CDIA CEKA CENT CFIN CGAS CHEK CHEM CINT CITA CITY CLAY CLEO CLPI CMNP CMNT CMPP CMRY CNKO CNMA COAL COCO COIN CPIN CPRI CPRO CRAB CRSN CSAP CSIS CSMI CSRA CTBN CTRA CTTH CUAN CYBR DAAZ DADA DART DATA DAYA DCII DEAL DEFI DEPO DEWA DEWI DFAM DGIK DGNS DGWG DIGI DILD DIVA DKFT DKHH DLTA DMAS DMMX DMND DNAR DNET DOID DOOH DOSS DPNS DPUM DRMA DSFI DSNG DSSA DUTI DVLA DWGL DYAN EAST ECII EDGE EKAD ELIT ELPI ELSA ELTY EMAS EMDE EMMI EMTK ENAK ENRG ENZO EPAC EPMT ERAA ERAL ERTX ESIP ESSA ESTA ESTI ETWA EXCL FAPA FAST FASW FILM FIRE FISH FITT FMII FOLK FOOD FORE FORU FPNI FUJI FUTR FWCT GAMA GDST GDYR GEMA GEMS GGRM GGRP GHON GIAA GJTL GLOB GLVA GMFI GMTD GOLD GOLF GOOD GOTO GPRA GPSO GRIA GRPH GSMF GTBO GTRA GTSI GULA GUNA GWSA GZCO HADE HAIS HALO HATM HDFA HDIT HEAL HELI HERO HEXA HGII HILL HITS HKMU HMSP HOKI HOME HOMI HOPE HOTL HRME HRTA HRUM HUMI HYGN IATA IBFN IBST ICBP ICON IDPR IFII IFSH IGAR IIKP IKAI IKAN IKBI IKPM IMAS IMJS IMPC INAF INAI INCF INCI INCO INDF INDO INDR INDS INDX INDY INET INKP INOV INPC INPP INPS INRU INTA INTD INTP IOTF IPAC IPCC IPCM IPOL IPPE IPTV IRRA IRSX ISAT ISEA ISSP ITIC ITMA ITMG JARR JAST JATI JAWA JAYA JECC JECX JELI JGLE JIHD JKON JMAS JPFA JRPT JSKY JSMR JSPT JTPE KAEF KAQI KARW KAYU KBAG KBLI KBLM KBLV KBRI KDSI KDTN KEEN KEJU KETR KIAS KICI KIJA KING KINO KIOS KJEN KKES KKGI KLAS KLBF KLIN KMDS KMTR KOBX KOCI KOIN KOKA KONI KOPI KOTA KPIG KRAS KREN KRYA KSIX KUAS LABA LABS LAJU LAND LAPD LCKM LEAD LFLO LIFE LINK LION LIVE LMPI LMSH LPCK LPGI LPIN LPKR LPLI LPPF LPPS LRNA LSIP LTLS LUCK MAGP MAHA MAIN MAPA MAPB MAPI MARI MARK MASB MAXI MAYA MBAP MBMA MBSS MBTO MCAS MCOL MCOR MDIA MDIY MDKA MDKI MDLA MDLN MDRN MEDC MEDS MEGA MERI MERK META MFMI MGNA MGRO MHKI MICE MIDI MIKA MINA MINE MIRA MITI MKAP MKNT MKPI MKTR MLBI MLIA MLPL MLPT MMIX MMLP MNCN MOLI MORA MPIX MPMX MPOW MPPA MPRO MPXL MRAT MREI MSIN MSJA MSKY MSTI MTDL MTEL MTFN MTLA MTMH MTPS MTSM MTWI MUTU MYOH MYOR MYTX NAIK NASI NCKL NELY NEST NETV NFCX NICE NICK NICL NIKL NIRO NISP NOBU NPGF NRCA NSSS NTBK NUSA NZIA OASA OBAT OBMD OCAP OILS OKAS OMED OMRE OPMS PADA PADI PALM PAMG PANI PANR PANS PART PBID PBRX PBSA PCAR PDES PDPP PEGE PEHA PEVE PGAS PGEO PGLI PGUN PICO PIPA PJAA PJHB PKPK PLIN PMJS PMMP PMUI PNBN PNBS PNGO PNIN PNLF PNSE POLA POLI POLL POLU POLY POOL PORT POSA POWR PPRE PPRI PPRO PRAY PRDA PRDL PRIM PSAB PSAT PSDN PSGO PSKT PSSI PTBA PTDU PTIS PTMP PTMR PTPP PTPS PTPW PTRO PTSN PTSP PUDP PURA PURE PURI PWON PYFA PZZA RAAM RAFI RAJA RALS RANC RANS RATU RBMS RDTX REAL RELI RGAS RICY RIGS RIMO RISE RLCO RMKE RMKO ROCK RODA RONY ROTI RSCH RSGK RUIS SAFE SAGE SAME SAMF SAPX SATU SBMA SCCO SCMA SCNP SCPI SDMU SDPC SDRA SEMA SFAN SGER SGRO SHID SHIP SICO SIDO SILO SIMA SIMP SINI SIPD SKBM SKLT SKRN SLIS SMAR SMBR SMCB SMDM SMDR SMGA SMGR SMIL SMKL SMLE SMMA SMMT SMRA SMRU SMSM SNLK SOCI SOHO SOLA SONA SOSS SOTS SPMA SPTO SQMI SRAJ SRSN SRTG SSIA SSMS SSTM STAA STAR STRK STTP SULI SUNI SUPA SUPR SURE SURI SWAT SWID TALF TAMA TAMU TAPG TARA TAXI TAYS TBIG TBLA TBMS TCID TCPI TEBE TECH TFAS TFCO TGKA TGRA TGUK TIFA TINS TIRA TIRT TKIM TLDN TLKM TMAS TMPO TNCA TOBA TOOL TOPS TOSK TOTL TOTO TOWR TPIA TPMA TRAM TRGU TRIM TRIN TRIO TRIS TRJA TRON TRST TRUE TRUK TRUS TSPC TUGU TYRE UANG UCID UFOE ULTJ UNIC UNIQ UNSP UNTD UNTR UNVR URBN UVCR VAST VERN VICI VICO VINS VISI VIVA VKTR VOKS VRNA VTNY WAPO WBSA WEGE WEHA WICO WIFI WIIM WIKA WINE WINR WINS WIRG WMPP WMUU WOMF WOOD WOWS WSBP WSKT WTON YELO YOII YPAS YULE YUPI ZATA ZBRA ZINC ZONE ZYRX"
tickers = [x + ".JK" for x in sorted(list(set(daftar.split())))]
print(f"Total: {len(tickers)} saham | CMF Baru Crossing 15m")
print("Download Daily buat Harga + Value...")
daily_all = yf.download(tickers, period="3mo", interval="1d", group_by="ticker", progress=False, auto_adjust=False, threads=True)
hasil = []
for i in range(0, len(tickers), 100):
    chunk = tickers[i:i+100]
    print(f"Download 15m {i+1} - {i+len(chunk)} buat cek crossing...")
    data15 = yf.download(chunk, period="5d", interval="15m", group_by="ticker", progress=False, auto_adjust=False, threads=True)
    for kode in chunk:
        try:
            d_daily = daily_all[kode].dropna() if len(chunk) > 1 else daily_all.dropna()
            if len(d_daily) < MIN_DATA_DAILY: continue
            harga_daily = float(d_daily["Close"].astype(float).iloc[-1])
            if harga_daily < HARGA_MIN or harga_daily > HARGA_MAX: continue
            val = d_daily["Close"].astype(float) * d_daily["Volume"].astype(float)
            value_ma10 = float(val.rolling(VALUE_MA_PERIOD, min_periods=1).mean().iloc[-1])
            if value_ma10 < VALUE_MIN_M * 1e9: continue
            df15_raw = data15[kode].dropna() if len(chunk) > 1 else data15.dropna()
            if len(df15_raw) < MIN_DATA_15M: continue
            df15 = df15_raw if MODE == "PAGI" else df15_raw.iloc[:-1]
            cmf15 = hitung_cmf(df15)
            cmf_terakhir = cmf15.iloc[-CONFIRM_CANDLES:]
            cmf_sebelum = float(cmf15.iloc[-CONFIRM_CANDLES-1])
            cmf_sekarang = float(cmf15.iloc[-1])
            if not (cmf_terakhir > 0).all(): continue
            if not (cmf_sebelum < 0): continue
            harga_15m = float(df15["Close"].astype(float).iloc[-1])
            hasil.append({"Stock": kode.replace(".JK",""), "Price_Daily": int(harga_daily), "Price_15m": int(harga_15m), "CMF_Sebelum": round(cmf_sebelum, 3), "CMF_Sekarang": round(cmf_sekarang, 3), "Value": round(float(value_ma10/1e9), 1)})
        except: continue
df_hasil = pd.DataFrame(hasil).sort_values("Value", ascending=False) if hasil else pd.DataFrame()
print(f"\nHASIL CMF BARU CROSSING 15m + TAHAN {CONFIRM_CANDLES} CANDLE: {len(hasil)} saham")
print(df_hasil.to_string(index=False))
tgl = now.strftime("%d %b %Y")
jam = now.strftime("%H:%M")
pesan = f"📊 <b>CMF BARU CROSSING 15m</b>\n"
pesan += f"📅 {tgl}  |  🕙 Jam {jam} WIB\n"
pesan += f"🔍 {len(tickers)} Saham  |  ✅ Lolos: {len(hasil)}\n"
pesan += f"──────────────────\n\n"
if hasil:
    for idx, h in enumerate(df_hasil.to_dict("records")[:MAX_TAMPIL_TELE], 1):
        pesan += f"<b>{idx}. {h['Stock']}</b>  —  {h['Price_Daily']} / {h['Price_15m']}\n"
        pesan += f"CMF Blm : {h['CMF_Sebelum']:.3f}  |  CMF Skr : {h['CMF_Sekarang']:.3f}\n"
        pesan += f"Val10 : {h['Value']:.1f}B  |  Tahan : {CONFIRM_CANDLES} Candle\n"
        pesan += f"──────────────────\n\n"
    pesan += "Hitung Daily  |  Crossing 15m\n"
    pesan += f"CMF Tahan &gt; 0 Selama {CONFIRM_CANDLES} Candle"
else:
    pesan += "Kosong - Gak ada yang crossing + bertahan"
if TOKEN and CHAT_ID:
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": pesan, "parse_mode": "HTML"})
    print("Kekirim!")
else:
    print("TOKEN / CHAT_ID masih kosong, isi dulu di Colab lo")
if N8N_WEBHOOK and hasil:
    try:
        requests.post(N8N_WEBHOOK, json={"mode": MODE, "tanggal": tgl, "jam": jam, "hasil": hasil, "type": "CMF"}, timeout=10)
        print("Kekirim ke n8n!")
    except Exception as e:
        print(f"Gagal ke n8n: {e}")
