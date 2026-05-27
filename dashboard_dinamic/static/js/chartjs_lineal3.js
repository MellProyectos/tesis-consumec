(() => {
  "use strict";

  const API_BASE = "/api/datos-tiempo-real";
  const CHART_CANVAS_ID = "chart_equipo_linear";
  const FECHA_INPUT_ID = "fecha-linea";
  const DISPOSITIVO_SELECT_ID = "seleccion_dispositivo";

  let combinedChart = null;
  let autoRefreshTimer = null;
  let zoomLevel = 0; 
  let visibleStartHour = 0;
  let currentSelectedDate = null;
  let currentSelectedDeviceId = null;
  let lastApiPayload = null;
  let currentScaleFactor = 1;
  let currentScaleExponent = null;
  let selectedDatasets = new Set();
  let emptyMessageEl = null;

 
  let originalDataPoints = new Map(); 

  const palette = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
    "#9467bd", "#8c564b", "#e377c2", "#7f7f7f",
    "#bcbd22", "#17becf"
  ];

  function limpiarNombreParametro(labelOriginal) {
    if (!labelOriginal) return "";
    const partes = labelOriginal.split(" - ");
    if (partes.length > 1) {
      return partes.slice(1).join(" - ");
    }
    return labelOriginal;
  }

  function normalizarValorSeguro(valor) {
    if (valor === null || valor === undefined) return 0;
    if (typeof valor === "string") {
      valor = valor.replace(",", ".");
    }
    const n = Number(valor);
    if (!Number.isFinite(n)) return 0;
    return n;
  }

  function pad2(n) {
    return String(Math.trunc(n)).padStart(2, "0");
  }

  function horaDecimalDesdeHora(hora) {
    if (!hora || typeof hora !== "string") return 0;
    const partes = hora.split(":").map(v => Number(v));
    const h = Number.isFinite(partes[0]) ? partes[0] : 0;
    const m = Number.isFinite(partes[1]) ? partes[1] : 0;
    const s = Number.isFinite(partes[2]) ? partes[2] : 0;
    return h + (m / 60) + (s / 3600);
  }

  function horaDesdeDecimal(decimal) {
    const totalSegundos = Math.max(0, Math.min(24 * 3600, Math.round(decimal * 3600)));
    const h = Math.floor(totalSegundos / 3600);
    const m = Math.floor((totalSegundos % 3600) / 60);
    const s = totalSegundos % 60;
    return `${pad2(h)}:${pad2(m)}:${pad2(s)}`;
  }

  function formatearEtiquetaHoraEjeX(value) {
    const h = Math.round(value);
    if (Math.abs(value - h) < 0.0001) {
      return `${pad2(h)}:00`;
    }
    return "";
  }

  function obtenerTextoDispositivoSeleccionado() {
    const select = document.getElementById(DISPOSITIVO_SELECT_ID);
    const optionText = select && select.selectedOptions && select.selectedOptions[0]
      ? (select.selectedOptions[0].textContent || "")
      : "";
    const apiTipo = [
      lastApiPayload?.tipo_dispositivo,
      lastApiPayload?.dispositivo_tipo,
      lastApiPayload?.dispositivo?.tipo,
      lastApiPayload?.dispositivo?.type,
      lastApiPayload?.tipo,
      currentSelectedDeviceId
    ].filter(v => v !== null && v !== undefined).join(" ");
    return `${optionText} ${apiTipo}`.trim();
  }

  function esRTU() {
    const texto = obtenerTextoDispositivoSeleccionado();
    return /(^|\b)rtu(\b|$)/i.test(texto);
  }

  function calcularEscalaRTU(datasetsProcesados) {
    const valores = [];
    for (const ds of datasetsProcesados || []) {
      for (const p of (ds.data || [])) {
        const y = normalizarValorSeguro(p.y);
        if (Number.isFinite(y)) valores.push(y);
      }
    }
    if (!valores.length) {
      return { stepSize: undefined, suggestedMin: undefined, suggestedMax: undefined };
    }
    const min = Math.min(...valores);
    const max = Math.max(...valores);
    const rango = max - min;
    let stepSize;
    if (rango <= 10) stepSize = 1;
    else if (rango <= 50) stepSize = 5;
    else if (rango <= 100) stepSize = 10;
    else if (rango <= 500) stepSize = 50;
    else stepSize = Math.max(1, Math.ceil(rango / 10));
    const suggestedMin = Math.floor(min / stepSize) * stepSize;
    const suggestedMax = Math.ceil(max / stepSize) * stepSize;
    return { stepSize, suggestedMin, suggestedMax };
  }

  function formatearValorTooltip(valor, esEscalado = false, exponenteEscala = null) {
    let v = normalizarValorSeguro(valor);
    if (esRTU()) return Number(v.toFixed(4)).toString();
    if (esEscalado && Number.isFinite(exponenteEscala) && exponenteEscala !== null) {
      const factor = Math.pow(10, exponenteEscala);
      if (factor !== 0) v = v / factor;
    }
    if (Math.abs(v) >= 1000 || (Math.abs(v) > 0 && Math.abs(v) < 0.001)) {
      return v.toExponential(4);
    }
    return Number(v.toFixed(4)).toString();
  }

  function esHoy(fechaStr) {
    if (!fechaStr) return false;
    const hoy = new Date();
    const hoyStr = `${hoy.getFullYear()}-${pad2(hoy.getMonth() + 1)}-${pad2(hoy.getDate())}`;
    return fechaStr === hoyStr;
  }

  function obtenerColor(index) {
    return palette[index % palette.length];
  }

  function asegurarControles() {
    const canvas = document.getElementById(CHART_CANVAS_ID);
    if (!canvas) return null;
    const contenedorCanvas = canvas.parentElement;
    if (!contenedorCanvas) return null;

    let wrapper = document.getElementById("chartjs-lineal-wrapper");
    if (!wrapper) {
      wrapper = document.createElement("div");
      wrapper.id = "chartjs-lineal-wrapper";
      wrapper.style.display = "grid";
      wrapper.style.gridTemplateColumns = "1fr auto";
      wrapper.style.gap = "12px";
      wrapper.style.alignItems = "start";
      wrapper.style.marginTop = "0px";
      const parent = contenedorCanvas.parentElement;
      if (parent) {
        parent.insertBefore(wrapper, contenedorCanvas);
        wrapper.appendChild(contenedorCanvas);
      }
    }

    let panel = document.getElementById("chartjs-lineal-panel");
    if (!panel) {
      panel = document.createElement("div");
      panel.id = "chartjs-lineal-panel";
      panel.style.minWidth = "90px";
      panel.style.maxWidth = "150px";
      panel.style.maxHeight = "300px";
      panel.style.border = "1px solid #d0d7de";
      panel.style.borderRadius = "12px";
      panel.style.padding = "12px";
      panel.style.background = "#fff";
      panel.style.boxShadow = "0 4px 16px rgba(0,0,0,0.06)";
      panel.style.fontFamily = "inherit";
      panel.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px;">
          <strong style="font-size:18px;">Leyenda</strong>
          <button id="btn-toggle-leyenda-lineal" type="button" style="border:1px solid #cbd5e1; background:#f8fafc; border-radius:8px; padding:4px 8px; cursor:pointer;">Ocultar</button>
        </div>
        <div id="leyenda-lineal-body">
          <div id="leyenda-lineal-list" style="display:grid; gap:6px; margin-bottom:10px; max-height:160px; overflow-y:auto; font-size:15px;"></div>
          <div id="leyenda-lineal-scale" style="font-size:12px; color:#475569; margin-bottom:6px;"></div>
          <div id="leyenda-lineal-refresh" style="font-size:12px; color:#475569;"></div>
        </div>
        <hr style="margin:12px 0; border:none; border-top:1px solid #e2e8f0;">
        <div style="display:grid; gap:8px;">
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button id="zoom-out-btn" type="button" style="border:1px solid #cbd5e1; background:#f8fafc; border-radius:8px; padding:6px 10px; cursor:pointer;">-</button>
            <button id="zoom-in-btn" type="button" style="border:1px solid #cbd5e1; background:#f8fafc; border-radius:8px; padding:6px 10px; cursor:pointer;">+</button>
            <button id="zoom-reset-btn" type="button" style="border:1px solid #cbd5e1; background:#f8fafc; border-radius:8px; padding:6px 10px; cursor:pointer;">Reset</button>
          </div>
          <div id="zoom-slider-wrap" style="display:none;">
            <input id="zoom-slider" type="range" min="0" max="0" step="0.01" value="0" style="width:50%;">
          </div>
        </div>
      `;
      if (wrapper) wrapper.appendChild(panel);

      const canvas = document.getElementById(CHART_CANVAS_ID);
      if (canvas && !emptyMessageEl) {
        const wrapper = canvas.parentElement;
        wrapper.style.position = "relative";
        emptyMessageEl = document.createElement("div");
        emptyMessageEl.style.position = "absolute";
        emptyMessageEl.style.inset = "0";
        emptyMessageEl.style.display = "none";
        emptyMessageEl.style.alignItems = "center";
        emptyMessageEl.style.justifyContent = "center";
        emptyMessageEl.style.background = "rgba(255,255,255,0.65)";
        emptyMessageEl.style.color = "#475569";
        emptyMessageEl.style.fontSize = "14px";
        emptyMessageEl.style.pointerEvents = "none";
        emptyMessageEl.innerText = "Seleccione un parámetro para visualizar";
        wrapper.appendChild(emptyMessageEl);
      }
    }

    const toggleBtn = document.getElementById("btn-toggle-leyenda-lineal");
    const body = document.getElementById("leyenda-lineal-body");
    if (toggleBtn && body && !toggleBtn.dataset.bound) {
      toggleBtn.dataset.bound = "1";
      toggleBtn.addEventListener("click", () => {
        const hidden = body.style.display === "none";
        body.style.display = hidden ? "" : "none";
        toggleBtn.textContent = hidden ? "Ocultar" : "Mostrar";
      });
    }

    const zoomOutBtn = document.getElementById("zoom-out-btn");
    const zoomInBtn = document.getElementById("zoom-in-btn");
    const zoomResetBtn = document.getElementById("zoom-reset-btn");
    const zoomSlider = document.getElementById("zoom-slider");
    if (zoomOutBtn && !zoomOutBtn.dataset.bound) {
      zoomOutBtn.dataset.bound = "1";
      zoomOutBtn.addEventListener("click", () => {
        zoomLevel = Math.max(0, zoomLevel - 1);
        aplicarZoom();
      });
    }
    if (zoomInBtn && !zoomInBtn.dataset.bound) {
      zoomInBtn.dataset.bound = "1";
      zoomInBtn.addEventListener("click", () => {
        zoomLevel = Math.min(3, zoomLevel + 1);
        aplicarZoom();
      });
    }
    if (zoomResetBtn && !zoomResetBtn.dataset.bound) {
      zoomResetBtn.dataset.bound = "1";
      zoomResetBtn.addEventListener("click", () => {
        zoomLevel = 0;
        visibleStartHour = 0;
        aplicarZoom();
      });
    }
    if (zoomSlider && !zoomSlider.dataset.bound) {
      zoomSlider.dataset.bound = "1";
      zoomSlider.addEventListener("input", (e) => {
        visibleStartHour = Number(e.target.value) || 0;
        aplicarZoom();
      });
    }
    return panel;
  }

  function actualizarLeyenda(datasets, escalaTexto, fechaStr) {
    const list = document.getElementById("leyenda-lineal-list");
    const scaleBox = document.getElementById("leyenda-lineal-scale");
    const refreshBox = document.getElementById("leyenda-lineal-refresh");
    const sliderWrap = document.getElementById("zoom-slider-wrap");
    const slider = document.getElementById("zoom-slider");
    if (scaleBox) scaleBox.textContent = escalaTexto || "Sin escalado aplicado";
    if (refreshBox) refreshBox.textContent = `Última actualización: ${new Date().toLocaleTimeString()}`;
    if (list) {
      list.innerHTML = "";
      datasets.forEach((ds, idx) => {
        const item = document.createElement("div");
        item.style.display = "flex";
        item.style.alignItems = "center";
        item.style.gap = "6px";
        item.style.fontSize = "11px";
        item.style.cursor = "pointer";
        item.style.lineHeight = "1.3";
        const swatch = document.createElement("span");
        swatch.style.width = "10px";
        swatch.style.height = "10px";
        swatch.style.borderRadius = "3px";
        swatch.style.background = ds.borderColor || obtenerColor(idx);
        swatch.style.flex = "0 0 auto";
        const txt = document.createElement("span");
        txt.textContent = limpiarNombreParametro(ds.label);
        txt.style.overflow = "hidden";
        txt.style.textOverflow = "ellipsis";
        txt.style.whiteSpace = "nowrap";
        item.appendChild(swatch);
        item.appendChild(txt);
        item.addEventListener("click", () => {
          if (selectedDatasets.has(idx)) selectedDatasets.delete(idx);
          else selectedDatasets.add(idx);
          aplicarVisibilidadDatasets();
        });
        list.appendChild(item);
      });
    }
    if (sliderWrap && slider) {
      const hoursVisible = [24, 12, 6, 3][zoomLevel] || 24;
      const maxStart = Math.max(0, 24 - hoursVisible);
      slider.max = String(maxStart);
      if (visibleStartHour > maxStart) visibleStartHour = maxStart;
      slider.value = String(visibleStartHour);
      sliderWrap.style.display = zoomLevel === 0 ? "none" : "block";
    }
  }

  function aplicarVisibilidadDatasets() {
    if (!combinedChart) return;
    combinedChart.data.datasets.forEach((_, i) => {
      const visible = selectedDatasets.has(i);
      combinedChart.setDatasetVisibility(i, visible);
    });
    combinedChart.update("none");
    if (emptyMessageEl) {
      emptyMessageEl.style.display = selectedDatasets.size === 0 ? "flex" : "none";
    }
  }

  function getHoraExactaDesdePunto(punto) {
    if (!punto) return "00:00:00";
    const x = normalizarValorSeguro(punto.x);
    return horaDesdeDecimal(x);
  }

  function construirPuntosSerie(datosHorarios) {
    if (!Array.isArray(datosHorarios)) return [];
    return datosHorarios
      .map((p) => {
        const x = horaDecimalDesdeHora(p.hora);
        const y = normalizarValorSeguro(p.valor_final);
        return { x, y, hora: p.hora, valor_original: y };
      })
      .filter((p) => Number.isFinite(p.x) && Number.isFinite(p.y));
  }

  function calcularEscaladoInversor(datasetsProcesados, selectedDeviceId) {
    if (Number(selectedDeviceId) !== 2) {
      return { factor: 1, exponent: null, title: "Inversor (W)" };
    }
    const valores = [];
    for (const ds of datasetsProcesados) {
      for (const p of ds.data) {
        const abs = Math.abs(normalizarValorSeguro(p.y));
        if (abs > 0) valores.push(abs);
      }
    }
    if (!valores.length) return { factor: 1, exponent: null, title: "Inversor (W)" };
    const minVal = Math.min(...valores);
    if (!(minVal > 0)) return { factor: 1, exponent: null, title: "Inversor (W)" };
    const exponent = Math.floor(Math.log10(minVal));
    const factor = Math.pow(10, -exponent);
    const title = `Inversor (×10^${-exponent})`;
    return { factor, exponent, title };
  }

  function aplicarEscaladoInversor(datasetsProcesados, selectedDeviceId) {
    const scaleInfo = calcularEscaladoInversor(datasetsProcesados, selectedDeviceId);
    currentScaleFactor = scaleInfo.factor;
    currentScaleExponent = scaleInfo.exponent;
    if (scaleInfo.factor !== 1 && Number(selectedDeviceId) === 2) {
      for (const ds of datasetsProcesados) {
        if (ds.yAxisID === "yInversor") {
          ds.data = ds.data.map(p => ({
            ...p,
            y: Number((p.y * scaleInfo.factor).toFixed(6))
          }));
        }
      }
    }
    return scaleInfo;
  }

  function prepararDatasets(apiData, selectedDeviceId) {
    const datasetsRaw = Array.isArray(apiData?.datasets) ? apiData.datasets : [];
    const datasetsProcesados = [];
    datasetsRaw.forEach((dataset, idx) => {
      const esInversor = Number(selectedDeviceId) === 2;
      const puntos = construirPuntosSerie(dataset.datos_horarios || []);
      
      datasetsProcesados.push({
        label: dataset.dispositivo_nombre || `Serie ${idx + 1}`,
        data: puntos,
        parsing: false,
        borderColor: obtenerColor(idx),
        backgroundColor: obtenerColor(idx),
        borderWidth: 1,             
        tension: 0.4,              
        pointRadius: 0,              
        pointHoverRadius: 0,         
        fill: false,
        spanGaps: false,
        stepped: false,
        yAxisID: esInversor ? "yInversor" : "yMedidor",
        showLine: true,
        cubicInterpolationMode: "monotone",
        _rawMeta: dataset
      });
    });
    const scaleInfo = aplicarEscaladoInversor(datasetsProcesados, selectedDeviceId);
    return { datasetsProcesados, scaleInfo };
  }

  function generarConfigChart(scaleInfo, fechaStr) {
    return {
      type: "line",
      data: { datasets: [] },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 300, easing: "linear" },
        transitions: { active: { animation: { duration: 0 } } },
        interaction: { mode: "index", intersect: false },
        elements: { line: { borderWidth: 1, capBezierPoints: true } },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title(items) {
                if (!items || !items.length) return "";
                const punto = items[0].raw;
                return getHoraExactaDesdePunto(punto);
              },
              label(context) {
                const ds = context.dataset;
                const punto = context.raw;
                let valorMostrar = punto?.valor_original ?? context.parsed.y;
                return `${ds.label}: ${formatearValorTooltip(valorMostrar)} W`;
              }
            }
          }
        },
        scales: {
          x: {
            type: "linear",
            min: 0,
            max: 24,
            title: { display: true, text: "Hora del Día" },
            ticks: {
              stepSize: 1,
              callback(value) { return formatearEtiquetaHoraEjeX(Number(value)); }
            }
          },
          yMedidor: {
            type: "linear",
            position: "left",
            beginAtZero: true,
            title: { display: true, text: "Medidores (W)" },
            grid: { color: "rgba(0,0,0,0.08)" }
          },
          yInversor: {
            type: "linear",
            position: "right",
            beginAtZero: true,
            title: { display: true, text: scaleInfo?.title || "Inversor (W)" },
            grid: { drawOnChartArea: false }
          }
        }
      }
    };
  }

  function aplicarZoom() {
    if (!combinedChart) return;
    const hoursVisibleList = [24, 12, 6, 3];
    const hoursVisible = hoursVisibleList[zoomLevel] || 24;
    let minX = 0, maxX = 24;
    if (zoomLevel > 0) {
      minX = visibleStartHour;
      maxX = visibleStartHour + hoursVisible;
    }
    if (esHoy(currentSelectedDate)) {
      const ahora = new Date();
      const horaMax = ahora.getHours() + (ahora.getMinutes() / 60) + 0.5;
      maxX = Math.min(maxX, horaMax);
      if (minX > maxX) minX = Math.max(0, maxX - hoursVisible);
    }
    combinedChart.options.scales.x.min = Math.max(0, minX);
    combinedChart.options.scales.x.max = Math.max(combinedChart.options.scales.x.min + 0.25, maxX);
    combinedChart.update("none");
  }

  function reconstruirGrafica(apiData) {
    const canvas = document.getElementById(CHART_CANVAS_ID);
    if (!canvas) return;
    const { datasetsProcesados, scaleInfo } = prepararDatasets(apiData, currentSelectedDeviceId);
    
   
    originalDataPoints.clear();
    datasetsProcesados.forEach((ds, idx) => {
      originalDataPoints.set(idx, [...ds.data]);
    });
    
    selectedDatasets.clear();
    if (datasetsProcesados.length > 0) selectedDatasets.add(0);
    const config = generarConfigChart(scaleInfo, currentSelectedDate);
    if (combinedChart) combinedChart.destroy();
    combinedChart = new Chart(canvas.getContext("2d"), {
      ...config,
      data: { datasets: datasetsProcesados }
    });
    if (esRTU()) {
      const escalaRTU = calcularEscalaRTU(datasetsProcesados);
      if (combinedChart && combinedChart.options && combinedChart.options.scales && combinedChart.options.scales.yMedidor) {
        if (combinedChart.options.scales.yMedidor.ticks) combinedChart.options.scales.yMedidor.ticks.stepSize = escalaRTU.stepSize;
        if (Number.isFinite(escalaRTU.suggestedMin)) combinedChart.options.scales.yMedidor.suggestedMin = escalaRTU.suggestedMin;
        if (Number.isFinite(escalaRTU.suggestedMax)) combinedChart.options.scales.yMedidor.suggestedMax = escalaRTU.suggestedMax;
      }
    }
    actualizarLeyenda(datasetsProcesados, scaleInfo?.title || "Sin escalado aplicado", currentSelectedDate);
    aplicarVisibilidadDatasets();
    combinedChart.options.animation = { duration: 300, easing: "linear" };
    aplicarZoom();
  }


  function actualizarGraficaAcumulativa(nuevosDatosApi) {
    if (!combinedChart) return false;
    
 
    const nuevosDatasetsRaw = prepararDatasets(nuevosDatosApi, currentSelectedDeviceId);
    

    let hayCambios = false;
    for (let i = 0; i < nuevosDatasetsRaw.length; i++) {
      const puntosExistentes = originalDataPoints.get(i) || [];
      const puntosNuevos = nuevosDatasetsRaw[i].data;
      
    
      const mapa = new Map();
      for (const p of puntosExistentes) mapa.set(p.hora, p);
      for (const p of puntosNuevos) {
        if (!mapa.has(p.hora)) mapa.set(p.hora, p);
      }
      const puntosCombinados = Array.from(mapa.values()).sort((a,b) => a.x - b.x);
      
      if (puntosCombinados.length !== puntosExistentes.length) {
        hayCambios = true;
        originalDataPoints.set(i, puntosCombinados);
      }
    }
    
    if (!hayCambios) {
     
      const refreshBox = document.getElementById("leyenda-lineal-refresh");
      if (refreshBox) refreshBox.textContent = `Última actualización: ${new Date().toLocaleTimeString()} (sin cambios)`;
      return false;
    }
    

    const datasetsActualizados = [];
    for (let i = 0; i < originalDataPoints.size; i++) {
      const puntosOriginales = originalDataPoints.get(i);
      const dsOriginal = combinedChart.data.datasets[i];
      if (!dsOriginal) continue;
      
      
      const nuevoDs = {
        ...dsOriginal,
        data: [...puntosOriginales] 
      };
      datasetsActualizados.push(nuevoDs);
    }
    

    const scaleInfo = calcularEscaladoInversor(datasetsActualizados, currentSelectedDeviceId);
    aplicarEscaladoInversor(datasetsActualizados, currentSelectedDeviceId);
    
   
    combinedChart.data.datasets = datasetsActualizados;
 
    if (combinedChart.options.scales.yInversor) {
      combinedChart.options.scales.yInversor.title.text = scaleInfo.title || "Inversor (W)";
    }
    combinedChart.update("none");
    

    actualizarLeyenda(datasetsActualizados, scaleInfo.title || "Sin escalado aplicado", currentSelectedDate);
    
    aplicarVisibilidadDatasets();
    

    const refreshBox = document.getElementById("leyenda-lineal-refresh");
    if (refreshBox) refreshBox.textContent = `Última actualización: ${new Date().toLocaleTimeString()}`;
    
    return true;
  }


  async function cargarDatosEnergia() {
    const fechaInput = document.getElementById(FECHA_INPUT_ID);
    const dispositivoSelect = document.getElementById(DISPOSITIVO_SELECT_ID);
    if (!fechaInput || !dispositivoSelect) return;
    const nuevaFecha = fechaInput.value;
    const nuevoDispositivo = dispositivoSelect.value;
    
 
    if (nuevaFecha !== currentSelectedDate || nuevoDispositivo !== currentSelectedDeviceId) {
      currentSelectedDate = nuevaFecha;
      currentSelectedDeviceId = nuevoDispositivo;
      if (!currentSelectedDate || !currentSelectedDeviceId) return;
      const url = `${API_BASE}/${encodeURIComponent(currentSelectedDeviceId)}/?fecha=${encodeURIComponent(currentSelectedDate)}`;
      try {
        const response = await fetch(url, { method: "GET", headers: { "X-Requested-With": "XMLHttpRequest" } });
        const data = await response.json();
        lastApiPayload = data;
        if (!data || !data.success) {
          console.error("Error API:", data?.error || "Respuesta inválida");
          return;
        }
        reconstruirGrafica(data);
        if (autoRefreshTimer) clearInterval(autoRefreshTimer);
        if (esHoy(currentSelectedDate)) {
          autoRefreshTimer = setInterval(() => cargarDatosEnergia(), 2000);
        }
      } catch (error) {
        console.error("Error cargando datos de energía:", error);
      }
      return;
    }
    
  
    if (!currentSelectedDate || !currentSelectedDeviceId) return;
    const url = `${API_BASE}/${encodeURIComponent(currentSelectedDeviceId)}/?fecha=${encodeURIComponent(currentSelectedDate)}`;
    try {
      const response = await fetch(url, { method: "GET", headers: { "X-Requested-With": "XMLHttpRequest" } });
      const data = await response.json();
      lastApiPayload = data;
      if (!data || !data.success) {
        console.error("Error API:", data?.error || "Respuesta inválida");
        return;
      }
      
      if (combinedChart) {
        actualizarGraficaAcumulativa(data);
      } else {
        reconstruirGrafica(data);
      }
      
      if (autoRefreshTimer) clearInterval(autoRefreshTimer);
      if (esHoy(currentSelectedDate)) {
        autoRefreshTimer = setInterval(() => cargarDatosEnergia(), 2000);
      }
    } catch (error) {
      console.error("Error cargando datos de energía:", error);
    }
  }

  function bindEvents() {
    const fechaInput = document.getElementById(FECHA_INPUT_ID);
    const dispositivoSelect = document.getElementById(DISPOSITIVO_SELECT_ID);
    if (fechaInput && !fechaInput.dataset.boundLineal) {
      fechaInput.dataset.boundLineal = "1";
      fechaInput.addEventListener("change", () => cargarDatosEnergia());
    }
    if (dispositivoSelect && !dispositivoSelect.dataset.boundLineal) {
      dispositivoSelect.dataset.boundLineal = "1";
      dispositivoSelect.addEventListener("change", () => cargarDatosEnergia());
    }
  }

  function init() {
    const canvas = document.getElementById(CHART_CANVAS_ID);
    const fechaInput = document.getElementById(FECHA_INPUT_ID);
    const dispositivoSelect = document.getElementById(DISPOSITIVO_SELECT_ID);
    if (!canvas || !fechaInput || !dispositivoSelect) return;
    asegurarControles();
    bindEvents();
    if (!fechaInput.value) {
      const hoy = new Date();
      fechaInput.value = `${hoy.getFullYear()}-${pad2(hoy.getMonth() + 1)}-${pad2(hoy.getDate())}`;
    }
    cargarDatosEnergia();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  window.cargarDatosEnergiaLineal = cargarDatosEnergia;
})();

