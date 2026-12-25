"""Unused markets from Yahoo, up to 30 June 2025. Prints only names, first and last days, counts."""
import json, time, urllib.request, urllib.parse, os, sys
D = "/tmp/e8/raw/refine_decide/y"
S = """^MERV ^IPSA ^OMX ^OMXC25 ^OMXH25 ^OSEAX ^ATX ^TA125.TA ^CASE30 ^JN0U.JO 000001.SS 399001.SZ 000300.SS ^NSEI PSEI.PS ^SET.BK GD.AT FTSEMIB.MI PSI20.LS ^RUT ^DJT ^DJU ^SOX ^MID ^BKX ^XAU ^HUI ^NBI ^DRG ^XOI ^OSX ^FTMC ^MDAXI ^TECDAX ^SDAXI ^AORD ^KQ11 ^SPCDNX WIG20.WA XU100.IS IMOEX.ME ^BVLG ^ISEQ ^VNINDEX.VN
HYG JNK MUB BWX BNDX EMB AGG BND SHY IEI IGIB MBB PCY WIP FLOT BKLN CWB PFF VCIT VCSH VWOB IGOV
THB=X PHP=X IDR=X MYR=X PLN=X HUF=X CZK=X ILS=X CNY=X TWD=X CLP=X COP=X PEN=X HKD=X RON=X DKK=X AUDNZD=X CADJPY=X NZDJPY=X CHFJPY=X EURCAD=X EURAUD=X GBPCHF=X AUDCAD=X EURNZD=X GBPAUD=X GBPCAD=X EURPLN=X EURHUF=X EURCZK=X EURTRY=X ISK=X MAD=X PKR=X LKR=X KES=X
GREK ARGT VNM NORW EDEN EFNL KSA QAT UAE GXG EPOL EWZS EWX SCZ DGS CQQQ KWEB FM AFK PAK MCHI ASHR HEWJ DXJ EWGS EWUS INDY SMIN ENZL GAF IEO IEZ IHE IYE IYF IYG IYH IYK IYM IYR IYW IGE IGM IAI IAK IAT ITOT RSP PSCE PSCT PHO CGW FIW PIN PIO FAN GRID QCLN KOL JO NIB COW CANE WEAT SOYB BNO UGA DBC GSG DJP DBE DBO DBP DBS SGOL PALL SIL URA REMX RING NLR CUT MOO2 PEJ PBS PBJ PSI PSP PKW PDP XSD XHS XHE XTL XSW KCE KBWB FDN FXU FXO FXN FXH FXG FXD FXL FXR FXZ SKYY HACK ROBO SOCL CARZ JETS IPAY FXC FXF FXS CYB CEW UUP UDN RIO BHP TTE BP SHEL AZN GSK NVS SAP ASML TM HMC SONY NTT MUFG SMFG BBVA SAN DB UBS ING VALE PBR ITUB BBD ABEV AMX TSM UMC INFY HDB IBN WIT RDY PKX KB SHG CHT E EQNR NVO ERIC NOK PHG UL DEO BTI RELX VOD RY TD BNS BMO CM ENB SU CNQ TRP CP CNI"""
BIN = S.split() + [c + "-USD" for c in "CRO LEO OKB KAS HT KCS XDC FLR TEL MAID NMC PPC FTC VTC MONA RDD GRC NXT BLK POT CLAM FLO ELA MWC GRIN XCP BTT1 ABBC BTM MED VRA GNO DAG RLC1 EWT DERO XST XPM BURST BCA NLG UBQ SMART PART1 ZANO BEAM1 HNS RVN1".split()]
if __name__ == "__main__":
    ok = 0
    for s in BIN:
        f = f"{D}/{s.replace('^','I_').replace('=','-')}.json"
        if os.path.exists(f): continue
        try: z = urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=315532800&period2=1751241600&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
        except urllib.error.HTTPError as e:
            print(s, e.code, end="; ")
            if e.code == 429: print("STOP"); break
            continue
        except Exception as e: print(s, type(e).__name__, end="; "); continue
        open(f, "wb").write(z); ok += 1; time.sleep(.15)
    print("\nsaved", ok, "of", len(BIN))
