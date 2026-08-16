// ==========================
// ATS SYSTEM SCRIPT
// ==========================

document.addEventListener("DOMContentLoaded", function () {

    console.log("AI Resume Screening System Loaded");

    animateBars();
    animateCards();
    animateTableRows();

});

// ==========================
// LOGIN & REGISTER VALIDATION
// ==========================

function validateUsername() {

    let username = document.getElementById("username");

    if (!username) return true;

    let error = document.getElementById("userError");

    if (username.value.trim() === "") {

        error.innerHTML = "Username is required";
        return false;
    }

    if (!/^[A-Za-z]+$/.test(username.value)) {

        error.innerHTML = "Only letters allowed";
        return false;
    }

    error.innerHTML = "";
    return true;
}

function validatePassword() {

    let password = document.getElementById("password");

    if (!password) return true;

    let error = document.getElementById("passError");

    let pattern =
        /^(?=.*[A-Z])(?=.*\d)(?=.*[@#$%^&+=!]).{8,}$/;

    if (password.value.trim() === "") {

        error.innerHTML = "Password is required";
        return false;
    }

    if (!pattern.test(password.value)) {

        error.innerHTML =
            "Minimum 8 chars, 1 Capital, 1 Number, 1 Special Character";

        return false;
    }

    error.innerHTML = "";
    return true;
}

function validateForm() {

    return validateUsername() && validatePassword();
}

// ==========================
// FILE UPLOAD PREVIEW
// ==========================

function showFileName() {

    let fileInput = document.getElementById("fileInput");

    if (!fileInput) return;

    let fileName = document.getElementById("fileName");

    if (fileInput.files.length > 0) {

        fileName.innerHTML =
            "📄 Selected: " + fileInput.files[0].name;
    }
}

// ==========================
// ANIMATE ATS BARS
// ==========================

function animateBars() {

    let bars = document.querySelectorAll(".bar");

    bars.forEach(bar => {

        let width = bar.style.width;

        bar.style.width = "0";

        setTimeout(() => {

            bar.style.transition = "1.5s";
            bar.style.width = width;

        }, 300);
    });
}

// ==========================
// CARD HOVER EFFECT
// ==========================

function animateCards() {

    let cards = document.querySelectorAll(
        ".card, .job-card, .stat-card"
    );

    cards.forEach(card => {

        card.addEventListener("mouseenter", () => {

            card.style.transform = "translateY(-5px)";
        });

        card.addEventListener("mouseleave", () => {

            card.style.transform = "translateY(0)";
        });
    });
}

// ==========================
// TABLE ROW FADE ANIMATION
// ==========================

function animateTableRows() {

    let rows = document.querySelectorAll("tbody tr");

    rows.forEach((row, index) => {

        row.style.opacity = "0";
        row.style.transform = "translateY(20px)";

        setTimeout(() => {

            row.style.transition = "0.5s";
            row.style.opacity = "1";
            row.style.transform = "translateY(0)";

        }, index * 100);
    });
}

// ==========================
// SCORE CIRCLE ANIMATION
// ==========================

function animateScoreCircle() {

    let circle = document.querySelector(".score-circle");

    if (!circle) return;

    circle.style.transform = "scale(0)";

    setTimeout(() => {

        circle.style.transition = "0.8s";
        circle.style.transform = "scale(1)";

    }, 300);
}

animateScoreCircle();

// ==========================
// TOAST MESSAGE
// ==========================

function showToast(message) {

    let toast = document.createElement("div");

    toast.innerHTML = message;

    toast.style.position = "fixed";
    toast.style.top = "20px";
    toast.style.right = "20px";
    toast.style.background = "#28a745";
    toast.style.color = "white";
    toast.style.padding = "12px 20px";
    toast.style.borderRadius = "8px";
    toast.style.zIndex = "9999";

    document.body.appendChild(toast);

    setTimeout(() => {

        toast.remove();

    }, 3000);
}

// ==========================
// CONFIRM APPLY
// ==========================

function confirmApply() {

    return confirm(
        "Are you sure you want to apply for this job?"
    );
}

// ==========================
// CONFIRM JOB POST
// ==========================

function confirmPost() {

    return confirm(
        "Post this job opening?"
    );
}

// ==========================
// PROFILE CIRCLE DROPDOWN
// ==========================

function toggleProfileMenu() {

    let dropdown = document.getElementById("profileDropdown");

    if (dropdown) {
        dropdown.classList.toggle("show");
    }
}

// Close the dropdown when clicking anywhere outside it
document.addEventListener("click", function (e) {

    let menu = document.querySelector(".profile-menu");
    let dropdown = document.getElementById("profileDropdown");

    if (menu && dropdown && !menu.contains(e.target)) {
        dropdown.classList.remove("show");
    }
});

// ==========================
// CHANGE PASSWORD MODAL
// ==========================

function openChangePasswordModal() {

    let modal = document.getElementById("changePasswordModal");
    let dropdown = document.getElementById("profileDropdown");

    if (modal) modal.classList.add("show");
    if (dropdown) dropdown.classList.remove("show");
}

function closeChangePasswordModal() {

    let modal = document.getElementById("changePasswordModal");
    if (!modal) return;

    modal.classList.remove("show");

    document.getElementById("currentPassword").value = "";
    document.getElementById("newPassword").value = "";

    let msg = document.getElementById("changePasswordMsg");
    msg.innerHTML = "";
}

function submitChangePassword() {

    let currentPassword = document.getElementById("currentPassword").value.trim();
    let newPassword = document.getElementById("newPassword").value.trim();
    let msg = document.getElementById("changePasswordMsg");

    if (!currentPassword || !newPassword) {
        msg.style.color = "#dc3545";
        msg.innerHTML = "Both fields are required";
        return;
    }

    fetch("/change_password", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            current_password: currentPassword,
            new_password: newPassword
        })
    })
    .then(res => res.json())
    .then(data => {

        if (data.success) {
            msg.style.color = "#28a745";
            msg.innerHTML = data.message;

            setTimeout(() => {
                closeChangePasswordModal();
            }, 1500);

        } else {
            msg.style.color = "#dc3545";
            msg.innerHTML = data.message;
        }
    })
    .catch(() => {
        msg.style.color = "#dc3545";
        msg.innerHTML = "Something went wrong. Please try again.";
    });
}