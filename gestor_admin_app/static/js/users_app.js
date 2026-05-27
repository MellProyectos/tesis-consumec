document.addEventListener("DOMContentLoaded", function () {
    const user_table = document.querySelector("#user_table tbody"); 
    const botonAnterior = document.querySelector(".paginacion button:first-child");
    const botonSiguiente = document.querySelector(".paginacion button:last-child");

    if (!user_table || !botonAnterior || !botonSiguiente) {
        console.error("❌ Error: No se encontraron los elementos necesarios.");
        return;
    }

    let paginaActual = 1;  
    const usuariosPorPagina = 5; 
    let todosLosUsuarios = [];  

    function cargarDatos() {
        fetch("/admin_tabla_users_consumec/")  
            .then((response) => response.json())
            .then((data) => {
                if (data.error) {
                    console.warn("⚠️ No hay datos disponibles.");
                    return;
                }
            
                
                todosLosUsuarios = data.usuarios

             
                mostrarUsuarios(paginaActual);
            })
            .catch((error) => console.error("❌ Error al cargar los datos:", error));
    }

    function mostrarUsuarios(pagina) {
   
        user_table.innerHTML = "";

        
        const inicio = (pagina - 1) * usuariosPorPagina;
        const fin = inicio + usuariosPorPagina;
        const usuariosPagina = todosLosUsuarios.slice(inicio, fin);

      
        usuariosPagina.forEach((usuario) => {
            const fila = document.createElement("tr");

           
            const celdas = [
                usuario.id, 
                usuario.user_name,
                usuario.email,
                usuario.grupos.join(', '),
                usuario.is_active ? "Sí" : "No"
            ];

            celdas.forEach((valor) => {
                const celda = document.createElement("td");
                celda.textContent = valor;
                fila.appendChild(celda);
            });

            user_table.appendChild(fila);
        });

     
        actualizarBotonesPaginacion();
    }

    function cambiarPagina(direccion) {
        const nuevaPagina = paginaActual + direccion;


        if (nuevaPagina >= 1 && nuevaPagina <= Math.ceil(todosLosUsuarios.length / usuariosPorPagina)) {
            paginaActual = nuevaPagina;
            mostrarUsuarios(paginaActual);
        }
    }

    function actualizarBotonesPaginacion() {
        const totalPaginas = Math.ceil(todosLosUsuarios.length / usuariosPorPagina);

       
        botonAnterior.disabled = paginaActual === 1;


        botonSiguiente.disabled = paginaActual === totalPaginas;
    }


    cargarDatos();

  
    botonAnterior.addEventListener("click", () => cambiarPagina(-1));
    botonSiguiente.addEventListener("click", () => cambiarPagina(1));
});