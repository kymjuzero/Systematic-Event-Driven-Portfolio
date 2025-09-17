import pandas as pd

import os

import datetime

import numpy as np


from openpyxl import load_workbook

from sklearn.metrics import r2_score

from sklearn.linear_model import Lasso

import statsmodels.api as sm

from statsmodels.regression.linear_model import GLSAR

def compound(r):
    """
    returns the result of compounding the set of returns in r
    """
    return np.expm1(np.log1p(r).sum())




def running_regression(df_private, df_asset, factor_return, col, ppp_list, verbose=True):
   
    df_select = df_private.loc[:,col].copy()
    rho=df_select.autocorr(lag=1)
    
    # Geltner method to unsmooth
    df_select_unsmooth = (df_select-rho*df_select.shift(1))/(1-rho)
    
    df_select_smooth_1Q = df_select
    
    df_select_smooth_2Q = df_select.rolling(2).apply(compound, raw=False)
    
    df_select_smooth_4Q = df_select.rolling(4).apply(compound, raw=False)
    
    
        
# 1Q unsmoothed regression   
    
    y_re = df_select_unsmooth.reset_index(drop=True).dropna()
    
    X_Factor=pd.concat([df_asset.loc[:,ppp_list], factor_return],axis=1)
    
    X_Factor=sm.add_constant(X_Factor)
    
    X_Factor = X_Factor.reset_index(drop=True).dropna()
    
    X_Factor,y_re = X_Factor.align(y_re,join='inner',axis=0)  # align the regression together
    
    model01 = sm.OLS(y_re,X_Factor).fit()
    
   # model01.params[0] = model01.params[0]*4   # Annualize
    
    print('1Q unsmoothed regressioncol is \n',col)
    print(model01.summary())
    
    # df_loading_realestate.loc[col,:] = np.append(model01.params[:].values, model01.rsquared_adj)

# 1Q smoothed regression   
    
    y_re_1Q = df_select_smooth_1Q.reset_index(drop=True).dropna()
    
    X_Factor_1Q = X_Factor.copy()
    
    X_Factor_1Q = X_Factor.reset_index(drop=True).dropna()
    
    X_Factor_1Q,y_re_1Q = X_Factor_1Q.align(y_re_1Q,join='inner',axis=0)
    
    model01_1Q = sm.OLS(y_re_1Q,X_Factor_1Q).fit()
   
 #   model01_1Q.params[0] = model01_1Q.params[0]*4  # Annualize

    glsar_model_1Q = GLSAR(y_re_1Q, X_Factor_1Q,rho=1)
    
    results_glsare_1Q = glsar_model_1Q.iterative_fit(maxiter=10)
                                                     
 #   results_glsare_1Q.params[0] = results_glsare_1Q.params[0]*4  # Annualize
    
    if verbose:
    
        print('OLS1Q smoothed regressioncol is \n',col)
        print(model01_1Q.summary())

        print('GLSAR_1Q smoothed regressioncol is \n',col)
        print(results_glsare_1Q.summary())
    
    # df_loading_realestate_1Q.loc[col,:] = np.append(model01_1Q.params[:].values, model01_1Q.rsquared_adj)
    
   # running 2Q smoothed one

    y_re_2Q = df_select_smooth_2Q.reset_index(drop=True).dropna()

    X_Factor_2Q = X_Factor.iloc[:,1:].rolling(2).apply(compound, raw=False)
    
    X_Factor_2Q = sm.add_constant(X_Factor_2Q)
    
    X_Factor_2Q = X_Factor_2Q.reset_index(drop=True).dropna()
    
    X_Factor_2Q,y_re_2Q = X_Factor_2Q.align(y_re_2Q,join='inner',axis=0)
    
   # fit OLS and use HAC standar errors (Newy-West)

    model01_2Q = sm.OLS(y_re_2Q, X_Factor_2Q).fit(
                    cov_type='HAC', 
                    cov_kwds={'maxlags':2}  # You can adjust maxlags based on your data
                    )
    
 #   model01_2Q.params[0] = model01_2Q.params[0]*2  # Annualize
    
    glsar_model_2Q = GLSAR(y_re_2Q, X_Factor_2Q,rho=2)
    
    results_glsare_2Q = glsar_model_2Q.iterative_fit(maxiter=10)
    
