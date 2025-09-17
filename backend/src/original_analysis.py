import pandas as pd

import os

import datetime

import numpy as np

from data_utils import *

from analytical_utils import *


from openpyxl import load_workbook

from sklearn.metrics import r2_score

from sklearn.linear_model import Lasso

import statsmodels.api as sm

from statsmodels.regression.linear_model import GLSAR

Base_currency = 'CAD'

overwrite_option = True


# Preqin_ret_df = Preqin_ret_df.dropna()

start_date = pd.to_datetime('2007-12-31')  # Preqin_ret_df.index[0]

end_date = pd.to_datetime('2025-03-31')   # Preqin_ret_df.index[-1]



Preqin_data = 'input/Preqin Indices All.xlsx'

Cliffwater_data = 'input/cliffwater_CDLI.xlsx'

BBG_data = 'input/BBG Public Credit.xlsx'

Macro_factor_data = 'input/Macro Factor.xlsx'

CMA_folder = 'input'

if Base_currency == 'USD':

    factor_loading_data = 'input/factor_definition.xlsx'

else:
    
    factor_loading_data = 'input/factor_definition - CAD.xlsx'
    
output_file_path = 'output/Private_regression_loadings.xlsx'

factor_premium_file_path = 'output/estimated_factor_premium.xlsx'

# Mapping from indiviual assets to Asset Class

Asset_mapping_dict = {"SP500":"US Equity - Large Cap", \
                       "Russell2000":"US Equity - Small/Mid Cap", \
                        "EAFE Equity":"Non-US Equity - Developed", \
                        "Emerging Market Equity":"Non-US Equity - Emerging",  \
                        "US Credit - Core": "US Corporate Bonds - Core",  \
                        "US Credit - Long Duration": "US Corporate Bonds - Long Duration", \
                       "US Credit - High Yield": "US Corporate Bonds - High Yield",  \
                        "non-US Debt - Developed": "Non-US Debt - Developed", \
                        "non-US Debt - EM": "Non-US Debt - Emerging", \
                        "US Cash": "US Treasuries (Cash Equivalents)", \
                        "US TIPS": "TIPS (Inflation-Protected)", 
                        "Commodities":"Commodities", 
                        "SP 15+ US TIPS": "TIPS (Inflation-Protected)", \
                        "iBoxx USD Treasuries": "US Corporate Bonds - Long Duration", \
                        "Bloomberg US TIPS": "TIPS (Inflation-Protected)", \
                        "Real Estate": "Real Estate", 
                        "Private Equity": "Private Equity", 
                        "Private Debt": "Private Debt",
                        "Infrastructure": "Infrastructure",
                        "Hedge Funds": "Hedge Funds", 
                        "US Treasuries 10Y": "US Treasuries - Long Duration",
                        "Long Federal Bonds": "Long-term Liability"}



# Reading data

# 1.1 Horizon CMA data 

CMA_ret = {}

CMA_corr = {}

for year in range(2012,2025):
    
    print('Year of ', year)
    
    file_name = "/CMA_"+ str(year) + ".xlsx"
    
    full_file_path = CMA_folder + file_name
    
    excel_data = pd.ExcelFile(full_file_path)
    
    sheet_names = excel_data.sheet_names
    
    for i, sheet_name in enumerate(sheet_names):
        print(f"Reading sheet {i + 1}: {sheet_name}")
        data = excel_data.parse(sheet_name=sheet_name)  # Read the sheet
        # print(data.head())  # Display the first few rows
        if i==0:
            CMA_ret[year]=data
        elif (i==1) & ("correlation" in sheet_name.lower()):
            CMA_corr[year]=data
            CMA_corr[year].rename(columns = {CMA_corr[year].columns[0]:"Asset Class"}, inplace=True)
        else:
            print("Error: no correlation sheets are found")
            print('sheet name is',sheet_name)


liability_file = 'input/FTSE Long Fed Index.csv'

liability_df = pd.read_csv(liability_file, skiprows = 1)

liability_df.rename(columns = {'Unnamed: 0': 'Date'}, inplace = True)

liability_df['Date'] = pd.to_datetime(liability_df['Date'])

liability_df.set_index('Date', inplace=True)

liability_df_ret = liability_df.pct_change()

liability_quarterly = liability_df_ret.resample('Q').apply(compound)

df_liability = liability_quarterly.truncate(before = start_date, after = end_date)

df_liability.rename(columns = {'TOT_RETURN_INDEX_GROSS_DVDS': 'Long Federal Bonds'}, inplace=True)


# 1.2 Macro Asset 


# 1.2 Macro Asset 


col_unhedged = ['SP500', 'Russell2000', 'EAFE Equity', \
                'Emerging Market Equity',  \
                'Commodities','ACWI']
                                                           

if Base_currency == 'USD':

    df_Macro = read_factor_data(Macro_factor_data, 'Macro', "A:Q", ['SP500', 'Russell2000', 'EAFE Equity', \
                                                                'Emerging Market Equity', 'US Credit - Core', \
                                                                'US Credit - Long Duration', 'US Credit - High Yield', \
                                                                'non-US Debt - Developed', 'non-US Debt - EM', \
                                                                'US Cash', 'US TIPS', 'Commodities','ACWI',
                                                                'US Treasuries 10Y','USDCAD','CAD Cash'], start_date, end_date) 
        # construct excess credit return adjusted by duration

 
    df_Macro_excess = df_Macro.subtract(df_Macro['US Cash'],axis=0)

    df_Macro_excess['USDCAD'] = df_Macro['USDCAD']

    df_Macro_excess = df_Macro_excess.drop(columns=['US Cash','ACWI'])  # exclude 

    df_Macro_excess['US Cash']= df_Macro['US Cash']  


    
elif Base_currency == 'CAD':
    
    df_Macro = read_factor_data_CAD(Macro_factor_data, 'Macro', "A:Q", ['SP500', 'Russell2000', 'EAFE Equity', \
                                                                'Emerging Market Equity', 'US Credit - Core', \
                                                                'US Credit - Long Duration', 'US Credit - High Yield', \
                                                                'non-US Debt - Developed', 'non-US Debt - EM', \
                                                                'US Cash', 'US TIPS', 'Commodities','ACWI',
                                                                'US Treasuries 10Y','USDCAD','CAD Cash'], col_unhedged, \
                                                                start_date, end_date) 
    
        # construct excess credit return adjusted by duration

    df_Macro = pd.merge(df_Macro, df_liability, how='left',left_index=True, right_index=True)

        
    df_Macro_excess = df_Macro.copy() * 0


    # for unhedged asset, convert the return to CAD and then subtract CAD return
    
    df_Macro_excess[col_unhedged] = df_Macro[col_unhedged].subtract(df_Macro['CAD Cash'],axis=0)

    
    # for hedged asset, use US Cash as the benchmark return
    
    col_hedged = list(set(df_Macro.columns.tolist()) - set(col_unhedged) - set(['Long Federal Bonds']))
    
    df_Macro_excess[col_hedged] = df_Macro[col_hedged].subtract(df_Macro['US Cash'],axis=0)

    df_Macro_excess['Long Federal Bonds'] = df_Macro['Long Federal Bonds'].subtract(df_Macro['CAD Cash'],axis=0)                  
    
    df_Macro_excess = df_Macro_excess.drop(columns=['US Cash','ACWI', 'CAD Cash', 'USDCAD'])  # exclude 

    df_Macro_excess[['US Cash', 'CAD Cash', 'USDCAD']]= df_Macro[['US Cash', 'CAD Cash', 'USDCAD']]  


