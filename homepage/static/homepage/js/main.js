// Актуальный год в подвале сайта
document.addEventListener("DOMContentLoaded", function () {
    const yearNode = document.getElementById("current-year");
    if (yearNode) {
        yearNode.textContent = new Date().getFullYear();
    }
});
