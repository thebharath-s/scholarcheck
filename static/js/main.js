const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;

document.querySelectorAll('form[method="post"]').forEach((form) => {
    if (csrfToken && !form.querySelector('input[name="csrf_token"]')) {
        const input = document.createElement("input");
        input.type = "hidden";
        input.name = "csrf_token";
        input.value = csrfToken;
        form.appendChild(input);
    }
});

const form = document.querySelector("form");

if (form) {
    form.addEventListener("submit", (event) => {
        const requiredFields = form.querySelectorAll("[required]");
        let firstInvalid = null;

        requiredFields.forEach((field) => {
            if (!field.value.trim()) {
                field.setAttribute("aria-invalid", "true");
                firstInvalid ||= field;
            } else {
                field.removeAttribute("aria-invalid");
            }
        });

        if (firstInvalid) {
            event.preventDefault();
            firstInvalid.focus();
        }
    });
}