df_Credit = read_BBG(BBG_data, 'Credit duration adjusted', "A:C", ['IG Dur. Adj.','HY Dur. Adj.'])

df_Credit = df_Credit * 0.01

df_Macro_excess = df_Macro_excess.merge(df_Credit, left_index = True, right_index = True, how='left')

# 1.3 Read the Private Asset Class's Public Proxy

if Base_currency == 'USD':
    
    df_PPP = read_factor_data(Macro_factor_data, 'Private Public Proxy', "A:M", ['MSCI World REITs', 'US REITs - Office', \
                                                                                 'US REITs - Industrials', \
                                                                    'US REITs - Residentials', 'US REITs - Retails', \
                                                                    'FTSE Infrastructure', 'SP Infrastructure', \
                                                                    'Dow Jones Brookfield Infrastructure', 'NASDAQ QMX Infra', \
                                                                    'US REITs','Hedge Funds','USDCAD']) 

    df_PPP=df_PPP.merge(df_Macro['US Cash'], left_index=True, right_index=True, how = 'left')

    df_PPP_excess = df_PPP.subtract(df_PPP['US Cash'],axis=0)

    df_PPP_excess = df_PPP_excess.drop(columns=['US Cash','USDCAD'])
    
    
else:
    
    PPP_col_unhedged = ['MSCI World REITs', 'US REITs - Office', \
                        'US REITs - Industrials', \
                        'US REITs - Residentials', 'US REITs - Retails', \
                        'FTSE Infrastructure', 'SP Infrastructure', \
                        'Dow Jones Brookfield Infrastructure', 'NASDAQ QMX Infra', \
                        'US REITs']
    
    df_PPP = read_factor_data_CAD(Macro_factor_data, 'Private Public Proxy', "A:M", ['MSCI World REITs', 'US REITs - Office', \
                                                                                 'US REITs - Industrials', \
                                                                    'US REITs - Residentials', 'US REITs - Retails', \
                                                                    'FTSE Infrastructure', 'SP Infrastructure', \
                                                                    'Dow Jones Brookfield Infrastructure', 'NASDAQ QMX Infra', \
                                                                    'US REITs','Hedge Funds','USDCAD'], \
                                                                    PPP_col_unhedged, start_date, end_date) 

    df_PPP=df_PPP.merge(df_Macro[['US Cash', 'CAD Cash']], left_index=True, right_index=True, how = 'left')

                                 
    df_PPP_excess = df_PPP.copy() * 0


    # for unhedged asset, convert the return to CAD and then subtract CAD return
    
    df_PPP_excess[PPP_col_unhedged] = df_PPP[PPP_col_unhedged].subtract(df_PPP['CAD Cash'],axis=0)

    
    # for hedged asset, use US Cash as the benchmark return
    
    PPP_col_hedged = list(set(df_PPP.columns.tolist()) - set(PPP_col_unhedged))
    
    df_PPP_excess[PPP_col_hedged] = df_PPP[PPP_col_hedged].subtract(df_PPP['US Cash'],axis=0)
    
    df_PPP_excess = df_PPP_excess.drop(columns=['US Cash', 'CAD Cash', 'USDCAD'])  # exclude 
    
# 1.4 Process Preqin data, which are used as proxy for private market performance

Alternative_df=pd.read_excel(Preqin_data,sheet_name='Preqin Indices All',skiprows=0)

Alternative_df.rename(columns={'Date':'Dates'}, inplace=True)

Alternative_df.set_index('Dates',inplace=True)

Alternative_df.index = pd.to_datetime(Alternative_df.index)
    
Alternative_df.index = Alternative_df.index + pd.offsets.MonthEnd(0)
    

Alternative_ret_df=Alternative_df.sort_index()


# Alternative_ret_df = Alternative_df.pct_change()



Alternative_ret_df = Alternative_ret_df.loc[start_date:end_date,:]


Alternative_ret_df = Alternative_ret_df.merge(df_Macro['US Cash'], left_index=True, right_index=True, how = 'left')

df_Alternative_excess = Alternative_ret_df.subtract(Alternative_ret_df['US Cash'],axis=0)

df_Alternative_excess = df_Alternative_excess.drop(columns=['US Cash'])

df_Alternative_excess['Hedge Funds']= df_PPP_excess['Hedge Funds']

df_PPP_excess.drop(columns=['Hedge Funds'], inplace=True)

# Real Estate Performance

# df_realestate_index = pd.read_excel(Macro_factor_data, sheet_name='Real Estate', skiprows=0, usecols='A:E')

df_real_estate = df_Alternative_excess.copy().loc[:,df_Alternative_excess.columns.str.contains("Real Estate")]

df_real_estate = df_real_estate[['Real Estate - North America']]

# df_pe_index = pd.read_excel(Macro_factor_data, sheet_name='Private Equity', skiprows=0, usecols='A:L')

df_pe = df_Alternative_excess.copy().loc[:, df_Alternative_excess.columns.str.contains(r'(Buyout)')]

df_pe = df_pe[['Buyout - North America']]

# df_pd_index = pd.read_excel(Macro_factor_data, sheet_name='Private Debt', skiprows=0, usecols='A:E')

df_pd = df_Alternative_excess.copy().loc[:, df_Alternative_excess.columns.str.contains("Private Debt")]

df_pd = df_pd[['Private Debt - North America']]

df_infra = df_Alternative_excess.copy().loc[:, df_Alternative_excess.columns.str.contains("Infrastructure")]

df_infra = df_infra[['Infrastructure - North America']]

df_HF = df_Alternative_excess.copy().loc[:, "Hedge Funds"].to_frame()

rho_HF=df_HF.iloc[:,0].autocorr(lag=1)
    
# Geltner method to unsmooth
df_HF_unsmooth = (df_HF - rho_HF * df_HF.shift(1))/(1-rho_HF)
    
df_HF_unsmooth.iloc[0,0] = df_HF.iloc[0,0]    
    
rho_infra=df_infra.iloc[:,0].autocorr(lag=1)
    
