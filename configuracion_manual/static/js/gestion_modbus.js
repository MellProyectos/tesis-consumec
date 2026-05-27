// gestion_modbus.js - Manejo de generación de archivos modbus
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

    // Función para generar modbus via AJAX
    function generarModbusDispositivo(dispositivoId, dispositivoNombre) {
        const url = `/dispositivos/generar_modbus/${dispositivoId}/`;
        
        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                Swal.fire({
                    title: '✅ Archivo Generado',
                    html: `
                        <p>${result.mensaje}</p>
                        <div class="text-start">
                            <strong>Detalles:</strong>
                            <ul>
                                <li>Archivo: <code>${result.archivo}</code></li>
                                <li>Parámetros incluidos: ${result.parametros_incluidos}</li>
                                <li>Ruta: ${result.ruta}</li>
                            </ul>
                        </div>
                    `,
                    icon: 'success',
                    confirmButtonText: 'Excelente'
                });
            } else {
                Swal.fire({
                    title: '❌ Error',
                    text: result.error,
                    icon: 'error',
                    confirmButtonText: 'Entendido'
                });
            }
        })
        .catch(error => {
            console.error('Error:', error);
            Swal.fire({
                title: '❌ Error',
                text: 'Error de conexión al generar archivo',
                icon: 'error',
                confirmButtonText: 'Entendido'
            });
        });
    }

    // Asignar evento a botones de generación
    document.querySelectorAll('.btn-generar-modbus').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const dispositivoId = this.dataset.dispositivoId;
            const dispositivoNombre = this.dataset.dispositivoNombre;
            
            Swal.fire({
                title: '🔧 Generar Archivo Modbus',
                html: `¿Generar archivo modbus.py para <b>${dispositivoNombre}</b>?<br>
                      <small class="text-info">
                      Se creará el archivo <code>dispositivo${dispositivoId}.py</code> con todos los parámetros configurados.
                      </small>`,
                icon: 'question',
                showCancelButton: true,
                confirmButtonColor: '#28a745',
                cancelButtonColor: '#6c757d',
                confirmButtonText: 'Sí, generar',
                cancelButtonText: 'Cancelar'
            }).then(result => {
                if (result.isConfirmed) {
                    generarModbusDispositivo(dispositivoId, dispositivoNombre);
                }
            });
        });
    });
});