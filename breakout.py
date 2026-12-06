import yfinance as yf
import pandas as pd
import numpy as np
import requests
import logging
import warnings
import os
from datetime import datetime, timezone, timedelta
warnings.filterwarnings("ignore")
logging.getLogger("yfinance").setLevel(logging.CRITICAL)

MODE = os.getenv("MODE", "PAGI")
FILTER = "KETAT"
TF = "1d"
HARGA_MIN = 50
HARGA_MAX = 1000
VALUE_MIN_M = 1
CMF_MIN = 0
CMF_PERIOD = 20
RSI_LO = 50
RSI_HI = 70
RSI_PERIOD = 14
VOL_MIN = 1.0
JARAK_MAX = 2.0
MA_PERIOD = 10

TOKEN = os.getenv("TELE_TOKEN", "")
CHAT_ID = os.getenv("TELE_CHAT_ID", "")
N8N_WEBHOOK = os.getenv("N8N_WEBHOOK", "")

WIB = timezone(timedelta(hours=7))
now = datetime.now(WIB)
print(f"Jalan: {now.strftime('%d %b %Y %H:%M')} WIB | MODE: {MODE} | TF: {TF}")

TF_PERIOD = {"5m": "60d", "15m": "60d", "30m": "60d", "1h": "60d", "1d": "6mo"}
TF_LABEL = {"5m": "5M", "15m": "15M", "30m": "30M", "1h": "1H", "1d": "DAILY"}
PERIOD = TF_PERIOD.get(TF, "60d")
LABEL = TF_LABEL.get(TF, TF)
KET = f"{FILTER} | CMF>{CMF_MIN} RSI {RSI_LO}-{RSI_HI} Vol>{VOL_MIN}x Jarak 0-{JARAK_MAX}%"

def hitung_cmf(df):
    c = df["Close"].astype(float); h = df["High"].astype(float); l = df["Low"].astype(float); v = df["Volume"].astype(float)
    m = ((c - l) - (h - c)) / (h - l).replace(0, float("nan"))
    m = m.fillna(0)
    return (m * v).rolling(CMF_PERIOD).sum() / v.rolling(CMF_PERIOD).sum()

def hitung_rsi(df):
    close = df["Close"].astype(float)
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(RSI_PERIOD).mean()
    loss = -delta.where(delta < 0, 0).rolling(RSI_PERIOD).mean()
    rs = gain / loss.replace(0, float("nan"))
    return 100 - (100 / (1 + rs))