# Geltner method to unsmooth
df_infra_unsmooth = (df_infra - rho_infra * df_infra.shift(1))/(1-rho_infra)
       
df_infra_unsmooth.iloc[0,0] = df_infra.iloc[0,0]      

rho_pe=df_pe.iloc[:,0].autocorr(lag=1)
    
# Geltner method to unsmooth
df_pe_unsmooth = (df_pe - rho_pe * df_pe.shift(1))/(1-rho_pe)
            

df_pe_unsmooth.iloc[0,0] = df_pe.iloc[0,0]      


rho_pd=df_pd.iloc[:,0].autocorr(lag=1)
    
# Geltner method to unsmooth
df_pd_unsmooth = (df_pd - rho_pd * df_pd.shift(1))/(1-rho_pd)
    
df_pd_unsmooth.iloc[0,0] = df_pd.iloc[0,0] 

# Geltner method to unsmooth

rho_re=df_real_estate.iloc[:,0].autocorr(lag=1)

df_re_unsmooth = (df_real_estate - rho_pd * df_real_estate.shift(1))/(1-rho_re)
    
df_re_unsmooth.iloc[0,0] = df_real_estate.iloc[0,0] 

df_asset = pd.merge(df_Macro_excess, df_PPP_excess, how='left',left_index=True, right_index=True)

# df_asset = pd.merge(df_asset, df_Liq, how='left', left_index=True, right_index=True )

df_asset = df_asset.dropna()

df_all_asset = pd.merge(df_asset, df_HF_unsmooth, how = 'left', left_index = True, right_index = True)

df_all_asset = pd.merge(df_all_asset, df_infra_unsmooth, how = 'left', left_index = True, right_index = True)

df_all_asset = pd.merge(df_all_asset, df_pe_unsmooth, how = 'left', left_index = True, right_index = True)

df_all_asset = pd.merge(df_all_asset, df_pd_unsmooth, how = 'left', left_index = True, right_index = True)

df_all_asset = pd.merge(df_all_asset, df_re_unsmooth, how = 'left', left_index = True, right_index = True)



df_loading = pd.read_excel(factor_loading_data)

df_loading.rename(columns={df_loading.columns[0]:"Asset"}, inplace=True)

df_loading.set_index(['Asset'],inplace=True)

df_loading.fillna(0,inplace=True)

df_loading = df_loading.loc[df_asset.columns,:]  #  Make sure that the order of the loading is the same as df_asset

omega_mf = df_loading.values

factor_return = df_asset @ omega_mf

factor_return.columns=['Growth','Real Rates','Inflation','Credit']

factor_return.std()

# These will be saved later in the output section

lagged_factor_return = factor_return.shift(1)

lagged_factor_return.columns =['Growth_lag(1)', 'Real Rates_lag(1)', 'Inflation_lag(1)', 'Credit_lag(1)']

factor_return_full = pd.concat([factor_return, lagged_factor_return],axis=1)

Sigma_a = df_asset.cov()

temp = (omega_mf.T@Sigma_a)@omega_mf

beta_mf=(Sigma_a@omega_mf)@np.linalg.inv(temp)   # loadings (betas) on the macroeconomic factors for the N assets

beta_mf.columns = ['Growth', 'Real Rates', 'Inflation', 'Credit']


mu_a_original = pd.DataFrame(np.zeros((beta_mf.shape[0],13)), \
                    index = beta_mf.index, \
                    columns=['2012','2013','2014','2015','2016', \
                             '2017','2018','2019','2020','2021', \
                             '2022','2023','2024'])

mu_a = mu_a_original.copy()

vol_a = mu_a_original.copy()

mu_a['Asset Class'] = mu_a.index.map(Asset_mapping_dict).values

vol_a['Asset Class'] = vol_a.index.map(Asset_mapping_dict).values

Private_list = ['Real Estate', 'Infrastructure', 'Private Equity', 'Hedge Funds']

cash_col = ['US Treasuries (Cash Equivalents)']


# Excess return based on CMA

CMA_ER = pd.DataFrame(index=Private_list, columns = mu_a.columns)

for year in range(2012,2025):
    
    temp=[]

    if year==2012:
                
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'E[R] (%)'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'E[R] (%)'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'StdDev (%)'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'E[R] (%)'].values*0.01 \
                        - cash_ER
        
        
    elif year==2013:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'Short-Term E[R] (10 Years)'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'Short-Term E[R] (10 Years)'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'StdDev (%)'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'Short-Term E[R] (10 Years)'].values*0.01 \
                                   - cash_ER
            
    
    elif year==2014:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col, \
                             'Short-Term Return (10 Years)'].str.rstrip('%').astype(float).values*0.01

        
        mu_a.loc[:,str(year)] = temp.loc[:,'Short-Term Return (10 Years)'].str.rstrip('%').astype(float).values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].str.rstrip('%').astype(float).values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list, \
                                                                               'Short-Term Return (10 Years)'].str.rstrip('%').astype(float).values*0.01 \
                                      - cash_ER
    elif year==2015:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col, \
                                '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01
    
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 - cash_ER
     
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].str.rstrip('%').astype(float).values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list, \
                                                                               '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 \
                                - cash_ER
        
    elif year==2016:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER =  CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Returns'].values*0.01 
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Returns'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Returns'].values*0.01 - \
                                  cash_ER
    
    elif year==2017:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col, \
                                        '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01
    
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 - cash_ER
      
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].str.rstrip('%').astype(float).values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list, \
                                                                               '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 \
                                - cash_ER
    elif year==2018:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,  \
                             '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01
    
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01-cash_ER
    
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].str.rstrip('%').astype(float).values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,  \
                                                                        '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 \
                            - cash_ER
    elif year==2019:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Geometric'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Geometric'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Geometric'].values*0.01 - \
                                  cash_ER
        
    elif year==2020:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,  \
                                        '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01
        
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01-cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].str.rstrip('%').astype(float).values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,  \
                                                                               '10-Year Expected Return (Geometric)'].str.rstrip('%').astype(float).values*0.01 \
                                - cash_ER
    elif year==2021:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Geom.'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Geom.'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Geom.'].values*0.01 \
                                 - cash_ER
          
    elif year==2022:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Geometric'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Geometric'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Geometric'].values*0.01 \
                                - cash_ER
            
    elif year==2023:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Geometric'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Geometric'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Geometric'].values*0.01 \
                                 - cash_ER
     
    else:
        
        temp=pd.merge(mu_a,CMA_ret[year], on=['Asset Class','Asset Class'], how='left' )
        
        cash_ER = CMA_ret[year].set_index(['Asset Class']).loc[cash_col,'10-Year Geometric'].values*0.01
        
        mu_a.loc[:,str(year)] = temp.loc[:,'10-Year Geometric'].values*0.01 - cash_ER
        
        vol_a.loc[:,str(year)] = temp.loc[:,'Standard Deviation'].values*0.01
        
        CMA_ER.loc[:,str(year)] = CMA_ret[year].set_index(['Asset Class']).loc[Private_list,'10-Year Geometric'].values*0.01 \
                                  - cash_ER
        
