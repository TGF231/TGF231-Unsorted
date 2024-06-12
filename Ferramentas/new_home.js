// Adicionando evento de clique aos elementos li
var sidenavul = document.getElementById('sidenavul');
var ferramenta = document.getElementById('ferramenta');

sidenavul.addEventListener('click', function (event) {
    if (event.target.tagName === 'LI') {
        var novoSrc = event.target.getAttribute('data-src');
        ferramenta.src = novoSrc;
    }
});