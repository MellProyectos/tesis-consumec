let chartBarra = null;
let dispositivoBarraSeleccionado = null;


document.addEventListener('DOMContentLoaded', function() {
    console.log('🔄 Inicializando gráfica de barras mensual...');
    

    if (typeof Chart === 'undefined') {
        console.error('❌ Chart.js no está cargado');
        setTimeout(initBarra, 100);
        return;
    }
    
    initBarra();
});

function initBarra() {
    inicializarSelectoresBarra();
    cargarDatosInicialesBarra();
    console.log('✅ Gráfica de barras inicializada correctamente');
}


function inicializarSelectoresBarra() {
    const selectorAno = document.getElementById('ano-barra');
    const selectorMes = document.getElementById('mes-barra');
    const selectorDispositivo = document.getElementById('seleccion_dispositivo');


    const fechaActual = new Date();
    const anoActual = fechaActual.getFullYear();
    const mesActual = fechaActual.getMonth() + 1;
    
    if (selectorAno) {
        selectorAno.value = anoActual;
    }
    
    if (selectorMes) {
        selectorMes.value = mesActual;
    }

   
    if (selectorAno) {
        selectorAno.addEventListener('change', function() {
            console.log('📅 Año cambiado:', this.value);
            if (dispositivoBarraSeleccionado) {
                cargarDatosMensuales();
            }
        });
    }


    if (selectorMes) {
        selectorMes.addEventListener('change', function() {
            console.log('📅 Mes cambiado:', this.value);
            if (dispositivoBarraSeleccionado) {
                cargarDatosMensuales();
            }
        });
    }


    if (selectorDispositivo) {
        selectorDispositivo.addEventListener('change', function() {
            dispositivoBarraSeleccionado = this.value;
            console.log('🔄 Dispositivo para barras seleccionado:', dispositivoBarraSeleccionado);
            if (dispositivoBarraSeleccionado) {
                cargarDatosMensuales();
            }
        });
    }
}


function cargarDatosInicialesBarra() {
    const selectorDispositivo = document.getElementById('seleccion_dispositivo');
    
   
    if (selectorDispositivo && selectorDispositivo.value) {
        dispositivoBarraSeleccionado = selectorDispositivo.value;
        console.log('🏠 Dispositivo inicial para barras:', dispositivoBarraSeleccionado);
    }

   
    crearGraficaBarraInicial();
    

    if (dispositivoBarraSeleccionado) {
        console.log('📊 Cargando datos mensuales iniciales...');
        cargarDatosMensuales();
    }
}


function crearGraficaBarraInicial() {
    const canvas = document.getElementById('chart_equipo_barra');
    if (!canvas) {
        console.error('❌ No se encontró el canvas para la gráfica de barras');
        return;
    }
    
    const ctx = canvas.getContext('2d');
    
    chartBarra = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Seleccione dispositivo'],
            datasets: [{
                label: 'Consumo Mensual',
                data: [0],
                backgroundColor: 'rgba(201, 203, 207, 0.8)',
                borderColor: 'rgb(201, 203, 207)',
                borderWidth: 1,
                borderRadius: 0,           
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
       
            animation: {
                duration: 1500,
                easing: 'easeOutQuart',
                delay: (context) => {
                    return context.dataIndex * 100; 
                }
            },
            plugins: {
                title: {
                    display: true,
                    text: 'Consumo Mensual por Parámetro - CONSUMEC',
                    font: {
                        size: 16
                    }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                label += new Intl.NumberFormat('es-ES', {
                                    maximumFractionDigits: 2
                                }).format(context.parsed.y);
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Parámetros'
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Consumo Total'
                    },
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return new Intl.NumberFormat('es-ES', {
                                maximumFractionDigits: 2
                            }).format(value);
                        }
                    }
                }
            }
        }
    });
    
    console.log('📊 Gráfica de barras inicial creada');
}