# drop asset class column

mu_a.drop('Asset Class',axis=1,inplace=True)

vol_a.drop('Asset Class',axis=1, inplace=True)

CMA_ER.drop('Asset Class',axis=1, inplace=True)


# Put BAI Funds CMA into the columns of 2025

# mu_a is all about excess returns over cash



mu_a.loc['SP500','BAI Funds'] = 0.06 - 0.024
mu_a.loc['Russell2000','BAI Funds'] = 0.06 - 0.024
mu_a.loc['EAFE Equity', 'BAI Funds'] = 0.06 - 0.024
mu_a.loc['Emerging Market Equity', 'BAI Funds'] = 0.06 - 0.024
mu_a.loc['US Credit - Core', 'BAI Funds'] = 0.041 - 0.024
mu_a.loc['US Credit - Long Duration', 'BAI Funds'] = 0.036 - 0.024
mu_a.loc['US Credit - High Yield', 'BAI Funds'] = 0.045 - 0.024    # I assume HY is between Private Debt and IG

mu_a.loc['non-US Debt - Developed', 'BAI Funds'] = 0.041 - 0.024  

mu_a.loc['non-US Debt - EM', 'BAI Funds'] = 0.045 - 0.024 

mu_a.loc['US TIPS', 'BAI Funds'] = 0.036 - 0.024 

mu_a.loc['Commodities', 'BAI Funds'] = 0.05 - 0.024 

mu_a.loc['US Cash', 'BAI Funds'] = 0.00  # keep it consistent 

mu_a.loc['US Treasuries 10Y', 'BAI Funds'] = 0.036 - 0.024

mu_a.loc['Long Federal Bonds', 'BAI Funds'] = 0.036 - 0.024

# fill in some missing return for mu_a

mu_a_T = mu_a.copy().T 

mu_a_T.loc['2012', 'US Credit - Long Duration']=mu_a_T.loc['2013', 'US Credit - Long Duration'] -  \
                                            mu_a_T.loc['2013', 'US Cash'] + mu_a_T.loc['2012', 'US Cash']

mu_a_T.loc[:,'US Treasuries 10Y'] = mu_a_T.loc[:,'US Credit - Long Duration']

mu_a_T.loc['2012':'2024','Long Federal Bonds'] = mu_a_T.loc[:,'US Credit - Long Duration']

mu_a_fill=mu_a_T.T


vol_a.loc['US Credit - Long Duration','2012'] = vol_a.loc['US Credit - Long Duration','2013']

vol_a.loc[:, 'BAI Funds'] = vol_a.loc[:,'2024']

vol_a.loc['US Treasuries 10Y',:] = vol_a.loc['US Credit - Long Duration', :]


# for Private Public Proxy, no expectation data


mu_a_fill.fillna(0,inplace=True)


# Approach 1: directly using factor loading information to transform asset space into factor space

mu_f = omega_mf.T@mu_a_fill

mu_f.index=beta_mf.columns


realestate_factors = load_factors(
    df_private   = df_real_estate,
    df_asset     = df_asset,
    factor_return = factor_return,
    factor_return_full = factor_return_full,
    start_date = start_date, 
    end_date = end_date,
    ppp_list     = []
)

df_loading_realestate = realestate_factors[0]
df_loading_realestate_1Q = realestate_factors[1]
df_loading_realestate_GLS1Q = realestate_factors[2]
df_loading_realestate_2Q = realestate_factors[3]
df_loading_realestate_GLS2Q = realestate_factors[4]
df_loading_realestate_4Q = realestate_factors[5]
df_loading_realestate_GLS4Q = realestate_factors[6]
df_loading_realestate_lag = realestate_factors[7]
df_loading_realestate_4Q_lag = realestate_factors[8]
df_loading_realestate_select = realestate_factors[9]

infra_factors = load_factors(
    df_private   = df_infra,
    df_asset     = df_asset,
    factor_return = factor_return,
    factor_return_full = factor_return_full,
    start_date = start_date, 
    end_date = end_date,
    ppp_list     = []
)

df_loading_infra = infra_factors[0]
df_loading_infra_1Q = infra_factors[1]
df_loading_infra_GLS1Q = infra_factors[2]
df_loading_infra_2Q = infra_factors[3]
df_loading_infra_GLS2Q = infra_factors[4]
df_loading_infra_4Q = infra_factors[5]
df_loading_infra_GLS4Q = infra_factors[6]
df_loading_infra_lag = infra_factors[7]
df_loading_infra_4Q_lag = infra_factors[8]
df_loading_infra_select = infra_factors[9]

pd_factors = load_factors(
    df_private   = df_pd,
    df_asset     = df_asset,
    factor_return = factor_return,
    factor_return_full =factor_return_full, 
    start_date = start_date, 
    end_date = end_date, 
    ppp_list     = []
)

df_loading_pd = pd_factors[0]
df_loading_pd_1Q = pd_factors[1]
df_loading_pd_GLS1Q = pd_factors[2]
df_loading_pd_2Q = pd_factors[3]
df_loading_pd_GLS2Q = pd_factors[4]
df_loading_pd_4Q = pd_factors[5]
df_loading_pd_GLS4Q = pd_factors[6]
df_loading_pd_lag = pd_factors[7]
df_loading_pd_4Q_lag = pd_factors[8]
df_loading_pd_select = pd_factors[9]

pe_factors = load_factors(
    df_private   = df_pe,
    df_asset     = df_asset,
    factor_return = factor_return, 
    factor_return_full = factor_return_full, 
    start_date = start_date, 
    end_date = end_date,
    ppp_list     = []
)

df_loading_pe = pe_factors[0]
df_loading_pe_1Q = pe_factors[1]
df_loading_pe_GLS1Q = pe_factors[2]
df_loading_pe_2Q = pe_factors[3]
df_loading_pe_GLS2Q = pe_factors[4]
df_loading_pe_4Q = pe_factors[5]
df_loading_pe_GLS4Q = pe_factors[6]
df_loading_pe_lag = pe_factors[7]
df_loading_pe_4Q_lag = pe_factors[8]
df_loading_pe_select = pe_factors[9]

HF_factors = load_factors(
    df_private   = df_HF,
    df_asset     = df_asset,
    factor_return = factor_return, 
    factor_return_full = factor_return_full, 
    start_date = start_date, 
    end_date = end_date, 
    ppp_list     = []
)

