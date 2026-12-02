@echo off
rem Millennium Age: delete placeholder portraits made by Claude
cd /d "%~dp0..\gfx\leaders"
set N=0
if exist "USA\Portrait_USA_bill_clinton.dds" ( del "USA\Portrait_USA_bill_clinton.dds" & set /a N+=1 )
if exist "ENG\Portrait_ENG_tony_blair.dds" ( del "ENG\Portrait_ENG_tony_blair.dds" & set /a N+=1 )
if exist "FRA\Portrait_FRA_jacques_chirac.dds" ( del "FRA\Portrait_FRA_jacques_chirac.dds" & set /a N+=1 )
if exist "GER\Portrait_GER_gerhard_schroeder.dds" ( del "GER\Portrait_GER_gerhard_schroeder.dds" & set /a N+=1 )
if exist "ITA\Portrait_ITA_massimo_dalema.dds" ( del "ITA\Portrait_ITA_massimo_dalema.dds" & set /a N+=1 )
if exist "JAP\Portrait_JAP_keizo_obuchi.dds" ( del "JAP\Portrait_JAP_keizo_obuchi.dds" & set /a N+=1 )
if exist "KOR\Portrait_KOR_kim_dae_jung.dds" ( del "KOR\Portrait_KOR_kim_dae_jung.dds" & set /a N+=1 )
if exist "SOV\Portrait_SOV_vladimir_putin.dds" ( del "SOV\Portrait_SOV_vladimir_putin.dds" & set /a N+=1 )
if exist "PRC\Portrait_PRC_jiang_zemin.dds" ( del "PRC\Portrait_PRC_jiang_zemin.dds" & set /a N+=1 )
if exist "RAJ\Portrait_RAJ_atal_bihari_vajpayee.dds" ( del "RAJ\Portrait_RAJ_atal_bihari_vajpayee.dds" & set /a N+=1 )
if exist "TUR\Portrait_TUR_bulent_ecevit.dds" ( del "TUR\Portrait_TUR_bulent_ecevit.dds" & set /a N+=1 )
if exist "PER\Portrait_PER_ali_khamenei.dds" ( del "PER\Portrait_PER_ali_khamenei.dds" & set /a N+=1 )
if exist "PAL\Portrait_PAL_yasser_arafat.dds" ( del "PAL\Portrait_PAL_yasser_arafat.dds" & set /a N+=1 )
if exist "ART\Portrait_ART_arkadi_ghukasyan.dds" ( del "ART\Portrait_ART_arkadi_ghukasyan.dds" & set /a N+=1 )
if exist "LES\Portrait_LES_pakalitha_mosisili.dds" ( del "LES\Portrait_LES_pakalitha_mosisili.dds" & set /a N+=1 )
if exist "ART" rmdir "ART" 2>nul
if exist "ENG" rmdir "ENG" 2>nul
if exist "FRA" rmdir "FRA" 2>nul
if exist "GER" rmdir "GER" 2>nul
if exist "ITA" rmdir "ITA" 2>nul
if exist "JAP" rmdir "JAP" 2>nul
if exist "KOR" rmdir "KOR" 2>nul
if exist "LES" rmdir "LES" 2>nul
if exist "PAL" rmdir "PAL" 2>nul
if exist "PER" rmdir "PER" 2>nul
if exist "PRC" rmdir "PRC" 2>nul
if exist "RAJ" rmdir "RAJ" 2>nul
if exist "SOV" rmdir "SOV" 2>nul
if exist "TUR" rmdir "TUR" 2>nul
if exist "USA" rmdir "USA" 2>nul
echo Deleted %N% files.
pause
