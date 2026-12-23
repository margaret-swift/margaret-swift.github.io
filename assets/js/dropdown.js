document.addEventListener("DOMContentLoaded", function () {
  const menus = document.querySelectorAll(
    ".masthead__menu-item.has-dropdown"
  );

  function closeMenu(menu) {
    menu.classList.remove("is-open");
    const button = menu.querySelector(".masthead__dropdown-toggle");
    if (button) button.setAttribute("aria-expanded", "false");
  }

  menus.forEach(function (menu) {
    const button = menu.querySelector(".masthead__dropdown-toggle");
    if (!button) return;

    button.addEventListener("click", function (event) {
      event.preventDefault();
      event.stopPropagation();

      const shouldOpen = !menu.classList.contains("is-open");

      menus.forEach(closeMenu);

      if (shouldOpen) {
        menu.classList.add("is-open");
        button.setAttribute("aria-expanded", "true");
      }
    });
  });

  document.addEventListener("click", function (event) {
    menus.forEach(function (menu) {
      if (!menu.contains(event.target)) closeMenu(menu);
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") menus.forEach(closeMenu);
  });
});