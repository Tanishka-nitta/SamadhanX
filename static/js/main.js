document.addEventListener("DOMContentLoaded", function () {

    // Close mobile navigation after clicking a navigation link.

    const navLinks = document.querySelectorAll(
        ".navbar-collapse .nav-link"
    );

    const navbarCollapse = document.querySelector(
        ".navbar-collapse"
    );

    navLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            if (
                navbarCollapse &&
                navbarCollapse.classList.contains("show")
            ) {

                const collapse =
                    bootstrap.Collapse.getOrCreateInstance(
                        navbarCollapse
                    );

                collapse.hide();

            }

        });

    });

    // Confirm before requesting further action on a complaint.

    const reopenButtons = document.querySelectorAll(
        ".reopen-button"
    );

    reopenButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {

            const confirmed = confirm(
                "Do you want to request further action on this complaint?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });

});