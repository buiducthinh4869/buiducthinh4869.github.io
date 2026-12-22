"""A small version of Stata's `sfi` Python module for python: blocks."""
import numpy as np

_ip = None


class Data:
    @staticmethod
    def getObsTotal():
        return _ip.data.n

    @staticmethod
    def getVarCount():
        return len(_ip.data.vars)

    @staticmethod
    def getVarName(i):
        return _ip.data.vars[i]

    @staticmethod
    def get(var=None, obs=None, selectvar=None, valuelabel=False, missingval=None):
        d = _ip.data
        vs = d.expand_varlist(var.split() if isinstance(var, str) else list(var)) if var is not None else list(d.vars)
        idx = np.arange(d.n) if obs is None else np.atleast_1d(obs)
        if selectvar:
            idx = idx[d.cols[d.resolve(selectvar)][idx] == 1]
        cols = [d.cols[v][idx].tolist() for v in vs]
        return cols[0] if len(vs) == 1 else [list(r) for r in zip(*cols)]

    @staticmethod
    def getAsDict(var=None, obs=None, selectvar=None, valuelabel=False, missingval=None):
        d = _ip.data
        vs = d.expand_varlist(var.split() if isinstance(var, str) else list(var)) if var is not None else list(d.vars)
        return {v: d.cols[v].tolist() for v in vs}

    @staticmethod
    def addVarDouble(name):
        _ip.data.add_var(name, np.full(_ip.data.n, np.nan), 'double')

    addVarFloat = addVarInt = addVarLong = addVarByte = addVarDouble

    @staticmethod
    def addVarStr(name, length):
        _ip.data.add_var(name, np.array([''] * _ip.data.n, dtype=object), f'str{length}')

    @staticmethod
    def store(var, obs, val, selectvar=None):
        d = _ip.data
        v = d.resolve(var) if isinstance(var, str) else d.vars[var]
        idx = np.arange(d.n) if obs is None else np.atleast_1d(obs)
        a = np.asarray(val, dtype=object if d.isstr(v) else float).ravel()
        c = d.cols[v].copy()
        c[idx] = a if a.size > 1 else a[0]
        d.set_col(v, c)

    @staticmethod
    def setObsTotal(n):
        _ip.data.set_obs(int(n))


class Macro:
    @staticmethod
    def getLocal(n):
        return _ip.locals.get(n, '')

    @staticmethod
    def setLocal(n, v):
        _ip.locals[n] = str(v)

    @staticmethod
    def getGlobal(n):
        return _ip.globals.get(n, '')

    @staticmethod
    def setGlobal(n, v):
        _ip.globals[n] = str(v)


class Scalar:
    @staticmethod
    def getValue(n):
        import re
        m = re.match(r'^([erc])\((\w+)\)$', n)
        return _ip.get_return(m.group(1), m.group(2)) if m else _ip.scalars.get(n)

    @staticmethod
    def setValue(n, v):
        _ip.scalars[n] = v if isinstance(v, str) else float(v)


class Matrix:
    @staticmethod
    def get(n):
        return _ip.get_matrix(n).a.tolist()

    @staticmethod
    def store(n, v):
        from .expr import Matrix as M
        _ip.matrices[n] = M(np.atleast_2d(np.asarray(v, float)))


class SFIToolkit:
    @staticmethod
    def stata(cmd, echo=False):
        _ip.dispatch(_ip.expand(cmd))

    @staticmethod
    def displayln(s):
        _ip.txt(str(s) + '\n')

    display = displayln
