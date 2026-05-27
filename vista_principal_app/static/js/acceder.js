document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('loginForm');
    const errorContainer = document.getElementById('errorMessages');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        errorContainer.innerHTML = ''; 
        
       
        const username = form.username.value.trim();
        const password = form.password.value.trim();
        
        
        if (!username || !password) {
            showError('Debe llenar todos los campos');
            return;
        }

        try {
      
            const response = await fetch(form.action, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': form.csrfmiddlewaretoken.value
                },
                body: new FormData(form)
            });
            
            const data = await response.json();

            if (data.success) {
                window.location.href = data.redirect_url;
            } else {
                showError(data.error || 'Usuario o contraseña incorrectos');
            }
            
        } catch (error) {
            showError('Error de conexión con el servidor');
        }
    });

    function showError(message) {
        errorContainer.innerHTML = `
            <p class="error">${message}</p>
        `;
    }
});