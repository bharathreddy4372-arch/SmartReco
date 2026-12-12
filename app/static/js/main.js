document.addEventListener("DOMContentLoaded", () => {
  const cards = document.querySelectorAll(
    ".product-list-card, .recommendation-card",
  );
  cards.forEach((card, index) => {
    card.style.transitionDelay = `${index * 40}ms`;
  });
});