df_loading_HF = HF_factors[0]
df_loading_HF_1Q = HF_factors[1]
df_loading_HF_GLS1Q = HF_factors[2]
df_loading_HF_2Q = HF_factors[3]
df_loading_HF_GLS2Q = HF_factors[4]
df_loading_HF_4Q = HF_factors[5]
df_loading_HF_GLS4Q = HF_factors[6]
df_loading_HF_lag = HF_factors[7]
df_loading_HF_4Q_lag = HF_factors[8]
df_loading_HF_select = HF_factors[9]


df_loading_realestate_all = pd.concat([df_loading_realestate,df_loading_realestate_1Q,df_loading_realestate_GLS1Q,
                                       df_loading_realestate_2Q,df_loading_realestate_GLS2Q,
                                      df_loading_realestate_4Q, df_loading_realestate_GLS4Q,
                                      df_loading_realestate_lag, df_loading_realestate_4Q_lag,
                                      df_loading_realestate_select])

df_loading_realestate_all.fillna(0, inplace=True)

df_loading_infra_all = pd.concat([df_loading_infra,df_loading_infra_1Q, df_loading_infra_GLS1Q,
                                  df_loading_infra_2Q, df_loading_infra_GLS2Q,
                                  df_loading_infra_4Q, df_loading_infra_GLS4Q,
                                  df_loading_infra_lag, df_loading_infra_4Q_lag,
                                 df_loading_infra_select])

df_loading_infra_all.fillna(0, inplace=True)

df_loading_pe_all = pd.concat([df_loading_pe,df_loading_pe_1Q,df_loading_pe_GLS1Q, 
                              df_loading_pe_2Q,df_loading_pe_GLS2Q,
                              df_loading_pe_4Q, df_loading_pe_GLS4Q,
                              df_loading_pe_lag, df_loading_pe_4Q_lag,
                              df_loading_pe_select])

df_loading_pe_all.fillna(0, inplace=True)

df_loading_pd_all = pd.concat([df_loading_pd,df_loading_pd_1Q, df_loading_pd_GLS1Q,
                               df_loading_pd_2Q,df_loading_pd_GLS2Q,
                               df_loading_pd_4Q, df_loading_pd_GLS4Q,
                               df_loading_pd_lag, df_loading_pd_4Q_lag,
                              df_loading_pd_select])

df_loading_pd_all.fillna(0, inplace=True)

df_loading_HF_all = pd.concat([df_loading_HF,df_loading_HF_1Q, df_loading_HF_GLS1Q,
                               df_loading_HF_2Q,df_loading_HF_GLS2Q,
                               df_loading_HF_4Q, df_loading_HF_GLS4Q,
                               df_loading_HF_lag, df_loading_HF_4Q_lag,
                              df_loading_HF_select])

df_loading_HF_all = df_loading_HF_all.fillna(0)


# BAI Funds Allocation Weight, seperating Public Equity into different parts

BAI_Funds_allocation = CMA_ret[2024].copy()['Asset Class'].to_frame()

BAI_Funds_allocation.set_index('Asset Class', inplace=True)

BAI_Funds_allocation.loc['US Equity - Large Cap', 'Weight'] = 0.28 * 0.6307 # as of March 31, 2025

BAI_Funds_allocation.loc['Non-US Equity - Developed', 'Weight'] = 0.28*0.2680

BAI_Funds_allocation.loc['Non-US Equity - Emerging', 'Weight'] = 0.28*0.1013

BAI_Funds_allocation.loc['US Corporate Bonds - Core', 'Weight'] = 0

BAI_Funds_allocation.loc['US Treasuries - Long Duration', 'Weight'] = 0.26

BAI_Funds_allocation.loc['US Corporate Bonds - Long Duration', 'Weight'] = 0.10

BAI_Funds_allocation.loc['US Corporate Bonds - High Yield', 'Weight'] = 0

BAI_Funds_allocation.loc['Non-US Debt - Developed', 'Weight'] = 0

BAI_Funds_allocation.loc['Non-US Debt - Emerging', 'Weight'] = 0

# BAI_Funds_allocation.loc['US Treasuries (Cash Equivalents)', 'Weight'] = -0.15

BAI_Funds_allocation.loc['TIPS (Inflation-Protected)', 'Weight'] = 0.08

BAI_Funds_allocation.loc['Real Estate', 'Weight'] = 0.08

BAI_Funds_allocation.loc['Hedge Funds', 'Weight'] = 0.12

BAI_Funds_allocation.loc['Commodities', 'Weight'] = 0

BAI_Funds_allocation.loc['Infrastructure', 'Weight'] = 0.1

BAI_Funds_allocation.loc['Private Equity', 'Weight'] = 0.07

BAI_Funds_allocation.loc['Private Debt', 'Weight'] = 0.06

BAI_Funds_allocation.loc['Inflation', 'Weight'] = 0.0


BAI_Funds_allocation.loc['Long-term Liability', 'Weight'] = -1


BAI_Funds_allocation.fillna(0,inplace=True)

# This will be saved later in the output section



asset_loading_all = beta_mf.copy()
asset_loading_all.loc['Hedge Funds',:]=df_loading_HF_all.loc[('Hedge Funds','unsmooth_select'),['Growth','Real Rates','Inflation','Credit']]
asset_loading_all.loc['Real Estate',:]=df_loading_realestate_all.loc[('Real Estate - North America','unsmooth_select'),['Growth','Real Rates','Inflation','Credit']]
asset_loading_all.loc['Infrastructure',:]=df_loading_infra_all.loc[('Infrastructure - North America','unsmooth_select'),['Growth','Real Rates','Inflation','Credit']]
asset_loading_all.loc['Private Equity',:]=df_loading_pe_all.loc[('Buyout - North America','unsmooth_select'),['Growth','Real Rates','Inflation','Credit']]
asset_loading_all.loc['Private Debt',:]=df_loading_pd_all.loc[('Private Debt - North America','unsmooth_select'),['Growth','Real Rates','Inflation','Credit']]

for asset in asset_loading_all.index.to_list():
    
    if asset in Asset_mapping_dict.keys():
        asset_loading_all.loc[asset,'Weight']=BAI_Funds_allocation.loc[Asset_mapping_dict[asset],'Weight']
    else:
        asset_loading_all.loc[asset,'Weight'] = 0


asset_loading_all.loc['US Cash', beta_mf.columns] = 0

asset_loading_all.loc['CAD Cash', beta_mf.columns] = 0       
      

asset_loading_all.fillna(0, inplace=True)

Factor_allocation=asset_loading_all.loc[:,['Growth', 'Real Rates', 'Inflation', 'Credit']].apply(lambda x: x*asset_loading_all.loc[:,'Weight']).sum()

asset_loading_all.loc['Total Portfolio', Factor_allocation.index] = Factor_allocation

asset_loading_all.loc['Total Portfolio', 'Weight'] = asset_loading_all.loc[:'Private Debt', 'Weight'].sum()

