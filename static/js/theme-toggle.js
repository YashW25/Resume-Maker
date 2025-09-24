document.addEventListener("DOMContentLoaded", function () {
    var themeToggleBtn = document.getElementById("themeToggle");
    themeToggleBtn.addEventListener("click", function () {
        var body = document.body;
        if (body.classList.contains("bg-dark")) {
            body.classList.remove("bg-dark");
            body.classList.add("bg-light");
        } else {
            body.classList.remove("bg-light");
            body.classList.add("bg-dark");
        }
    });
});
