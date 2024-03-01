document.addEventListener('DOMContentLoaded', function () {
    // Move a definição do toggleButton para dentro do escopo onde é usada
    var toggleButton = document.getElementById("btnexpand");

    toggleButton.addEventListener('click', function () {
        toggleNav();
    });
});

function toggleNav() {
    var sidenav = document.getElementById("sidenav");
    var toggleButton = document.getElementById("btnexpand"); // Adiciona um ID ao botão no seu HTML

    if (sidenav.style.width === "20svw") {
        sidenav.style.width = "4.8svw";
        expandText.style.opacity = 1;
        collapseText.style.opacity = 0;
    } else {
        sidenav.style.width = "20svw";
        expandText.style.opacity = 0;
        collapseText.style.opacity = 1;
    }
}