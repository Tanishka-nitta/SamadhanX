
document.addEventListener("DOMContentLoaded", function () {

    // ======================================
    // OFFICER STATUS FORM VALIDATION
    // ======================================

    const statusForm = document.getElementById(
        "officerStatusForm"
    );

    if (statusForm) {

        statusForm.addEventListener("submit", function (event) {

            const status = document.getElementById("status");

            if (!status || !status.value) {

                event.preventDefault();

                alert("Please select a complaint status.");

                return;
            }

            const confirmed = confirm(
                "Are you sure you want to update this complaint?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    }


    // ======================================
    // TABLE SEARCH
    // ======================================

    const searchInput = document.getElementById(
        "officerComplaintSearch"
    );

    const complaintTable = document.querySelector(
        ".data-table tbody"
    );

    if (searchInput && complaintTable) {

        searchInput.addEventListener("input", function () {

            const searchText = this.value.toLowerCase();

            const rows = complaintTable.querySelectorAll("tr");

            rows.forEach(function (row) {

                const rowText = row.textContent.toLowerCase();

                row.style.display = rowText.includes(searchText)
                    ? ""
                    : "none";

            });

        });

    }

});
