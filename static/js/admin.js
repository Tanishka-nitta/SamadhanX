
document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // COMPLAINT SEARCH
    // ======================================

    const searchInput = document.getElementById(
        "adminComplaintSearch"
    );

    const complaintTable = document.getElementById(
        "adminComplaintsTable"
    );

    if (searchInput && complaintTable) {

        searchInput.addEventListener("input", function () {

            const searchText = this.value.toLowerCase();

            const rows = complaintTable.querySelectorAll("tbody tr");

            rows.forEach(function (row) {

                const rowText = row.textContent.toLowerCase();

                row.style.display = rowText.includes(searchText)
                    ? ""
                    : "none";

            });

        });

    }


    // ======================================
    // ASSIGNMENT FORM CONFIRMATION
    // ======================================

    const assignmentForms = document.querySelectorAll(
        ".assignment-form"
    );

    assignmentForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const department = form.querySelector(
                '[name="department_id"]'
            );

            const officer = form.querySelector(
                '[name="officer_id"]'
            );

            if (
                !department ||
                !department.value ||
                !officer ||
                !officer.value
            ) {

                event.preventDefault();

                alert("Please select both a department and an officer.");

                return;
            }

            if (!confirm("Confirm complaint assignment?")) {
                event.preventDefault();
            }

        });

    });


    // ======================================
    // DEPARTMENT FORM VALIDATION
    // ======================================

    const departmentForm = document.querySelector(
        'form[action="/admin/manage-departments/add"]'
    );

    if (departmentForm) {

        departmentForm.addEventListener("submit", function (event) {

            const name = document.getElementById(
                "departmentName"
            );

            if (!name || name.value.trim().length < 2) {

                event.preventDefault();

                alert("Please enter a valid department name.");

            }

        });

    }


    // ======================================
    // MANUAL REVIEW CONFIRMATION
    // ======================================

    const reviewForms = document.querySelectorAll(
        'form[action*="complete-review"]'
    );

    reviewForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            if (!confirm("Confirm this complaint review?")) {
                event.preventDefault();
            }

        });

    });

});
