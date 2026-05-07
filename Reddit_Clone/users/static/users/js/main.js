document.addEventListener('DOMContentLoaded', () => {

    // --- THEME ENGINE ---
    window.applyTheme = function(theme) {
        if (theme === 'light') { document.body.classList.add('light-theme'); } 
        else if (theme === 'dark') { document.body.classList.remove('light-theme'); } 
        else {
            if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
                document.body.classList.add('light-theme');
            } else { document.body.classList.remove('light-theme'); }
        }
        document.querySelectorAll('.check-icon').forEach(icon => icon.style.display = 'none');
        const checkIcon = document.getElementById('check-' + theme);
        if (checkIcon) checkIcon.style.display = 'inline';
    };

    window.setTheme = function(theme) {
        localStorage.setItem('reddit-theme', theme); 
        window.applyTheme(theme);
    };

    const savedTheme = localStorage.getItem('reddit-theme') || 'auto';
    window.applyTheme(savedTheme);

    // --- MODALS & DROPDOWNS ---
    const signupModal = document.getElementById('signup-modal');
    const loginModal = document.getElementById('login-modal');
    const displayModal = document.getElementById('display-modal');
    const profileDropdown = document.getElementById('profile-dropdown');
    const profileContainer = document.getElementById('profile-menu-container');

    // Button Listeners
    if(document.getElementById('nav-signup-btn')) document.getElementById('nav-signup-btn').addEventListener('click', () => signupModal.classList.add('active'));
    if(document.getElementById('nav-login-btn')) document.getElementById('nav-login-btn').addEventListener('click', () => loginModal.classList.add('active'));
    
    if(document.getElementById('open-display-modal')) {
        document.getElementById('open-display-modal').addEventListener('click', (e) => {
            e.preventDefault();
            displayModal.classList.add('active');
            profileDropdown.style.display = 'none';
        });
    }

    if(document.getElementById('profile-dropdown-btn')) {
        document.getElementById('profile-dropdown-btn').addEventListener('click', (e) => {
            e.stopPropagation();
            profileDropdown.style.display = profileDropdown.style.display === 'block' ? 'none' : 'block';
        });
    }

    // Global Functions
    window.closeAuthModals = () => {
        if(signupModal) signupModal.classList.remove('active');
        if(loginModal) loginModal.classList.remove('active');
    };
    window.closeDisplayModal = () => { if(displayModal) displayModal.classList.remove('active'); };
    window.switchToLogin = () => { window.closeAuthModals(); loginModal.classList.add('active'); };
    window.switchToSignup = () => { window.closeAuthModals(); signupModal.classList.add('active'); };

    // Outside Click Handling
    window.onclick = function(event) {
        if (event.target === signupModal || event.target === loginModal) window.closeAuthModals();
        if (event.target === displayModal) window.closeDisplayModal();
        if (profileContainer && !profileContainer.contains(event.target)) profileDropdown.style.display = 'none';
    };

    // --- FORM VALIDATION ---
    const signupSubmit = document.getElementById('signup-submit');
    const loginSubmit = document.getElementById('login-submit');
    
    if(signupSubmit) {
        document.getElementById('signup-modal').addEventListener('input', () => {
            signupSubmit.disabled = !(document.getElementById('signup-username').value && document.getElementById('signup-email').value && document.getElementById('signup-password').value);
        });
    }
    if(loginSubmit) {
        document.getElementById('login-modal').addEventListener('input', () => {
            loginSubmit.disabled = !(document.getElementById('login-username').value && document.getElementById('login-password').value);
        });
    }
});