const mybtn = document.getElementById('btnexpand');
const mydiv = document.getElementById('sidenav');

mybtn.addEventListener('click', () => {
    if (parseInt(mydiv.style.width) === "20svw") {
        mydiv.style.width = "4.8svw";
    } else {
        mydiv.style.width = "20svw";
    }
});