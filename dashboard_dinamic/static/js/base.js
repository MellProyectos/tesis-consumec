const chevronLeftElem = document.getElementById('chevron_left');
const chevronRightBtn = document.querySelector('.links_menu button');
const linksMenuElem = document.querySelector('.links_menu');


const chevronLeftIcon = chevronLeftElem ? chevronLeftElem.querySelector('img') : null;


function showMenu() {
    if (!linksMenuElem) return;
    linksMenuElem.style.display = 'block';
    linksMenuElem.classList.remove('hide');
    linksMenuElem.classList.add('show');
    if (chevronLeftIcon) {
        chevronLeftIcon.style.display = 'none'; 
    }
}


function hideMenu() {
    if (!linksMenuElem) return;
    linksMenuElem.classList.remove('show');
    linksMenuElem.classList.add('hide');
    setTimeout(() => {
        linksMenuElem.style.display = 'none';
    }, 300);
    if (chevronLeftIcon) {
        chevronLeftIcon.style.display = 'block'; 
    }
}


if (chevronLeftElem) {
    chevronLeftElem.addEventListener('click', () => {
        if (!linksMenuElem.classList.contains('show')) {
            showMenu();
        }
    });
}


if (chevronRightBtn) {
    chevronRightBtn.addEventListener('click', () => {
        hideMenu();
    });
}



document.addEventListener('DOMContentLoaded', function() {
    const selector = document.getElementById('seleccion_dispositivo');
 
    if (selector) {
        selector.addEventListener('change', function() {
            const dispositivoId = this.value;
            
            if (!dispositivoId) {
                return;
            }

        
            fetch(`/chartjs_dinamic/api/parametros/${dispositivoId}/`)
                .then(response => response.json())
                .then(data => {
                    console.log('✅ Parámetros cargados para dispositivo:', dispositivoId, data);
                    
                   
                    document.dispatchEvent(new CustomEvent('deviceChanged', {
                        detail: {
                            device: dispositivoId,
                            deviceData: data
                        }
                    }));
                })
                .catch(error => {
                    console.error('Error al obtener datos del dispositivo:', error);
                });
        });
    }
});

