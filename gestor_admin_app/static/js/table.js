document.addEventListener("DOMContentLoaded", function () {
    const tablaCuerpo = document.getElementById("tabla-cuerpo");

    if (!tablaCuerpo) {
        console.error("❌ Error: No se encontró el elemento <tbody> con ID 'tabla-cuerpo'.");
        return;
    }

    function cargarDatos() {
        fetch("/table/")  
            .then((response) => response.json())
            .then((data) => {
                if (data.error) {
                    console.warn("⚠️ No hay datos disponibles.");
                    return;
                }

             
                tablaCuerpo.innerHTML = "";

           
                data.mediciones.forEach((medicion) => {
                    const fila = document.createElement("tr");

                   
                    const celdas = [
                        medicion.timestamp,
                        medicion.energia_activa_total,
                        medicion.corriente,
                        medicion.voltaje_a,
                        medicion.voltaje_b,
                        medicion.voltaje_c,
                        medicion.potencia_activa,
                        medicion.potencia_reactiva,
                        medicion.potencia_aparente,
                        medicion.factor_potencia_a,
                        medicion.factor_potencia_b,
                        medicion.factor_potencia_c,
                    ];

                    celdas.forEach((valor) => {
                        const celda = document.createElement("td");
                        celda.textContent = valor;
                        fila.appendChild(celda);
                    });

                    tablaCuerpo.appendChild(fila);
                });
            })
            .catch((error) => console.error("❌ Error al cargar los datos:", error));
    }


    cargarDatos();

  
    setInterval(cargarDatos, 5000);
});



