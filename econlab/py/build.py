# Concatenate runtime parts into a single module source (used by tests and by the web worker build).
import os
HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ['mlrt.py', 'mlrt_lib.py', 'mlrt_plot.py', 'mlrt_ext.py', 'mlrt_sym.py', 'mlrt_stats.py', 'mlrt_dynare.py', 'mlrt_table.py', 'mlrt_ts.py', 'mlrt_dynest.py', 'mlrt_dyn2.py', 'mlrt_opt2.py', 'mlrt_htest.py', 'mlrt_dynsd.py', 'mlrt_dynopt.py', 'mlrt_occbin.py', 'mlrt_mom.py', 'mlrt_econ2.py', 'mlrt_oop.py', 'mlrt_data2.py', 'mlrt_dbg.py', 'mlrt_str.py', 'mlrt_int.py', 'mlrt_ctrl.py', 'mlrt_tb3.py', 'mlrt_ha.py', 'mlrt_xl.py', 'mlrt_lang.py', 'mlrt_fast.py', 'mlrt_more.py', 'mlrt_new.py', 'mlrt_num2.py', 'mlrt_stat2.py', 'mlrt_dyn3.py']
def source():
    return '\n'.join(open(os.path.join(HERE, p), encoding='utf-8').read() for p in PARTS)
if __name__ == '__main__':
    open(os.path.join(HERE, 'runtime.py'), 'w', encoding='utf-8').write(source())
    print('runtime.py written')