daftar = "AADI AALI ABBA ABDA ABMM ACES ACRO ACST ADCP ADES ADHI ADMF ADMG ADMR ADRO AGAR AGII AGRO AGRS AHAP AIMS AISA AKKU AKPI AKRA AKSI ALDO ALII ALKA ALMI ALTO AMAG AMAN AMAR AMFG AMIN AMMN AMOR AMRT ANDI ANJT ANTM APEX APIC APII APLI APLN ARCI AREA ARGO ARII ARKA ARKO ARMY ARNA ARTA ARTI ARTO ASBI ASDM ASGR ASHA ASII ASJT ASLC ASLI ASMI ASPI ASPR ASRI ASRM ASSA ATAP ATIC ATLA AUTO AVIA AWAN AXIO AYAM AYLS BABP BABY BACA BACH BAIK BAJA BALI BANK BAPA BAPI BATA BATR BAUT BAYU BBCA BBHI BBKP BBLD BBMD BBNI BBRI BBRM BBSI BBSS BBTN BBYB BCAP BCIC BCIP BDKR BDMN BEBS BEEF BEER BEKS BELI BELL BESS BEST BFIN BGTG BHAT BHIT BIKA BIKE BIMA BINA BINO BIPI BIPP BIRD BISI BJBR BJTM BKDP BKSL BKSW BLES BLOG BLTA BLTZ BLUE BMAS BMHS BMRI BMSR BMTR BNBA BNBR BNGA BNII BNLI BOAT BOBA BOGA BOLA BOLT BOSS BPFI BPII BPTR BRAM BREN BRIS BRMS BRNA BRPT BRRC BSBK BSDE BSIM BSML BSSR BSWD BTEK BTEL BTON BTPN BTPS BUAH BUDI BUKA BUKK BULL BUMI BUVA BVIC BWPT BYAN CAKK CAMP CANI CARE CARS CASA CASH CASS CBDK CBMF CBPE CBRE CBUT CCSI CDIA CEKA CENT CFIN CGAS CHEK CHEM CINT CITA CITY CLAY CLEO CLPI CMNP CMNT CMPP CMRY CNKO CNMA COAL COCO COIN CPIN CPRI CPRO CRAB CRSN CSAP CSIS CSMI CSRA CTBN CTRA CTTH CUAN CYBR DAAZ DADA DART DATA DAYA DCII DEAL DEFI DEPO DEWA DEWI DFAM DGIK DGNS DGWG DIGI DILD DIVA DKFT DKHH DLTA DMAS DMMX DMND DNAR DNET DOID DOOH DOSS DPNS DPUM DRMA DSFI DSNG DSSA DUTI DVLA DWGL DYAN EAST ECII EDGE EKAD ELIT ELPI ELSA ELTY EMAS EMDE EMMI EMTK ENAK ENRG ENZO EPAC EPMT ERAA ERAL ERTX ESIP ESSA ESTA ESTI ETWA EXCL FAPA FAST FASW FILM FIRE FISH FITT FMII FOLK FOOD FORE FORU FPNI FUJI FUTR FWCT GAMA GDST GDYR GEMA GEMS GGRM GGRP GHON GIAA GJTL GLOB GLVA GMFI GMTD GOLD GOLF GOOD GOTO GPRA GPSO GRIA GRPH GSMF GTBO GTRA GTSI GULA GUNA GWSA GZCO HADE HAIS HALO HATM HDFA HDIT HEAL HELI HERO HEXA HGII HILL HITS HKMU HMSP HOKI HOME HOMI HOPE HOTL HRME HRTA HRUM HUMI HYGN IATA IBFN IBST ICBP ICON IDPR IFII IFSH IGAR IIKP IKAI IKAN IKBI IKPM IMAS IMJS IMPC INAF INAI INCF INCI INCO INDF INDO INDR INDS INDX INDY INET INKP INOV INPC INPP INPS INRU INTA INTD INTP IOTF IPAC IPCC IPCM IPOL IPPE IPTV IRRA IRSX ISAT ISEA ISSP ITIC ITMA ITMG JARR JAST JATI JAWA JAYA JECC JECX JELI JGLE JIHD JKON JMAS JPFA JRPT JSKY JSMR JSPT JTPE KAEF KAQI KARW KAYU KBAG KBLI KBLM KBLV KBRI KDSI KDTN KEEN KEJU KETR KIAS KICI KIJA KING KINO KIOS KJEN KKES KKGI KLAS KLBF KLIN KMDS KMTR KOBX KOCI KOIN KOKA KONI KOPI KOTA KPIG KRAS KREN KRYA KSIX KUAS LABA LABS LAJU LAND LAPD LCKM LEAD LFLO LIFE LINK LION LIVE LMPI LMSH LPCK LPGI LPIN LPKR LPLI LPPF LPPS LRNA LSIP LTLS LUCK MAGP MAHA MAIN MAPA MAPB MAPI MARI MARK MASB MAXI MAYA MBAP MBMA MBSS MBTO MCAS MCOL MCOR MDIA MDIY MDKA MDKI MDLA MDLN MDRN MEDC MEDS MEGA MERI MERK 【entity-META¦canonical_name=META】 MFMI MGNA MGRO MHKI MICE MIDI MIKA MINA MINE MIRA MITI MKAP MKNT MKPI MKTR MLBI MLIA MLPL MLPT MMIX MMLP MNCN MOLI MORA MPIX MPMX MPOW MPPA MPRO MPXL MRAT MREI MSIN MSJA MSKY MSTI MTDL MTEL MTFN MTLA MTMH MTPS MTSM MTWI MUTU MYOH MYOR MYTX NAIK NASI NCKL NELY NEST NETV NFCX NICE NICK NICL NIKL NIRO NISP NOBU NPGF NRCA NSSS NTBK NUSA NZIA OASA OBAT OBMD OCAP OILS OKAS OMED OMRE OPMS PADA PADI PALM PAMG PANI PANR PANS PART PBID PBRX PBSA PCAR PDES PDPP PEGE PEHA PEVE PGAS PGEO PGLI PGUN PICO PIPA PJAA PJHB PKPK PLIN PMJS PMMP PMUI PNBN PNBS PNGO PNIN PNLF PNSE POLA POLI POLL POLU POLY POOL PORT POSA POWR PPRE PPRI PPRO PRAY PRDA PRDL PRIM PSAB PSAT PSDN PSGO PSKT PSSI PTBA PTDU PTIS PTMP PTMR PTPP PTPS PTPW PTRO PTSN PTSP PUDP PURA PURE PURI PWON PYFA PZZA RAAM RAFI RAJA RALS RANC RANS RATU RBMS RDTX REAL RELI RGAS RICY RIGS RIMO RISE RLCO RMKE RMKO ROCK RODA RONY ROTI RSCH RSGK RUIS SAFE SAGE SAME SAMF SAPX SATU SBMA SCCO SCMA SCNP SCPI SDMU SDPC SDRA SEMA SFAN SGER SGRO SHID SHIP SICO SIDO SILO SIMA SIMP SINI SIPD SKBM SKLT SKRN SLIS SMAR SMBR SMCB SMDM SMDR SMGA SMGR SMIL SMKL SMLE SMMA SMMT SMRA SMRU SMSM SNLK SOCI SOHO SOLA SONA SOSS SOTS SPMA SPTO SQMI SRAJ SRSN SRTG SSIA SSMS SSTM STAA STAR STRK STTP SULI SUNI SUPA SUPR SURE SURI SWAT SWID TALF TAMA TAMU TAPG TARA TAXI TAYS TBIG TBLA TBMS TCID TCPI TEBE TECH TFAS TFCO TGKA TGRA TGUK TIFA TINS TIRA TIRT TKIM TLDN TLKM TMAS TMPO TNCA TOBA TOOL TOPS TOSK TOTL TOTO TOWR TPIA TPMA TRAM TRGU TRIM TRIN TRIO TRIS TRJA TRON TRST TRUE TRUK TRUS TSPC TUGU TYRE UANG UCID UFOE ULTJ UNIC UNIQ UNSP UNTD UNTR UNVR URBN UVCR VAST VERN VICI VICO VINS VISI VIVA VKTR VOKS VRNA VTNY WAPO WBSA WEGE WEHA WICO WIFI WIIM WIKA WINE WINR WINS WIRG WMPP WMUU WOMF WOOD WOWS WSBP WSKT WTON YELO YOII YPAS YULE YUPI ZATA ZBRA ZINC ZONE ZYRX"
tickers = [x + ".JK" for x in sorted(list(set(daftar.split())))]
print(f"Total: {len(tickers)} saham | Breakout TF {TF}")
hasil_pre = []; hasil_break = []
data_all = yf.download(tickers, period=PERIOD, interval=TF, group_by="ticker", progress=False, auto_adjust=False, threads=True)
for kode in tickers:
    try:
        df_raw = data_all[kode].dropna() if len(tickers) > 1 else data_all.dropna()
        if len(df_raw) < 30: continue
        df = df_raw if MODE == "PAGI" else df_raw.iloc[:-1]
        if len(df) < 30: continue
        harga = float(df["Close"].astype(float).iloc[-1])
        if harga < HARGA_MIN or harga > HARGA_MAX: continue
        close_tf = df["Close"].astype(float); vol_tf = df["Volume"].astype(float)
        ma_tf = float(close_tf.rolling(MA_PERIOD).mean().iloc[-1])
        value_ma = float((close_tf * vol_tf).rolling(MA_PERIOD, min_periods=1).mean().iloc[-1])
        if value_ma < VALUE_MIN_M * 1e9: continue
        if ma_tf > 0 and harga < ma_tf: continue
        cmf_now = float(hitung_cmf(df).iloc[-1])
        if cmf_now <= CMF_MIN: continue
        rsi_now = float(hitung_rsi(df).iloc[-1])
        if not (RSI_LO <= rsi_now <= RSI_HI): continue
        vol_now = float(df["Volume"].astype(float).iloc[-1]); vol_ma = float(df["Volume"].astype(float).rolling(MA_PERIOD).mean().iloc[-1])
        if vol_now <= vol_ma * VOL_MIN: continue
        highs = df["High"].astype(float)
        resistance = float(highs.rolling(MA_PERIOD).max().iloc[-2]) if len(highs) >= 2 else float(highs.max())
        if resistance == float(highs.iloc[-1]):
            resistance = float(highs.iloc[:-1].rolling(MA_PERIOD).max().iloc[-1])
        jarak = (resistance - harga) / resistance * 100 if resistance > 0 else 999
        item = {"Stock": kode.replace(".JK", ""), "Price": int(harga), "CMF": round(cmf_now, 2), "RSI": int(rsi_now), "Vol": round(vol_now / vol_ma, 1), "Resis": int(resistance), "Jarak": round(float(jarak), 1), "Value": round(float(value_ma / 1e9), 1)}
        if 0 <= jarak <= JARAK_MAX: hasil_pre.append(item)
        elif harga >= resistance: hasil_break.append(item)
    except: continue