#    results_glsare_2Q.params[0] = results_glsare_2Q.params[0]*2  # Annualize
    
    # 2Q unsmoothed regression 
    
    if verbose:
    
        print('2Q smoothed regressioncol is ',col,'\n')
        print(model01_2Q.summary())

        print('GLSAR_2Q smoothed regressioncol is \n',col)
        print(results_glsare_2Q.summary())

   # df_loading_realestate_2Q.loc[col,:] = np.append(model01_2Q.params[:].values, model01_2Q.rsquared_adj)
    
   # running 4Q smoothed one

    y_re_4Q = df_select_smooth_4Q.reset_index(drop=True).dropna()

    X_Factor_4Q = X_Factor.iloc[:,1:].rolling(4).apply(compound, raw=False)
    
    X_Factor_4Q = sm.add_constant(X_Factor_4Q)
    
    X_Factor_4Q = X_Factor_4Q.reset_index(drop=True).dropna()
    
    X_Factor_4Q,y_re_4Q = X_Factor_4Q.align(y_re_4Q,join='inner',axis=0)
    
   # fit OLS and use HAC standar errors (Newy-West)

    model01_4Q = sm.OLS(y_re_4Q, X_Factor_4Q).fit(
                    cov_type='HAC', 
                    cov_kwds={'maxlags':4}  # You can adjust maxlags based on your data
                    )
    
   
    
    glsar_model_4Q = GLSAR(y_re_4Q, X_Factor_4Q,rho=1)
    
    results_glsare_4Q = glsar_model_4Q.iterative_fit(maxiter=10)
    
    
    
    print('4Q smoothed regressioncol is ',col,'\n')
    print(model01_4Q.summary()) 
    
    print('GLSAR_4Q smoothed regressioncol is \n',col)
    print(results_glsare_4Q.summary())
    
    # df_loading_realestate_4Q.loc[col,:] = np.append(model01_4Q.params[:].values, model01_4Q.rsquared_adj)
    
    return model01, model01_1Q, model01_2Q, model01_4Q, results_glsare_1Q, results_glsare_2Q,results_glsare_4Q
    
    


