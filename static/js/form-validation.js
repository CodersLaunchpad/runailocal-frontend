// Email and password validation functions
function validateEmail(email) {
    // Use a regular expression to validate email format
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return emailRegex.test(email);
  }
  
  function validatePassword(password) {
    // Password must be at least 8 characters
    if (password.length < 8) {
      return {
        valid: false,
        message: "Password must be at least 8 characters long"
      };
    }
    
    // Password must contain at least one uppercase letter
    if (!/[A-Z]/.test(password)) {
      return {
        valid: false,
        message: "Password must contain at least one uppercase letter"
      };
    }
    
    // Password must contain at least one digit
    if (!/[0-9]/.test(password)) {
      return {
        valid: false,
        message: "Password must contain at least one number"
      };
    }
    
    // Password must contain at least one special character
    if (!/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password)) {
      return {
        valid: false,
        message: "Password must contain at least one special character"
      };
    }
    
    return {
      valid: true,
      message: "Password is strong"
    };
  }
  
  // Add the validation to the DOM ready function
  document.addEventListener("DOMContentLoaded", function() {
    const form = document.getElementById("email-form");
    if (!form) return;
    
    const emailInput = document.getElementById("Email");
    const emailStatus = document.getElementById("email-status");
    const passwordInput = document.getElementById("Password");
    const confirmPasswordInput = document.getElementById("Confirm-Password");
    const passwordStatus = document.createElement("span");
    passwordStatus.id = "password-status";
    passwordStatus.style.fontSize = "0.9em";
    passwordStatus.style.marginLeft = "8px";
    passwordInput.parentNode.appendChild(passwordStatus);
    
    // Add password match status element
    const passwordMatchStatus = document.createElement("span");
    passwordMatchStatus.id = "password-match-status";
    passwordMatchStatus.style.fontSize = "0.9em";
    passwordMatchStatus.style.marginLeft = "8px";
    confirmPasswordInput.parentNode.appendChild(passwordMatchStatus);
    
    // Email validation on input
    emailInput.addEventListener("input", function() {
      const email = this.value.trim();
      if (email.length === 0) {
        emailStatus.textContent = "";
        return;
      }
      
      if (validateEmail(email)) {
        emailStatus.textContent = "Valid email format";
        emailStatus.style.color = "green";
        this.setCustomValidity("");
      } else {
        emailStatus.textContent = "Invalid email format";
        emailStatus.style.color = "red";
        this.setCustomValidity("Please enter a valid email address");
      }
    });
    
    // Password validation on input
    passwordInput.addEventListener("input", function() {
      const password = this.value;
      const validationResult = validatePassword(password);
      
      passwordStatus.textContent = validationResult.message;
      passwordStatus.style.color = validationResult.valid ? "green" : "red";
      
      this.setCustomValidity(validationResult.valid ? "" : validationResult.message);
      
      // Check password match if confirm password has value
      if (confirmPasswordInput.value) {
        checkPasswordMatch();
      }
    });
    
    // Check if passwords match
    function checkPasswordMatch() {
      if (passwordInput.value === confirmPasswordInput.value) {
        passwordMatchStatus.textContent = "Passwords match";
        passwordMatchStatus.style.color = "green";
        confirmPasswordInput.setCustomValidity("");
      } else {
        passwordMatchStatus.textContent = "Passwords do not match";
        passwordMatchStatus.style.color = "red";
        confirmPasswordInput.setCustomValidity("Passwords must match");
      }
    }
    
    // Confirm password validation
    confirmPasswordInput.addEventListener("input", checkPasswordMatch);
    
    // Form submission
    form.addEventListener("submit", function(event) {
      // Validate email
      const email = emailInput.value.trim();
      if (!validateEmail(email)) {
        event.preventDefault();
        emailStatus.textContent = "Please enter a valid email address";
        emailStatus.style.color = "red";
        emailInput.focus();
        return;
      }
      
      // Validate password
      const password = passwordInput.value;
      const passwordValidation = validatePassword(password);
      if (!passwordValidation.valid) {
        event.preventDefault();
        passwordStatus.textContent = passwordValidation.message;
        passwordStatus.style.color = "red";
        passwordInput.focus();
        return;
      }
      
      // Validate password match
      if (passwordInput.value !== confirmPasswordInput.value) {
        event.preventDefault();
        passwordMatchStatus.textContent = "Passwords do not match";
        passwordMatchStatus.style.color = "red";
        confirmPasswordInput.focus();
        return;
      }
      
      // If we get here, the form is valid
      // The default form handler will take care of submission
    });
  });