df_pre = pd.DataFrame(hasil_pre).sort_values("Value", ascending=False) if hasil_pre else pd.DataFrame()
df_break = pd.DataFrame(hasil_break).sort_values("Value", ascending=False) if hasil_break else pd.DataFrame()
print(f"PRE: {len(hasil_pre)} | BREAKOUT: {len(hasil_break)}")
print(df_break.to_string(index=False))
print(df_pre.to_string(index=False))
tgl = now.strftime("%d %b %Y")
jam = now.strftime("%H:%M")
label_mode = "PAGI (10.00)" if MODE == "PAGI" else "SIANG (15.00)"
pesan = f"📊 <b>BREAKOUT - TF {LABEL} - {MODE}</b>\n"
pesan += f"📅 {tgl}  |  🕙 {label_mode} WIB | Jam {jam}\n"
pesan += f"🔍 {len(tickers)} Saham  |  FILTER: {FILTER}  |  Harga {HARGA_MIN}-{HARGA_MAX}  |  Val MA10 &gt;{VALUE_MIN_M}M\n"
pesan += f"──────────────────\n\n"
pesan += f"<b>🚀 BREAKOUT : {len(hasil_break)}</b>\n"
pesan += f"──────────────────\n\n"
if hasil_break:
    for idx, h in enumerate(df_break.to_dict("records")[:20], 1):
        pesan += f"<b>{idx}. {h['Stock']}</b>  —  {h['Price']}\n"
        pesan += f"CMF : {h['CMF']:.2f}  |  RSI : {h['RSI']}\n"
        pesan += f"Vol : {h['Vol']:.1f}x  |  Val : {h['Value']:.1f}B\n"
        pesan += f"Resis : {h['Resis']}  |  Jarak : {h['Jarak']:.1f}%\n"
        pesan += f"──────────────────\n\n"
