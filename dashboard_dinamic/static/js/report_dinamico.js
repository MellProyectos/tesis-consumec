document.addEventListener('DOMContentLoaded', function() {
   
    let dispositivoActual = null;
    let fechaActual = new Date().toISOString().split('T')[0];
    let parametrosDispositivo = [];
    let paginaActual = 1;
    const parametrosPorPagina = 10;
    let datosReales = null;
    let intervaloActualizacion = null;

    
    const fechaInput = document.getElementById('fecha');
    const selectorDispositivo = document.getElementById('selector-dispositivo');
    const btnCargar = document.getElementById('btn-cargar');
    const fechaHeader = document.getElementById('fecha-header');
    const tablaMedidorCuerpo = document.getElementById('tabla-medidor-cuerpo');
    const btnAnterior = document.getElementById('btn-anterior');
    const btnSiguiente = document.getElementById('btn-siguiente');
    const estadoPaginacion = document.getElementById('estado-paginacion');
    const exportarSelect = document.getElementById('exportar');

   
    async function inicializar() {
        
        fechaInput.value = fechaActual;
        
   
        await cargarDispositivos();
        
        
        configurarEventListeners();
        
       
        crearTabla();
        
    
        iniciarActualizacionAutomatica();
    }

    function iniciarActualizacionAutomatica() {
    
        if (intervaloActualizacion) {
            clearInterval(intervaloActualizacion);
        }
        
       
        intervaloActualizacion = setInterval(async () => {
            if (dispositivoActual && parametrosDispositivo.length > 0) {
                console.log('🕐 Actualización automática - Recargando datos...');
                
                
                const fechaSeleccionada = new Date(fechaInput.value);
                const esFechaActual = fechaSeleccionada.toDateString() === new Date().toDateString();
                
                if (esFechaActual) {
                    await cargarDatosReales();
                    if (datosReales && datosReales.tiene_datos) {
                        limpiarTabla();
                        crearEstructuraTablaConDatosReales();
                        ajustarTamanioLetra();
                        console.log('✅ Tabla actualizada automáticamente');
                    }
                }
            }
        }, 3600000); 
    }

    function detenerActualizacionAutomatica() {
        if (intervaloActualizacion) {
            clearInterval(intervaloActualizacion);
            intervaloActualizacion = null;
            console.log('⏹️ Actualización automática detenida');
        }
    }

    async function cargarDispositivos() {
        try {
            const response = await fetch('/api/parametros-dispositivos/');
            const resultado = await response.json();
            
            if (resultado.success && resultado.dispositivos.length > 0) {
                llenarSelectorDispositivos(resultado.dispositivos);
                seleccionarPrimerDispositivo(resultado.dispositivos);
            } else {
                mostrarMensajeSinDispositivos();
            }
        } catch (error) {
            console.error('Error cargando dispositivos:', error);
            mostrarMensajeSinDispositivos();
        }
    }

    function llenarSelectorDispositivos(dispositivos) {
        selectorDispositivo.innerHTML = '';
        
        dispositivos.forEach(dispositivo => {
            const option = document.createElement('option');
            option.value = dispositivo.dispositivo_id;
            option.textContent = `${dispositivo.dispositivo_nombre} (${dispositivo.total_parametros} parámetros)`;
            selectorDispositivo.appendChild(option);
        });
    }

    function seleccionarPrimerDispositivo(dispositivos) {
        if (dispositivos.length > 0) {
            const primerDispositivo = dispositivos[0];
            selectorDispositivo.value = primerDispositivo.dispositivo_id;
            dispositivoActual = {
                id: primerDispositivo.dispositivo_id,
                nombre: primerDispositivo.dispositivo_nombre
            };
            parametrosDispositivo = primerDispositivo.parametros || [];
        }
    }

    function configurarEventListeners() {
        btnCargar.addEventListener('click', function() {
            paginaActual = 1;
            crearTabla();
            iniciarActualizacionAutomatica();
        });
        
        selectorDispositivo.addEventListener('change', async function() {
            if (this.value) {
                paginaActual = 1;
                await cargarParametrosDispositivo(this.value);
                crearTabla();
                iniciarActualizacionAutomatica();
            }
        });

        btnAnterior.addEventListener('click', function() {
            if (paginaActual > 1) {
                paginaActual--;
                crearTabla();
            }
        });

        btnSiguiente.addEventListener('click', function() {
            const totalPaginas = Math.ceil(parametrosDispositivo.length / parametrosPorPagina);
            if (paginaActual < totalPaginas) {
                paginaActual++;
                crearTabla();
            }
        });

        exportarSelect.addEventListener('change', function() {
            manejarExportacion(this.value);
            this.value = ''; 
        });

      
        document.addEventListener('visibilitychange', function() {
            if (document.hidden) {
                detenerActualizacionAutomatica();
            } else {
                iniciarActualizacionAutomatica();
            }
        });
    }

    async function cargarParametrosDispositivo(dispositivoId) {
        try {
            const response = await fetch('/api/parametros-dispositivos/');
            const resultado = await response.json();
            
            if (resultado.success) {
                const dispositivo = resultado.dispositivos.find(d => d.dispositivo_id == dispositivoId);
                if (dispositivo) {
                    dispositivoActual = {
                        id: dispositivo.dispositivo_id,
                        nombre: dispositivo.dispositivo_nombre
                    };
                    parametrosDispositivo = dispositivo.parametros || [];
                }
            }
        } catch (error) {
            console.error('Error cargando parámetros del dispositivo:', error);
        }
    }

    async function crearTabla() {
        if (!dispositivoActual || parametrosDispositivo.length === 0) {
            mostrarMensajeSinDatos('No hay parámetros configurados para este dispositivo');
            return;
        }

      
        actualizarFechaHeader();
        
       
        limpiarTabla();
        
      
        await cargarDatosReales();
        
     
        crearHeaders();
        
      
        crearEstructuraTablaConDatosReales();
        
       
        actualizarPaginacion();
        
       
        ajustarAnchoTabla();
        
     
        ajustarTamanioLetra();
    }

    async function cargarDatosReales() {
        try {
            const response = await fetch(`/api/datos-reporte/${dispositivoActual.id}/?fecha=${fechaInput.value}`);
            const resultado = await response.json();
            
            if (resultado.success) {
                datosReales = resultado;
            } else {
                datosReales = null;
                console.error('Error cargando datos:', resultado.error);
            }
        } catch (error) {
            console.error('Error cargando datos reales:', error);
            datosReales = null;
        }
    }

    function crearHeaders() {
        const headerPrincipal = document.getElementById('tabla-medidor-header-principal');
        const headerSecundario = document.getElementById('tabla-medidor-header-secundario');
        
      
        while (headerPrincipal.children.length > 1) {
            headerPrincipal.removeChild(headerPrincipal.lastChild);
        }
        while (headerSecundario.children.length > 1) {
            headerSecundario.removeChild(headerSecundario.lastChild);
        }
        
       
        const inicio = (paginaActual - 1) * parametrosPorPagina;
        const fin = inicio + parametrosPorPagina;
        const parametrosPagina = parametrosDispositivo.slice(inicio, fin);
        

        parametrosPagina.forEach(parametro => {
            const thPrincipal = document.createElement('th');
            thPrincipal.colSpan = 1;
            thPrincipal.textContent = parametro.parametro_nombre;
            thPrincipal.className = 'header-parametro';
            thPrincipal.style.padding = '8px 4px';
            thPrincipal.style.textAlign = 'center';
            thPrincipal.style.wordWrap = 'break-word';
            thPrincipal.style.overflow = 'hidden';
            headerPrincipal.appendChild(thPrincipal);
            
            const thSecundario = document.createElement('th');
            thSecundario.textContent = parametro.unidad_medida || '';
            thSecundario.className = 'sub-header unidad-medida';
            thSecundario.style.padding = '4px';
            thSecundario.style.textAlign = 'center';
            thSecundario.style.wordWrap = 'break-word';
            thSecundario.style.overflow = 'hidden';
            headerSecundario.appendChild(thSecundario);
        });
    }

    function crearEstructuraTablaConDatosReales() {
       
        const inicio = (paginaActual - 1) * parametrosPorPagina;
        const fin = inicio + parametrosPorPagina;
        const parametrosPagina = parametrosDispositivo.slice(inicio, fin);
        
        const horasDisponibles = 24;
        
      
        const hayDatos = datosReales && datosReales.tiene_datos;
        
        
        for (let hora = 0; hora < horasDisponibles; hora++) {
            const fila = document.createElement('tr');
            
            const tdHora = document.createElement('td');
            tdHora.textContent = `${hora.toString().padStart(2, '0')}:00`;
            tdHora.className = 'hora-columna';
            tdHora.style.padding = '8px 4px';
            tdHora.style.textAlign = 'center';
            tdHora.style.fontWeight = 'bold';
            tdHora.style.wordWrap = 'break-word';
            tdHora.style.overflow = 'hidden';
            
           
            const ahora = new Date();
            const horaActual = ahora.getHours();
            const fechaSeleccionada = new Date(fechaInput.value);
            const esFechaActual = fechaSeleccionada.toDateString() === new Date().toDateString();
            
            if (esFechaActual && hora === horaActual) {
                tdHora.style.backgroundColor = '#e3f2fd';
                tdHora.style.color = '#1976d2';
            }
            
            fila.appendChild(tdHora);
            
   
            parametrosPagina.forEach(parametro => {
                const td = document.createElement('td');
                
                if (hayDatos) {
                 
                    const datoHora = obtenerDatoReal(parametro.parametro_id, hora);
                    
                    if (datoHora) {
                    
                        td.textContent = formatearValor(datoHora.valor_filtrado);
                        td.className = 'valor-columna con-datos';
                        td.style.color = '#2e7d32';
                        
                    
                        let tooltip = `${parametro.parametro_nombre} - ${hora.toString().padStart(2, '0')}:00`;
                        if (datoHora.transformado) {
                            tooltip += `\n(Valor transformado: ${datoHora.valor_original} → ${datoHora.valor_filtrado})`;
                        }
                        td.title = tooltip;
                    } else {
                       
                        td.textContent = '-';
                        td.className = 'valor-columna sin-datos';
                        td.style.color = '#757575';
                        td.title = `${parametro.parametro_nombre} - ${hora.toString().padStart(2, '0')}:00 - Sin datos para esta hora`;
                    }
                } else {
                    
                    td.textContent = '-';
                    td.className = 'valor-columna sin-datos';
                    td.style.color = '#757575';
                    td.title = `${parametro.parametro_nombre} - ${hora.toString().padStart(2, '0')}:00 - Sin datos disponibles`;
                }
                
                td.style.padding = '6px 3px';
                td.style.textAlign = 'center';
                td.style.wordWrap = 'break-word';
                td.style.overflow = 'hidden';
                fila.appendChild(td);
            });
            
            tablaMedidorCuerpo.appendChild(fila);
        }
    }

    function obtenerDatoReal(parametroId, hora) {
        if (!datosReales || !datosReales.datos || !datosReales.datos[parametroId]) {
            return null;
        }
        
        const parametroData = datosReales.datos[parametroId];
        return parametroData.lecturas_por_hora && parametroData.lecturas_por_hora[hora] 
            ? parametroData.lecturas_por_hora[hora] 
            : null;
    }

    
    function formatearValor(valor) {
    if (typeof valor !== 'number' || isNaN(valor)) {
        return valor; // string o null
    }


    if (valor === 0) return '0';

    const absVal = Math.abs(valor);

  
    if (absVal < 0.001) {
        return valor.toExponential(3); 
    }


    return valor.toFixed(3);
}

    function ajustarTamanioLetra() {
        const tabla = document.getElementById('tabla-medidor');
        if (!tabla) return;
        
      
        const anchoTabla = tabla.offsetWidth;
        const anchoVentana = window.innerWidth;
        

        let factorEscala = 1;
        if (anchoTabla > anchoVentana) {
            factorEscala = anchoVentana / anchoTabla;
        }
        
        const headersParametros = document.querySelectorAll('.header-parametro');
        const unidadesMedida = document.querySelectorAll('.unidad-medida');
        const horas = document.querySelectorAll('.hora-columna');
        const valores = document.querySelectorAll('.valor-columna');
        
    
        const tamanoHeader = Math.max(10, 12 * factorEscala);
        const tamanoUnidad = Math.max(9, 11 * factorEscala);
        const tamanoHora = Math.max(10, 12 * factorEscala);
        const tamanoValor = Math.max(9, 11 * factorEscala);
        
       
        headersParametros.forEach(header => {
            header.style.fontSize = `${tamanoHeader}px`;
            header.style.lineHeight = '1.2';
        });
        
        unidadesMedida.forEach(unidad => {
            unidad.style.fontSize = `${tamanoUnidad}px`;
            unidad.style.lineHeight = '1.1';
        });
        
        horas.forEach(hora => {
            hora.style.fontSize = `${tamanoHora}px`;
            hora.style.lineHeight = '1.2';
        });
        
        valores.forEach(valor => {
            valor.style.fontSize = `${tamanoValor}px`;
            valor.style.lineHeight = '1.1';
        });
    }

    function actualizarPaginacion() {
        const totalPaginas = Math.ceil(parametrosDispositivo.length / parametrosPorPagina);
        estadoPaginacion.textContent = `Página ${paginaActual} de ${totalPaginas}`;
        
        btnAnterior.disabled = paginaActual === 1;
        btnSiguiente.disabled = paginaActual === totalPaginas;
        
       
        const paginacionContainer = document.querySelector('.paginacion');
        if (paginacionContainer) {
            paginacionContainer.style.display = totalPaginas > 1 ? 'flex' : 'none';
        }
    }

    function ajustarAnchoTabla() {
        const tabla = document.getElementById('tabla-medidor');
        const contenedor = document.getElementById('tabla-medidor-container');
        
        if (tabla && contenedor) {
            tabla.style.width = '';
            tabla.style.minWidth = '';
            tabla.style.tableLayout = 'fixed';
            
            contenedor.style.width = '';
            contenedor.style.overflowX = '';
            
            const tablaResponsive = document.querySelector('.tabla-responsive');
            if (tablaResponsive) {
                tablaResponsive.style.width = '';
                tablaResponsive.style.overflowX = '';
            }
        }
    }

    function limpiarTabla() {
        tablaMedidorCuerpo.innerHTML = '';
    }

    function actualizarFechaHeader() {
        const opciones = { year: 'numeric', month: 'long', day: 'numeric' };
        const fechaFormateada = new Date(fechaInput.value).toLocaleDateString('es-ES', opciones);
        fechaHeader.innerHTML = `<h3>Reporte del ${fechaFormateada} - ${dispositivoActual.nombre}</h3>`;
    }

    function mostrarMensajeSinDispositivos() {
        const contenedor = document.querySelector('.contenedor-datos');
        const mensaje = document.createElement('div');
        mensaje.className = 'mensaje-sin-dispositivos';
        mensaje.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: #666;">
                <h3>No hay dispositivos configurados</h3>
                <p>No se encontraron dispositivos en el sistema.</p>
            </div>
        `;
        contenedor.appendChild(mensaje);
        
        fechaInput.disabled = true;
        selectorDispositivo.disabled = true;
        btnCargar.disabled = true;
        exportarSelect.disabled = true;
    }

    function mostrarMensajeSinDatos(mensaje) {
        limpiarTabla();
        const filaMensaje = document.createElement('tr');
        filaMensaje.innerHTML = `<td colspan="${Math.min(parametrosDispositivo.length, parametrosPorPagina) + 1}" style="text-align: center; padding: 2rem; color: #666;">${mensaje}</td>`;
        tablaMedidorCuerpo.appendChild(filaMensaje);
        
        const paginacionContainer = document.querySelector('.paginacion');
        if (paginacionContainer) {
            paginacionContainer.style.display = 'none';
        }
    }

    function manejarExportacion(opcion) {
        switch (opcion) {
            case 'pdf-medidor':
                exportarPDF();
                break;
        }
    }

    async function exportarPDF() {
        if (!dispositivoActual) {
            alert('No hay dispositivo seleccionado');
            return;
        }

        if (parametrosDispositivo.length === 0) {
            alert('No hay parámetros vinculados al dispositivo');
            return;
        }

        try {
            const { jsPDF } = window.jspdf;
            const doc = new jsPDF();
            
            const fechaReporte = new Date(fechaInput.value).toLocaleDateString('es-ES');
            const nombreDispositivo = dispositivoActual.nombre;
            const hayDatos = datosReales && datosReales.tiene_datos;
            
            
            doc.setFontSize(16);
            doc.text(`Reporte de Mediciones - ${nombreDispositivo}`, 14, 15);
            doc.setFontSize(12);
            doc.text(`Fecha: ${fechaReporte}`, 14, 22);
            doc.text(`Generado: ${new Date().toLocaleString('es-ES')}`, 14, 29);
            
            if (!hayDatos) {
                doc.setFontSize(14);
                doc.text('No hay lecturas disponibles para esta fecha', 14, 45);
                doc.setFontSize(10);
                doc.text('El dispositivo no registró datos en el período seleccionado', 14, 55);
            } else {
                const gruposParametros = [];
                const maxColumnasPorTabla = 7;
                
                for (let i = 0; i < parametrosDispositivo.length; i += maxColumnasPorTabla) {
                    gruposParametros.push(parametrosDispositivo.slice(i, i + maxColumnasPorTabla));
                }
                
                let startY = 40;
                
              
                for (let grupoIndex = 0; grupoIndex < gruposParametros.length; grupoIndex++) {
                    const grupo = gruposParametros[grupoIndex];
                    
             
                    if (grupoIndex > 0) {
                        doc.addPage();
                        startY = 20; 
                    }
                    
                
                    if (gruposParametros.length > 1) {
                        doc.setFontSize(11);
                        doc.text(`Tabla ${grupoIndex + 1} de ${gruposParametros.length}`, 14, startY - 5);
                        startY += 5;
                    }
                    
              
                    const datosTabla = [];
                    const headers = ['Hora'];
                    
              
                    grupo.forEach(parametro => {
                        headers.push(`${parametro.parametro_nombre} (${parametro.unidad_medida || ''})`);
                    });
                    
   
                    const horasAMostrar = 24;
                    
                    
                    for (let hora = 0; hora < horasAMostrar; hora++) {
                        const fila = [`${hora.toString().padStart(2, '0')}:00`];
                        
                        grupo.forEach(parametro => {
                            const datoHora = obtenerDatoReal(parametro.parametro_id, hora);
                            if (datoHora) {
                                fila.push(formatearValor(datoHora.valor_filtrado));
                            } else {
                                fila.push('-');
                            }
                        });
                        
                        datosTabla.push(fila);
                    }
                    
             
                    doc.autoTable({
                        head: [headers],
                        body: datosTabla,
                        startY: startY,
                        styles: { 
                            fontSize: 7,
                            cellPadding: 2,
                            overflow: 'linebreak',
                            cellWidth: 'auto'
                        },
                        headStyles: { 
                            fillColor: [41, 128, 185],
                            fontSize: 8,
                            fontStyle: 'bold',
                            textColor: [255, 255, 255]
                        },
                        alternateRowStyles: { 
                            fillColor: [245, 245, 245] 
                        },
                        margin: { top: startY },
                        tableWidth: 'auto',
                        columnStyles: {
                            0: { 
                                cellWidth: 25,
                                fontStyle: 'bold'
                            }
                        },
                        didDrawPage: function(data) {
                            
                            const pageCount = doc.internal.getNumberOfPages();
                            doc.setFontSize(8);
                            doc.text(
                                `Página ${doc.internal.getCurrentPageInfo().pageNumber} de ${pageCount}`,
                                data.settings.margin.left,
                                doc.internal.pageSize.height - 10
                            );
                        }
                    });
                    
          
                    if (grupoIndex < gruposParametros.length - 1) {
                        startY = 20;
                    }
                }
            }
            
     
            doc.save(`reporte_${nombreDispositivo}_${fechaInput.value}.pdf`);
            
        } catch (error) {
            console.error('Error generando PDF:', error);
            alert('Error al generar el PDF. Asegúrate de que la librería jsPDF esté cargada correctamente.');
        }
    }

  
    window.addEventListener('resize', function() {
        if (parametrosDispositivo.length > 0) {
            ajustarTamanioLetra();
        }
    });

 
    inicializar();
});