macrofactor_ER_BAI_Funds = mu_f.loc[['Growth', 'Real Rates','Inflation', 'Credit'], 'BAI Funds']

# Asset loading for BAI Funds Portfolio

individual_asset_loading = asset_loading_all.loc[((asset_loading_all['Weight'] > 0) & (asset_loading_all.index !='Total Portfolio')),:].copy()

asset_Factor_allocation=individual_asset_loading.loc[:,['Growth', 'Real Rates', 'Inflation', 'Credit']].apply(lambda x: x*asset_loading_all.loc[:,'Weight']).sum()


individual_asset_loading.fillna(0, inplace=True)

individual_asset_loading.drop(columns='Weight', inplace=True)




# Liability loading

individual_liability_loading = asset_loading_all.loc[((asset_loading_all['Weight'] < 0) & (asset_loading_all.index !='Total Portfolio')),:].copy()

liability_Factor_allocation=individual_liability_loading.loc[:,['Growth', 'Real Rates', 'Inflation', 'Credit']].apply(lambda x: x*asset_loading_all.loc[:,'Weight']).sum()


individual_liability_loading.fillna(0, inplace=True)

individual_liability_loading.drop(columns='Weight', inplace=True)

BAI_Funds_public_liability = individual_liability_loading.index

BAI_Funds_factor_allocation = pd.concat([asset_Factor_allocation, liability_Factor_allocation], axis = 1)

BAI_Funds_factor_allocation.columns = ['Asset', 'Liability']

BAI_Funds_factor_allocation['Net'] = BAI_Funds_factor_allocation['Asset'] + BAI_Funds_factor_allocation['Liability']



individual_all_loading = pd.concat([individual_asset_loading,individual_liability_loading ])


# Separate Public Asset List and Private Asset List

BAI_Funds_public_asset = individual_asset_loading.index[:-5].to_list()


BAI_Funds_alternative_asset = individual_asset_loading.index[-5:].to_list()


BAI_Funds_public_liability = individual_liability_loading.index.to_list()

df_allfactors_asset = pd.merge(df_asset, factor_return, how='left', left_index=True, right_index=True )

sys_component_public_asset= df_allfactors_asset.loc[:, ['Growth','Real Rates','Inflation','Credit']] @ individual_asset_loading.loc[BAI_Funds_public_asset,:].T


# there are a couple of ways to calculate the alpha

# historical alpha time series

idio_component_public_asset_hist = df_allfactors_asset.loc[:, BAI_Funds_public_asset] - sys_component_public_asset

# expected alpha embedded in expectation

idio_component_public_asset_ER = pd.DataFrame(index = BAI_Funds_public_asset, columns = mu_a.columns)

for col in mu_a.columns.to_list():    
                
    row1=beta_mf.loc[BAI_Funds_public_asset, ['Growth', 'Real Rates','Inflation','Credit']]                                                  

    idio_component_public_asset_ER.loc[BAI_Funds_public_asset,col] = mu_a_fill.loc[BAI_Funds_public_asset,col]  -  \
                        np.dot(row1,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])



# start to assemble Alpha estimation for public asset

idio_public_asset_alpha = pd.DataFrame(idio_component_public_asset_hist.mean() * 4)

idio_public_asset_alpha.columns = ['Historical']

for col in mu_a.columns.to_list(): 
    
    col_name =  col 

    idio_public_asset_alpha.loc[:, col_name] = idio_component_public_asset_ER.loc[:, col]

# This will be saved later in the output section


df_allfactors_liab = pd.merge(df_liability, factor_return, how='left', left_index=True, right_index=True )

sys_component_public_liab= df_allfactors_liab.loc[:, ['Growth','Real Rates','Inflation','Credit']] @ individual_liability_loading.loc[BAI_Funds_public_liability,:].T


# historical alpha time series

# idio_component_public_asset_hist = df_allfactors.loc[:, BAI_Funds_public_asset] - sys_component_public_asset

idio_component_public_liab_hist = df_allfactors_liab.loc[:, BAI_Funds_public_liability] - sys_component_public_liab


# expected alpha embedded in expectation

idio_component_public_liab_ER = pd.DataFrame(index = BAI_Funds_public_liability, columns = mu_a.columns)

for col in mu_a.columns.to_list():    
                
    row1=beta_mf.loc[BAI_Funds_public_liability, ['Growth', 'Real Rates','Inflation','Credit']]                                                  

    idio_component_public_liab_ER.loc[BAI_Funds_public_liability,col] = mu_a_fill.loc[BAI_Funds_public_liability,col]  -  \
                        np.dot(row1,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])



# start to assemble Alpha estimation for public asset

idio_public_liab_alpha = pd.DataFrame(idio_component_public_liab_hist.mean() * 4)

idio_public_liab_alpha.columns = ['Historical']

for col in mu_a.columns.to_list(): 
    
    col_name = col 

    idio_public_liab_alpha.loc[:, col_name] = idio_component_public_liab_ER.loc[:, col]

# This will be saved later in the output section


# esimtate both systematic components and idio components

df_alternative_asset = df_all_asset.loc[:, ["Hedge Funds", 'Buyout - North America', "Private Debt - North America", \
                                           "Real Estate - North America", 'Infrastructure - North America' ]]

df_alternative_asset.rename(columns = {"Buyout - North America":"Private Equity", "Private Debt - North America": "Private Debt", 
                                      "Real Estate - North America": "Real Estate", "Infrastructure - North America": "Infrastructure"}, inplace = True)


sys_component_alternative_asset= df_allfactors_asset.loc[:, ['Growth','Real Rates',  \
                                                   'Inflation','Credit']] @ individual_asset_loading.loc[BAI_Funds_alternative_asset,:].T


# there are a couple of ways to calculate the alpha

# historical alpha time series

idio_component_alternative_asset_hist = df_alternative_asset.loc[:, BAI_Funds_alternative_asset] - sys_component_alternative_asset

# expected alpha embedded in expectation

idio_component_alternative_asset_ER = pd.DataFrame(index = BAI_Funds_public_asset, columns = mu_a.columns)