else:
    pesan += "Kosong\n\n──────────────────\n\n"
pesan += f"<b>👀 PRE-BREAKOUT : {len(hasil_pre)}</b>\n"
pesan += f"──────────────────\n\n"
if hasil_pre:
    for idx, h in enumerate(df_pre.to_dict("records")[:20], 1):
        pesan += f"<b>{idx}. {h['Stock']}</b>  —  {h['Price']}\n"
        pesan += f"CMF : {h['CMF']:.2f}  |  RSI : {h['RSI']}\n"
        pesan += f"Vol : {h['Vol']:.1f}x  |  Val : {h['Value']:.1f}B\n"
        pesan += f"Resis : {h['Resis']}  |  Jarak : {h['Jarak']:.1f}%\n"
        pesan += f"──────────────────\n\n"
else:
    pesan += "Kosong\n\n"
pesan += f"TF {LABEL}  |  {KET}"
if TOKEN and CHAT_ID:
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": pesan, "parse_mode": "HTML"})
    print("Kekirim ke Tele!")
if N8N_WEBHOOK and (hasil_pre or hasil_break):
    try:
        requests.post(N8N_WEBHOOK, json={"mode": MODE, "tanggal": tgl, "jam": jam, "pre": hasil_pre, "breakout": hasil_break, "type": "BREAKOUT"}, timeout=10)
        print("Kekirim ke n8n!")
    except Exception as e:
        print(f"Gagal ke n8n: {e}")
