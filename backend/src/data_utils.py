import pandas as pd

import os

import datetime

import numpy as np

from analytical_utils import *

from openpyxl import load_workbook



def read_BBG(file_name, sheet_name, use_col, new_col_list):
    
    df=pd.read_excel(file_name, sheet_name=sheet_name, skiprows=5, usecols=use_col)

    
    old_col_list=df.columns
    
    for icol,mycol in enumerate(old_col_list):
    
        if icol>0:
        
            df.rename(columns={old_col_list[icol]:new_col_list[icol-1]},inplace=True)
    
    df['Dates'] = pd.to_datetime(df['Dates'])
    
    df['Dates'] = df['Dates'] + pd.offsets.MonthEnd(0)
    

    df.set_index('Dates',inplace=True)
    
    
    return df

# Now collect 


def read_factor_data(file_name,sheet_name, col_range, new_col_list, start_date, end_date):

    df = read_BBG(file_name, sheet_name, col_range, new_col_list) 

    df_ret = df.pct_change()

    # df_quarterly = df.resample('Q')

    df_quarterly_ret = df_ret.resample('Q').apply(compound)

    df_quarterly_ret = df_quarterly_ret.truncate(before = start_date, after = end_date)

    return df_quarterly_ret


def read_factor_data_CAD(file_name,sheet_name, col_range, new_col_list,col_unhedged, start_date, end_date):

    df = read_BBG(file_name, sheet_name, col_range, new_col_list) 
    
    df_ret = df.pct_change()
    
    for col in df_ret.columns:
        
        if col in col_unhedged:
            
            df_ret[col] = (1 + df_ret[col])*(1 + df_ret['USDCAD']) - 1
            
        else:
            
            continue
            

    # df_quarterly = df.resample('Q')

    df_quarterly_ret = df_ret.resample('Q').apply(compound)

    df_quarterly_ret = df_quarterly_ret.truncate(before = start_date, after = end_date)

    return df_quarterly_ret

