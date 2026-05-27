// static/js/dashboard_dinamico.js
(function () {

    const apiUrl = '/api/energia-dispositivos';
    const canvasId = 'combinedChart';
    const defaultDecimals = 3;
    let chart = null;
    let autoUpdateInterval = null;              

    const FULL_DAY_SECONDS = 24 * 3600;

    const energyKeywords = ['power', 'energy', 'yield', 'current'];

    function secondsToHHMM(sec) {
        const h = Math.floor(sec / 3600);
        const m = Math.floor((sec % 3600) / 60);
        return `${h.toString().padStart(2, '0')}:${m.toString().padStart(2, '0')}`;
    }

    function hhmmToSeconds(hhmm) {
        const parts = hhmm.split(':').map(Number);
        const h = parts[0] || 0;
        const m = parts[1] || 0;
        const s = parts[2] || 0;
        return (h * 3600) + (m * 60) + s;
    }

    function median(arr) {
        const s = arr.slice().sort((a,b)=>a-b);
        const mid = Math.floor(s.length/2);
        return s.length % 2 === 0 ? (s[mid-1]+s[mid])/2 : s[mid];
    }

    function safeExponent(v) {
        if (!isFinite(v) || v === 0) return null;
        return Math.floor(Math.log10(Math.abs(v)));
    }

    function buildDatasetsFromApi(datasetsFromApi) {

        const chartDatasets = [];

        datasetsFromApi.forEach((ds) => {

            const nombre = (ds.dispositivo_nombre || '').toLowerCase();
            const coincide = energyKeywords.some(k => nombre.includes(k));
            if (!coincide) return;

            const tipo = (ds.tipo_dispositivo || 'rtu').toLowerCase();
            const puntos = ds.datos_horarios || [];

            const ptsXY = puntos
                .map(p => {
                    const sec = hhmmToSeconds(p.hora);
                    const val = Number(p.valor_final);
                    return {
                        x: sec,
                        y: val,
                        original: val
                    };
                })
                .filter(p => !isNaN(p.x) && !isNaN(p.y))
                .sort((a, b) => a.x - b.x);

            if (ptsXY.length === 0) return;

            if (tipo === 'sma') {

                const exps = [];
                ptsXY.forEach(p => {
                    if (p.y !== 0) {
                        const e = safeExponent(p.y);
                        if (e !== null) exps.push(e);
                    }
                });

                let commonExp = 0;
                if (exps.length > 0) {
                    commonExp = Math.floor(median(exps));
                }

                const scaleFactor = Math.pow(10, -commonExp);
                const displayFactorExp = -commonExp;

                const scaledPts = ptsXY.map(p => ({
                    x: p.x,
                    y: Number((p.y * scaleFactor).toFixed(defaultDecimals)),
                    original: p.original
                }));

                chartDatasets.push({
                    label: ds.dispositivo_nombre,
                    data: scaledPts,
                    borderWidth: 1,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 0,
                    cubicInterpolationMode: 'monotone',
                    yAxisID: 'y_sma',
                    _meta: {
                        tipo: 'sma',
                        scaleExp: displayFactorExp
                    }
                });

            } else {

                chartDatasets.push({
                    label: ds.dispositivo_nombre,
                    data: ptsXY,
                    borderWidth: 1,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 0,
                    cubicInterpolationMode: 'monotone',
                    yAxisID: 'y_rtu',
                    _meta: { tipo: 'rtu' }
                });
            }
        });

        return {
            datasets: chartDatasets,
            minX: 0,
            maxX: FULL_DAY_SECONDS
        };
    }

    function renderChart(prepared) {

        const ctx = document.getElementById(canvasId).getContext('2d');

        let smaAxisLabel = 'Valores SMA (escala visual)';

        const smaExps = prepared.datasets
            .filter(d => d._meta?.tipo === 'sma')
            .map(d => Math.abs(d._meta.scaleExp || 0));

        if (smaExps.length > 0) {
            const chosenExp = smaExps.sort((a,b)=>b-a)[0];
            smaAxisLabel = `Valores SMA (×10^${chosenExp})`;
        }

        if (chart) chart.destroy();

        chart = new Chart(ctx, {
            type: 'line',
            data: {
                datasets: prepared.datasets
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'nearest',
                    intersect: true
                },
                plugins: {
                    legend: {
                        position: 'top'
                    },
                    tooltip: {
                        intersect: true,
                        mode: 'nearest',
                        callbacks: {
                            label: function(context) {
                                const ds = context.dataset;
                                const point = ds.data[context.dataIndex];
                                if (point?.original !== undefined) {
                                    return `${ds.label}: ${point.original}`;
                                }
                                return `${ds.label}: ${context.parsed.y}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        type: 'linear',
                        position: 'bottom',
                        min: 0,
                        max: FULL_DAY_SECONDS,
                        title: {
                            display: true,
                            text: 'Hora del día (HH:MM)'
                        },
                        ticks: {
                            callback: function(value) {
                                return secondsToHHMM(value);
                            }
                        }
                    },
                    y_rtu: {
                        type: 'linear',
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Valores RTU'
                        },
                        grid: {
                            drawOnChartArea: true
                        }
                    },
                    y_sma: {
                        type: 'linear',
                        position: 'right',
                        title: {
                            display: true,
                            text: smaAxisLabel
                        },
                        grid: {
                            drawOnChartArea: false
                        }
                    }
                }
            }
        });
    }

    async function loadAndDraw(fecha) {
        try {
            const resp = await fetch(`${apiUrl}?fecha=${fecha}`);
            const json = await resp.json();

            if (!json.success) {
                console.error('API error:', json.error);
                return;
            }

            const prepared = buildDatasetsFromApi(json.datasets || []);
            renderChart(prepared);

        } catch (err) {
            console.error('Error cargando datos para la gráfica:', err);
        }
    }

  
    function fechaEsHoy(fechaStr) {
        const hoy = new Date().toISOString().slice(0,10);
        return fechaStr === hoy;
    }

    function iniciarActualizacionAutomatica() {
        
        if (autoUpdateInterval) {
            clearInterval(autoUpdateInterval);
            autoUpdateInterval = null;
        }

        const fechaInput = document.getElementById('fecha');
        if (!fechaInput) return;

        const fechaSeleccionada = fechaInput.value;

        if (fechaEsHoy(fechaSeleccionada)) {
            autoUpdateInterval = setInterval(() => {
                console.log('🔄 Auto-refresh: cargando datos para', fechaSeleccionada);
                loadAndDraw(fechaSeleccionada);
            }, 2000); // cada 2 segundos
            console.log('⏱️ Auto-refresh activado (cada 2s) para fecha actual');
        } else {
            console.log('🛑 Auto-refresh desactivado (fecha no es hoy)');
        }
    }
    // ========================================================

    function init() {

        const fechaInput = document.getElementById('fecha');
        const btnActualizar = document.getElementById('btn-actualizar');

        const fechaDefault = fechaInput
            ? fechaInput.value
            : new Date().toISOString().slice(0,10);

        loadAndDraw(fechaDefault);

 
        if (btnActualizar && fechaInput) {
            btnActualizar.addEventListener('click', () => {
                loadAndDraw(fechaInput.value);
              
                iniciarActualizacionAutomatica();
            });
        }

        
        if (fechaInput) {
            fechaInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') {
                    loadAndDraw(fechaInput.value);
                    iniciarActualizacionAutomatica();
                }
            });

        
            fechaInput.addEventListener('change', () => {
                iniciarActualizacionAutomatica();
            });
        }

        const container = document.querySelector('.grafica-container');
        if (container) {
            container.style.height = '520px';
        }

      
        iniciarActualizacionAutomatica();
    }

   
    window.addEventListener('beforeunload', function() {
        if (autoUpdateInterval) {
            clearInterval(autoUpdateInterval);
            console.log('🧹 Intervalo de auto-refresh limpiado');
        }
    });

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

})();