async function cargarDatosMensuales() {
    if (!dispositivoBarraSeleccionado) {
        console.log('⏳ Esperando selección de dispositivo...');
        return;
    }

    const selectorAno = document.getElementById('ano-barra');
    const selectorMes = document.getElementById('mes-barra');
    
    const ano = selectorAno ? selectorAno.value : new Date().getFullYear();
    const mes = selectorMes ? selectorMes.value : new Date().getMonth() + 1;
    
    console.log('🔍 Buscando datos mensuales:', {
        dispositivo: dispositivoBarraSeleccionado,
        ano: ano,
        mes: mes
    });
    
    try {
        const response = await fetch(`/api/datos-mensuales/${dispositivoBarraSeleccionado}/?ano=${ano}&mes=${mes}`);
        
        if (!response.ok) {
            throw new Error(`Error HTTP: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || 'Error en los datos');
        }
        
        console.log('📦 Datos mensuales recibidos:', data);
        actualizarGraficaBarra(data);
        
    } catch (error) {
        console.error('❌ Error al cargar datos mensuales:', error);
        mostrarGraficaBarraSinDatos();
    }
}


function actualizarGraficaBarra(datos) {
    if (!chartBarra) {
        crearGraficaBarraInicial();
        return;
    }

   
    const labels = [];
    const valores = [];
    const colores = [];
    const unidades = [];

    if (datos.parametros && datos.parametros.length > 0) {
        datos.parametros.forEach(parametro => {
            labels.push(parametro.parametro_nombre);
            if (parametro.tiene_datos) {
                valores.push(parametro.consumo_total);
            } else {
                valores.push(0);
            }
            colores.push(parametro.color);
            unidades.push(parametro.unidad_medida);
        });
    }

    if (valores.length === 0) {
        console.warn('⚠️ No hay datos para mostrar en la gráfica de barras');
        mostrarGraficaBarraSinDatos();
        return;
    }


    const unidadPrincipal = obtenerUnidadPrincipal(unidades);

    const esPrimeraCarga = chartBarra.data.labels[0] === 'Seleccione dispositivo';
    
    if (esPrimeraCarga) {
        chartBarra.options.animation = {
            duration: 1500,
            easing: 'easeOutQuart',
            delay: (context) => {
                return context.dataIndex * 100; 
            }
        };
        console.log('🎬 Animación de crecimiento activada');
    } else {
       
        chartBarra.options.animation = {
            duration: 500,
            easing: 'easeOutQuart'
        };
    }


    chartBarra.data.labels = labels;
    chartBarra.data.datasets = [{
        label: `Consumo Mensual (${unidadPrincipal})`,
        data: valores,
        backgroundColor: colores,
        borderColor: colores.map(color => color.replace('0.8', '1')),
        borderWidth: 2,
        borderRadius: 0,          
        borderSkipped: false,
    }];


    const nombreMes = obtenerNombreMes(parseInt(datos.mes));
    chartBarra.options.plugins.title.text = `Consumo Mensual - ${datos.dispositivo_nombre} (${nombreMes} ${datos.ano})`;
    
 
    chartBarra.options.scales.y.title.text = `Consumo Total (${unidadPrincipal})`;

   
    chartBarra.options.plugins.tooltip.callbacks.label = function(context) {
        const parametroIndex = context.dataIndex;
        const unidad = unidades[parametroIndex] || unidadPrincipal;
        let label = context.dataset.label || '';
        label = labels[parametroIndex] + ': ';
        
        if (context.parsed.y !== null) {
            label += new Intl.NumberFormat('es-ES', {
                maximumFractionDigits: 2
            }).format(context.parsed.y) + ' ' + unidad;
        }
        return label;
    };

    chartBarra.update();
    
    console.log(`🔄 Gráfica de barras actualizada con ${valores.length} parámetros`);
}


function mostrarGraficaBarraSinDatos() {
    if (!chartBarra) return;

    chartBarra.data.labels = ['Sin datos disponibles'];
    chartBarra.data.datasets = [{
        label: 'Consumo Mensual',
        data: [0],
        backgroundColor: 'rgba(201, 203, 207, 0.8)',
        borderColor: 'rgb(201, 203, 207)',
        borderWidth: 1,
        borderRadius: 0          
    }];
    
    chartBarra.options.plugins.title.text = 'Consumo Mensual - Sin Datos';
    chartBarra.options.animation = { duration: 0 };
    
    chartBarra.update();
}


function obtenerUnidadPrincipal(unidades) {
    const conteo = {};
    unidades.forEach(unidad => {
        conteo[unidad] = (conteo[unidad] || 0) + 1;
    });
    
    const unidadPrincipal = Object.keys(conteo).reduce((a, b) => 
        conteo[a] > conteo[b] ? a : b
    );
    
    return unidadPrincipal || 'Unidades';
}


function obtenerNombreMes(numeroMes) {
    const meses = [
        'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
        'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
    ];
    return meses[numeroMes - 1] || 'Mes Desconocido';
}


function sincronizarDispositivoBarra(dispositivoId) {
    dispositivoBarraSeleccionado = dispositivoId;
    if (dispositivoBarraSeleccionado) {
        cargarDatosMensuales();
    }
}
