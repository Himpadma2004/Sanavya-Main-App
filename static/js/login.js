// Password toggle functionality
function togglePassword() {
    const passwordInput = document.getElementById('id_password');
    const toggleButton = document.querySelector('.password-toggle');
    if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        toggleButton.textContent = '🙈';
    } else {
        passwordInput.type = 'password';
        toggleButton.textContent = '👁';
    }
}

// Add some interactive effects
document.addEventListener('DOMContentLoaded', function() {
    // Add click animation to floating vegetables
    const floatingElements = document.querySelectorAll('.floating-element');
    floatingElements.forEach(element => {
        element.addEventListener('click', function() {
            this.style.transform = 'scale(1.2) rotate(360deg)';
            setTimeout(() => {
                this.style.transform = '';
            }, 500);
        });
    });

    // Salad bowl interaction
    const saladBowl = document.querySelector('.salad-bowl');
    if (saladBowl) {
        const ingredients = saladBowl.querySelectorAll('.ingredient');
        saladBowl.addEventListener('click', function() {
            ingredients.forEach((ingredient, index) => {
                setTimeout(() => {
                    ingredient.style.animation = 'none';
                    ingredient.style.transform = 'translateY(-20px) scale(1.2)';
                    setTimeout(() => {
                        ingredient.style.animation = 'ingredientBob 2s ease-in-out infinite';
                        ingredient.style.transform = '';
                    }, 300);
                }, index * 50);
            });
        });
    }

    // Input focus effects
    document.querySelectorAll('.form-input').forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.style.transform = 'translateY(-2px)';
        });
        input.addEventListener('blur', function() {
            this.parentElement.style.transform = '';
        });
    });
}); 