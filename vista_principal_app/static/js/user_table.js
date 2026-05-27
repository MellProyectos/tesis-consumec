// user_table.js (modificado)
document.addEventListener("DOMContentLoaded", function () {
    const tableBody = document.querySelector(".user-table tbody");
    const url = "/usuarios-tabla/";
    
    function loadUsers() {
        fetch(url)
            .then(response => response.json())
            .then(data => {
                tableBody.innerHTML = "";
                data.forEach(user => {
                    const row = document.createElement("tr");
                    row.innerHTML = `
                        <td>${user.user_name}</td>
                        <td>${user.email}</td>
                        <td>${user.is_active ? 'Activo' : 'Inactivo'}</td>
                        <td>${user.grupos.join(', ') || 'Sin grupo'}</td>
                    `;
                    tableBody.appendChild(row);
                });
            })
            .catch(error => console.error("Error:", error));
    }
    
    loadUsers();
});