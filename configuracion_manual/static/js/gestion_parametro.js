
document.addEventListener("DOMContentLoaded", function () {

    const csrftoken = (function() {
        function getCookie(name) {
            let cookieValue = null;
            if (document.cookie && document.cookie !== '') {
                const cookies = document.cookie.split(';');
                for (let i = 0; i < cookies.length; i++) {
                    const cookie = cookies[i].trim();
                    if (cookie.substring(0, name.length + 1) === (name + '=')) {
                        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                        break;
                    }
                }
            }
            return cookieValue;
        }
        return getCookie('csrftoken');
    })();

    const match = window.location.pathname.match(/\/dispositivos\/parametros\/(\d+)/);
    const dispositivoId = match ? match[1] : null;

   
    const selectParametro = document.getElementById('parametro-maestro');
    const infoUnidad = document.getElementById('info-unidad');
    
    if (selectParametro && infoUnidad) {
        selectParametro.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            if (selectedOption.value) {
                const unidadSimbolo = selectedOption.getAttribute('data-unidad');
                const unidadNombre = selectedOption.getAttribute('data-unidad-nombre');
                infoUnidad.innerHTML = `<strong>Unidad de medida:</strong> ${unidadNombre} (${unidadSimbolo})`;
            } else {
                infoUnidad.textContent = 'Selecciona un parámetro para ver su unidad de medida';
            }
        });
    }


    const formAgregar = document.getElementById('form-agregar-parametro');
    if (formAgregar && dispositivoId) {
        formAgregar.addEventListener('submit', function(e) {
            e.preventDefault();
            agregarParametroADispositivo();
        });
    }

    function agregarParametroADispositivo() {
        const parametroSelect = document.getElementById('parametro-maestro');
        const parametroNombre = parametroSelect.options[parametroSelect.selectedIndex].text;
        const unidadInfo = parametroSelect.options[parametroSelect.selectedIndex].getAttribute('data-unidad-nombre');
        
        if (unidadInfo === 'No definida') {
            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    title: '❌ Error',
                    text: 'Este parámetro maestro no tiene unidad de medida definida. Edita el parámetro maestro primero.',
                    icon: 'error',
                    confirmButtonText: 'Entendido'
                });
            } else {
                alert('Error: Este parámetro maestro no tiene unidad de medida definida.');
            }
            return;
        }

        const formData = new FormData(formAgregar);
        const url = `/dispositivos/parametros/agregar/${dispositivoId}/`;

        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: formData
        })
        .then(async response => {
            const data = await response.json();
            if (!response.ok) throw new Error(data.error || 'Error del servidor');
            return data;
        })
        .then(result => {
            if (result.success) {
                if (typeof Swal !== 'undefined') {
                    Swal.fire({
                        title: '✅ Vinculado',
                        text: result.message,
                        icon: 'success',
                        timer: 2000,
                        showConfirmButton: false
                    }).then(() => location.reload());
                } else {
                    alert(result.message);
                    location.reload();
                }
            } else {
                throw new Error(result.error);
            }
        })
        .catch(error => {
            console.error('Error al vincular parámetro:', error);
            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    title: '❌ Error',
                    text: error.message,
                    icon: 'error',
                    confirmButtonText: 'Entendido'
                });
            } else {
                alert('Error: ' + error.message);
            }
        });
    }

    if (dispositivoId) {
        document.addEventListener('click', function(e) {
            if (e.target.classList.contains('eliminar-parametro-dispositivo')) {
                e.preventDefault();
                e.stopImmediatePropagation();
                
                const button = e.target;
                const configId = button.getAttribute('data-config-id');
                const parametroNombre = button.getAttribute('data-parametro-nombre');
                const elemento = button.closest('.parametro-configurado');

                if (!configId || !elemento) {
                    console.error('No se pudo obtener ID o elemento del parámetro configurado');
                    return;
                }

                const confirmarDesvinculacion = () => {
                    const url = `/dispositivos/parametros/eliminar/${dispositivoId}/${configId}/`;
                    fetch(url, {
                        method: 'DELETE',
                        headers: { 
                            'X-CSRFToken': csrftoken,
                            'X-Requested-With': 'XMLHttpRequest',
                            'Content-Type': 'application/json'
                        }
                    })
                    .then(async response => {
                        if (!response.ok) {
                            const errorText = await response.text();
                            throw new Error(`HTTP ${response.status}: ${errorText}`);
                        }
                        return response.json();
                    })
                    .then(result => {
                        if (result.success) {
                            if (typeof Swal !== 'undefined') {
                                Swal.fire({
                                    title: '✅ Desvinculado',
                                    text: result.message,
                                    icon: 'success',
                                    timer: 2000,
                                    showConfirmButton: false
                                }).then(() => {
                                    elemento.style.transition = 'all 0.5s ease';
                                    elemento.style.opacity = '0';
                                    elemento.style.transform = 'translateX(-100%)';
                                    setTimeout(() => {
                                        elemento.remove();
                                        const lista = document.getElementById('lista-parametros-configurados');
                                        if (lista && lista.children.length === 0) {
                                            lista.innerHTML = `<div class="alert alert-info">Este dispositivo aún no tiene parámetros configurados.</div>`;
                                        }
                                    }, 500);
                                });
                            } else {
                                alert(result.message);
                                elemento.remove();
                            }
                        } else {
                            throw new Error(result.error || 'Error desconocido');
                        }
                    })
                    .catch(error => {
                        console.error('Error al desvincular:', error);
                        if (typeof Swal !== 'undefined') {
                            Swal.fire({
                                title: '❌ Error',
                                text: `Error desvinculando parámetro "${parametroNombre}": ${error.message}`,
                                icon: 'error',
                                confirmButtonText: 'Entendido'
                            });
                        } else {
                            alert(`Error: ${error.message}`);
                        }
                    });
                };

                if (typeof Swal !== 'undefined') {
                    Swal.fire({
                        title: '🔗 Confirmar Desvinculación',
                        html: `¿Estás seguro de desvincular <b>"${parametroNombre}"</b> del dispositivo?<br><small>El parámetro maestro permanecerá en el sistema.</small>`,
                        icon: 'question',
                        showCancelButton: true,
                        confirmButtonColor: '#d33',
                        cancelButtonColor: '#3085d6',
                        confirmButtonText: 'Sí, desvincular',
                        cancelButtonText: 'Cancelar'
                    }).then(result => {
                        if (result.isConfirmed) confirmarDesvinculacion();
                    });
                } else {
                    if (confirm(`¿Desvincular parámetro "${parametroNombre}" del dispositivo?`)) confirmarDesvinculacion();
                }
            }
        });
    }

  
    function eliminarParametroMaestro(parametroId, parametroNombre, elementoFila) {
        const url = `/parametros/eliminar/${parametroId}/`;
        fetch(url, {
            method: 'DELETE',
            headers: {
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest',
                'Content-Type': 'application/json'
            }
        })
        .then(async response => {
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`HTTP ${response.status}: ${errorText}`);
            }
            return response.json();
        })
        .then(result => {
            if (result.success) {
                if (typeof Swal !== 'undefined') {
                    Swal.fire({
                        title: '✅ Eliminado',
                        text: `Parámetro "${parametroNombre}" eliminado permanentemente con todas sus configuraciones y lecturas.`,
                        icon: 'success',
                        timer: 2000,
                        showConfirmButton: false
                    }).then(() => {
                        if (elementoFila) elementoFila.remove();
                        else location.reload();
                    });
                } else {
                    alert(`Parámetro "${parametroNombre}" eliminado.`);
                    if (elementoFila) elementoFila.remove();
                    else location.reload();
                }
            } else {
                throw new Error(result.error || 'Error desconocido');
            }
        })
        .catch(error => {
            console.error('Error eliminando parámetro maestro:', error);
            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    title: '❌ Error',
                    text: `No se pudo eliminar "${parametroNombre}": ${error.message}`,
                    icon: 'error',
                    confirmButtonText: 'Entendido'
                });
            } else {
                alert(`Error: ${error.message}`);
            }
        });
    }


    document.querySelectorAll('.eliminar-parametro-maestro').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopImmediatePropagation();
            const paramId = this.getAttribute('data-id');
            const paramNombre = this.getAttribute('data-nombre') || 'este parámetro';
            const fila = this.closest('tr'); // o el contenedor que corresponda

            if (!paramId) {
                console.error('Falta data-id en el botón eliminar-parametro-maestro');
                return;
            }

            const confirmar = () => eliminarParametroMaestro(paramId, paramNombre, fila);

            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    title: '⚠️ Eliminar Parámetro Maestro',
                    html: `¿Estás seguro de eliminar <b>"${paramNombre}"</b>?<br><span style="color:red;">Esta acción eliminará también todas las configuraciones y lecturas asociadas a este parámetro en cualquier dispositivo. No se puede deshacer.</span>`,
                    icon: 'warning',
                    showCancelButton: true,
                    confirmButtonColor: '#d33',
                    cancelButtonColor: '#3085d6',
                    confirmButtonText: 'Sí, eliminar permanentemente',
                    cancelButtonText: 'Cancelar'
                }).then(result => {
                    if (result.isConfirmed) confirmar();
                });
            } else {
                if (confirm(`¿Eliminar permanentemente el parámetro "${paramNombre}"?\nSe perderán TODAS las configuraciones y lecturas asociadas.`)) {
                    confirmar();
                }
            }
        });
    });


    const codigoModbusInput = document.getElementById('codigo-modbus');
    if (codigoModbusInput) {
        codigoModbusInput.addEventListener('input', function() {
            let value = parseInt(this.value);
            if (isNaN(value)) value = 0;
            if (value < 0) this.value = 0;
            if (value > 65535) this.value = 65535;
        });
    }

    console.log("Sistema de gestión de parámetros (incluyendo eliminación de maestros) cargado correctamente");
});
