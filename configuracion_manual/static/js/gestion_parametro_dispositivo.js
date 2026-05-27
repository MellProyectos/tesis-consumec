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

    const dispositivoId = window.location.pathname.match(/\/dispositivos\/parametros\/(\d+)/)[1];
    
   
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
    if (formAgregar) {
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
            
            if (!response.ok) {
                throw new Error(data.error || 'Error del servidor');
            }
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
                    }).then(() => {
                        location.reload();
                    });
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

            console.log('Intentando desvincular parámetro del dispositivo:', {configId, parametroNombre});

        
            const confirmarDesvinculacion = () => {
                const url = `/dispositivos/parametros/eliminar/${dispositivoId}/${configId}/`;
                
                console.log('Enviando DELETE a:', url);
                
                fetch(url, {
                    method: 'DELETE',
                    headers: { 
                        'X-CSRFToken': csrftoken,
                        'X-Requested-With': 'XMLHttpRequest',
                        'Content-Type': 'application/json'
                    }
                })
                .then(async response => {
                    console.log('Respuesta HTTP:', response.status);
                    
                    if (!response.ok) {
                        const errorText = await response.text();
                        throw new Error(`HTTP ${response.status}: ${errorText}`);
                    }
                    return response.json();
                })
                .then(result => {
                    console.log('Resultado JSON:', result);
                    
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
                                    console.log('Parámetro desvinculado del DOM');
                                    
                                 
                                    const lista = document.getElementById('lista-parametros-configurados');
                                    if (lista.children.length === 0) {
                                        lista.innerHTML = `
                                            <div class="alert alert-info" role="alert">
                                                Este dispositivo aún no tiene parámetros configurados.
                                            </div>
                                        `;
                                    }
                                }, 500);
                            });
                        } else {
                            alert(result.message);
                            elemento.remove();
                        }
                    } else {
                        throw new Error(result.error || 'Error desconocido del servidor');
                    }
                })
                .catch(error => {
                    console.error('Error completo al desvincular:', error);
                    
                    const errorMsg = `Error desvinculando parámetro "${parametroNombre}": ${error.message}`;
                    
                    if (typeof Swal !== 'undefined') {
                        Swal.fire({
                            title: '❌ Error',
                            text: errorMsg,
                            icon: 'error',
                            confirmButtonText: 'Entendido'
                        });
                    } else {
                        alert(errorMsg);
                    }
                });
            };

          
            if (typeof Swal !== 'undefined') {
                Swal.fire({
                    title: '🔗 Confirmar Desvinculación',
                    html: `¿Estás seguro de desvincular el parámetro <b>"${parametroNombre}"</b> del dispositivo?<br>
                          <small class="text-info">
                          ⓘ Esta acción solo desvinculará el parámetro de este dispositivo.<br>
                          El parámetro maestro permanecerá en el sistema y disponible para otros dispositivos.
                          </small>`,
                    icon: 'question',
                    showCancelButton: true,
                    confirmButtonColor: '#d33',
                    cancelButtonColor: '#3085d6',
                    confirmButtonText: 'Sí, desvincular',
                    cancelButtonText: 'Cancelar',
                    reverseButtons: true,
                    backdrop: true
                }).then(result => {
                    if (result.isConfirmed) {
                        confirmarDesvinculacion();
                    }
                });
            } else {
                if (confirm(`¿Desvincular parámetro "${parametroNombre}" del dispositivo?\n\nEsta acción solo desvincula el parámetro de este dispositivo. El parámetro maestro permanecerá disponible.`)) {
                    confirmarDesvinculacion();
                }
            }
            
            return false;
        }
    });

   
    const codigoModbusInput = document.getElementById('codigo-modbus');
    if (codigoModbusInput) {
        codigoModbusInput.addEventListener('input', function() {
            const value = parseInt(this.value);
            if (value < 0) this.value = 0;
            if (value > 65535) this.value = 65535;
        });
    }

    console.log("Sistema de gestión de parámetros por dispositivo cargado correctamente");
});