def load_factors(df_private = [], df_asset=[], factor_return =[], factor_return_full=[], start_date=[], end_date = [], ppp_list=None, verbose=True, t_stat = 2.5):
    """
    Estimate factor exposures with significance filtering.

    Parameters
    ----------
    df_private : DataFrame
        Private‑market returns.
    df_asset : DataFrame
        Public‑market returns.
    ppp_list : list[str], optional
        Asset columns to include; default all.
    verbose : bool, default True
        Print progress.
    t_stat : float, default 2.5
        Threshold for significance.

    Returns
    -------
    DataFrame
        Significant loadings per portfolio and factor.
    """
    df_loading = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                     + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_1Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_2Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_4Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_GLS1Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_GLS2Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_GLS4Q = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return.columns.to_list() + ['Adj. R-squared','Std.Err'])
    
    df_loading_lag = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                            + factor_return_full.columns.to_list() + ['Adj. R-squared','Std.Err'])
        
    df_loading_4Q_lag = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                                + factor_return_full.columns.to_list() + ['Adj. R-squared','Std.Err'])

    df_private = df_private.truncate(before = start_date, after = end_date) # make start and end date into parameters

    col_list = df_private.columns.to_list()
    col = col_list[0]

    model01, model01_1Q, model01_2Q, model01_4Q, \
     results_glsare_1Q, results_glsare_2Q, \
     results_glsare_4Q = running_regression(df_private, df_asset, factor_return, col, ppp_list,verbose=False)

    model01_lag, model01_1Q_lag, model01_2Q_lag, model01_4Q_lag, \
     results_glsare_1Q_lag, results_glsare_2Q_lag, \
     results_glsare_4Q_lag = running_regression(df_private, df_asset, factor_return_full, col, ppp_list,verbose=False)
    
    # selected factors, t statistic > 2.5
    selected_factors = list(model01.tvalues[model01.tvalues >= t_stat].index)
    selected_factors = [factor for factor in selected_factors if factor != "const"]

    model01_select, model01_1Q_select, model01_2Q_select, model01_4Q_select, \
     results_glsare_1Q_select, results_glsare_2Q_select, \
     results_glsare_4Q_select = running_regression(df_private, df_asset, factor_return_full[selected_factors], col, ppp_list,verbose=False)

    df_loading.loc[col,:] = np.append(np.append(model01.params[:].values, model01.rsquared_adj), model01.scale**0.5) 
    df_loading_1Q.loc[col,:] = np.append(np.append(model01_1Q.params[:].values, model01_1Q.rsquared_adj), model01_1Q.scale**0.5)
    df_loading_2Q.loc[col,:] = np.append(np.append(model01_2Q.params[:].values, model01_2Q.rsquared_adj), model01_2Q.scale**0.5)
    df_loading_4Q.loc[col,:] = np.append(np.append(model01_4Q.params[:].values, model01_4Q.rsquared_adj), model01_4Q.scale**0.5)
    df_loading_GLS1Q.loc[col,:] = np.append(np.append(results_glsare_1Q.params[:].values, results_glsare_1Q.rsquared_adj), results_glsare_1Q.scale**0.5)
    df_loading_GLS2Q.loc[col,:] = np.append(np.append(results_glsare_2Q.params[:].values, results_glsare_2Q.rsquared_adj), results_glsare_2Q.scale**0.5)
    df_loading_GLS4Q.loc[col,:] = np.append(np.append(results_glsare_4Q.params[:].values, results_glsare_4Q.rsquared_adj), results_glsare_4Q.scale**0.5)

    df_loading_lag.loc[col,:] = np.append(np.append(model01_lag.params[:].values, model01_lag.rsquared_adj), model01_lag.scale**0.5) 
    df_loading_4Q_lag.loc[col,:] = np.append(np.append(model01_4Q_lag.params[:].values, model01_4Q_lag.rsquared_adj), model01_4Q_lag.scale**0.5)

    df_loading['smoothing_type'] = 'unsmooth'

    df_loading= df_loading.set_index('smoothing_type', append=True)
        
    df_loading_1Q['smoothing_type'] = 'smooth_1Q'

    df_loading_1Q=df_loading_1Q.set_index('smoothing_type', append=True)

    df_loading_GLS1Q['smoothing_type'] = 'smooth_1Q_GLS'

    df_loading_GLS1Q=df_loading_GLS1Q.set_index('smoothing_type', append=True)
        
        
    df_loading_2Q['smoothing_type'] = 'smooth_2Q'

    df_loading_2Q=df_loading_2Q.set_index('smoothing_type', append=True)

    df_loading_GLS2Q['smoothing_type'] = 'smooth_2Q_GLS'

    df_loading_GLS2Q=df_loading_GLS2Q.set_index('smoothing_type', append=True)
        
        
    df_loading_4Q['smoothing_type'] = 'smooth_4Q'

    df_loading_4Q=df_loading_4Q.set_index('smoothing_type', append=True)
                
    df_loading_GLS4Q['smoothing_type'] = 'smooth_4Q_GLS'

    df_loading_GLS4Q=df_loading_GLS4Q.set_index('smoothing_type', append=True)
            
        
    df_loading_lag['smoothing_type'] = 'unsmooth_lag'

    df_loading_lag= df_loading_lag.set_index('smoothing_type', append=True)    
        
    df_loading_4Q_lag['smoothing_type'] = 'smooth_4Q_lag'

    df_loading_4Q_lag=df_loading_4Q_lag.set_index('smoothing_type', append=True)
            
    df_loading_select = pd.DataFrame(columns = ['Intercept'] + ppp_list 
                                                + factor_return_full[selected_factors].columns.to_list() + ['Adj. R-squared','Std.Err'])

    df_loading_select.loc[col,:] = np.append(np.append(model01_select.params[:].values, model01_select.rsquared_adj), model01_select.scale**0.5) 

    df_loading_select['smoothing_type'] = 'unsmooth_select'

    df_loading_select= df_loading_select.set_index('smoothing_type', append=True)

    return [df_loading, df_loading_1Q, df_loading_GLS1Q, df_loading_2Q, df_loading_GLS2Q, df_loading_4Q, df_loading_GLS4Q, df_loading_lag, df_loading_4Q_lag, df_loading_select]



