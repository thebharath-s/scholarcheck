const form = document.querySelector("form");

if (form) {
    const disabilitySelect = form.querySelector('[name="has_disability"]');
    const disabilityField = form.querySelector("[data-disability-field]");
    const disabilityInput = form.querySelector('[name="disability"]');
    const numericRules = {
        family_income: {
            isValid: (value) => value >= 0,
            message: "Enter a number greater than or equal to 0",
        },
        percentile_12: {
            isValid: (value) => value >= 0 && value <= 100,
            message: "Enter a number between 0 and 100",
        },
        disability: {
            isValid: (value) => value >= 0 && value <= 100,
            message: "Enter a number between 0 and 100",
            isEnabled: () => !disabilitySelect || disabilitySelect.value === "yes",
        },
        girls_in_family: {
            isValid: (value) => Number.isInteger(value) && value >= 0,
            message: "Enter a whole number greater than or equal to 0",
        },
    };

    const clearNumericError = (field) => {
        field.removeAttribute("aria-invalid");
        field.parentElement
            .querySelector('[data-client-validation-error="true"]')
            ?.remove();
    };

    const validateNumericField = (field) => {
        const rule = numericRules[field.name];
        if (!rule) {
            return true;
        }

        if (rule.isEnabled && !rule.isEnabled()) {
            clearNumericError(field);
            return true;
        }

        const rawValue = field.value.trim();
        if (!rawValue) {
            clearNumericError(field);
            return true;
        }

        const value = Number(rawValue);
        if (Number.isFinite(value) && rule.isValid(value)) {
            clearNumericError(field);
            return true;
        }

        field.setAttribute("aria-invalid", "true");
        let error = field.parentElement.querySelector(
            '[data-client-validation-error="true"]',
        );
        if (!error) {
            error = document.createElement("small");
            error.className = "field-error";
            error.dataset.clientValidationError = "true";
            field.insertAdjacentElement("afterend", error);
        }
        error.textContent = rule.message;
        return false;
    };

    const numericFields = form.querySelectorAll(
        'input[name="family_income"], input[name="percentile_12"], ' +
        'input[name="disability"], input[name="girls_in_family"]',
    );

    numericFields.forEach((field) => {
        field.addEventListener("blur", () => validateNumericField(field));
    });

    if (disabilitySelect && disabilityField && disabilityInput) {
        const updateDisabilityField = () => {
            const hasDisability = disabilitySelect.value === "yes";
            disabilityField.hidden = !hasDisability;
            disabilityInput.disabled = !hasDisability;
            disabilityInput.required = hasDisability;
            if (!hasDisability) {
                clearNumericError(disabilityInput);
            }
        };

        disabilitySelect.addEventListener("change", updateDisabilityField);
        updateDisabilityField();
    }

    form.addEventListener("submit", (event) => {
        const requiredFields = form.querySelectorAll("[required]");
        let hasInvalidField = false;

        numericFields.forEach((field) => {
            if (!validateNumericField(field)) {
                hasInvalidField = true;
            }
        });

        requiredFields.forEach((field) => {
            if (!field.value.trim()) {
                field.setAttribute("aria-invalid", "true");
                hasInvalidField = true;
            } else if (
                !numericRules[field.name] ||
                !field.parentElement.querySelector(
                    '[data-client-validation-error="true"]',
                )
            ) {
                field.removeAttribute("aria-invalid");
            }
        });

        const firstInvalid = form.querySelector('[aria-invalid="true"]');
        if (hasInvalidField && firstInvalid) {
            event.preventDefault();
            firstInvalid.focus();
        }
    });
}
