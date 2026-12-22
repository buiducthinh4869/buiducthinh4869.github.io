/* figures.js — render MATLAB-style figure descriptions (from mlrt_plot.py) with Plotly. */
/* global Plotly */
(function (root) {
  'use strict';

  const PARULA = [[0, '#3E26A8'], [0.1, '#4743E0'], [0.2, '#3B6CF9'], [0.3, '#2A91EC'], [0.4, '#1CAED4'], [0.5, '#24BFA2'],
    [0.6, '#6AC963'], [0.7, '#BCBE38'], [0.8, '#F4BA3C'], [0.9, '#F8DA2B'], [1, '#F9FB15']];
  const CMAPS = {
    parula: PARULA, jet: 'Jet', hot: 'Hot', gray: 'Greys', grey: 'Greys', bone: 'Greys', cool: [[0, '#00FFFF'], [1, '#FF00FF']],
    turbo: 'Turbo', viridis: 'Viridis', copper: [[0, '#000000'], [1, '#FFC77F']], spring: [[0, '#FF00FF'], [1, '#FFFF00']],
    summer: [[0, '#008066'], [1, '#FFFF66']], autumn: [[0, '#FF0000'], [1, '#FFFF00']], winter: [[0, '#0000FF'], [1, '#00FF80']],
    hsv: 'Rainbow', pink: 'Reds', redblue: 'RdBu', bwr: 'RdBu',
  };
  const FONT = { family: 'Helvetica, Arial, sans-serif', size: 11, color: '#262626' };
  const AXCOLOR = '#262626';

  function cmap(name) {
    if (Array.isArray(name)) {
      const n = name.length;
      if (n === 1) return [[0, name[0]], [1, name[0]]];
      return name.map((c, i) => [i / (n - 1), c]);
    }
    if (name === 'gray' || name === 'grey' || name === 'bone') return [[0, '#000'], [1, '#fff']];
    return CMAPS[name] || PARULA;
  }
  const symbolMap = {
    o: 'circle-open', '+': 'cross-thin-open', '*': 'asterisk-open', '.': 'circle', x: 'x-thin-open', s: 'square-open', d: 'diamond-open',
    '^': 'triangle-up-open', v: 'triangle-down-open', '<': 'triangle-left-open', '>': 'triangle-right-open', p: 'star-open', h: 'hexagram-open',
    square: 'square-open', diamond: 'diamond-open', pentagram: 'star-open', hexagram: 'hexagram-open',
  };
  function markerFor(tr, fallbackColor) {
    const m = tr.marker;
    if (!m) return null;
    let sym = symbolMap[m] || 'circle-open';
    let filled = !!tr.mfill || m === '.';
    if (filled) sym = sym.replace('-open', '');
    const size = m === '.' ? Math.max(3, (tr.msize || 6) * 0.6) : (tr.msize || 6);
    return { symbol: sym, size, color: filled ? (tr.mfill || fallbackColor) : fallbackColor, line: { color: tr.medge || fallbackColor, width: 1 } };
  }
  const dashMap = { solid: 'solid', dash: 'dash', dot: 'dot', dashdot: 'dashdot' };

  function domainFor(pos, nAxesRows) {
    if (!pos) return { x: [0.09, 0.95], y: [0.11, 0.9] };
    const [m, n, P] = pos;
    const rows = P.map(p => Math.floor((p - 1) / n));
    const cols = P.map(p => (p - 1) % n);
    const r0 = Math.min(...rows), r1 = Math.max(...rows) + 1;
    const c0 = Math.min(...cols), c1 = Math.max(...cols) + 1;
    const gx = n > 1 ? 0.075 : 0.07, gyTop = m > 1 ? 0.07 : 0.1, gyBot = m > 1 ? 0.075 : 0.11;
    const x0 = c0 / n + gx * (c0 === 0 ? 1.15 : 0.9), x1 = c1 / n - (c1 === n ? 0.03 : gx * 0.35);
    const y1 = 1 - r0 / m - gyTop, y0 = 1 - r1 / m + gyBot;
    return { x: [Math.max(0, x0), Math.min(1, x1)], y: [Math.max(0, y0), Math.min(1, y1)] };
  }

  function camera(view) {
    const az = (view ? view[0] : -37.5) * Math.PI / 180;
    const el = (view ? view[1] : 30) * Math.PI / 180;
    const r = 2.5;
    if (Math.abs(view ? view[1] : 30) >= 89.9) return { eye: { x: 0, y: -0.0001, z: r }, up: { x: 0, y: 1, z: 0 } };
    return { eye: { x: r * Math.sin(az) * Math.cos(el), y: -r * Math.cos(az) * Math.cos(el), z: r * Math.sin(el) }, up: { x: 0, y: 0, z: 1 } };
  }

  const legendPos = {
    northeast: { x: 0.98, y: 0.98, xa: 'right', ya: 'top' }, northwest: { x: 0.02, y: 0.98, xa: 'left', ya: 'top' },
    southeast: { x: 0.98, y: 0.02, xa: 'right', ya: 'bottom' }, southwest: { x: 0.02, y: 0.02, xa: 'left', ya: 'bottom' },
    north: { x: 0.5, y: 0.98, xa: 'center', ya: 'top' }, south: { x: 0.5, y: 0.02, xa: 'center', ya: 'bottom' },
    east: { x: 0.98, y: 0.5, xa: 'right', ya: 'middle' }, west: { x: 0.02, y: 0.5, xa: 'left', ya: 'middle' },
    best: { x: 0.98, y: 0.98, xa: 'right', ya: 'top' }, northeastoutside: { x: 1.02, y: 1, xa: 'left', ya: 'top' },
    eastoutside: { x: 1.02, y: 0.5, xa: 'left', ya: 'middle' }, southoutside: { x: 0.5, y: -0.18, xa: 'center', ya: 'top' },
    northoutside: { x: 0.5, y: 1.12, xa: 'center', ya: 'bottom' }, bestoutside: { x: 1.02, y: 1, xa: 'left', ya: 'top' },
  };

  function niceExtent(arr) {
    let lo = Infinity, hi = -Infinity;
    for (const v of arr) { if (v == null) continue; if (v < lo) lo = v; if (v > hi) hi = v; }
    return [lo, hi];
  }

  function build(fig) {
    const data = [];
    const layout = {
      font: FONT, paper_bgcolor: '#FFFFFF', plot_bgcolor: '#FFFFFF', showlegend: false,
      margin: { l: 10, r: 10, t: fig.sgtitle ? 40 : 18, b: 10 }, shapes: [], annotations: [], hovermode: 'closest',
    };
    if (fig.sgtitle) layout.title = { text: fig.sgtitle, font: { size: 14, color: AXCOLOR }, x: 0.5, y: 0.985 };
    let barmode = null;
    const nAx = fig.axes.length;
    fig.axes.forEach((ax, i) => {
      const k = i + 1;
      const xa = k === 1 ? 'xaxis' : 'xaxis' + k;
      const ya = k === 1 ? 'yaxis' : 'yaxis' + k;
      const xr = k === 1 ? 'x' : 'x' + k;
      const yr = k === 1 ? 'y' : 'y' + k;
      const sc = k === 1 ? 'scene' : 'scene' + k;
      const lg = k === 1 ? 'legend' : 'legend' + k;
      const dom = domainFor(ax.pos, nAx);
      if (ax.colorbar) { const w = dom.x[1] - dom.x[0]; dom.x = [dom.x[0], dom.x[1] - Math.min(0.09, 0.16 * w)]; }
      const fs = ax.fontsize || 11;
      const is3d = ax.is3d;
      const isPie = ax.traces.some(t => t.t === 'pie');
      let colorbarDone = false;
      const anyLegend = ax.legend === true;
      if (ax.xdate && !ax._xdateDone) {
        const iso = (v) => (v == null || !isFinite(v)) ? null : new Date(Math.round(v * 86400000)).toISOString().replace('T', ' ').replace(/(\.000)?Z$/, '').replace(/ 00:00:00$/, '');
        for (const t of ax.traces) if (Array.isArray(t.x)) t.x = t.x.map(iso);
        if (ax.xlim) ax.xlim = ax.xlim.map(iso);
        ax._xdateDone = true;
      }

      const firstTrace = data.length;
      for (const tr of ax.traces) {
        if (tr.hidden) continue;
        const base = is3d ? { scene: sc } : { xaxis: xr, yaxis: (ax.yy && tr.y2) ? 'y' + (k + 50) : yr };
        const showLeg = anyLegend && tr.legendable && tr.showlegend !== false && !!tr.name;
        const common = Object.assign({ name: tr.name || '', showlegend: showLeg, legend: lg, hoverlabel: { namelength: -1 } }, base);
        switch (tr.t) {
          case 'line': {
            const mk = markerFor(tr, tr.color);
            const hasLine = tr.dash !== null && tr.dash !== undefined;
            const t = Object.assign({}, common, {
              type: 'scatter', x: tr.x, y: tr.y, mode: (hasLine ? 'lines' : '') + (mk ? (hasLine ? '+markers' : 'markers') : ''),
              line: { color: tr.color, width: tr.width || 1.5, dash: dashMap[tr.dash] || 'solid', shape: tr.shape || 'linear' },
            });
            if (!t.mode) t.mode = 'lines';
            if (mk) t.marker = mk;
            if (tr.errlo) t.error_y = { type: 'data', array: tr.errhi, arrayminus: tr.errlo, color: tr.color, thickness: 1, width: 4 };
            data.push(t); break;
          }
          case 'line3': {
            const mk = markerFor(tr, tr.color);
            const hasLine = tr.dash !== null && tr.dash !== undefined;
            const t = Object.assign({}, common, { type: 'scatter3d', x: tr.x, y: tr.y, z: tr.z, mode: (hasLine ? 'lines' : '') + (mk ? (hasLine ? '+markers' : 'markers') : '') || 'lines', line: { color: tr.color, width: (tr.width || 1.5) * 2 } });
            if (mk) t.marker = Object.assign(mk, { size: mk.size * 0.6 });
            data.push(t); break;
          }
          case 'scatter': case 'scatter3': {
            const sym = (symbolMap[tr.marker] || 'circle-open');
            const filled = tr.filled || tr.marker === '.';
            const m = { symbol: filled ? sym.replace('-open', '') : sym, size: tr.msize, line: { width: 1 } };
            if (tr.cvals) {
              m.color = tr.cvals; m.colorscale = cmap(ax.colormap);
              if (!filled) { m.line = { color: tr.cvals, colorscale: cmap(ax.colormap), width: 1 }; m.symbol = sym; }
              if (ax.colorbar && !colorbarDone) { m.showscale = true; colorbarDone = true; m.colorbar = { x: dom.x[1] + 0.012, xanchor: 'left', y: (dom.y[0] + dom.y[1]) / 2, len: dom.y[1] - dom.y[0], thickness: 12 }; }
            } else { m.color = tr.color; m.line.color = tr.color; }
            const t = Object.assign({}, common, { type: tr.t === 'scatter3' ? 'scatter3d' : 'scatter', x: tr.x, y: tr.y, mode: 'markers', marker: m });
            if (tr.t === 'scatter3') { t.z = tr.z; t.marker.size = (tr.msize || 6) * 0.7; }
            data.push(t); break;
          }
          case 'surface': {
            const t = Object.assign({}, common, { type: 'surface', x: tr.x, y: tr.y, z: tr.z, colorscale: cmap(tr.colormap || ax.colormap), showscale: !!ax.colorbar && !colorbarDone, lighting: { ambient: 0.9, diffuse: 0.3, specular: 0.05 } });
            if (t.showscale) { colorbarDone = true; t.colorbar = { x: dom.x[1] + 0.012, xanchor: 'left', len: dom.y[1] - dom.y[0], y: (dom.y[0] + dom.y[1]) / 2, thickness: 12 }; }
            if (ax.clim) { t.cmin = ax.clim[0]; t.cmax = ax.clim[1]; }
            if (tr.mesh) { t.opacity = 1; t.surfacecolor = tr.z; t.colorscale = [[0, '#FFFFFF'], [1, '#FFFFFF']]; t.showscale = false; t.lighting = { ambient: 1 }; }
            data.push(t);
            const shading = tr.shading || (tr.edge === 'none' ? 'flat' : 'faceted');
            if (shading === 'faceted' || tr.mesh) data.push(...wireframe(tr, sc, tr.mesh ? cmap(tr.colormap || ax.colormap) : null));
            break;
          }
          case 'contour': {
            const z = tr.z;
            const t = Object.assign({}, common, { type: 'contour', x: tr.x, y: tr.y, z, colorscale: cmap(tr.colormap || ax.colormap), showscale: !!ax.colorbar && !colorbarDone, line: { width: tr.width || 1 } });
            if (t.showscale) { colorbarDone = true; t.colorbar = { x: dom.x[1] + 0.012, xanchor: 'left', len: dom.y[1] - dom.y[0], y: (dom.y[0] + dom.y[1]) / 2, thickness: 12 }; }
            const c = { coloring: tr.fill ? 'fill' : 'lines', showlabels: !!tr.showtext };
            if (tr.levels && tr.levels.length) {
              const L = tr.levels.filter(v => v != null);
              const lo = Math.min(...L), hi = Math.max(...L);
              const size = L.length > 1 && hi > lo ? (hi - lo) / (L.length - 1) : 1;
              Object.assign(c, { start: lo, end: hi, size });
              t.autocontour = false;
            } else if (tr.ncontours) { t.ncontours = tr.ncontours; t.autocontour = true; }
            else { t.ncontours = 10; }
            if (tr.linecolor) { c.coloring = tr.fill ? 'fill' : 'none'; t.line.color = tr.linecolor; t.showscale = false; }
            t.contours = c;
            data.push(t); break;
          }
          case 'heatmap': {
            const t = Object.assign({}, common, { type: 'heatmap', x: tr.x, y: tr.y, z: tr.z, colorscale: cmap(tr.colormap || ax.colormap), showscale: !!ax.colorbar });
            if (ax.clim) { t.zmin = ax.clim[0]; t.zmax = ax.clim[1]; }
            data.push(t); break;
          }
          case 'quiver': {
            const xs = [], ys = [];
            for (let q = 0; q < tr.x.length; q++) {
              const x = tr.x[q], y = tr.y[q], u = tr.u[q], v = tr.v[q];
              if (x == null || y == null || u == null || v == null) continue;
              const x2 = x + u, y2 = y + v;
              xs.push(x, x2, null); ys.push(y, y2, null);
              const L = Math.hypot(u, v);
              if (L > 0) {
                const hl = 0.3 * L, ang = Math.atan2(v, u), a1 = ang + Math.PI * 0.85, a2 = ang - Math.PI * 0.85;
                xs.push(x2, x2 + hl * Math.cos(a1), null, x2, x2 + hl * Math.cos(a2), null);
                ys.push(y2, y2 + hl * Math.sin(a1), null, y2, y2 + hl * Math.sin(a2), null);
              }
            }
            data.push(Object.assign({}, common, { type: 'scatter', x: xs, y: ys, mode: 'lines', line: { color: tr.color, width: tr.width || 1 }, hoverinfo: 'skip' }));
            break;
          }
          case 'bar': {
            const t = Object.assign({}, common, { type: 'bar', marker: { color: tr.color, line: { color: tr.edge || '#000000', width: 0.5 } } });
            if (tr.horiz) { t.orientation = 'h'; t.x = tr.y; t.y = tr.x; } else { t.x = tr.x; t.y = tr.y; }
            if (!tr.group) t.width = tr.width;
            barmode = tr.stacked ? 'relative' : (tr.group ? 'group' : (barmode || 'overlay'));
            data.push(t); break;
          }
          case 'hist': {
            const e = tr.edges, centers = [], widths = [];
            for (let q = 0; q + 1 < e.length; q++) { centers.push((e[q] + e[q + 1]) / 2); widths.push(e[q + 1] - e[q]); }
            if (tr.stairs) {
              const xs = [], ys = [];
              for (let q = 0; q < centers.length; q++) { xs.push(e[q], e[q + 1]); ys.push(tr.y[q], tr.y[q]); }
              data.push(Object.assign({}, common, { type: 'scatter', x: xs, y: ys, mode: 'lines', line: { color: tr.color, width: 1.5 } }));
            } else {
              data.push(Object.assign({}, common, { type: 'bar', x: centers, y: tr.y, width: widths, marker: { color: tr.color, opacity: tr.alpha, line: { color: tr.edge || '#000000', width: 0.6 } } }));
              barmode = barmode || 'overlay';
            }
            break;
          }
          case 'area': data.push(Object.assign({}, common, { type: 'scatter', x: tr.x, y: tr.y, mode: 'lines', fill: 'tozeroy', fillcolor: tr.color, line: { color: '#000000', width: 0.5 }, opacity: tr.alpha })); break;
          case 'fill': data.push(Object.assign({}, common, { type: 'scatter', x: tr.x, y: tr.y, mode: 'lines', fill: 'toself', fillcolor: hexA(tr.color, tr.alpha), line: { color: tr.edge === 'none' ? 'rgba(0,0,0,0)' : (tr.edge || '#000000'), width: 0.5 } })); break;
          case 'mesh3': data.push(Object.assign({}, common, { type: 'mesh3d', x: tr.x, y: tr.y, z: tr.z, i: tr.x.map((_, q) => q).filter(q => q % 3 === 0), j: tr.x.map((_, q) => q).filter(q => q % 3 === 1), k: tr.x.map((_, q) => q).filter(q => q % 3 === 2), color: tr.color, opacity: tr.alpha == null ? 1 : tr.alpha, flatshading: true })); break;
          case 'stem': {
            const xs = [], ys = [];
            tr.x.forEach((x, q) => { xs.push(x, x, null); ys.push(0, tr.y[q], null); });
            data.push(Object.assign({}, common, { type: 'scatter', x: xs, y: ys, mode: 'lines', line: { color: tr.color, width: 1 }, hoverinfo: 'skip', showlegend: false }));
            data.push(Object.assign({}, common, { type: 'scatter', x: tr.x, y: tr.y, mode: 'markers', marker: { symbol: tr.filled ? 'circle' : 'circle-open', size: 6, color: tr.color } }));
            break;
          }
          case 'pie': {
            data.push({ type: 'pie', values: tr.values, labels: tr.labels || tr.values.map((v, q) => String(q + 1)), domain: { x: dom.x, y: dom.y }, sort: false, direction: 'counterclockwise', textinfo: tr.labels ? 'label' : 'percent', marker: { colors: PARULA.map(p => p[1]).filter((_, q) => q % 2 === 0) } });
            break;
          }
          case 'refline': {
            const isX = tr.kind === 'x';
            layout.shapes.push({
              type: 'line', xref: isX ? xr : xr + ' domain', yref: isX ? yr + ' domain' : yr,
              x0: isX ? tr.v : 0, x1: isX ? tr.v : 1, y0: isX ? 0 : tr.v, y1: isX ? 1 : tr.v,
              line: { color: tr.color, width: tr.width || 1, dash: dashMap[tr.dash] || 'solid' },
            });
            if (tr.label) layout.annotations.push({ text: tr.label, xref: isX ? xr : xr + ' domain', yref: isX ? yr + ' domain' : yr, x: isX ? tr.v : 0.99, y: isX ? 0.98 : tr.v, showarrow: false, xanchor: 'right', yanchor: isX ? 'top' : 'bottom', textangle: isX ? -90 : 0, font: { size: fs - 1, color: tr.color } });
            if (showLeg) data.push(Object.assign({}, common, { type: 'scatter', x: [null], y: [null], mode: 'lines', line: { color: tr.color, width: tr.width || 1, dash: dashMap[tr.dash] || 'solid' }, hoverinfo: 'skip' }));
            break;
          }
          case 'box': data.push(Object.assign({}, common, { type: 'box', y: tr.y, x0: tr.x0, name: tr.name, marker: { color: tr.color }, line: { color: tr.color } })); break;
        }
      }

      if (ax.cblabel) for (const d of data.slice(firstTrace)) {
        const o = d.marker && d.marker.showscale ? d.marker : d;
        if (o.showscale) o.colorbar = Object.assign({}, o.colorbar, { title: { text: ax.cblabel, side: 'right', font: { size: fs } } });
      }
      if (isPie) {
        if (ax.title) layout.annotations.push({ text: '<b>' + ax.title + '</b>', x: (dom.x[0] + dom.x[1]) / 2, y: dom.y[1] + 0.01, xref: 'paper', yref: 'paper', showarrow: false, yanchor: 'bottom', font: { size: fs + 1 } });
        return;
      }

      // axes styling
      const axisStyle = (title, range, type, log, ticks, ticklabels, showGrid, lab) => {
        const a = {
          title: { text: title || '', font: { size: (lab && ax[lab + 'fs']) || fs, color: (lab && ax[lab + 'color']) || AXCOLOR }, standoff: 6 }, showline: !ax.axisoff, linecolor: AXCOLOR, linewidth: 1,
          mirror: ax.box ? 'ticks' : false, ticks: ax.axisoff ? '' : 'inside', ticklen: 4, tickcolor: AXCOLOR, zeroline: false,
          showgrid: !!showGrid, gridcolor: '#E3E3E3', gridwidth: 1, tickfont: { size: fs - 1, color: AXCOLOR }, automargin: true,
          showticklabels: !ax.axisoff, visible: !ax.axisoff || true,
        };
        if (ax.minorgrid) a.minor = { showgrid: true, gridcolor: '#F2F2F2' };
        if (log) a.type = 'log';
        if (range && range[0] != null && range[1] != null) a.range = log ? [Math.log10(range[0]), Math.log10(range[1])] : range;
        else if (range && (range[0] != null || range[1] != null)) a.autorange = range[0] == null ? 'min' : 'max';
        if (ticks) { a.tickvals = ticks; a.tickmode = 'array'; if (ticklabels) a.ticktext = ticklabels; }
        else if (ticklabels) a.ticktext = ticklabels;
        return a;
      };

      if (is3d) {
        layout[sc] = {
          domain: { x: dom.x, y: dom.y }, camera: camera(ax.view), aspectmode: ax.equal ? 'data' : 'manual', aspectratio: { x: 1, y: 1, z: 0.8 },
          xaxis: Object.assign(axisStyle(ax.xlabel, ax.xlim, null, ax.xscale === 'log', ax.xticks, ax.xticklabels, ax.grid !== false, 'xlabel'), { showbackground: true, backgroundcolor: '#FFFFFF', gridcolor: '#DCDCDC', showspikes: false }),
          yaxis: Object.assign(axisStyle(ax.ylabel, ax.ylim, null, ax.yscale === 'log', ax.yticks, ax.yticklabels, ax.grid !== false, 'ylabel'), { showbackground: true, backgroundcolor: '#FFFFFF', gridcolor: '#DCDCDC', showspikes: false }),
          zaxis: Object.assign(axisStyle(ax.zlabel, ax.zlim, null, false, null, null, ax.grid !== false, 'zlabel'), { showbackground: true, backgroundcolor: '#FFFFFF', gridcolor: '#DCDCDC', showspikes: false }),
        };
        for (const key of ['xaxis', 'yaxis', 'zaxis']) { delete layout[sc][key].mirror; delete layout[sc][key].automargin; delete layout[sc][key].minor; layout[sc][key].ticks = 'outside'; }
      } else {
        layout[xa] = Object.assign(axisStyle(ax.xlabel, ax.xlim, null, ax.xscale === 'log', ax.xticks, ax.xticklabels, ax.grid, 'xlabel'), { domain: dom.x, anchor: yr });
        if (ax.xdate) layout[xa].type = 'date';
        layout[ya] = Object.assign(axisStyle(ax.ylabel, ax.ylim, null, ax.yscale === 'log', ax.yticks, ax.yticklabels, ax.grid, 'ylabel'), { domain: dom.y, anchor: xr });
        if (ax.ydir === 'reverse') layout[ya].autorange = 'reversed';
        if (ax.yy) {
          // yyaxis: left axis blue, right axis orange, as in MATLAB
          const L = '#0072BD', R = '#D95319';
          Object.assign(layout[ya], { color: L, linecolor: L, tickfont: Object.assign({}, layout[ya].tickfont || {}, { color: L }) });
          if (layout[ya].mirror) layout[ya].mirror = false;
          layout['yaxis' + (k + 50)] = Object.assign(axisStyle(ax.ylabel2 || '', ax.ylim2, null, false, null, null, false),
            { overlaying: yr, side: 'right', anchor: xr, domain: dom.y, color: R, linecolor: R, showgrid: false, mirror: false });
        }
        if (ax.equal) { layout[ya].scaleanchor = xr; layout[ya].scaleratio = 1; }
        if (ax.tight) { layout[xa].autorange = true; layout[ya].autorange = layout[ya].autorange || true; }
        // MATLAB pads y slightly for line plots? keep Plotly defaults
        const xt = ax.traces.filter(t => t.t !== 'refline');
        if (!ax.xlim && !ax.xdate && xt.length && xt.every(t => t.t === 'line' || t.t === 'area')) {
          // MATLAB: x limits fit the data exactly for line plots
          let lo = Infinity, hi = -Infinity;
          for (const t of xt) { const e = niceExtent(t.x); lo = Math.min(lo, e[0]); hi = Math.max(hi, e[1]); }
          if (isFinite(lo) && isFinite(hi) && hi > lo && ax.xscale !== 'log') layout[xa].range = [lo, hi];
        }
        for (const sh of ax.shapes) {
          const isX = sh.kind === 'x';
          layout.shapes.push({
            type: 'line', xref: isX ? xr : xr + ' domain', yref: isX ? yr + ' domain' : yr,
            x0: isX ? sh.v : 0, x1: isX ? sh.v : 1, y0: isX ? 0 : sh.v, y1: isX ? 1 : sh.v,
            line: { color: sh.color, width: sh.width || 1, dash: dashMap[sh.dash] || 'solid' },
          });
          if (sh.label) layout.annotations.push({ text: sh.label, xref: isX ? xr : xr + ' domain', yref: isX ? yr + ' domain' : yr, x: isX ? sh.v : 0.99, y: isX ? 0.98 : sh.v, showarrow: false, xanchor: isX ? 'right' : 'right', yanchor: isX ? 'top' : 'bottom', textangle: isX ? -90 : 0, font: { size: fs - 1, color: sh.color } });
        }
        for (const tx of ax.texts) layout.annotations.push({ text: tx.text, x: tx.x, y: tx.y, xref: xr, yref: yr, showarrow: false, xanchor: tx.halign === 'center' ? 'center' : (tx.halign === 'right' ? 'right' : 'left'), font: { size: tx.size || fs, color: tx.color } });
      }
      if (ax.title || ax.subtitle) {
        const txt = (ax.title ? '<b>' + ax.title + '</b>' : '') + (ax.subtitle ? '<br><span style="font-size:' + (fs - 1) + 'px">' + ax.subtitle + '</span>' : '');
        layout.annotations.push({ text: txt, x: (dom.x[0] + dom.x[1]) / 2, y: dom.y[1] + (is3d ? -0.01 : 0.012), xref: 'paper', yref: 'paper', showarrow: false, yanchor: 'bottom', font: { size: ax.titlefs || fs + 1, color: ax.titlecolor || AXCOLOR } });
      }
      if (anyLegend) {
        const lp = legendPos[ax.legendloc] || legendPos.northeast;
        const W = dom.x[1] - dom.x[0], H = dom.y[1] - dom.y[0];
        layout[lg] = {
          x: dom.x[0] + lp.x * W, y: dom.y[0] + lp.y * H, xanchor: lp.xa, yanchor: lp.ya, bgcolor: 'rgba(255,255,255,0.95)',
          bordercolor: AXCOLOR, borderwidth: ax.legendbox === false ? 0 : 0.6, font: { size: ax.legendfs || fs - 1 }, orientation: ax.legendorient === 'horizontal' ? 'h' : 'v',
        };
        layout.showlegend = true;
      }
    });
    if (barmode) { layout.barmode = barmode; layout.bargap = 0.2; }
    return { data, layout };
  }

  function hexA(hex, a) {
    if (!hex || hex[0] !== '#' || a == null || a >= 1) return hex;
    const r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
    return `rgba(${r},${g},${b},${a})`;
  }

  function wireframe(tr, sc, colorscale) {
    const X = tr.x, Y = tr.y, Z = tr.z;
    const nr = Z.length, nc = Z[0] ? Z[0].length : 0;
    if (!nr || !nc || nr * nc > 160 * 160) return [];
    const get = (A, i, j, isX) => {
      if (!Array.isArray(A[0])) return isX ? A[j] : A[i];
      return A[i][j];
    };
    let zmin = Infinity, zmax = -Infinity;
    for (const row of Z) for (const v of row) { if (v == null) continue; if (v < zmin) zmin = v; if (v > zmax) zmax = v; }
    const lift = isFinite(zmax - zmin) ? (zmax - zmin) * 0.004 : 0;
    const xs = [], ys = [], zs = [];
    const stepR = Math.max(1, Math.floor(nr / 60)), stepC = Math.max(1, Math.floor(nc / 60));
    for (let i = 0; i < nr; i += stepR) { for (let j = 0; j < nc; j++) { xs.push(get(X, i, j, true)); ys.push(get(Y, i, j, false)); zs.push(Z[i][j] == null ? null : Z[i][j] + lift); } xs.push(null); ys.push(null); zs.push(null); }
    for (let j = 0; j < nc; j += stepC) { for (let i = 0; i < nr; i++) { xs.push(get(X, i, j, true)); ys.push(get(Y, i, j, false)); zs.push(Z[i][j] == null ? null : Z[i][j] + lift); } xs.push(null); ys.push(null); zs.push(null); }
    const line = colorscale ? { color: zs.map(v => v == null ? 0 : v), colorscale, width: 2 } : { color: 'rgba(20,20,20,0.75)', width: 1.5 };
    return [{ type: 'scatter3d', mode: 'lines', x: xs, y: ys, z: zs, scene: sc, line, hoverinfo: 'skip', showlegend: false, connectgaps: false }];
  }

  const config = {
    responsive: false, displaylogo: false, scrollZoom: false,
    modeBarButtonsToRemove: ['select2d', 'lasso2d', 'autoScale2d', 'toggleSpikelines', 'hoverCompareCartesian', 'hoverClosestCartesian'],
    toImageButtonOptions: { format: 'png', scale: 2 },
  };

  function render(fig, el) {
    const { data, layout } = build(fig);
    return Plotly.react(el, data, layout, config);
  }

  root.MFigures = { render, build };
})(typeof self !== 'undefined' ? self : this);
