"""Names written from memory on 2 January 2027 before any price of them was fetched here."""
STYLE={ # fund: (style, index fund it is compared with)
'EFV':('value','EFA'),'IVLU':('value','EFA'),'FNDF':('value','EFA'),'PXF':('value','EFA'),'DFIVX':('value','EFA'),'DFIV':('value','EFA'),'DTH':('value','EFA'),'DOO':('value','EFA'),'IDV':('value','EFA'),'PID':('value','EFA'),'FNDC':('value','SCZ'),'DISVX':('value','SCZ'),'AVDV':('value','SCZ'),'DLS':('value','SCZ'),'PDN':('value','SCZ'),
'DEM':('value','EEM'),'FNDE':('value','EEM'),'PXH':('value','EEM'),'DFEVX':('value','EEM'),'DGS':('value','EEM'),'EDIV':('value','EEM'),'AVES':('value','EEM'),'DVYE':('value','EEM'),'DFE':('value','VGK'),'DFJ':('value','EWJ'),'DXJ':('value','EWJ'),
'EFAV':('low_risk','EFA'),'IDLV':('low_risk','EFA'),'ACWV':('low_risk','ACWI'),'EEMV':('low_risk','EEM'),'EELV':('low_risk','EEM'),'IDHQ':('quality','EFA'),'IQLT':('quality','EFA'),'QEFA':('quality','EFA'),'IHDG':('quality','EFA'),
'IMTM':('momentum','EFA'),'IDMO':('momentum','EFA'),'PIZ':('momentum','EFA'),'PIE':('momentum','EEM'),'EEMO':('momentum','EEM'),
'IEFV.L':('value','IMEU.L'),'IEFQ.L':('quality','IMEU.L'),'IEFM.L':('momentum','IMEU.L'),'MVEU.L':('low_risk','IMEU.L'),'EMMV.L':('low_risk','IEEM.L'),'MVOL.L':('low_risk','SWDA.L'),'IWVL.L':('value','SWDA.L'),'IWQU.L':('quality','SWDA.L'),'IWMO.L':('momentum','SWDA.L'),
'XDEV.L':('value','SWDA.L'),'XDEQ.L':('quality','SWDA.L'),'XDEM.L':('momentum','SWDA.L'),'XDEB.L':('low_risk','SWDA.L')}
BONDS={ # government bond funds: (currency area, length)
'VUSTX':('us_old','long'),'VFITX':('us_old','mid'),'PRULX':('us_old','long'),'VFISX':('us_old','short'),'FGOVX':('us_old','mid'),'WHOSX':('us_old','long'),
'EXX6.DE':('de','mid'),'EXX5.DE':('de','short'),'EXHF.DE':('de','long'),'EXHE.DE':('de','mid'),'EXHC.DE':('de','mid'),'EXHD.DE':('de','mid'),'IBGL.AS':('eu','long'),'IBGM.AS':('eu','mid'),'IBGX.AS':('eu','short'),'IBCL.DE':('eu','long'),'DBXG.DE':('eu','long'),'DBXD.DE':('eu','mid'),'MTD.PA':('eu','mid'),'MTE.PA':('eu','long'),'MTH.PA':('eu','long'),
'IGLT.L':('uk','mid'),'VGOV.L':('uk','mid'),'GLTL.L':('uk','long'),'GILS.L':('uk','mid'),'XGB.TO':('ca','mid'),'XLB.TO':('ca','long'),'ZFL.TO':('ca','long'),'CLF.TO':('ca','short'),'XBB.TO':('ca','mid'),'ZGB.TO':('ca','mid'),
'VGB.AX':('au','mid'),'IGB.AX':('au','mid'),'BOND.AX':('au','mid'),'GGOV.AX':('au','long'),'2510.T':('jp','mid'),'2561.T':('jp','mid'),'1482.T':('jp','hedged'),'IITB.MI':('it','mid'),'BTP10.MI':('it','mid'),'XBTR.DE':('it','mid')}
TAX={'^GSPC':1}
SERVE={}
