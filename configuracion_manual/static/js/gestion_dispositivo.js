document.addEventListener("DOMContentLoaded", function () {

    if (!document.getElementById('swal-custom-styles')) {
        const style = document.createElement('style');
        style.id = 'swal-custom-styles';
        style.textContent = `
            .btn-swal-success {
                background-color: #2c7da0 !important;
                color: white !important;
                border: none !important;
                border-radius: 8px !important;
                padding: 10px 24px !important;
                font-weight: 600 !important;
                font-size: 14px !important;
                transition: all 0.2s ease !important;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1) !important;
            }
            .btn-swal-success:hover {
                background-color: #1f5e7a !important;
                transform: translateY(-1px) !important;
                box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important;
                cursor: pointer !important;
            }
        `;
        document.head.appendChild(style);
    }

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

   
    const tabla = document.getElementById('tabla-dispositivos');
    const detalle = document.getElementById('detalle-dispositivo');
    const formDetalle = document.getElementById('form-detalle-disp');
    const formNuevo = document.getElementById('form-nuevo-disp');

  
    function mostrarMensajeExito(mensaje, callback) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                title: '✅ Cambio guardado',
                text: mensaje,
                icon: 'success',
                confirmButtonText: 'Aceptar',
                background: '#fff',
                customClass: {
                    confirmButton: 'btn-swal-success'
                },
                buttonsStyling: false
            }).then(callback);
            return;
        }
        
        const modal = document.createElement('div');
        modal.style.position = 'fixed';
        modal.style.top = '0';
        modal.style.left = '0';
        modal.style.width = '100%';
        modal.style.height = '100%';
        modal.style.backgroundColor = 'rgba(0,0,0,0.5)';
        modal.style.display = 'flex';
        modal.style.alignItems = 'center';
        modal.style.justifyContent = 'center';
        modal.style.zIndex = '9999';
        
        const card = document.createElement('div');
        card.style.backgroundColor = '#fff';
        card.style.borderRadius = '16px';
        card.style.padding = '24px';
        card.style.minWidth = '300px';
        card.style.textAlign = 'center';
        card.style.boxShadow = '0 20px 35px -8px rgba(0,0,0,0.2)';
        card.style.fontFamily = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
        
        const icon = document.createElement('div');
        icon.innerHTML = '✅';
        icon.style.fontSize = '48px';
        icon.style.marginBottom = '16px';
        
        const title = document.createElement('h3');
        title.textContent = 'Cambio guardado';
        title.style.margin = '0 0 8px 0';
        title.style.color = '#1e293b';
        
        const msg = document.createElement('p');
        msg.textContent = mensaje;
        msg.style.margin = '0 0 24px 0';
        msg.style.color = '#475569';
        
        const btn = document.createElement('button');
        btn.textContent = 'Aceptar';
        btn.style.backgroundColor = '#2c7da0';
        btn.style.color = 'white';
        btn.style.border = 'none';
        btn.style.borderRadius = '8px';
        btn.style.padding = '10px 24px';
        btn.style.fontSize = '14px';
        btn.style.fontWeight = '600';
        btn.style.cursor = 'pointer';
        btn.style.transition = 'all 0.2s ease';
        btn.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
        
        btn.addEventListener('mouseenter', () => {
            btn.style.backgroundColor = '#1f5e7a';
            btn.style.transform = 'translateY(-1px)';
            btn.style.boxShadow = '0 4px 8px rgba(0,0,0,0.15)';
        });
        btn.addEventListener('mouseleave', () => {
            btn.style.backgroundColor = '#2c7da0';
            btn.style.transform = 'translateY(0)';
            btn.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
        });
        
        btn.onclick = () => {
            document.body.removeChild(modal);
            if (callback) callback();
        };
        
        card.appendChild(icon);
        card.appendChild(title);
        card.appendChild(msg);
        card.appendChild(btn);
        modal.appendChild(card);
        document.body.appendChild(modal);
    }

    function mostrarMensajeError(mensaje) {
        if (typeof Swal !== 'undefined') {
            Swal.fire({
                title: '❌ Error',
                text: mensaje,
                icon: 'error',
                confirmButtonText: 'Entendido',
                confirmButtonColor: '#d33'
            });
        } else {
            alert(mensaje);
        }
    }

    
    function isValidIP(ip) {
        const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/;
        if (!ipRegex.test(ip)) return false;
        const octetos = ip.split('.');
        return octetos.every(octeto => {
            const num = parseInt(octeto, 10);
            return num >= 0 && num <= 255 && octeto === num.toString();
        });
    }

  
    function add_dispositivo(event) {
        if (event) event.preventDefault();
        const form = document.getElementById('form-nuevo-disp');
        if (!form) {
            console.error('Formulario de agregar dispositivo no encontrado');
            return false;
        }
        const nombre = form.querySelector('[name="nombre"]').value.trim();
        const ip = form.querySelector('[name="ip_dispositivo"]').value.trim();
        const unitId = form.querySelector('[name="unit_id"]').value;
        
        if (!nombre) {
            alert('El nombre del dispositivo es obligatorio');
            return false;
        }
        if (!ip) {
            alert('La dirección IP del dispositivo es obligatoria');
            return false;
        }
        if (!isValidIP(ip)) {
            alert('Por favor ingresa una dirección IP válida (ej: 192.168.1.100)');
            return false;
        }
        if (unitId && (unitId < 1 || unitId > 255)) {
            alert('Unit ID debe estar entre 1 y 255');
            return false;
        }
        form.submit();
        return true;
    }

    
    if (formNuevo) {
        formNuevo.addEventListener('submit', function(e) {
            add_dispositivo(e);
        });
    }


    if (formDetalle) {
        formDetalle.addEventListener('submit', function(event) {
            event.preventDefault();
            const dispositivoId = this.dataset.dispositivoId;
            if (dispositivoId) {
                editarDispositivo(dispositivoId);
            }
        });
    }

   
    function construirListaParametros(parametros) {
        const cont = document.getElementById('lista-parametros-disp');
        if (!cont) return;
        cont.innerHTML = '';
        parametros.forEach(p => {
            const id = p.parametro_id || p.id;
            const html = `
                <div class="param-row" data-param-id="${id}">
                    <span class="param-nombre">${p.nombre}</span>
                    <input class="form-control codigo-param" type="text" value="${p.codigo_modbus || ''}" placeholder="Código Modbus">
                    <button class="btn btn-sm btn-danger quitar-param">Quitar</button>
                </div>
            `;
            cont.insertAdjacentHTML('beforeend', html);
        });
        cont.querySelectorAll('.quitar-param').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                const pr = e.target.closest('.param-row');
                if (pr) pr.remove();
            });
        });
    }

    
    if (tabla) {
        document.querySelectorAll('#tabla-dispositivos tr[data-id]').forEach(tr => {
            tr.addEventListener('click', () => {
                const id = tr.dataset.id;
                if (!id) return;
                fetch(`/dispositivos/editar/${id}/`, { 
                    headers: { 'X-CSRFToken': csrftoken }
                })
                .then(r => {
                    if (!r.ok) throw new Error('Error en la respuesta del servidor');
                    return r.json();
                })
                .then(data => {
                    if (detalle) detalle.style.display = 'block';
                    if (formDetalle) {
                        if (formDetalle.querySelector('input[name="id"]'))
                            formDetalle.querySelector('input[name="id"]').value = data.id || '';
                        if (formDetalle.querySelector('input[name="nombre"]'))
                            formDetalle.querySelector('input[name="nombre"]').value = data.nombre || '';
                        if (formDetalle.querySelector('input[name="ip_dispositivo"]'))
                            formDetalle.querySelector('input[name="ip_dispositivo"]').value = data.ip_dispositivo || '';
                        if (formDetalle.querySelector('input[name="unit_id"]'))
                            formDetalle.querySelector('input[name="unit_id"]').value = data.unit_id || '';
                        if (formDetalle.querySelector('input[name="codigo_acceso"]'))
                            formDetalle.querySelector('input[name="codigo_acceso"]').value = data.codigo_acceso || '';
                    }
                    if (data.parametros) construirListaParametros(data.parametros);
                })
            });
        });
    }


    window.editarDispositivo = function(dispositivoId) {
        if (!dispositivoId) {
            alert('ID de dispositivo no válido');
            return;
        }
        const url = `/dispositivos/editar/${dispositivoId}/`;
        const form = document.getElementById('form-detalle-disp');
        if (!form) {
            alert('Formulario de edición no encontrado');
            return;
        }
        const formData = new FormData(form);
        const parametros = [];
        document.querySelectorAll('.param-row').forEach(row => {
            const parametroId = row.dataset.paramId;
            const codigoModbus = row.querySelector('.codigo-param')?.value;
            const unidadSelect = row.querySelector('select.unidad-medida');
            const unidadId = unidadSelect ? unidadSelect.value : null;
            if (parametroId && codigoModbus) {
                parametros.push({
                    parametro_id: parametroId,
                    codigo_modbus: codigoModbus,
                    unidad_id: unidadId
                });
            }
        });
        const data = {
            nombre: formData.get('nombre'),
            ip_dispositivo: formData.get('ip_dispositivo'),
            unit_id: formData.get('unit_id') || null,
            codigo_acceso: formData.get('codigo_acceso') || '',
            localizacion: formData.get('localizacion') || '',
            parametros: parametros
        };

        fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify(data)
        })
        .then(response => {
            if (!response.ok) throw new Error('Error en la respuesta del servidor');
            return response.json();
        })
        .then(result => {
            if (result.success) {
                const successMsg = result.message || 'El cambio se ha guardado correctamente.';
                mostrarMensajeExito(successMsg, () => {
                    window.location.href = `/dispositivos/`;
                });
            } else {
                const errorMsg = result.errors ? JSON.stringify(result.errors) : result.message;
                mostrarMensajeError('Error: ' + errorMsg);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            mostrarMensajeError('Ocurrió un error al intentar editar el dispositivo.');
        });
    };

  
    const btnAddParam = document.getElementById('btn-add-param');
    if (btnAddParam) {
        btnAddParam.addEventListener('click', () => {
            const sel = document.getElementById('select-param-add');
            const cont = document.getElementById('lista-parametros-disp');
            if (!sel || !cont) return;
            const pid = sel.value;
            const text = sel.options[sel.selectedIndex].text;
            if (!pid) return;
            const el = document.createElement('div');
            el.classList.add('param-row');
            el.dataset.paramId = pid;
            el.innerHTML = `
                <span class="param-nombre">${text}</span>
                <input class="form-control codigo-param" type="text" placeholder="Código Modbus">
                <button class="btn btn-sm btn-danger quitar-param">Quitar</button>
            `;
            cont.appendChild(el);
            el.querySelector('.quitar-param').addEventListener('click', () => el.remove());
        });
    }

    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('eliminar-disp')) {
            e.preventDefault();
            e.stopImmediatePropagation();
            const button = e.target;
            const id = button.getAttribute('data-id');
            const nombre = button.getAttribute('data-nombre') || 'Dispositivo';
            const fila = button.closest('tr');
            if (!id || !fila) {
                console.error('No se pudo obtener ID o fila del dispositivo');
                return;
            }
            const confirmarEliminacion = () => {
                const url = `/dispositivos/delete/${id}/`;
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
                                text: result.message,
                                icon: 'success',
                                timer: 2000,
                                showConfirmButton: false
                            }).then(() => {
                                fila.style.transition = 'all 0.5s ease';
                                fila.style.opacity = '0';
                                fila.style.transform = 'translateX(-100%)';
                                setTimeout(() => fila.remove(), 500);
                            });
                        } else {
                            alert(result.message);
                            fila.remove();
                        }
                    } else {
                        throw new Error(result.error || 'Error desconocido del servidor');
                    }
                })
                .catch(error => {
                    console.error('Error eliminando:', error);
                    const errorMsg = `Error eliminando dispositivo "${nombre}": ${error.message}`;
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
                    title: '🗑️ Confirmar Eliminación',
                    html: `¿Estás seguro de eliminar el dispositivo <b>"${nombre}"</b>?<br>
                          <small class="text-danger">Esta acción no se puede deshacer. Se eliminarán todas las configuraciones asociadas.</small>`,
                    icon: 'warning',
                    showCancelButton: true,
                    confirmButtonColor: '#d33',
                    cancelButtonColor: '#3085d6',
                    confirmButtonText: 'Sí, eliminar',
                    cancelButtonText: 'Cancelar',
                    reverseButtons: true
                }).then(result => {
                    if (result.isConfirmed) confirmarEliminacion();
                });
            } else {
                if (confirm(`¿Eliminar dispositivo "${nombre}"?\n\nEsta acción eliminará todas las configuraciones asociadas y no se puede deshacer.`)) {
                    confirmarEliminacion();
                }
            }
        }
    });

    console.log("Sistema de gestión de dispositivos cargado correctamente");
});