for col in mu_a.columns.to_list():    
    
    if col!= 'BAI Funds':
    
        row1=df_loading_realestate_all.loc[('Real Estate - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Real Estate",col] = CMA_ER.loc['Real Estate',col]  - np.dot(row1,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        row2 = df_loading_infra_all.loc[('Infrastructure - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Infrastructure",col]=CMA_ER.loc['Infrastructure',col]  - np.dot(row2,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        row3 = df_loading_pe_all.loc[('Buyout - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Private Equity",col]=CMA_ER.loc['Private Equity',col]  - np.dot(row3,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        # for private debt, we use historical realized one
        
        idio_component_alternative_asset_ER.loc["Private Debt",col]=df_loading_pd_select['Intercept'].values[0] * 4  

        row5 = df_loading_HF_all.loc[('Hedge Funds', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Hedge Funds",col]=CMA_ER.loc['Hedge Funds',col]  - np.dot(row5,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

    else:
        
        row1=df_loading_realestate_all.loc[('Real Estate - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Real Estate",col] = 0.057 - 0.024 - np.dot(row1,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        row2 = df_loading_infra_all.loc[('Infrastructure - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Infrastructure",col]= 0.057 -0.024 - np.dot(row2,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        row3 = df_loading_pe_all.loc[('Buyout - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Private Equity",col]= 0.072 -0.024 - np.dot(row3,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])

        row4 = df_loading_pd_all.loc[('Private Debt - North America', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  
        
        idio_component_alternative_asset_ER.loc["Private Debt",col]= 0.050 - 0.024 - np.dot(row4,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])
 

        row5 = df_loading_HF_all.loc[('Hedge Funds', 'unsmooth_select'), ['Growth', 'Real Rates','Inflation','Credit']]                                                  

        idio_component_alternative_asset_ER.loc["Hedge Funds",col]= 0.056 - 0.024  - np.dot(row5,mu_f.loc[['Growth', 'Real Rates','Inflation','Credit'],col])


   
    # start to assemble Alpha estimation for public asset

idio_alternative_asset_alpha = pd.DataFrame(idio_component_alternative_asset_hist.mean() * 4)

idio_alternative_asset_alpha.columns = ['Historical']

for col in mu_a.columns.to_list(): 
    
    col_name = col 

    idio_alternative_asset_alpha.loc[:, col_name] = idio_component_alternative_asset_ER.loc[:, col]

# This will be saved later in the output section


# Expected returns for assets

individual_asset_ER = individual_asset_loading.copy()

individual_asset_ER = individual_asset_ER.fillna(0)

individual_asset_ER.loc[:, 'Beta'] = individual_asset_ER.apply(lambda row: np.dot(row,macrofactor_ER_BAI_Funds), axis=1)

# we base BAI Funds CMA as our forecast of alpha

idio_public_asset_alpha['Alpha'] = idio_public_asset_alpha['BAI Funds']

individual_asset_ER = individual_asset_ER.merge(idio_public_asset_alpha['Alpha'], left_index = True, right_index = True, how = 'left')

# idio_alternative_asset_alpha['Alpha'] = idio_alternative_asset_alpha['Alpha_BAI_Funds_CMA_implied']

# idio_alternative_asset_alpha = idio_alternative_asset_alpha.rename(index={'Hedge Funds':'HF'})

individual_asset_ER.loc[BAI_Funds_alternative_asset, "Alpha"] = idio_alternative_asset_alpha.loc[BAI_Funds_alternative_asset, 'BAI Funds']

individual_asset_ER = individual_asset_ER.loc[:,['Beta','Alpha']]

individual_asset_ER['ER_Excess_Total'] = individual_asset_ER.loc[:,['Beta','Alpha']].sum(axis=1)


# Expected returns for liability

individual_liability_ER = individual_liability_loading.copy()

individual_liability_ER = individual_liability_ER.fillna(0)

individual_liability_ER.loc[:, 'Beta'] = individual_liability_ER.apply(lambda row: np.dot(row,macrofactor_ER_BAI_Funds), axis=1)

idio_public_liab_alpha['Alpha'] = idio_public_liab_alpha['BAI Funds']

individual_liability_ER = individual_liability_ER.merge(idio_public_liab_alpha, left_index = True, right_index = True, how = 'left')

individual_liability_ER.fillna(0, inplace=True)

individual_liability_ER = individual_liability_ER.loc[:,['Beta','Alpha']]

individual_liability_ER['ER_Excess_Total'] = individual_liability_ER.loc[:,['Beta','Alpha']].sum(axis=1)


asset_ER = individual_asset_ER.copy()

asset_ER = pd.merge(asset_ER, asset_loading_all['Weight'], left_index = True, right_index = True, how = 'left')

Asset_excess_return=asset_ER.iloc[:,:-1].apply(lambda x: x*asset_ER.loc[:,'Weight']).sum()


asset_ER.loc['Total Portfolio',:] = Asset_excess_return

asset_ER.loc['Total Portfolio', 'Weight'] = asset_ER.loc[:'Private Debt', 'Weight'].sum()

asset_ER.drop(columns = 'Weight', inplace = True)


all_ER = pd.concat([individual_asset_ER, individual_liability_ER])

all_ER = pd.merge(all_ER, asset_loading_all['Weight'], left_index = True, right_index = True, how = 'left')

Total_Portfolio_excess_return=all_ER.iloc[:,:-1].apply(lambda x: x*all_ER.loc[:,'Weight']).sum()


all_ER.loc['Total Portfolio',:] = Total_Portfolio_excess_return

all_ER.loc['Total Portfolio', 'Weight'] = all_ER.loc[:'Long Federal Bonds', 'Weight'].sum()

all_ER.drop(columns = 'Weight', inplace = True)

if Base_currency == 'USD':

    expected_returns_a = individual_asset_ER.loc[:,'ER_Excess_Total']  \
                         # + individual_liability_ER.loc['US Cash','Alpha']

    expected_returns_l = individual_liability_ER.loc[:,'ER_Excess_Total']  \
                         # + individual_liability_ER.loc['US Cash','Alpha']

    expected_returns_all = pd.concat([expected_returns_a, expected_returns_l])

    expected_returns_f = macrofactor_ER_BAI_Funds  # + individual_liability_ER.loc['US Cash','Alpha']
    
elif Base_currency == 'CAD':
    
    expected_returns_a = individual_asset_ER.loc[:,'ER_Excess_Total'] # + \
                         # individual_liability_ER.loc['CAD Cash','Alpha']

    expected_returns_l = individual_liability_ER.loc[:,'ER_Excess_Total'] # + \
                         # individual_liability_ER.loc['CAD Cash','Alpha']

    expected_returns_all = pd.concat([expected_returns_a, expected_returns_l])

    expected_returns_f = macrofactor_ER_BAI_Funds  # + individual_liability_ER.loc['CAD Cash','Alpha']


Sigma_f = (omega_mf.T@Sigma_a)@omega_mf

df_Sigma_f = Sigma_f.copy()

df_Sigma_f.columns = macrofactor_ER_BAI_Funds.index

df_Sigma_f.index = macrofactor_ER_BAI_Funds.index

# Calculate asset covariance matrix

# systematic component

Sigma_a_sys = (individual_asset_loading.values @ Sigma_f) @ individual_asset_loading.T.values

df_Sigma_a_sys = pd.DataFrame(Sigma_a_sys)  #, index = individual_asset_loading.index, columns =individual_asset_loading.index)

df_Sigma_a_sys.columns = individual_asset_loading.index

df_Sigma_a_sys.index = individual_asset_loading.index


# systematic component: asset + liability

Sigma_all_sys = (individual_all_loading.values @ Sigma_f) @ individual_all_loading.T.values

df_Sigma_all_sys = pd.DataFrame(Sigma_all_sys)  #, index = individual_asset_loading.index, columns =individual_asset_loading.index)

df_Sigma_all_sys.columns = individual_all_loading.index

df_Sigma_all_sys.index = individual_all_loading.index

# Asset idiosyncratic variance-covariance matrix

df_Sigma_a_idio = df_Sigma_a_sys.copy()*0

# print(df_Sigma_a_idio.head())

df_Sigma_all_idio = df_Sigma_all_sys.copy()*0

df_Sigma_a_idio.loc[BAI_Funds_public_asset, BAI_Funds_public_asset] =  idio_component_public_asset_hist.cov()

df_Sigma_a_idio.loc['Hedge Funds', 'Hedge Funds'] = df_loading_HF_select['Std.Err'].values[0]**2

df_Sigma_a_idio.loc['Real Estate', 'Real Estate'] = df_loading_realestate_select['Std.Err'].values[0]**2

df_Sigma_a_idio.loc['Infrastructure', 'Infrastructure'] = df_loading_infra_select['Std.Err'].values[0]**2

df_Sigma_a_idio.loc['Private Equity', 'Private Equity'] = df_loading_pe_select['Std.Err'].values[0]**2

df_Sigma_a_idio.loc['Private Debt', 'Private Debt'] = df_loading_pd_select['Std.Err'].values[0]**2


df_Sigma_all_idio.loc[df_Sigma_a_idio.index, df_Sigma_a_idio.columns] = df_Sigma_a_idio.values


# variance-covariance

cov_matrix_a = df_Sigma_a_sys + df_Sigma_a_idio

cov_matrix_all = df_Sigma_all_sys + df_Sigma_all_idio

cov_matrix_f = df_Sigma_f


cov_matrix_original = df_all_asset.cov()

cov_matrix_original.rename(columns={'Infrastructure - North America':'Infrastructure'}, inplace=True)

cov_matrix_original.rename(index={'Infrastructure - North America':'Infrastructure'}, inplace=True)

cov_matrix_original.rename(columns={'Buyout - North America':'Private Equity'}, inplace=True)

cov_matrix_original.rename(index={'Buyout - North America':'Private Equity'}, inplace=True)

cov_matrix_original.rename(columns={'Private Debt - North America':'Private Debt'}, inplace=True)

cov_matrix_original.rename(index={'Private Debt - North America':'Private Debt'}, inplace=True)

cov_matrix_original.rename(columns={'Real Estate - North America':'Real Estate'}, inplace=True)

cov_matrix_original.rename(index={'Real Estate - North America':'Real Estate'}, inplace=True)


print(asset_ER.head(10).to_string())

print(BAI_Funds_factor_allocation.to_string())

expected_alpha = pd.concat([idio_public_asset_alpha, idio_alternative_asset_alpha])

print(expected_alpha.to_string())


import matplotlib.pyplot as plt

# This plot will be created and saved later in the output section


# Save all outputs to output folder first
print("\n=== SAVING OUTPUTS ===")

# Save factor returns
factor_return.to_excel('output/factor_return.xlsx')
factor_return.describe().to_excel('output/factor_return_statistics_alternative.xlsx')

# Save BAI Funds allocation
BAI_Funds_allocation.to_excel('output/BAI_Funds_asset_mix.xlsx')

# Save alpha analysis
idio_public_asset_alpha.round(3).to_excel('output/All_Asset_Alpha.xlsx')
idio_public_liab_alpha.round(3).to_excel('output/Liab_alpha.xlsx')
idio_alternative_asset_alpha.round(3).to_excel('output/Alt_asset_alpha.xlsx')

# Save factor allocation
BAI_Funds_factor_allocation.to_excel('output/BAI_Funds_factor_allocation.xlsx')

# Save expected returns
asset_ER.to_excel('output/asset_expected_returns.xlsx')
all_ER.to_excel('output/total_portfolio_expected_returns.xlsx')

# Save covariance matrices
cov_matrix_a.to_excel('output/asset_covariance_matrix.xlsx')
cov_matrix_all.to_excel('output/total_portfolio_covariance_matrix.xlsx')
cov_matrix_f.to_excel('output/factor_covariance_matrix.xlsx')

print("All outputs saved to output/ folder")

# Create plots and save them (non-blocking)
print("\n=== CREATING PLOTS ===")

# Plot 1: Beta + Alpha Contributions
fig1, ax1 = plt.subplots(figsize=(10,6))
(asset_ER[['Beta','Alpha']].plot(kind='barh', stacked=True, ax=ax1))
ax1.axvline(0, color='black', lw=1)
ax1.set_title("Beta + Alpha Contributions by Asset Class")
ax1.set_xlabel("Contribution")
plt.tight_layout()
plt.savefig('output/beta_alpha_contributions.png', dpi=300, bbox_inches='tight')
plt.close(fig1)

# Plot 2: Asset vs Liability
fig2, ax2 = plt.subplots(figsize=(10,6))
BAI_Funds_factor_allocation[['Asset', 'Liability']].plot(kind='bar', stacked=True, ax=ax2)
# Overlay Net as red dots
for i, val in enumerate(BAI_Funds_factor_allocation['Net']):
    ax2.plot(i, val, 'ro')
ax2.axhline(0, color='black', lw=1)
ax2.set_title("Asset vs Liability (Stacked) with Net as Dots")
ax2.set_ylabel("Contribution")
ax2.tick_params(axis='x', rotation=0)
plt.tight_layout()
plt.savefig('output/asset_liability_allocation.png', dpi=300, bbox_inches='tight')
plt.close(fig2)

# Plot 3: Historical Values
fig3, ax3 = plt.subplots(figsize=(14,6))
x_cols = ["Historical"] + [str(y) for y in range(2012, 2025)] + ["BAI Funds"]
df_plot = expected_alpha[x_cols].T
df_plot.plot(kind="bar", ax=ax3)
ax3.set_title("Asset Class Values: Historical, 2012–2024, BAI Funds")
ax3.set_ylabel("Value")
ax3.set_xlabel("Period")
ax3.tick_params(axis='x', rotation=45)
ax3.set_xticklabels(ax3.get_xticklabels(), ha='right')
ax3.legend(title="Asset Class", bbox_to_anchor=(1.05,1), loc="upper left")
plt.tight_layout()
plt.savefig('output/historical_values.png', dpi=300, bbox_inches='tight')
plt.close(fig3)

print("All plots saved to output/ folder")
print("\n=== ANALYSIS COMPLETE ===")