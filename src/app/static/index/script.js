const contact = document.querySelector('#contact');
const modal = document.querySelector('#modal');

if (contact && modal) {
	contact.addEventListener('click', () => {
		modal.classList.toggle('active');
});
}