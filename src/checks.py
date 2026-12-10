from src.style import *
NUMERIC=[]
def check_values(panel,actual,expected,source):
 actual=np.asarray(actual,dtype=float);expected=np.asarray(expected,dtype=float)
 assert actual.shape==expected.shape,(panel,actual.shape,expected.shape)
 assert np.array_equal(np.isnan(actual),np.isnan(expected))
 delta=float(np.max(np.abs(actual[np.isfinite(actual)]-expected[np.isfinite(expected)]))) if np.isfinite(actual).any() else 0.
 NUMERIC.append(dict(panel=panel,n_values=actual.size,max_abs_difference=delta,source=source))
 assert delta==0,(panel,delta)
